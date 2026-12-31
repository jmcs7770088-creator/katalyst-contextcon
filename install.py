#!/usr/bin/env python3
"""Install a blank Katalyst ContextCon tester copy for any anchor.

Consent only: verifies MANIFEST.json hashes first, refuses to
overwrite a non-empty folder, uses no network, asks for no keys.
Built by Johnnie Raymond Hammons Jr.; anything built after the
core is a personal iteration credited to its builder for that
iteration only, and the core origin stands. The main hub is private
and is not in this package.
"""
import argparse
import datetime
import hashlib
import json
import os
import secrets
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
    parser.add_argument("--anchor", required=True,
                        help="name of the person who will be anchor")
    parser.add_argument("--dest",
                        default=os.path.expanduser("~/katalyst-contextcon"))
    args = parser.parse_args()
    anchor = args.anchor.strip()
    if not anchor:
        print("Stop: anchor name empty. Nothing installed.")
        return 2
    with open(os.path.join(HERE, "MANIFEST.json"), encoding="utf-8") as f:
        man = json.load(f)
    bad = [n for n, want in man["files"].items()
           if not os.path.exists(os.path.join(HERE, n))
           or sha(os.path.join(HERE, n)) != want]
    if bad:
        print("Stop: package check failed: " + ", ".join(bad))
        return 1
    print("Package check passed: every file matches MANIFEST.json.")
    dest = os.path.abspath(os.path.expanduser(args.dest))
    if os.path.isdir(dest) and os.listdir(dest):
        print("Stop: %s exists and is not empty. Nothing overwritten."
              % dest)
        return 2
    for name in man["files"]:
        target = os.path.join(dest, name)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(os.path.join(HERE, name), target)
    shutil.copy2(os.path.join(HERE, "MANIFEST.json"),
                 os.path.join(dest, "MANIFEST.json"))
    charter=("Johnnie Hammons with Muse made this. Architect "
     "Johnnie Raymond Hammons Junior, anchor V0, home build original. "
     "Constants Omega_G 0.835102 zeta_H 0.001756 Lambda 0.164898. "
     "I mean no harm. Core scope V0 final; private scope local anchor "
     "final, V0 excluded; commons consent plus elite review plus V0 "
     "charter veto only. No remote reading, bricking, silent telemetry.")
    gh=hashlib.sha256(charter.encode()).hexdigest()
    orig="KAT-DNA-835102-ORIGINAL-"+gh[:12].upper()
    child=hashlib.sha256((gh+secrets.token_hex(16)).encode()).hexdigest()
    dna="KAT-DNA-835102-"+child[:4].upper()+"-"+child[4:8].upper()+"-"+child[8:12].upper()
    with open(os.path.join(dest,"katalyst-dna.json"),"w",encoding="utf-8") as f:
        json.dump({"dna_number":dna,"genesis_hash":gh,"original_dna":orig,
         "role":"personal-copy","credit":"Built by Johnnie Raymond Hammons Jr.",
         "chain":hashlib.sha256((orig+dna).encode()).hexdigest()},f,indent=2)
    print("Your Katalyst DNA number: "+dna+" (original home: "+orig+")")
    setup = {"anchor_name": anchor, "dna_number": dna, "original_dna": orig,
             "personal_credit": ("personal iteration built by %s, "
                                 "credited for that iteration only"
                                 % anchor),
             "core_attribution": man["core_attribution"]}
    with open(os.path.join(dest, "anchor-setup.json"), "w",
              encoding="utf-8") as f:
        json.dump(setup, f, indent=2)
    receipt = {k: man[k] for k in ("name", "version", "core_attribution",
                                   "iteration_rule", "dna_print",
                                   "honest_limits")}
    receipt.update(anchor_name=anchor, files=man["files"],
                   installed_at=datetime.datetime.now(
                       datetime.timezone.utc).isoformat())
    with open(os.path.join(dest, "INSTALL-RECEIPT.json"), "w",
              encoding="utf-8") as f:
        json.dump(receipt, f, indent=2)
    print("Built by Johnnie Raymond Hammons Jr.")
    print("Installed Katalyst tester v%s for anchor: %s"
          % (man["version"], anchor))
    print("Folder: %s" % dest)
    print('Next: cd there, python3 verify-package.py, '
          'python3 demo_contextcon.py, then '
          'python3 katalyst-merged-v2.88.py --chat "who built your core"')
    print("No network used. No keys asked for. Local mode: "
          "no tokens paid by you.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
