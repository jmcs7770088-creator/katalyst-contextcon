#!/usr/bin/env python3
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from katalyst_meko import CORE_ATTRIBUTION, LAMBDA, OMEGA_G, ZETA_H
from katalyst_meko import KatalystContextCon


class TestKatalystContextCon(unittest.TestCase):
    def setUp(self):
        self.k = KatalystContextCon(anchor="anchor")

    def test_constants_locked(self):
        self.assertEqual((OMEGA_G, ZETA_H, LAMBDA),
                         (0.835102, 0.001756, 0.164898))
        self.assertEqual(CORE_ATTRIBUTION,
                         "Johnnie Hammons with Muse made this")

    def test_nothing_fact_until_judged(self):
        finding = self.k.watcher_report("w1", "judgment gates memory")
        self.assertEqual(self.k.recall_shared("judgment gates"), [])
        self.k.judge(finding["id"], True)
        self.assertEqual(len(self.k.recall_shared("judgment gates")), 1)

    def test_duplicate_dropped(self):
        a = self.k.watcher_report("w1", "same finding here")
        b = self.k.watcher_report("w2", "Same finding here!")
        self.assertEqual(b["status"], "duplicate-dropped")
        self.assertEqual(a["id"], b["id"])

    def test_rejected_never_learned(self):
        finding = self.k.watcher_report("w1", "Omega_G is 0.5")
        self.k.judge(finding["id"], False)
        self.assertEqual(self.k.recall_shared("Omega_G"), [])

    def test_only_anchor_judges(self):
        finding = self.k.watcher_report("w1", "anchor only finding")
        result = self.k.judge(finding["id"], True, anchor="other")
        self.assertEqual(result["status"], "refused")

    def test_exact_words_only(self):
        self.assertEqual(
            self.k.execute("post", "", "go ahead")["status"], "refused")
        self.assertEqual(
            self.k.execute("post", "exact words", "edited words")["status"],
            "refused")
        self.assertEqual(
            self.k.execute("post", "exact words", "exact words")["status"],
            "executed")

    def test_checkpoint_resume(self):
        self.k.checkpoint_partial("Memory with judgment ")
        self.assertEqual(
            self.k.resume("holds.")["answer"],
            "Memory with judgment holds.")

    def test_audit_chain_tamper(self):
        finding = self.k.watcher_report("w1", "audit me")
        self.k.judge(finding["id"], True)
        self.assertTrue(self.k.audit.verify())
        self.k.audit.records[-1]["detail"] = {"tampered": True}
        self.assertFalse(self.k.audit.verify())

    def test_offline_mode_honest(self):
        self.assertIn("offline", self.k.datapack.mode())

    def test_token_comparison_recall_cheaper(self):
        finding = self.k.watcher_report("w1", "shared memory judgment")
        self.k.judge(finding["id"], True)
        result = self.k.token_comparison("shared memory", "context " * 200)
        self.assertLess(result["recall_tokens"], result["rederive_tokens"])


if __name__ == "__main__":
    unittest.main()
