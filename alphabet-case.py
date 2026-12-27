#!/usr/bin/env python3
"""Standalone alphabet-case backpack for Katalyst."""
import ast
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time

VERSION = "alphabet-case-v1"
FORBIDDEN = ("api_key", "apikey", "password", "secret", "token=",
             "/phone", "personal", "architect_key", "private")


def _sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class LetterPiece:
    def __init__(self, name, kind, body, origin="johnnie"):
        self.name = name
        self.kind = kind
        self.body = body
        self.origin = origin
        self.sha = _sha(body)
        self.uses = 0

    def to_dict(self):
        return {"name": self.name, "kind": self.kind, "body": self.body,
                "origin": self.origin, "sha": self.sha, "uses": self.uses}


class AlphabetCase:
    def __init__(self, path=None):
        self.path = path
        self.pieces = {}
        self.log = []

    def add(self, name, kind, body, origin="johnnie"):
        low = (name + " " + body).lower()
        for marker in FORBIDDEN:
            if marker in low:
                return False, "cut: forbidden marker"
        if len(body.strip()) < 3:
            return False, "cut: empty piece"
        if len(body) > 20000:
            return False, "cut: oversize piece"
        self.pieces[name] = LetterPiece(name, kind, body, origin)
        return True, "kept: stacks true"

    def build_code(self, names, header="# built from alphabet case"):
        parts = [header]
        for name in names:
            piece = self.pieces[name]
            piece.uses += 1
            parts.append("# piece: %s (%s, %s)\n%s" %
                         (piece.name, piece.kind, piece.origin, piece.body))
        return "\n\n".join(parts) + "\n"

    def gate_apply(self, code, target_path, johnnie_approved=False):
        try:
            ast.parse(code)
        except SyntaxError as exc:
            return {"applied": False, "reason": "syntax fail: %s" % exc}
        low = code.lower()
        for marker in FORBIDDEN:
            if marker in low:
                return {"applied": False, "reason": "fence: %r" % marker}
        if not johnnie_approved:
            return {"applied": False,
                    "reason": "gate passed syntax and fence; waiting Johnnie"}
        backup = None
        if os.path.exists(target_path):
            backup = target_path + ".backup-%d" % int(time.time())
            shutil.copy2(target_path, backup)
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(code)
        return {"applied": True, "backup": backup, "sha": _sha(code)}


def seed_case():
    case = AlphabetCase()
    case.add("anchor-center", "pattern",
             "CENTER = 0  # operator at center")
    case.add("gap-open", "pattern",
             "GAP = 0.001756  # torsion gap")
    case.add("i-mean-no-harm", "moral",
             "MORAL = 'I mean no harm'")
    case.add("ac-bounce", "pattern",
             "def ac(n):\n    return (-1) ** n")
    case.add("overflow", "pattern",
             "def overflow(x, limit=4/9, lam=0.164898):\n"
             "    return limit + lam if x < limit else x")
    return case


def _tests():
    case = seed_case()
    assert len(case.pieces) == 5
    ok, _ = case.add("evil", "code", "api_key = 'x'")
    assert not ok
    code = case.build_code(["anchor-center", "gap-open", "ac-bounce"])
    ast.parse(code)
    with tempfile.TemporaryDirectory() as td:
        target = os.path.join(td, "out.py")
        open(target, "w").write("# old\n")
        result = case.gate_apply(code, target, johnnie_approved=True)
        assert result["applied"] and os.path.exists(result["backup"])
    print("ALL TESTS PASS")
    return True


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(0 if _tests() else 1)
    case = seed_case()
    print(case.build_code(
        ["anchor-center", "gap-open", "i-mean-no-harm"]))
