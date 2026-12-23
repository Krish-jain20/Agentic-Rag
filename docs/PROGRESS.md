# Progress

**Part:** BASE
**Current step:** B1
**Status:** B0b done, B1 in progress

## Results by version
| Version | Dataset | recall@5 | MRR | Correct | Faithful | p95 latency | Results file |
|---|---|---|---|---|---|---|---|
| base-v1 | | | | | | | Not measured yet |

**LLM calls used today:** 0 / 450

## Known problems
None yet.

## Session log
- **B0** (2026-12-23): `make up`, `make lint` and `make test` (3 tests) pass on a clean clone. CI runs on every push. Olist CSV files are in `data/raw/` (ignored by Git) for U11.
- **B0b** (2026-12-23): `/ask` and `/pipeline` scenes in `docs/design/`, checked at 375 and 1440 px. Design saved in `docs/DESIGN.md`. unslop has not been run yet.
