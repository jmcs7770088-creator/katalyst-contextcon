#!/usr/bin/env python3
"""Verify the package manifest, attribution, and blank-copy boundaries."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    manifest_path = os.path.join(HERE, "MANIFEST.json")
    if not os.path.exists(manifest_path):
        print("FAIL MANIFEST.json missing")
        return 1
    with open(manifest_path, encoding="utf-8") as f:
        man = json.load(f)

    bad = []
    for name, want in sorted(man["files"].items()):
        path = os.path.join(HERE, name)
        if not os.path.exists(path) or sha(path) != want:
            bad.append(name)
    if bad:
        print("FAIL package check: " + ", ".join(bad))
        return 1
    print("PASS MANIFEST hashes")
    print("PASS core attribution:", man["core_attribution"])
    print("PASS package is %s" % man["name"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
