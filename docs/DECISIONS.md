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

**2026-12-23, Sandbox design**
- Problem: the model writes code, and code can do anything.
- Options: `exec` with a word filter; a subprocess in the backend; Docker started by the backend; a separate container.
- Choice and why: a separate container with `network_mode: none`. The backend talks to it through a Unix socket in a shared folder, because it has no network. Giving the backend the Docker socket would give it control of the whole machine. The server is root without rights, the program runs as `nobody`, so it cannot touch the server.
- Found by the tests: programs could leave files for the next program in `/tmp` and in `/dev/mqueue`. Both are closed now. The test tries every folder on the disk, not a list of known ones.
- Limits: containers share the kernel with the host. A public service with strangers' code would need gVisor or a small virtual machine.

**2026-12-23, Checking the inputs of a calculation**
- The model must name the passage of every input value, and code checks that the number stands in that passage. Otherwise a correct program could calculate with an invented number.

**2026-12-23, Who may name a visitor**
- Problem: the API counts questions per visitor, but it only sees the address of our own website server. A visitor can invent the header with another address.
- Options: a list of trusted addresses, or a shared token.
- Choice and why: a token (`SITE_TOKEN`) that only the website server knows. Addresses change on free hosting. Without the right token, the header is ignored.

**2026-12-23, The website reads results files when it is built**
- Problem: numbers on the website must come from real runs.
- Choice and why: `evals/website.json` names the results files, and the build reads them. There is no place to type a number. A new result appears after the next build, so the site and the commit always show the same scores.

**2026-12-23, Evaluations run inside Docker**
- Problem: the sandbox can only be reached through a Unix socket, which a Mac or Windows computer cannot open from outside Docker.
- Choice and why: `make ingest` and `make eval` run in a small `tools` container on the files of this folder. The Makefile sends the commit, because there is no Git in the image.

**2026-12-23, Left as it is in BASE: extra citations**
- The base system sometimes names a page that the claim does not need (calc-04 also cites the February report). The answer is right. This is not patched in the prompt, because U4 (claim checking) must show its effect on the saved base answers.
