#!/usr/bin/env python3
"""Install a blank Katalyst tester copy for an anchor."""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(
        description="Install a blank Katalyst tester copy.")
    parser.add_argument("--anchor", required=True)
    parser.add_argument("--dest",
                        default=os.path.expanduser("~/katalyst-contextcon"))
    args = parser.parse_args()
    anchor = args.anchor.strip()
    if not anchor:
        print("Stop: anchor name empty. Nothing installed.")
        return 2

    with open(os.path.join(HERE, "MANIFEST.json"), encoding="utf-8") as f:
        man = json.load(f)
    bad = [name for name, want in man["files"].items()
           if not os.path.exists(os.path.join(HERE, name))
           or sha(os.path.join(HERE, name)) != want]
    if bad:
        print("Stop: package check failed: " + ", ".join(bad))
        return 1

    dest = os.path.abspath(os.path.expanduser(args.dest))
    if os.path.isdir(dest) and os.listdir(dest):
        print("Stop: %s exists and is not empty. Nothing overwritten." % dest)
        return 2
    os.makedirs(dest, exist_ok=True)
    for name in man["files"]:
        target = os.path.join(dest, name)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(os.path.join(HERE, name), target)
    shutil.copy2(os.path.join(HERE, "MANIFEST.json"),
                 os.path.join(dest, "MANIFEST.json"))
    setup = {
        "anchor_name": anchor,
        "personal_credit": ("personal iteration built by %s, "
                            "credited for that iteration only" % anchor),
        "core_attribution": man["core_attribution"],
    }
    with open(os.path.join(dest, "anchor-setup.json"), "w",
              encoding="utf-8") as f:
        json.dump(setup, f, indent=2)
    receipt = {k: man[k] for k in (
        "name", "version", "core_attribution", "iteration_rule",
        "dna_print", "honest_limits")}
    receipt.update(anchor_name=anchor, files=man["files"],
                   installed_at=datetime.datetime.now(
                       datetime.timezone.utc).isoformat())
    with open(os.path.join(dest, "INSTALL-RECEIPT.json"), "w",
              encoding="utf-8") as f:
        json.dump(receipt, f, indent=2)
    print("Package check passed.")
    print("Johnnie Hammons with Muse made this core.")
    print("Installed Katalyst tester v%s for anchor: %s"
          % (man["version"], anchor))
    print("Folder: %s" % dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
