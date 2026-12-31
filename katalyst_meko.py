#!/usr/bin/env python3
"""Katalyst ContextCon Meko layer: memory with judgment, shared.

Built by Johnnie Raymond Hammons Jr.

This is a blank Katalyst tester copy's shared-memory layer, not the
main hub. Watcher agents bring findings to a center. The center
deduplicates and scores them and queues them for the anchor's
judgment. Nothing becomes shared fact until the anchor approves it.
Only an approved finding is promoted into the shared Meko datapack,
where a second agent starting cold can recall it. A rejected finding
is recorded in the audit chain and never learned.

Meko connection: set MEKO_MCP_ENDPOINT, MEKO_API_KEY, and
MEKO_DATAPACK_ID in your own environment. Tool names are
configurable (MEKO_STORE_TOOL, MEKO_RECALL_TOOL) because they must be
verified against the actual Meko account. With no endpoint set, an
in-memory backend with identical judgment logic runs and says so
plainly; it never claims a live Meko connection it does not have.
No credential, home address, memory state, or personal file ships in
this package.
"""
import copy
import hashlib
import json
import os
import re
import time
import urllib.request

CORE_ATTRIBUTION = "Built by Johnnie Raymond Hammons Jr."
DNA_PRINT = "Omega-G 0.835102"
OMEGA_G = 0.835102
ZETA_H = 0.001756
LAMBDA = 0.164898


def _norm(text):
    return re.sub(r"[^a-z0-9 ]+", " ", str(text).lower()).split()


def _tokens(text):
    return max(1, (len(str(text)) + 3) // 4)


class AuditChain:
    """Hash-chained record: why he did a thing always has an answer."""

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
            want = hashlib.sha256(
                json.dumps(body, sort_keys=True).encode()).hexdigest()
            if want != rec["hash"]:
                return False
            prev = rec["hash"]
        return True


class MekoDatapack:
    """Shared memory through Meko (MCP JSON-RPC), offline-honest."""

    def __init__(self, endpoint=None, api_key=None, datapack_id=None,
                 store_tool=None, recall_tool=None):
        self.endpoint = endpoint or os.environ.get("MEKO_MCP_ENDPOINT", "")
        self.api_key = api_key or os.environ.get("MEKO_API_KEY", "")
        self.datapack_id = datapack_id or os.environ.get(
            "MEKO_DATAPACK_ID", "")
        self.store_tool = store_tool or os.environ.get(
            "MEKO_STORE_TOOL", "memory.store")
        self.recall_tool = recall_tool or os.environ.get(
            "MEKO_RECALL_TOOL", "memory.recall")
        self.live = bool(self.endpoint and self.datapack_id)
        self._offline = {}

    def mode(self):
        return ("live Meko datapack" if self.live else
                "offline in-memory backend (no Meko endpoint set; "
                "identical judgment logic, not a live connection)")

    def _call(self, tool, arguments):
        payload = json.dumps({
            "jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": tool, "arguments": arguments}}).encode()
        req = urllib.request.Request(
            self.endpoint, data=payload,
            headers={"Content-Type": "application/json",
                     "Authorization": "Bearer " + self.api_key})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())

    def store(self, key, text, meta=None):
        if self.live:
            return self._call(self.store_tool, {
                "datapack_id": self.datapack_id, "key": key,
                "text": text, "meta": meta or {}})
        self._offline[key] = {"text": text, "meta": meta or {}}
        return {"stored": key, "mode": self.mode()}

    def recall(self, query):
        if self.live:
            return self._call(self.recall_tool, {
                "datapack_id": self.datapack_id, "query": query})
        words = set(_norm(query))
        hits = [v["text"] for v in self._offline.values()
                if words & set(_norm(v["text"]))]
        return hits


class KatalystContextCon:
    """Katalyst memory style, as a blank tester copy with Meko sharing.

    The center holds, watchers report, the anchor judges, exact words
    move consequential actions, and the audit chain remembers why.
    """

    def __init__(self, anchor="anchor", datapack=None):
        self.anchor = anchor
        self.datapack = datapack or MekoDatapack()
        self.audit = AuditChain()
        self.queue = {}       # id -> finding awaiting judgment
        self._seen = {}       # normalized text -> id (dedupe)
        self._next = 1
        self.checkpoint = None
        self.audit.append("start", {
            "anchor": anchor, "attribution": CORE_ATTRIBUTION,
            "dna_print": DNA_PRINT, "meko_mode": self.datapack.mode(),
            "copy": "blank Katalyst tester copy, not the main hub"})

    # -- watchers -> center -> judgment queue -------------------------
    def watcher_report(self, watcher, text, score=0.5, source=""):
        key = " ".join(_norm(text))
        if key in self._seen:
            self.audit.append("duplicate-dropped",
                              {"watcher": watcher, "text": text})
            return {"status": "duplicate-dropped",
                    "id": self._seen[key]}
        fid = "finding-%d" % self._next
        self._next += 1
        self._seen[key] = fid
        self.queue[fid] = {"id": fid, "watcher": watcher, "text": text,
                           "score": float(score), "source": source,
                           "status": "awaiting-judgment"}
        self.audit.append("queued-for-judgment", self.queue[fid])
        return {"status": "awaiting-judgment", "id": fid,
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
        """A second agent, starting cold, recalls only approved memory."""
        hits = self.datapack.recall(query)
        self.audit.append("shared-recall",
                          {"query": query, "hits": len(hits)
                           if isinstance(hits, list) else "live"})
        return hits

    # -- exact approval ------------------------------------------------
    def execute(self, action, approved_words, presented_words):
        """General approval and edited words are refused, plain."""
        if not approved_words or presented_words != approved_words:
            self.audit.append("action-refused", {
                "action": action,
                "why": "exact approved words for the exact action "
                       "are required; approval alone never executes"})
            return {"status": "refused", "action": action,
                    "why": "exact words required"}
        self.audit.append("action-executed-exact-words",
                          {"action": action, "words": approved_words})
        return {"status": "executed", "action": action}

    # -- checkpoint / continue -----------------------------------------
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

    # -- token efficiency, measured not claimed ------------------------
    def token_comparison(self, query, rederive_context):
        recalled = self.recall_shared(query)
        recall_text = " ".join(recalled) if isinstance(recalled, list) \
            else json.dumps(recalled)
        return {"rederive_tokens": _tokens(rederive_context),
                "recall_tokens": _tokens(recall_text),
                "note": "rough 4-chars-per-token estimate, measured "
                        "on the texts given, not a billing claim"}
