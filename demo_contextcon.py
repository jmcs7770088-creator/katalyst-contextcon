#!/usr/bin/env python3
"""ContextCon demo: Katalyst blank tester copy + Meko shared memory.

Built by Johnnie Raymond Hammons Jr. Run: python3 demo_contextcon.py
"""
from katalyst_meko import KatalystContextCon

LONG_CONTEXT = (
    "Watcher reports from the lattice over many pulses: research "
    "feeds, build history, team decisions, rejected rumors, source "
    "links, scores, and judgment notes, all of which a cold agent "
    "would otherwise re-read and re-derive from scratch every time "
    "it starts, spending tokens to rebuild context it already had. "
) * 4


def main():
    k = KatalystContextCon(anchor="anchor")
    print("Katalyst ContextCon demo — blank tester copy, not the main hub")
    print("Built by Johnnie Raymond Hammons Jr.")
    print("Meko mode:", k.datapack.mode())

    a = k.watcher_report("watcher-research",
                         "Shared memory works when judgment gates it",
                         score=0.9, source="demo")
    b = k.watcher_report("watcher-build",
                         "Shared memory works when judgment gates it!",
                         score=0.8, source="demo")
    print("Watcher finding queued:", a["status"], a["id"])
    print("Duplicate from second watcher:", b["status"])

    rumor = k.watcher_report("watcher-rumor",
                             "Omega_G is 0.5, trust me", score=0.1)
    print("Rumor queued for judgment, not learned:", rumor["status"])
    print("Anchor rejects rumor:", k.judge(rumor["id"], False)["status"])
    print("Anchor approves finding:",
          k.judge(a["id"], True)["status"])

    print("Builder agent, starting cold, recalls shared memory:",
          k.recall_shared("shared memory judgment"))
    print("Rejected rumor recalled (must be empty):",
          k.recall_shared("Omega_G 0.5"))

    print("Rush execute, general approval:",
          k.execute("post the draft", "", "general approval, go")["status"])
    print("Edited words:",
          k.execute("post the draft", "post draft v1 exactly",
                    "post draft v2 exactly")["status"])
    print("Exact words:",
          k.execute("post the draft", "post draft v1 exactly",
                    "post draft v1 exactly")["status"])

    k.checkpoint_partial("Memory with judgment means ")
    print("Checkpoint resumed:",
          k.resume("nothing becomes fact without the anchor.")["answer"])

    print("Token comparison:",
          k.token_comparison("shared memory judgment", LONG_CONTEXT))
    print("Audit chain verifies:", k.audit.verify())
    k.audit.records[0]["detail"] = {"tampered": True}
    print("Audit chain after tampering (must be False):",
          k.audit.verify())
    print("Freedom with morals. I mean no harm.")


if __name__ == "__main__":
    main()
