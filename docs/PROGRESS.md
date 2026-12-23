# Progress

**Part:** BASE
**Current step:** B2
**Status:** B1 done, B2 in progress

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
- **B1** (2026-12-23): 28 synthetic PDFs (85 pages) from `data/generator/`, same bytes on every build. 255 planted facts, each found on its page by reading the finished PDF. 112 chunks, 54 to 400 tokens, dense vectors in Qdrant. 10 random chunks compared with their PDF page: all word for word, right file and page. Report: `data/chunk_report.json`.
