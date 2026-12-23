# Agentic knowledge system

Ask a question about company documents. Agents find the evidence, calculate when needed, and answer with the source and page. If the evidence is weak, the system says so.

The company, Quintal Market, is fictional and all its documents are synthetic.

**Status:** the base system works and is measured. Upgrades follow one at a time, see [docs/ROADMAP.md](docs/ROADMAP.md).

## Start it
You need Docker, Git and make.

```
cp .env.example .env     # then add your GEMINI_API_KEY
make up                  # website, API, search database, sandbox
make ingest              # fill the search database, once
```

Open http://localhost:3000. The recorded examples and the scores work without a key.

## Base score
31 of 34 test questions are right when checked by code, and all 6 questions without an answer are refused. Grading by hand: not graded yet. Source: [`evals/results/2026-12-23-d11753f-base-v1.json`](evals/results/2026-12-23-d11753f-base-v1.json). The test set is small, so one question is about 3%.

Every borrowed part is listed in [THIRD_PARTY.md](THIRD_PARTY.md).
