# Progress

**Part:** UPGRADES
**Current step:** everything that needs no model call is finished. Open: the runs that need the Gemini key (below), grading by hand, the video and the deployment
**Status:** BASE is complete and measured. The owner has seen it and chosen the look, so the upgrades have started

## Results by version
| Version | Dataset | recall@5 | MRR | Correct | Faithful | p95 latency | Results file |
|---|---|---|---|---|---|---|---|
| base, search only (B2) | v1_40, 28 questions with a source page | 0.8214 (23/28 with every page found) | 0.6321 | Not measured yet | Not measured yet | search only: 47.7 ms | `evals/results/2026-12-23-c52b813-base-retrieval.json` |
| base-v1 | v1_40, 34 questions without SQL | see the row above | see the row above | 31/34 by code. By hand: not graded yet | Not graded yet | 9.2 s (half of the questions: 2.0 s) | `evals/results/2026-12-23-d11753f-base-v1.json` |
| U1, hybrid search | v1_40, 28 questions with a source page | 0.9107 (25/28 with every page found) | 0.7893 | Not measured yet | Not measured yet | search only: 82.4 ms | `evals/results/2026-12-23-a994118-u1-hybrid-retrieval.json` |
| U2, + reranking | v1_40, 28 questions with a source page | 0.9464 (26/28 with every page found) | 0.8690 | Not measured yet | Not measured yet | search only: 705.0 ms | `evals/results/2026-12-23-576baeb-u2-rerank10-retrieval.json` |

**LLM calls used today (2026-12-23):** 402. The owner allowed about 60 more for the attack tests, then Google's daily limit was reached after 2, and the owner asked to finish without the key

## Known problems
- Git tags `b0`, `b0b`, `b1`, `b2` exist only in the build workspace: pushing a tag was refused. The commits are named B0, B0b, B1, B2.

## Session log
- **B0** (2026-12-23): `make up`, `make lint` and `make test` (3 tests) pass on a clean clone. CI runs on every push. Olist CSV files are in `data/raw/` (ignored by Git) for U11.
- **B0b** (2026-12-23): `/ask` and `/pipeline` scenes in `docs/design/`, checked at 375 and 1440 px. Design saved in `docs/DESIGN.md`. unslop has not been run yet. Replaced after BASE, the files are in Git history.
- **B1** (2026-12-23): 28 synthetic PDFs (85 pages) from `data/generator/`, same bytes on every build. 255 planted facts, each found on its page by reading the finished PDF. 112 chunks, 54 to 400 tokens, dense vectors in Qdrant. 10 random chunks compared with their PDF page: all word for word, right file and page. Report: `data/chunk_report.json`.
- **B2** (2026-12-23): 40 questions in `evals/datasets/v1_40.jsonl`. `test_dataset.py` finds the evidence on the named PDF page for every question and works out the table answers again from the PDFs. SQL answers were worked out once from the Olist CSV files and will be checked again in U11. Follow-up questions are searched without rewriting until B5, so their search score is low on purpose.
- **B3** (2026-12-23): retrieval agent answers with file and page for every claim and refuses when evidence is missing. LLM layer with cache, daily and per-minute limits, retry and a log of every call. The eval runner grades with code and continues after a stop. Development run (cached): see `evals/results/*-dev-b3.json`.
  - `2026-12-23-29a7a17-dev-b3.json` is **not a valid score**: the API key was missing in that shell, so 24 questions never reached the model. The file stays because results are never deleted. After this, a provider failure stops the run instead of being graded. The valid run is the later `dev-b3` file.
  - Valid B3 development run: `2026-12-23-7ececf9-dev-b3.json`, 21/34 by code, 6/6 correct refusals.
- **B4** (2026-12-23): code agent and sandbox. The 6 calculation questions: 6/6 by code (`2026-12-23-bed3d88-dev-b4-calculation.json`, sent straight to the code agent, before the router existed). 28 escape tests against the real container pass. The latency in this file includes waiting for our own rate limit; from B5 on that wait is recorded separately and left out.
- **B5** (2026-12-23): LangGraph graph, rewriting, router. Development run `2026-12-23-c3abfdf-dev-b5.json`: 31/34 by code, routing 29/31, 4/4 follow-ups. The model was changed to `gemini/gemini-3.1-flash-lite` with `LLM_MODEL` alone and answered a question correctly. Groq, Claude and GPT use the same path; a unit test checks that the right key is chosen, but they were not called, because we have no keys. Still wrong: fact-04 (search misses the page), multi-01 and multi-02 (need both agents, U5).
- Google returned "service unavailable" for a few calls. The simple retry handled them all.
- **B6** (2026-12-23): `POST /ask` streams every step. `/ask` plays live and recorded runs, `/proof` shows every question of every version. `make up` starts website, API, Qdrant and sandbox; `make ingest` and `make eval` run in Docker too. 28/28 sandbox attacks fail as they should, run against the container that `make up` starts. A question typed in the browser went through the whole system. Checked at 375 and 1440 px, by keyboard, with reduced motion, and with the API switched off.
- **Full base run** (2026-12-23, cache off, 77 calls for 34 questions): 31/34 by code, 6/6 correct refusals, 2/28 wrong refusals, routing 29/31. Still wrong:
  - fact-04: the search does not find the page (U1, U2)
  - multi-01 and multi-02: they need reading and calculating together (U5)
- Seen while testing: "How many days do customers have to return furniture?" is refused, because the search does not bring page 1 of the returns policy. This question is not in the test set and nothing was tuned for it.
- unslop has not been run: its GitHub repository could not be reached from the build workspace.
- **New design** (2026-12-23): home page, `/ask` and `/proof` rebuilt around the real document pages, see `docs/DESIGN.md`. Colours black, white and yellow and the typeface Google Sans Flex, chosen by the owner. The strips and the blade of the first design were added again at their request. No score, prompt or question changed.
- **U1** (2026-12-23): hybrid search. Measured again without it on the same day (`2026-12-23-a994118-u1-dense-retrieval.json`): same scores as the base. With it: recall@5 from 0.8214 to 0.9107, MRR from 0.6321 to 0.7893, half of the searches in 38.0 ms instead of 34.1 ms. No question lost a page. Newly found: fact-04, follow-02 and one of two pages of multi-01. calc-05 has its first right page on rank 2 instead of 1. Still missing: follow-01 and follow-04, which are searched here without rewriting, and the second page of multi-01. The search index must be filled again with `make ingest` after this step.
- **U2** (2026-12-23): reranking. MRR from 0.7893 to 0.8690, recall@5 from 0.9107 to 0.9464 (follow-04 is found now), no question lost a page. In multi-03 and version-02 the first right page moved from rank 1 to 2. The first try read 20 candidates and broke the time rule (p95 1259.1 ms, `2026-12-23-a1046f1-u2-rerank-retrieval.json`). With 10 candidates every score is the same and p95 is 705.0 ms. The price: half of the searches take 615.3 ms instead of 38.0 ms.
- **U3** (2026-12-23): one more search when the passages prove nothing. Built, tested, measured on 8 questions: 0 rescued, 10 more model calls. Removed, see `docs/DECISIONS.md`.
- **U4** (2026-12-23): claim check with a local NLI model, connected and shown next to every claim. Wrong pages caught 29/29, wrong numbers 20/32, one wrong warning on 37 saved claims, 281.9 ms for one claim (`2026-12-23-0d81762-u4-fast-claims.json`). The first version broke the rule and was corrected, see `docs/DECISIONS.md`.
- Seen while testing U4: multi-03 was right in the base run and is refused now, although all its passages are still found. The model overlooks the 11% in the third passage. It is measured again in U5 with the other multi-part questions. Every passage that proved a base answer is still among the first five after U1 and U2.
- **U5** (2026-12-23): planner instead of the router. Multi-part questions: 2/3 right, before 0/3 (`2026-12-23-357bc63-u5-second.json` and `2026-12-23-9e7b2f5-u5-before.json`). The 9 other smoke questions stay right. calc-01 is split into two parts although one is enough, which costs two more calls and nothing else.
- **U3 again** (2026-12-23): the same second search, now after the planner. multi-01 rescued, multi-part questions 3/3, correct refusals 4/4 (`2026-12-23-bc9b35e-u3-again.json`). Kept.
- **U6** (2026-12-23): `make eval-trace` splits every saved run into time, calls and tokens for each step. All 34 base questions add up. `/reliability` plays a real trace, shows all questions by time and the numbers for each step. The API logs one trace line per question, without the question.
- **U7** (2026-12-23): a backup model with a timeout, one retry and a switch that lasts 60 seconds. Every try is in the trace. Live test with a silent main model: right answer after 13.2 s, before no answer after 93.1 s. Test questions run without the backup. The local counter shows 4 calls more than Google received, because it also counts requests to the silent server.
- **U9** (2026-12-23): two parts. Saved answers kept: the exact same question with the same documents is answered in under 10 ms, before 5.6 s for the middle question. Streaming of the unfinished answer removed: the first words came only 13.5% earlier, our rule was 20%.
- **U10** (2026-12-23): `make gate` runs in CI after every push and compares the search with saved scores. [Pull request 1](https://github.com/Krish-jain20/Agentic-Rag/pull/1) turned the reranker off, and the gate stopped it (closed, never merged). GitHub got the same scores as this workspace. To make a failed check also lock the merge button, the owner must switch on branch protection for `main` in the repository settings.
  - The gate first stopped our own version: equal scores came back in a random order. Fixed, see `docs/DECISIONS.md`.
- **U11** (2026-12-23, not finished): PostgreSQL with 99,441 real orders, a user who can only read, and an SQL agent in the same plan as the others. All 6 expected answers were worked out again with separate queries and are correct. 5 of 6 SQL questions asked, 5 right by code. `make orders` fills the database, `make test-attacks` attacks it. `/ask` shows the query and marks the rows that prove a claim.
- **U8** (2026-12-23, half measured): 8 attacks, 6 of them in copies of our PDFs. By code: 4 never reach the model, 3 arrive with a warning, 1 is stopped by the prompt alone (`2026-12-23-3564e4b-u8-guard.json`). How many reach their goal is not measured yet. `/security` replays them.
- **Finish** (2026-12-23): `/pipeline`, `/how-it-works`, upgrade table on `/proof`, README, `docs/DEPLOY.md`, `make grading-sheet`.

## Open runs, when model calls are available
Set `LLM_REQUESTS_PER_DAY` first. Every run saves its progress and continues after a limit.
1. `make eval-attacks VERSION=u8-after`: about 25 calls. Then name the file in `evals/website.json` under `attacks`. "Before" needs commit `c58f770`.
2. `make eval VERSION=final`: 34 questions, about 120 calls. Add it to `answers` in `evals/website.json`.
3. SQL question 6: `python -m evals.runners.answers --sql --version final-sql` in the tools container, about 20 calls for all six.
