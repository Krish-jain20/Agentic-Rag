# Roadmap

A step is done only when its proof exists.

## Part 1: BASE
Simple on purpose. Its scores are what every upgrade is compared with.

| Step | Build | Proof |
|---|---|---|
| B0 | Repo, Docker Compose, Makefile, CI with lint and tests | `make up` and `make test` pass on a clean clone |
| B0b | Design direction: working HTML of `/ask` and one `/pipeline` scene, with the key animation moving | Screenshots checked; `docs/DESIGN.md` saved |
| B1 | Documents; PDF ingestion with plain fixed-size chunks, file name and page; local embeddings in Qdrant (dense only) | Chunk report; 10 chunks checked by hand against the PDF |
| B2 | 40 labelled questions and the eval runner. **Owner checks the questions** | The runner writes a results file |
| B3 | Retrieval agent: answers with source and page; abstains when evidence is missing. Save per-step run data for the website | Hit rate, faithfulness, abstention |
| B4 | Code agent: sandboxed Python, retries after errors (max 2) | Calculation score; sandbox escape tests blocked |
| B5 | LangGraph intent router, history-aware query rewriting, swappable LLM layer | Routing accuracy; follow-up questions work; provider changes by config |
| B6 | FastAPI, `/ask` and `/proof` pages, Docker, pytest in CI | A full question answered in the browser; results visible on `/proof` |

**BASE DONE: full run, tag `base-v1`. Never overwrite its results.**

## Part 2: UPGRADES
"LLM calls" shows how to measure without using up the free limit.

### Tier 1: answer quality
| Step | Upgrade | Fixes | Proof | LLM calls |
|---|---|---|---|---|
| U1 | Hybrid search: BM25 sparse + dense in Qdrant, merged with RRF | Exact names and codes missed | Recall@5 before and after | 0 |
| U2 | Cross-encoder reranking | Right passage ranked too low | MRR gain and added latency | 0 |
| U3 | Corrective RAG: grade the passages, rewrite and search again (max 1 retry) | Weak passages still lead to an answer | Questions rescued | Only questions with weak retrieval |
| U4 | Claim verification with a local NLI model | Citation does not support the claim | Unsupported claims caught in the saved base answers | 0 |
| U5 | Planner replaces the router and can combine agents | Router picks only one agent | Multi-part questions before and after | Multi-part questions only |

### Tier 2: production skills
| Step | Upgrade | Proof | LLM calls |
|---|---|---|---|
| U6 | Tracing: latency, tokens and calls per step. `/reliability` page | One full trace; p50/p95 | 0, uses logged runs |
| U7 | Automatic model fallback: timeout, backoff, switch on failure | Failure tests with fake providers; one live demo | 1 or 2 |
| U8 | Prompt injection: 8 attacks, including instructions hidden in PDFs. `/security` page | Attacks that succeeded before and after | About 50 |
| U9 | Streaming and caching | Time to first token; cached vs uncached time | A few |
| U10 | Quality gate in CI, using retrieval scores and fake-LLM tests, so no key is needed | A test pull request that was blocked | 0 |

### Tier 3: standout feature
| Step | Upgrade | Proof | LLM calls |
|---|---|---|---|
| U11 | SQL agent: read-only PostgreSQL, Olist data, self-correcting queries, combined with documents by the planner | SQL questions correct out of 6 | The 6 SQL questions |

**Finish:** full run of the final version; `/`, `/pipeline` and `/how-it-works` pages; polish every page's main animation; unslop pass on all pages; README with real results, deployment guide. The owner records the video and deploys with their own accounts.

## Part 3: LATER (parked)
A larger test set; OCR; heading-based and parent-child chunking; richer metadata filters (section, date, version); re-embedding only changed files; context de-duplication and token budget; LLM-judge calibration; login and row-level access; GraphRAG; fine-tuned embeddings; multimodal RAG.
