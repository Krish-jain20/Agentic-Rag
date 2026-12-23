# Decisions

Record choices and things that did not work. This is interview material.

## Template
**Date, title**
- Problem:
- Options:
- Choice and why:
- Measured effect (link to results file):
- What would change our mind:

## Log

**2026-12-23, Embedding model**
- Problem: we need vectors on a CPU, for free.
- Options: bge-small-en-v1.5, all-MiniLM-L6-v2, a hosted API.
- Choice and why: `BAAI/bge-small-en-v1.5`, pinned to one revision. MIT licence, 384 numbers per vector, and it reads 512 tokens. MiniLM is cut at 256 tokens, so our 400-token chunks would lose text without a warning. Ingestion stops if a chunk is longer than the model can read.
- Measured effect: not measured yet, comes with the first eval run.
- What would change our mind: a multilingual corpus, or low recall that hybrid search does not fix.

**2026-12-23, PDF libraries**
- Choice and why: `pypdf` to read (BSD) and `reportlab` to write the synthetic PDFs (BSD, development only). PyMuPDF is faster but AGPL, which does not suit a public portfolio project. The brief did not name a PDF library.

**2026-12-23, Documents made longer**
- Problem: in the first version every page was shorter than one chunk, so nothing was cut and similar pages were rare. Search would have looked better than it is.
- Choice and why: every document got a dense third page with worked cases and procedures. 57 chunks became 112. This was done before any question or score existed.

**2026-12-23, CPU build of PyTorch**
- Problem: the normal Linux package of PyTorch brings GPU libraries that we never use, so CI and the Docker image become several GB larger.
- Choice and why: `uv` takes `torch` from PyTorch's own CPU index. Everything else still comes from PyPI. The smoke search scores were the same before and after the change.

**2026-12-23, Who checked the 40 questions**
- The owner delegated the check to Claude. Claude looked for the same answer on pages that are not listed as a source (none in conflict) and read each question for a second meaning.
- One question changed, before any answer existed: sql-02 now says that all order items count, whatever the order status. Without this, "earned" could leave out cancelled orders and give another number.
- Each answer in words got a short list of phrases that must appear, also before any answer existed. This gives an automatic check for all 34 questions. It is reported next to the owner's hand grading, not instead of it.

**2026-12-23, How citations are made**
- Options: let the model write "file, page" as text, or let it return passage numbers.
- Choice and why: passage numbers in a typed answer. Code looks up the file and page. The model cannot misspell or invent a source, and U4 can check each claim against exactly these passages.

**2026-12-23, Model**
- `gemini-3.5-flash-lite`, listed as stable in Google's documentation. The real daily limit of the key must be checked in AI Studio by the owner. Our own limit is 400 calls a day.
