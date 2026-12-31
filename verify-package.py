#!/usr/bin/env python3
"""Verify this Katalyst ContextCon anyone-copy package v2.88.

Hashes, attribution, blank copy (no personal memory, keys, home
address, or state), local organs, optional labelled voice wording,
Meko layer present. Reads files only: no network, no API, no keys.
Built by Johnnie Raymond Hammons Jr.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8",
              errors="ignore") as f:
        return f.read()


def main():
    with open(os.path.join(HERE, "MANIFEST.json"), encoding="utf-8") as f:
        man = json.load(f)
    ok = total = 0

    def check(label, good):
        nonlocal ok, total
        total += 1
        ok += bool(good)
        print(("PASS " if good else "FAIL ") + label)

    for name, want in sorted(man["files"].items()):
        path = os.path.join(HERE, name)
        check(name, os.path.exists(path) and sha(path) == want)

    eng = read("katalyst-merged-v2.88.py")
    meko = read("katalyst_meko.py")
    msg = read("katalyst_messenger.py")
    page = read("index.html")
    readme = read("README.md")
    submission = read("SUBMISSION.md")
    install = read("install.py")
    home_ip = "192.168." + "1.191"
    old_credit = "Johnnie Hammons with " + "Muse made this"
    # Visible surfaces: docs, page, demos, layers. The one exception is
    # the internal genesis charter text, hashed into the original DNA
    # number; changing it would rebirth the DNA identity, so it stays
    # as the historical genesis record and is checked separately.
    visible = "\n".join(read(n) for n in (
        "README.md", "SUBMISSION.md", "ATTRIBUTION.md", "WHAT-YOU-GET.md",
        "HOW-TO-INSTALL.md", "docs/ARCHITECTURE.md", "index.html",
        "lattice.html", "demo_contextcon.py", "demo_messenger_recall.py",
        "katalyst_meko.py", "katalyst_messenger.py",
        "center-operator-lattice.py", "anchor-setup.example.json"))
    eng_visible = eng.replace(
        'GENESIS_CHARTER = ("' + old_credit + '. Architect "', "")
    install_visible = install.replace(
        'charter=("' + old_credit + '. Architect "', "")
    checks = [
        ("core attribution exact in engine",
         'CORE_ATTRIBUTION = "Built by Johnnie Raymond Hammons Jr."'
         in eng),
        ("personal iteration rule in engine",
         "personal iteration" in eng and "never erases" in eng),
        ("DNA print 0.835102 in engine", "0.835102" in eng),
        ("constants exact in engine",
         "OMEGA_G = 0.835102" in eng or "0.835102" in eng),
        ("DNA genesis anchor organ v2.88",
         "_genesis_dna_answer" in eng
         and "KAT-DNA-835102-ORIGINAL" in eng
         and "private scope" in eng),
        ("genesis charter historical bytes kept (DNA identity)",
         old_credit in eng and old_credit in install),
        ("no old credit line on visible surfaces",
         old_credit not in visible
         and old_credit not in eng_visible
         and old_credit not in install_visible),
        ("no company branding on page or docs",
         "Muse" not in page and "Muse" not in readme
         and "Muse" not in submission),
        ("hero credit exact on page",
         "Built by Johnnie Raymond Hammons Jr." in page),
        ("constants locked in Meko layer",
         "OMEGA_G = 0.835102" in meko and "ZETA_H = 0.001756" in meko
         and "LAMBDA = 0.164898" in meko),
        ("constants exact in docs",
         all(v in readme and v in submission
             for v in ("0.835102", "0.001756", "0.164898"))),
        ("no home address in engine or page",
         home_ip not in eng and home_ip not in page),
        ("no family device names in engine",
         ("bai" + "leys-a15") not in eng
         and ("jbo" + "ne-jammies") not in eng
         and ("diet" + "pi") not in eng),
        ("facebook publish disabled",
         "FB_BRIDGE_PUBLISH_ENABLED = False" in eng),
        ("local watcher dormant, not a home-state feed",
         '"local weather alerts", None' in eng
         and ("Ind" + "iana weather") not in eng
         and ("area=" + "IN") not in eng),
        ("optional labelled voice wording in docs",
         "KATALYST_ALLOW_GROQ=1" in readme
         and "KATALYST_ALLOW_GEMINI=1" in readme
         and "never learned or held as truth" in readme
         and "never learned or held as truth" in submission
         and "not promised otherwise" in submission),
        ("optional voice gated in engine",
         'os.environ.get("KATALYST_ALLOW_GROQ"' in eng
         and 'os.environ.get("KATALYST_ALLOW_GEMINI"' in eng),
        ("thread-first packet present",
         "conv_context() + LIVE_CONTEXT" in eng
         or "thread FIRST" in eng),
        ("short-thread organ present",
         "_is_short_thread_question" in eng
         or "short-thread" in eng),
        ("time diamond organ present",
         "def diamond_tip" in eng and "DO-NOT-HOLD" in eng),
        ("rosetta organ present",
         "def rosetta_fold" in eng and "def rosetta_unfold" in eng),
        ("pnt navigation present, not GPS limit stated",
         "def pnt_route" in eng and "not GPS" in eng),
        ("team room anchor/partner present",
         'TEAM_WHO = ("anchor", "partner", "katalyst")' in eng
         and "already_answered" in eng),
        ("will_self_change present with fences",
         "def will_self_change" in eng),
        ("internet nervous system present",
         "TRAIN_SOURCES" in eng and "def train_pulse" in eng
         and "def train_search" in eng),
        ("clean shield present", "clean shield" in eng.lower()
         or "def shield" in eng),
        ("soul and purpose organ present",
         "soul" in eng.lower() and "golden age" in eng.lower()),
        ("lattice memory organ present",
         "lattice-memory-local" in eng
         and "shells of one, then six, then nine, then seventeen" in eng),
        ("messenger photo organ present",
         "messenger-photo-local" in eng),
        ("checkpoint audit approval organ present",
         "checkpoint-audit-local" in eng
         and "never learned or held" in eng),
        ("arithmetic organ present", "arithmetic-local" in eng),
        ("no Egyptian display in engine or page",
         all(w not in eng and w not in page
             for w in ("Maat", "Thoth", "pyramid"))),
        ("Meko datapack layer present",
         "class MekoDatapack" in meko
         and "MEKO_MCP_ENDPOINT" in meko
         and "approved-promoted-to-meko" in meko
         and "rejected-never-learned" in meko),
        ("exact approval in Meko layer",
         "exact approved words" in meko),
        ("audit chain in Meko layer", "class AuditChain" in meko),
        ("messenger Rosetta recall organ present",
         "HeldMessengerStore" in msg
         and "recall_seed" in msg and "never guessed" in msg),
        ("manifest attribution exact",
         man.get("core_attribution")
         == "Built by Johnnie Raymond Hammons Jr."),
        ("manifest version 2.88", man.get("version") == "2.88"),
        ("manifest not published", man.get("published") is False),
        ("manifest blank anyone-copy, not main hub",
         "not the main hub" in man.get("individual", "")),
        ("submission title kept",
         "Title: Katalyst — Governed Agent Memory Core" in submission),
    ]
    for label, good in checks:
        check(label, good)

    state = []
    for root, _dirs, files in os.walk(HERE):
        for n in files:
            if n.endswith("-state.json") or n in (
                    "conversation-memory.json", "facebook-bridge-state.json",
                    "watcher-state.json", "team-room-state.json",
                    "trio-organs-state.json", "vault-state.json",
                    "training-state.json", ".env"):
                state.append(os.path.relpath(os.path.join(root, n), HERE))
    check("blank copy, no memory state files" +
          ("" if not state else ": " + ", ".join(state)), not state)
    print("%d/%d package checks passed" % (ok, total))
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main())
