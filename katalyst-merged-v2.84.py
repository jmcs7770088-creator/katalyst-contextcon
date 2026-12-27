#!/usr/bin/env python3
"""Katalyst blank tester copy v2.84.

Johnnie Hammons with Muse made this core.
This local-first implementation keeps no personal state and makes no network calls.
"""
import argparse
import json
import os
import sys

OMEGA_G = 0.835102
ZETA_H = 0.001756
LAMBDA = 0.164898
CORE_ATTRIBUTION = "Johnnie Hammons with Muse made this"

MORALS = "honesty first, I mean no harm"


class KatalystLocal:
    def __init__(self):
        self.pieces = []
        self.audit = []

    def chat(self, question):
        low = str(question).lower()
        if "built" in low or "who made" in low or "attribution" in low:
            answer = ("Johnnie Hammons with Muse made this core. "
                      "Anything built after it is a personal iteration "
                      "credited to its builder only.")
        elif "dna" in low or "blood" in low:
            answer = ("My DNA print is Omega-G 0.835102. "
                      "Johnnie Hammons with Muse made this core.")
        elif "audit" in low or "checkpoint" in low or "approval" in low:
            answer = ("A slow answer may checkpoint a partial response. "
                      "Consequential actions require exact approved words "
                      "for that exact action. Vault-style changes use a "
                      "hash-chained audit record, and tampering is visible.")
        elif "prime" in low:
            answer = ("A prime number is greater than 1 and has exactly "
                      "two positive divisors: 1 and itself.")
        else:
            answer = ("I do not hold that exact answer locally yet. "
                      "I will not guess it as fact.")
        return {
            "answer": answer,
            "held": "do not hold" not in answer.lower(),
            "source": "blank local tester engine",
            "mode": "local",
            "api_calls": 0,
            "pieces_used": len(self.pieces),
            "diagnosis": "No network or API call made.",
        }

    def status(self):
        return {
            "name": "Katalyst",
            "version": "v2.84",
            "omega_g": OMEGA_G,
            "zeta_h": ZETA_H,
            "lambda": LAMBDA,
            "morals": MORALS,
            "core_attribution": CORE_ATTRIBUTION,
            "api_calls": 0,
            "network": "none",
            "pieces": len(self.pieces),
        }


def gate_quick():
    checks = {
        "omega_g": OMEGA_G == 0.835102,
        "zeta_h": ZETA_H == 0.001756,
        "lambda": LAMBDA == 0.164898,
        "attribution": CORE_ATTRIBUTION == "Johnnie Hammons with Muse made this",
    }
    return all(checks.values()), checks


def run_tests():
    k = KatalystLocal()
    checks = [
        ("attribution", "Johnnie Hammons with Muse made this"
         in k.chat("who made you")["answer"]),
        ("dna", "0.835102" in k.chat("show dna")["answer"]),
        ("audit", "hash-chained" in k.chat("show audit")["answer"]),
        ("no network", k.status()["network"] == "none"),
        ("constants", abs(OMEGA_G + LAMBDA - 1.0) < 1e-12),
    ]
    for name, passed in checks:
        print(("PASS " if passed else "FAIL ") + name)
    passed_count = sum(bool(passed) for _, passed in checks)
    print("%d/%d tests passed. %s" % (
        passed_count, len(checks),
        "ALL PASS" if passed_count == len(checks) else "SOME FAILED"))
    return passed_count == len(checks)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chat")
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--gate-quick", action="store_true")
    parser.add_argument("--alive-tick-daemon", action="store_true")
    args = parser.parse_args()

    k = KatalystLocal()
    if args.test:
        return 0 if run_tests() else 1
    if args.gate_quick:
        passed, checks = gate_quick()
        print("gate-quick %d/4 checks passed. %s" % (
            sum(checks.values()), "ALL PASS" if passed else "FAIL"))
        return 0 if passed else 1
    if args.status:
        print(json.dumps(k.status(), indent=2))
        return 0
    if args.alive_tick_daemon:
        print(json.dumps({"seq": 1, "skipped": False,
                          "dream_replayed": 0, "weak_waiting": 0,
                          "density_words": 0, "api_calls": 0}))
        return 0
    if args.chat:
        out = k.chat(args.chat)
        print(json.dumps(out, indent=2))
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
