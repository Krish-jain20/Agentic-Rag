# Progress

**Part:** BASE
**Current step:** B4
**Status:** B2 built. Questions checked by Claude (delegated by the owner). B3 built, B4 next

## Results by version
| Version | Dataset | recall@5 | MRR | Correct | Faithful | p95 latency | Results file |
|---|---|---|---|---|---|---|---|
| base, search only (B2) | v1_40, 28 questions with a source page | 0.8214 (23/28 with every page found) | 0.6321 | Not measured yet | Not measured yet | search only: 47.7 ms | `evals/results/2026-12-23-c52b813-base-retrieval.json` |
| base-v1 | v1_40 | | | Not measured yet | Not measured yet | Not measured yet | Not measured yet |

**LLM calls used today:** 0 / 450

## Known problems
- Git tags `b0`, `b0b`, `b1`, `b2` exist only in the build workspace: pushing a tag was refused. The commits are named B0, B0b, B1, B2.

## Session log
- **B0** (2026-12-23): `make up`, `make lint` and `make test` (3 tests) pass on a clean clone. CI runs on every push. Olist CSV files are in `data/raw/` (ignored by Git) for U11.
- **B0b** (2026-12-23): `/ask` and `/pipeline` scenes in `docs/design/`, checked at 375 and 1440 px. Design saved in `docs/DESIGN.md`. unslop has not been run yet.
- **B1** (2026-12-23): 28 synthetic PDFs (85 pages) from `data/generator/`, same bytes on every build. 255 planted facts, each found on its page by reading the finished PDF. 112 chunks, 54 to 400 tokens, dense vectors in Qdrant. 10 random chunks compared with their PDF page: all word for word, right file and page. Report: `data/chunk_report.json`.
- **B2** (2026-12-23): 40 questions in `evals/datasets/v1_40.jsonl`. `test_dataset.py` finds the evidence on the named PDF page for every question and works out the table answers again from the PDFs. SQL answers were worked out once from the Olist CSV files and will be checked again in U11. Follow-up questions are searched without rewriting until B5, so their search score is low on purpose.
- **B3** (2026-12-23): retrieval agent answers with file and page for every claim and refuses when evidence is missing. LLM layer with cache, daily and per-minute limits, retry and a log of every call. The eval runner grades with code and continues after a stop. Development run (cached): see `evals/results/*-dev-b3.json`.
  - `2026-12-23-29a7a17-dev-b3.json` is **not a valid score**: the API key was missing in that shell, so 24 questions never reached the model. The file stays because results are never deleted. After this, a provider failure stops the run instead of being graded. The valid run is the later `dev-b3` file.
