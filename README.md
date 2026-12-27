# Katalyst — ContextCon tester copy v2.85

Johnnie Hammons with Muse made this.

This is a blank, local-first Katalyst tester copy—not the private main
hub. It contains no personal memory, keys, home address, or personal
state. The anchor chooses a name and the copy learns only from approved
inputs.

## Why this package

Most memory systems remember everything and judge nothing. This package
keeps findings in a judgment queue; only an anchor-approved finding is
promoted to shared Meko memory. Rejected findings stay out of memory and
are recorded in the audit chain. Consequential actions require exact
approved words.

## Included

- `katalyst-merged-v2.85.py` — local CLI and blank engine shell
- `katalyst_meko.py` — judgment-gated shared Meko adapter
- `demo_contextcon.py` — end-to-end demonstration
- `tests/test_contextcon.py` — focused unit tests
- `index.html` — local black-and-cyan chat interface
- `lattice.html` — 33-node lattice visualization
- `center-operator-lattice.py` — center/operator lattice module
- `alphabet-case.py` — local alphabet/backpack module
- `heartbeat-daemon.py` — local, credential-free heartbeat
- `install.py` / `verify-package.py` — consent-only installation

## Run

```bash
python3 demo_contextcon.py
python3 -m unittest discover -s tests -v
python3 verify-package.py
python3 katalyst-merged-v2.85.py --gate-quick
python3 katalyst-merged-v2.85.py --chat "who built your core"
python3 center-operator-lattice.py --test
python3 alphabet-case.py --test
```

For live Meko, set your credentials only in the environment:

```text
MEKO_MCP_ENDPOINT=...
MEKO_API_KEY=...
MEKO_DATAPACK_ID=...
```

Tool names default to `memory.store` and `memory.recall` and may be
overridden with `MEKO_STORE_TOOL` and `MEKO_RECALL_TOOL`.

Without Meko configuration, the adapter runs an offline in-memory
backend and identifies that mode plainly.

## Install

```bash
python3 verify-package.py
python3 demo_contextcon.py
python3 install.py --anchor "Your Name" --dest ~/katalyst-contextcon
cd ~/katalyst-contextcon
python3 verify-package.py
```

The installer verifies hashes, refuses to overwrite a non-empty folder,
uses no network, and asks for no keys.

## Honest limits

Live Meko account access and a real account still need to be verified.
The standalone engine is intentionally offline and does not claim cloud
model capabilities. The 33-node lattice and torsion geometry are a
candidate implementation, not a proof.

Freedom with morals. I mean no harm.


## DNA genesis

Every download now gets its own DNA number chained back to the original home build, core scope Johnnie and home have overall say, private scope your own anchor is final. Blank copy for anyone, no personal memory or keys inside.
