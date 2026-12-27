#!/usr/bin/env python3
"""Safe local heartbeat daemon. No network, no API, no credential variables."""
import fcntl
import json
import os
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "katalyst-merged-v2.84.py")
STATUS_FILE = os.path.join(HERE, "heartbeat-daemon.json")
PAUSE_FILE = os.path.join(HERE, "heartbeat.paused")
LOCK_FILE = os.path.join(".heartbeat-daemon.lock")
stop = False


def now():
    return datetime.now(timezone.utc).isoformat()


def status(state):
    state = dict(state)
    state["updated_at"] = now()
    state["paused"] = os.path.exists(PAUSE_FILE)
    state["api_calls"] = 0
    state["ports_opened"] = "none"
    state["network"] = "none"
    tmp = STATUS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    os.replace(tmp, STATUS_FILE)


def main():
    global stop
    if os.environ.get("KATALYST_HEARTBEAT", "").lower() == "off":
        status({"running": False, "reason": "off by environment"})
        return 0
    lock = open(os.path.join(HERE, LOCK_FILE), "a+")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except Exception:
        return 1

    def handle(_sig, _frame):
        global stop
        stop = True

    signal.signal(signal.SIGTERM, handle)
    signal.signal(signal.SIGINT, handle)
    interval = 120
    state = {"running": True, "started_at": now(), "interval_s": interval,
             "ticks": 0, "failures": 0}
    status(state)
    while not stop:
        time.sleep(5)
        if stop or os.path.exists(PAUSE_FILE) or not os.path.exists(ENGINE):
            continue
        try:
            env = os.environ.copy()
            for key in list(env):
                upper = key.upper()
                if any(x in upper for x in (
                        "KEY", "TOKEN", "SECRET", "PASSWORD", "AUTH", "CREDENTIAL")):
                    env.pop(key, None)
            env["KATALYST_HEARTBEAT_CHILD"] = "1"
            result = subprocess.run(
                [sys.executable, ENGINE, "--alive-tick-daemon"],
                cwd=HERE, env=env, capture_output=True, text=True,
                timeout=45)
            if result.returncode == 0:
                state["ticks"] += 1
                state["last_tick_at"] = now()
                state["last_error"] = None
            else:
                state["failures"] += 1
                state["last_error"] = "engine exit %d" % result.returncode
        except Exception as exc:
            state["failures"] += 1
            state["last_error"] = str(exc)
        status(state)
    state["running"] = False
    state["stopped_at"] = now()
    status(state)
    return 0


if __name__ == "__main__":
    sys.exit(main())
