# Architecture

Katalyst is organized as a local-first center and 33-node lattice.
Watchers report candidates to the center. The center deduplicates and
scores findings, but only the anchor may promote them to Meko memory.

The Meko adapter supports:

- offline in-memory memory,
- MCP JSON-RPC live memory with environment-only credentials,
- exact-approval execution checks,
- checkpoint and resume,
- hash-chained audit verification.
