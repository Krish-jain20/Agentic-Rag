# Agentic knowledge system

Ask a question about company documents. Agents find the evidence, calculate when needed, and answer with the source and page. If the evidence is weak, the system says so.

![The answer to a question, joined to the rows that prove it](docs/images/ask.png)

The company, Quintal Market, is fictional and all its documents are synthetic. The order database holds real, anonymised orders by Olist.

## Results
Every number comes from a file in [`evals/results/`](evals/results). The test set has 40 questions, so one question is about 3% and small differences can be chance.

| What | Result | File |
|---|---|---|
| Base version, 34 questions without SQL, right by code | **31/34** | `d11753f-base-v1` |
| Questions without an answer, refused by the base version | **6/6** | `d11753f-base-v1` |
| Complete final version on all 40 questions | **Not measured yet** | |
| Answers graded by a person | **Not graded yet** | |

**The search**, measured on 28 questions without a language model:

| Search | Every page found | Recall@5 | MRR | p95 |
|---|---|---|---|---|
| By meaning | 23/28 | 0.82 | 0.63 | 48 ms |
| + by exact words | 25/28 | 0.91 | 0.79 | 51 ms |
| + sorted again by a small model | 26/28 | 0.95 | 0.87 | 644 ms |

**Single upgrades**, each on the questions it was made for:

| Upgrade | Measured on | Before | After |
|---|---|---|---|
| Planner and second search | Questions with several parts | 0/3 | 3/3 |
| Claim check | Claims with a wrong page, noticed | new | 29/29 |
| Claim check | Claims with a changed number, noticed | new | 20/32 |
| SQL agent | Questions on 99,441 orders | new | 5/5 asked, the sixth not measured yet |
| Backup model | One question while the main model is silent | no answer after 93.1 s | right answer after 13.2 s |
| Saved answers | The same question again, middle of 5 | 5.6 s | 6.6 ms |
| Protection against hidden instructions | 8 attacks | | 4 never reach the model, 3 arrive with a warning, 1 is stopped by the prompt alone. How many reach their goal is not measured yet |

Showing the answer word by word was built, measured and removed: the first words came only 13.5% earlier. All decisions, also the wrong ones, are in [docs/DECISIONS.md](docs/DECISIONS.md).

## How it works
```
question -> make it complete -> plan
              -> reading agent      hybrid search, rerank, second search if needed
              -> calculating agent  the model writes a program, a sealed sandbox runs it
              -> SQL agent          one SELECT as a user who can only read
         -> check every claim -> answer with sources, or "not enough evidence"
```

Python 3.12, FastAPI, LangGraph, Pydantic, Qdrant, PostgreSQL, sentence-transformers, Gemini through LiteLLM. The website uses Next.js, Tailwind, Motion and Anime.js.

| Page | What you see |
|---|---|
| `/ask` | The agents at work, then a line from each claim to its place in the PDF |
| `/pipeline` | One real search, from 85 pages to the passage that proves the answer |
| `/proof` | Every test question of every version, failures included |
| `/reliability` | Where the time goes, and what happens when the model is silent |
| `/security` | Instructions hidden in PDFs, and what the code does with them |
| `/how-it-works` | The parts, the reasons and the limits |

## Start it
You need Docker, Git and make.

```
cp .env.example .env     # then add your GEMINI_API_KEY
make up                  # website, API, search database, sandbox, order database
make ingest              # fill the search database, once
```

Open http://localhost:3000. The recorded examples, the scores and the replays work without a key. New questions need one.

For questions on the orders, download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), put its CSV files into `data/raw/` and run `make orders`. To put the site on the internet, see [docs/DEPLOY.md](docs/DEPLOY.md).

## Test it
| Command | What it does |
|---|---|
| `make test`, `make lint` | Unit tests with a fake model, types and style. No key |
| `make test-attacks` | 57 attacks on the real sandbox and the real order database |
| `make gate` | Stops when the search gets worse. GitHub runs it for every change |
| `make eval VERSION=final` | All 34 questions without SQL, about 120 model calls |
| `make eval-attacks VERSION=u8-after` | 8 attacks with hidden instructions, about 25 model calls |
| `make grading-sheet FILE=...` | A CSV to grade answers by hand |

## Limits
- The final version has no full score. The upgrades were measured one by one, because the free model quota was used up.
- The questions were written for this project, and there is no hidden test set.
- The claim check misses about a third of changed numbers, when the changed number also stands on the page.
- The main model and its backup both come from Google. An outage of Google stops new questions.
- Everybody sees all documents. There is no login.
- Scanned pages and pictures are not read.

## Licences
Every borrowed part is listed in [THIRD_PARTY.md](THIRD_PARTY.md). The Olist data is CC BY-NC-SA 4.0: do not use it commercially.
