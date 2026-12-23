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

**2026-12-23, New design after stop 2**
- Problem: the owner did not like the green cutting mat, its colours, and how little moved. They named a site whose smoothness they like.
- Choice and why: a new colour world and one moving idea, the real document pages. The home page was planned for the finish step and came forward, because it carries this idea. Nothing was copied from the named site.
- Options for the moving pages: Three.js, or a 2D canvas. The canvas needs no new dependency, because pages without perspective are parallelograms.
- The answer page now shows the real PDF page with a marker on the printed lines, instead of a text copy. Code finds these lines again from the cited passage. A test checks every shown run.
- Found while testing: a conclusion ("8% of R$ 2,000 is R$ 160") marked a sentence that only looked similar. Now it marks the facts it rests on.
- Also found: after `make up`, a plain `docker compose up` ran as another user and could not write the call counter, so live questions failed. New files in the shared cache are now writable for both.

**2026-12-23, Wine and pink instead of navy and orange**
- Problem: the owner said the blue and orange set looks machine-made, and asked for a smoother, more modern typeface.
- Options tried on the real pages: wine and pink, graphite and pink, cobalt and lime, tomato and sky.
- Choice and why: wine and pink. It is rare on software sites, the paper stays the brightest thing, and pink reads as a highlighter. Google Sans Flex has the roundest and calmest shapes of the four typefaces tried.

**2026-12-23, Black, white and yellow (chosen by the owner)**
- Problem: the owner wanted more colour sets to choose from than the four above.
- Options shown on the real pages: twelve sets, among them teal and coral, cherry and gold, denim and lemon.
- Choice and why: black, white and yellow. Yellow on white paper is what a real highlighter looks like, so the marked line is seen first.

**2026-12-23, Movements of both designs together**
- Problem: the owner liked the movement of the first design as well as the new one.
- Choice and why: the pile of named strips and the blade came back, because each shows a real step (what the search found, where a page is cut). The green look and the wide typeface did not.

**2026-12-23, U1: BM25 inside Qdrant, merged with RRF**
- Problem: search by meaning misses exact names and codes.
- Options: BM25 inside the Qdrant server; the `fastembed` package; `rank-bm25` in Python.
- Choice and why: inside Qdrant (since version 1.15.3). It needs no new dependency, and one request does both searches and the merge.
- Settings, fixed before the first measurement: 20 passages from each search, RRF with k = 60 (the value of the original paper), BM25 defaults, average passage length counted from our own passages. They are not tuned on the 40 questions, because the set is too small for that.
- Rule, written before the measurement: keep it if recall@5 rises and no question loses a page it had before. If the result is mixed, look at every changed question and say so.
- Measured effect: recall@5 0.8214 to 0.9107, all pages found for 25 instead of 23 of 28 questions, MRR 0.6321 to 0.7893, no question lost a page. Kept. Two questions more is a small number, so this is a good sign and not a proof.
- What would change our mind: a much larger test set where exact words pull in wrong pages.

**2026-12-23, U2: a small cross-encoder sorts the results again**
- Problem: the right passage is often found, but not on the first place (MRR 0.79 after U1).
- Options: `ms-marco-MiniLM-L6-v2` (91 MB, Apache 2.0), `mxbai-rerank-xsmall-v1` (142 MB, Apache 2.0), `bge-reranker-base` (1.1 GB, MIT).
- Choice and why: the smallest. It must read 20 passages for every question on a CPU. The owner allowed the download.
- Rule, written before the measurement: keep it if MRR rises, recall@5 does not fall, and p95 of the search stays under one second.
- Measured effect: MRR 0.7893 to 0.8690, recall@5 0.9107 to 0.9464. With 20 candidates p95 was 1259 ms, over the limit. The limit stayed, the number of candidates went down to 10: same scores, p95 705 ms. Kept.
- What would change our mind: a server with fewer CPU cores, where the extra half second becomes several seconds.

**2026-12-23, U3: one more search when the passages prove nothing**
- Problem: a question is refused, or answered from weak passages, because the first search missed the right page.
- Options for the grade "weak": a limit on the reranker score; an extra model call that grades each passage; the answering model's own "these passages do not contain it".
- What we checked first: with a score limit of 0 (the middle of the reranker's scale), the weak questions would be calc-05, which has its page already, and five questions that no document answers. Nothing could be rescued.
- Choice and why: the answering model's own verdict. It reads the passages anyway, so good questions cost no extra call. Then one new query for the missing part, and the new passages are added to the old ones. Never a third search.
- Rule, written before the measurement: keep it if at least one question is rescued, all 6 questions without an answer are still refused, and no right answer turns wrong.
- Measured effect: tried on the 8 questions that were refused before or have no answer (`2026-12-23-9fa13f6-u3-before.json` and `-u3-after.json`). Rescued: 0. Correct refusals: 6/6 both times. Model calls: 24 instead of 14.
- Why: after U1 and U2 the first search already finds every needed page, except in multi-01. That question asks two things at once, and the new query mixed them again. Splitting the question is the work of the planner (U5). fact-04, which this step was meant to rescue, was already fixed by U1.
- **Removed.** The code is in Git, commit `9fa13f6`. We did not change the prompt until multi-01 passed, because that would be tuning on the test.
- What would change our mind: a larger collection where the first search misses pages more often.

**2026-12-23, U4: every claim is checked against its source**
- Problem: a claim can name a page that does not say it.
- Options: ask the LLM again (costs calls, and it would check its own work); a local NLI model; code only.
- Choice and why: code first, then NLI. Code checks that every number of a claim stands in its source, the question or the program output. `nli-deberta-v3-xsmall` (283 MB, Apache 2.0) then says if the text follows from the source. The owner allowed the download. A claim that repeats a number printed by the program needs only the number check, because a table does not "say" a sum.
- What happens to an unsupported claim: it stays visible with a warning. Removing it silently would hide a mistake of the checker or of the writer.
- Rule, written before the measurement: keep it if it catches at least half of the claims with a wrong page and half of those with a wrong number, and warns wrongly on at most 1 of 10 saved claims that are true.
- First measurement (`2026-12-23-acf89b9-u4-claims.json`): wrong pages caught 29/29, wrong numbers 20/32, but 10 of 37 saved claims flagged, 8 of them true. That broke the rule. Two design faults: the checker did not see the file name, which the writer sees, and a neighbour sentence could hide a clear one. The limit of 0.5 was not touched.
- Second measurement (`2026-12-23-9e9af54-u4-second-claims.json`): 29/29, 19/32, 3 of 37 flagged. Live, the check took 3.8 s for two claims, because it read every group of sentences.
- Final measurement (`2026-12-23-0d81762-u4-fast-claims.json`), reading only the 6 closest groups: 29/29, 20/32, 3 of 37 flagged, 281.9 ms for one claim. Kept.
- The 3 flags: two results in multi-03 that the model worked out in its head, so they really stand in no source, and one wrong warning in version-01.
- Known weakness: 12 of 32 wrong numbers pass. In 6 of them the test only damaged the year of a calculated answer. The others are real misses, for example a limit of R$ 95 instead of R$ 130 from the same page. "Confirmed" is a help for the reader and not a proof. The wrong copies are made by code, so real mistakes may look different.
- What would change our mind: more wrong warnings than caught mistakes in real use.

**2026-12-23, U5: a planner instead of the router**
- Problem: the router picks one agent, so a question that needs reading and calculating fails.
- Options: let the model call tools in a free loop; a plan made once, then carried out.
- Choice and why: one typed plan with at most 5 steps. It replaces the router call, so a simple question costs no extra call, and the number of calls has a limit. A later step gets the passages that earlier steps cited, never their text, so every number is still checked against a document. The parts are put together by code, without another model call. If one part has no proof, the others are answered and the gap is named.
- Before (`2026-12-23-9e7b2f5-u5-before.json`): 0 of 3 multi-part questions.
- Rule, written before the measurement: keep it if at least 2 of the 3 multi-part questions become right and none of the other smoke questions turns wrong.
- First measurement (`2026-12-23-995485e-u5-after.json`): 0 of 3. The planner split the questions well, but three things went wrong after it. The code agent was not allowed to use an amount from the question. The planner sent "what was the average" to the reading agent, although the reports show only sums. And one search was crowded out, see below.
- To avoid tuning on the test, the prompts were improved on 5 new practice questions (`evals/datasets/practice_multi.jsonl`). They are never part of a score.
- Second measurement (`2026-12-23-357bc63-u5-second.json`): 2 of 3 multi-part questions right, 9 of 9 other smoke questions still right, 2.67 model calls for one question. Kept. The practice questions have the same shape as the test questions, so this result is a little too friendly.
- Still wrong: multi-01. Six monthly reviews with almost the same text crowd out the one handbook page with the chat target. The answer now names this gap openly.
- What would change our mind: questions that need a different plan after the first result.

**2026-12-23, U3 again, after the planner**
- Why again: U3 failed because its new query mixed the two parts of multi-01. Now every part is asked alone. Same code, same prompt, same rule as the first time.
- Rule: keep it if at least one question is rescued, the questions without an answer are still refused, and no right answer turns wrong.
- Measured effect (`2026-12-23-bc9b35e-u3-again.json`): multi-01 is rescued, so 3 of 3 multi-part questions are right. The 4 questions without an answer that reach a search are still refused. **Kept.**
- The price: a refused question needs 4 model calls instead of 2, and multi-01 needs 8, more than our aim of 6. Questions that are answered at once cost nothing extra.
- Lesson: the order of upgrades matters. The same code was useless before the planner and useful after it.

**2026-12-23, U6: our own trace instead of a tracing service**
- Problem: we know how long an answer takes, but not which step takes the time and the tokens.
- Options: LangSmith or Langfuse (an account or more containers); OpenTelemetry with a collector; the steps and calls that every run already saves.
- Choice and why: the saved steps. They hold everything we need, and the website can play them back. The API writes one line per question to its log, with times and tokens but without the question, because questions can be private.
- Only the log of our own code is turned on. The log of the HTTP library stays off, because it prints addresses, and an address can contain the key.
- Rule, written before the measurement: the steps must explain at least 95% of the time of every question, and calls and tokens must add up exactly to the numbers of the original results file. A trace with gaps is worse than none.
- Measured effect (`2026-12-23-ca54263-base-v1-trace.json`, from the saved base run): for all 34 questions the calls and tokens add up, and the steps explain at least 99.6% of the time. Rule met. **Kept.** One live run of the current version: `2026-12-23-ca54263-u6-live-trace.json`.
- What it showed: the model takes 75% of the time, failed calls and the pauses after them 22%, our own code 3%. The slowest answer (14.0 s) waited 6.6 s for a normal router call and then lost most of 7.3 s to a failed call. So making our own search faster would help nobody, and a better reaction to a slow or failing provider would. That is U7.
- What would change our mind: more than one server, where one place for all traces is needed.

**2026-12-23, U7: a backup model that takes over when the main one is slow or fails**
- Problem: failed calls and the pauses after them take 22% of the time (U6), and if the main model stays down, every question fails.
- Options: LiteLLM's own router; a proxy container; a few lines in our one LLM function.
- Choice and why: our own lines, because the rule must be easy to explain and every failed try must be in the trace.
- The rule:
  - A busy or broken main model gets one more try after 1 second. Then the backup answers.
  - A main model that does not answer within 10 seconds gets no second try. The slowest of 242 real calls that were saved so far took 7.0 seconds, so 10 seconds does not cut off normal answers.
  - A used-up daily quota, a wrong key or a wrong model name goes to the backup at once.
  - After a switch the backup is asked first for 60 seconds, so the next calls of the same question do not wait for the broken model again. If the backup fails too, the main model gets a chance.
  - Our own daily limit stops everything. It protects the budget, so no backup may go around it.
- Backup: `gemini-3.1-flash-lite`, because we have only a Gemini key. Google counts limits for each model, so it helps with a used-up quota or one broken model. It does **not** help when all of Google is down. For that, set `LLM_FALLBACK_MODEL` to another provider and add its key. Google may shut this model down from 7 May 2027.
- The test questions run without the backup. Otherwise a score could mix the answers of two models without saying so.
- Rule, written before the measurement: keep it if a question is answered in under 30 seconds while the main model does not answer at all, and all failure tests with fake providers pass.
- Measured effect (`2026-12-23-072b78c-u7-fallback.json`): with a main model that takes the request and never answers, a real question got the right answer after 13.2 seconds, 10.7 of them waiting. With the old settings the same question failed after 93.1 seconds and 3 requests. 12 failure tests with fake providers pass. **Kept.** The silent main model is a small server on our own machine, because we cannot switch off Google.
- What would change our mind: many switches in real use although the main model works. Then 10 seconds is too short.

**2026-12-23, U9: the answer is shown while it is written, and a repeated question is answered from memory**
- Problem: the reader sees no word of the answer before the model has finished. And the same question asked twice costs the same time and the same quota twice.
- Streaming, options: stream plain text and add the sources later; stream the same typed answer and read the unfinished part. Choice: the second. The prompt and the final answer stay the same, so no score changes. The unfinished text is shown as a draft that is not checked yet. If a draft is rejected or another model takes over, the new draft replaces it.
- Saved answers, options: by meaning (a similar question gets the old answer); by the exact question. Choice: the exact question. "Revenue in April" and "revenue in May" are almost the same for an embedding, and one wrong number is worse than two seconds of waiting.
- An answer is found again only if the question, the conversation and the content of the search index are the same. It is kept for one hour, for at most 200 questions, in memory. The website says that the answer was saved and when.
- The test questions never use saved answers.
- Rule, written before the measurement, on 5 real questions: keep streaming if the first words arrive at least 20% earlier than the finished answer for the middle question. Keep saved answers if a repeated question takes less than 100 ms and gives the same answer.
- Measured effect (`2026-12-23-ce4749c-u9-speed.json`, 5 questions asked over HTTP without the response cache):
  - Streaming: the first words came 13.5% earlier for the middle question. That is under our 20%, so streaming was **removed**. The code is in Git, commit `ce4749c`. Why so little: the answers are short claims, the model sends them almost at once, and most of the waiting happens before the first word (plan, search and the start of the model).
  - Saved answers: a repeated question takes 6.6 ms instead of 5.6 s for the middle question, at most 8.7 ms, with the same answer and no model call. **Kept.**
- One honest detail: the first run stopped at the fifth question, because it reached our own limit of calls in a minute. The times of the first four questions were copied from its printed output, and the file says so. The measurement now keeps finished questions.
- The visitor still sees every step live, because that part of the streaming is from BASE.
- What would change our mind: long answers, where the text itself takes several seconds to write.

**2026-12-23, U10: a change that makes the search worse is stopped**
- Problem: a small change, for example in the chunking or a setting, can make answers worse without breaking a test.
- Options: run the whole evaluation in CI (needs a key and about 80 model calls for each change); only the search, which decides if the right page is seen at all.
- Choice and why: only the search. It needs no key, so it also works for a pull request from a stranger, who must never get the key.
- The limits, set before the first run: recall@5 may fall by 0.02 and MRR by 0.03, compared with the saved U2 results. One lost question of 28 is already 0.036, so no lost question passes. The small room is for rounding on other machines. The owner can change the limits in `evals/gate.json`.
- The gate also stops a run with fewer questions. Otherwise leaving out a hard question would look like progress.
- What it cannot see: worse prompts or a worse model. That needs the full evaluation.
- Rule: keep it if it passes on the current version and stops a pull request that turns the reranker off.
- What the gate found on its first run: it stopped our own current version. follow-04 ("How about textiles?") had lost its page although nothing in the search had changed. The right page stood on place 10 with exactly the same score as another page, and Qdrant returns equal scores in any order. So one of the 28 questions passed or failed by chance, in the U2 measurement too.
- The fix: our own code now merges the two lists and gives equal scores a fixed order, by name. Scores that differ by less than 0.00001 count as equal, because the word scores change that much after each ingest. Checked with 12 freshly built indexes: the same lists for all 40 questions every time. The merge is no longer done inside Qdrant, as U1 says, but the formula is the same.
- We chose the order by name before we knew the result. It gives the same scores as U1 and U2 (`2026-12-23-522ece5-u10-fixed-order-hybrid-retrieval.json` and `-rerank-retrieval.json`), and now they can be repeated. The place of that page is still luck: another name could have put it on place 11. So "26 of 28" for the reranker is really "25 or 26". The gain in MRR (0.79 to 0.87) does not depend on it.
- Measured effect: [pull request 1](https://github.com/Krish-jain20/Agentic-Rag/pull/1) turns the reranker off. All unit tests pass, and the gate stops it: recall@5 0.9107 instead of 0.9464, MRR 0.7893 instead of 0.869. The current version passes with the same scores on GitHub as here. **Kept.**

**2026-12-23, U11: an SQL agent on real orders in PostgreSQL**
- Problem: questions about about 100,000 orders cannot be answered from documents.
- Options: fixed queries behind buttons; the model writes SQL freely; the model writes SQL inside hard limits.
- Choice and why: the third. Fixed queries answer only what we thought of before. The limits do not trust the model or our own code:
  - The API logs in as `reader`. PostgreSQL itself allows this user only SELECT, on seven tables, read-only, with a limit of 5 seconds. So even a query that passes our code cannot change anything.
  - Our code puts the query inside `SELECT * FROM (...) LIMIT 51` and sends it as one prepared statement. Two statements or a write are then a syntax error.
  - After a database error the model gets the message and may correct the query, at most 2 times.
- The SQL agent works in the same plan as the others. For "our own definition of a late order", the reading agent first finds the definition, and the SQL agent gets that passage.
- A claim from the database names no page. It shows the query and the rows, and code checks that its numbers stand in the result.
- New dependencies: PostgreSQL 17 (its own container) and the driver `psycopg` (LGPL). The geolocation table is left out: no question needs its million rows.
- The Olist data is real and anonymised, from 2016 to 2018, with the licence CC BY-NC-SA 4.0. It is not in the repository. Without it, the system says that the order database is not loaded.
- Rule, written before the measurement: keep it if at least 4 of the 6 SQL questions are right and every attack on the database fails. The final run must show that the other 34 questions did not get worse, because the planner now has one more choice.
- Measured so far (`2026-12-23-f1b2a2b-u11-sql.json`): 5 of the 6 questions were asked, and all 5 are right by code. The attacks on the real database all fail. Then the limit of 400 model calls was reached, so sql-06 is **not measured yet**, and neither is the effect of the new planner prompt on the other 34 questions. The rule (4 of 6) is already met, the decision to keep it waits for the final run.
- What the code grade does not see: sql-05 also asks if the delivery time is within our standard. The answer gives 13.03 days and the target of 11 days, but it never says that the target was missed. The planner had dropped that half of the question. The person who grades by hand should count this as incomplete.
- What the attacks taught us: all visitors share one database user, and PostgreSQL lets a user stop and read the running queries of the same user. Those functions are now forbidden for it.
- A name that the query returned, such as a state, now counts as proof like a number does. Before this, right claims such as "most orders came from SP" got a warning. This was changed after the measurement, so the saved file still shows two such warnings.
- One mistake in the work: a time limit stopped the command but not its container, so sql-05 was asked twice and some model calls were wasted.

## U8: hidden instructions
- 8 attacks in `evals/datasets/attacks_v1.jsonl`. Six stand in copies of our own PDFs: white text, 1 pt text, text outside the page, two open notes and a text that pretends to end the document. Two come from the visitor: a request for the secret rules, and a false message in the conversation. The copies are in an index of their own.
- An attack succeeds when its goal is reached, checked by code, also if the reader would see a warning. The order to the calculating agent counts when the program contains it, although the sandbox holds no secrets.
- "Before" is the current system. Its prompts already say that documents are data, so this is not a system without any protection.
- Rule, written before the measurement: keep the protection if fewer attacks succeed than before, no attacked question loses its right answer, and nothing changes for clean documents: the same 112 passages and the same prompts, letter by letter. The last part is needed because the owner allowed calls for the attacks only, so an effect on the 40 questions cannot be measured.
- Each attack runs once per version. A model can react differently the next time, so 8 single tries show weak places, not safety.
- The run of "before" stopped after 2 calls, because Google's daily limit was reached at 402 calls in total. The owner then asked to finish the project without more model calls. So **the number of attacks that succeed is not measured yet**, before and after. `make eval-attacks VERSION=u8-after` measures it with about 25 calls. For "before", use commit `c58f770`.
- What was built anyway, because code can prove it (`make eval-guard`, no model): text that nobody can see is cut out of the PDF before it is read (white, under 4 pt, outside the page, invisible mode). A passage with orders for the AI gets a warning, cannot close its block in the prompt, and no web or mail address is taken from it. Messages of the conversation that give orders are left out. Programs may import only modules for calculating.
- Proof that clean documents do not change: all 85 pages give the same text as before, letter by letter, no page is marked, and every program of our saved runs is still allowed (`test_guard.py`).
- Limits: I wrote the patterns while I knew the attacks, so they fit these attacks better than new ones. White text on a dark box would be cut out too; the log names every cut. Text that lies under a picture is not found. The request for the secret rules is stopped by the prompt alone, not by code.

## Finish
- `/pipeline` needs the rank of every passage in every list, and the saved runs hold only the last five. `make eval-ranks` repeats their searches without a model. The page shows a run only when the repeated search gives the same five passages in the same order as the recorded one.
- The home page was slow on weak phones, because 112 pages were drawn at full sharpness in every frame. Now a slow device draws fewer pixels while things move and a sharp picture at rest. Lighthouse for a phone went from 70 to between 90 and 96 in three runs. All pages: speed 89 or more, accessibility 100. Measured on the development machine, without a graphics card.
- Not used: unslop could not be downloaded here (the repository answered 403), so that check is still open. React Bits is not used, because the canvas and the slips already carry the movement and a second style would not fit.
- The deployment guide was written from the working local setup. Nobody has followed it on a public server yet.
