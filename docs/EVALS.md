# Evaluation

`evals/datasets/v1_40.jsonl`. Each case: id, question, chat history if any, type, expected answer, correct files and pages, expected behaviour (answer or abstain).

| Type | Count |
|---|---|
| Single fact | 8 |
| Calculation from a table | 6 |
| Follow-up using history | 4 |
| Not answerable or out of scope | 6 |
| SQL, or SQL + document (scored only from U11) | 6 |
| **Hard:** exact code or name | 3 |
| **Hard:** similar-looking documents | 2 |
| **Hard:** multi-part, needs both agents | 3 |
| **Hard:** old vs new version | 2 |
| **Total** | **40** (30 normal, 10 hard) |

The owner reads and approves every question. There is no held-out split, because the set is small. State this limit in the README.

Compare base and final on the same 34 non-SQL questions. Report the 6 SQL questions separately.

## LLM call budget (free Gemini key, one day)
Developers report about 500 calls a day on Flash-Lite. The owner checks the real limit in AI Studio.

| Use | Calls |
|---|---|
| Building and testing, cached | about 100 |
| Full run of the base (34 questions) | about 100 |
| Injection tests | about 50 |
| Full run of the final version (40 questions) | about 200 |
| **Total** | **about 450** |

Run the full eval only twice: base and final, with the cache off. Save every answer and its passages, so later checks can reuse them. If the limit is reached, save progress and resume after the reset. Never cut questions from a run to fit.

## Metrics
| Area | Metric |
|---|---|
| Retrieval | recall@5, MRR (precision@5 as extra) |
| Answers | correctness, faithfulness |
| Behaviour | routing accuracy; abstention: correct refusals AND wrong refusals |
| Operations | latency p50/p95, LLM calls and tokens per question |

Top-k and top-p are settings, not metrics.

## Grading
- Grade numbers, routing, retrieval and abstention with code.
- The owner hand-grades free-text correctness and faithfulness, using a simple grading page or CSV. This costs no LLM calls. Mark anything not graded yet as "Not graded yet".
- The U4 verifier must not grade its own work. Its output is not the faithfulness score.
- Report counts first (31/34). One question is about 3%, so differences of a few questions may be chance. Say so.

## Comparison tables for the README and `/proof`
1. **Retrieval:** dense only, + hybrid, + reranking. Columns: recall@5, MRR, latency.
2. **End to end:** base vs final. Columns: correctness, faithfulness, abstention, latency, LLM calls.
3. **Single upgrades:** corrective RAG, verifier and planner, each on the questions it affects, with the count.

## Results files
`evals/results/<date>-<git-sha>-<version>.json` with dataset version, models, config, metrics and output per question. Never edit or delete them. The website reads them directly.

## CI
Every pull request: lint and tests with a fake LLM. From U10: also the retrieval scores, which need no key. Block the merge if they drop beyond the agreed margin.
