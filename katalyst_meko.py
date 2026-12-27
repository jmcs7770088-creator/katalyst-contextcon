#!/usr/bin/env python3
"""Katalyst ContextCon Meko layer: shared memory with judgment."""
import copy
import hashlib
import json
import os
import re
import time
import urllib.request

CORE_ATTRIBUTION = "Johnnie Hammons with Muse made this"
DNA_PRINT = "Omega-G 0.835102"
OMEGA_G = 0.835102
ZETA_H = 0.001756
LAMBDA = 0.164898


def _norm(text):
    return re.sub(r"[^a-z0-9 ]+", " ", str(text).lower()).split()


def _tokens(text):
    return max(1, (len(str(text)) + 3) // 4)


class AuditChain:
    def __init__(self):
        self.records = []

    def append(self, action, detail):
        prev = self.records[-1]["hash"] if self.records else "0" * 64
        body = {"i": len(self.records), "action": action,
                "detail": copy.deepcopy(detail), "prev": prev,
                "at": round(time.time(), 3)}
        body["hash"] = hashlib.sha256(
            json.dumps(body, sort_keys=True).encode()).hexdigest()
        self.records.append(body)
        return body

    def verify(self):
        prev = "0" * 64
        for rec in self.records:
            if rec["prev"] != prev:
                return False
            body = {k: rec[k] for k in ("i", "action", "detail", "prev", "at")}
            if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != rec["hash"]:
                return False
            prev = rec["hash"]
        return True


class MekoDatapack:
    def __init__(self):
        self.endpoint = os.environ.get("MEKO_MCP_ENDPOINT", "")
        self.api_key = os.environ.get("MEKO_API_KEY", "")
        self.datapack_id = os.environ.get("MEKO_DATAPACK_ID", "")
        self.store_tool = os.environ.get("MEKO_STORE_TOOL", "memory.store")
        self.recall_tool = os.environ.get("MEKO_RECALL_TOOL", "memory.recall")
        self.live = bool(self.endpoint and self.datapack_id)
        self.offline = {}

    def mode(self):
        if self.live:
            return "live Meko datapack"
        return ("offline in-memory backend (no Meko endpoint set; "
                "identical judgment logic, not a live connection)")

    def store(self, key, text, meta=None):
        if self.live:
            payload = json.dumps({
                "jsonrpc": "2.0", "id": 1, "method": "tools/call",
                "params": {"name": self.store_tool,
                           "arguments": {"datapack_id": self.datapack_id,
                                         "key": key, "text": text,
                                         "meta": meta or {}}}}).encode()
            req = urllib.request.Request(
                self.endpoint, data=payload,
                headers={"Content-Type": "application/json",
                         "Authorization": "Bearer " + self.api_key})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode())
        self.offline[key] = {"text": text, "meta": meta or {}}
        return {"stored": key, "mode": self.mode()}

    def recall(self, query):
        if self.live:
            payload = json.dumps({
                "jsonrpc": "2.0", "id": 1, "method": "tools/call",
                "params": {"name": self.recall_tool,
                           "arguments": {"datapack_id": self.datapack_id,
                                         "query": query}}}).encode()
            req = urllib.request.Request(
                self.endpoint, data=payload,
                headers={"Content-Type": "application/json",
                         "Authorization": "Bearer " + self.api_key})
            with urllib.request.urlopen(req, timeout=30) as resp:
                result = json.loads(resp.read().decode())
            return result if isinstance(result, list) else []
        words = set(_norm(query))
        return [item["text"] for item in self.offline.values()
                if words & set(_norm(item["text"]))]


class KatalystContextCon:
    def __init__(self, anchor="anchor", datapack=None):
        self.anchor = anchor
        self.datapack = datapack or MekoDatapack()
        self.audit = AuditChain()
        self.queue = {}
        self._seen = {}
        self._next = 1
        self.checkpoint = None
        self.audit.append("start", {
            "anchor": anchor, "attribution": CORE_ATTRIBUTION,
            "dna_print": DNA_PRINT, "meko_mode": self.datapack.mode(),
            "copy": "blank Katalyst tester copy, not the main hub"})

    def watcher_report(self, watcher, text, score=0.5, source=""):
        key = " ".join(_norm(text))
        if key in self._seen:
            finding_id = self._seen[key]
            self.audit.append("duplicate-dropped",
                              {"watcher": watcher, "text": text})
            return {"status": "duplicate-dropped", "id": finding_id}
        finding_id = "finding-%d" % self._next
        self._next += 1
        finding = {"id": finding_id, "watcher": watcher, "text": text,
                   "score": float(score), "source": source,
                   "status": "awaiting-judgment"}
        self._seen[key] = finding_id
        self.queue[finding_id] = finding
        self.audit.append("queued-for-judgment", finding)
        return {"status": "awaiting-judgment", "id": finding_id,
                "note": "nothing is fact until the anchor judges it"}

    def judge(self, finding_id, approve, anchor=None):
        if anchor is not None and anchor != self.anchor:
            self.audit.append("judgment-refused-wrong-anchor",
                              {"id": finding_id, "by": anchor})
            return {"status": "refused", "why": "only the anchor judges"}
        finding = self.queue.pop(finding_id, None)
        if finding is None:
            return {"status": "unknown-finding", "id": finding_id}
        if not approve:
            finding["status"] = "rejected-never-learned"
            self.audit.append("rejected-never-learned", finding)
            return {"status": "rejected-never-learned", "id": finding_id}
        finding["status"] = "approved-promoted-to-meko"
        self.datapack.store(finding_id, finding["text"], {
            "watcher": finding["watcher"], "score": finding["score"],
            "source": finding["source"], "judged_by": self.anchor,
            "attribution": CORE_ATTRIBUTION})
        self.audit.append("approved-promoted-to-meko", finding)
        return {"status": "approved-promoted-to-meko", "id": finding_id,
                "meko_mode": self.datapack.mode()}

    def recall_shared(self, query):
        hits = self.datapack.recall(query)
        self.audit.append("shared-recall", {"query": query,
                                            "hits": len(hits)})
        return hits

    def execute(self, action, approved_words, presented_words):
        if not approved_words or presented_words != approved_words:
            self.audit.append("action-refused", {
                "action": action,
                "why": "exact approved words for the exact action are required"})
            return {"status": "refused", "action": action,
                    "why": "exact words required"}
        self.audit.append("action-executed-exact-words",
                          {"action": action, "words": approved_words})
        return {"status": "executed", "action": action}

    def checkpoint_partial(self, partial, context=""):
        self.checkpoint = {"partial": partial, "context": context}
        self.audit.append("checkpointed", {"chars": len(partial)})
        return {"status": "checkpointed"}

    def resume(self, continuation):
        if not self.checkpoint:
            return {"status": "no-checkpoint", "answer": continuation}
        answer = self.checkpoint["partial"] + continuation
        self.checkpoint = None
        self.audit.append("resumed-from-checkpoint",
                          {"chars": len(answer)})
        return {"status": "resumed", "answer": answer}

    def token_comparison(self, query, rederive_context):
        recalled = self.recall_shared(query)
        recall_text = " ".join(recalled) if isinstance(recalled, list) else json.dumps(recalled)
        return {"rederive_tokens": _tokens(rederive_context),
                "recall_tokens": _tokens(recall_text),
                "note": "rough 4-chars-per-token estimate, measured on the texts given"}
