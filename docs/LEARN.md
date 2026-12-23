# What I built and why

Three simple sentences and one interview question per step.

## B0: Project skeleton
I built a small FastAPI service and a Qdrant database that start together with one command, `make up`. Docker Compose waits until both are healthy, so later steps never talk to a database that is not ready. CI runs the same lint and test commands as my laptop, so a broken change is caught before it is merged.

**Interview question:** Why does `/health` report Qdrant's state separately instead of failing when Qdrant is down?

## B0b: Design direction
I chose a cutting mat as the visual world, because the system really does cut documents into strips and sort them. The yellow marker always means "the system is looking here", so colour carries information. Each big animation is one timeline that can be paused and scrubbed, which makes it an explanation instead of decoration.

**Interview question:** How do you make an animation honest when it shows what a RAG system did?

## B1: Documents, chunks and vectors
I wrote a generator that makes 28 PDFs with planted facts, so I always know the right answer and the right page. Each page is cut into chunks of at most 400 tokens that never cross a page, which keeps every citation exact. A small local model turns each chunk into a vector, and Qdrant finds the chunks closest to a question.

**Interview question:** What goes wrong without any error message when a chunk is longer than the embedding model can read?

## B2: Test questions and scores
I wrote 40 questions with the right answer and the exact page, before building any agent. A test reads the PDFs again and proves that each answer is really there. The first score measures the search alone, so later I can tell whether a wrong answer comes from the search or from the model.

**Interview question:** Your answer is wrong. How do you find out whether retrieval or generation caused it?

## B3: Retrieval agent
The agent gets five numbered passages and must list the passage numbers behind every claim. Code then turns these numbers into file and page, so the model can never invent a source: a number that does not exist is rejected. When the passages do not contain the answer, the agent says so, and I count both correct and wrong refusals.

**Interview question:** Why should you measure wrong refusals as well as correct refusals?

## B4: Code agent and sandbox
Language models are unreliable at arithmetic, so the model writes a small program and a sealed container runs it. Before the program runs, my code checks that every input number is really in the passage it names. The container has no network, no secrets and strict limits, and 28 attack tests prove it.

**Interview question:** Why is it a bad idea to give the backend access to the Docker socket, so that it can start a container for each program?

## B5: Router and question rewriting
A follow-up such as "How about textiles?" cannot be searched, so a first step turns it into a full question. A router then picks one agent: reading, calculating or "out of scope". LangGraph holds the order of the steps, and the graph has a step limit, so it can never run forever.

**Interview question:** Your router picks exactly one agent. Which kind of question must fail, and how would you prove it?

## B6: Website, API and Docker
The API streams each step while the agents work, so the page shows real progress and never a made-up waiting animation. A saved run can be played again in the same way, which keeps the site useful when the free quota is used up. One command starts all four parts in Docker: website, API, search database and sandbox.

**Interview question:** Your page plays a recorded run. How do you make sure that a visitor does not think it is live?

## Redesign: one scene for the whole system
The website draws 112 real passages on one canvas, and every scene is only a new list of positions for the same pieces. Scrolling chooses the position between two scenes, and each piece follows with a small delay, which makes it smooth. The map uses the real vectors flattened from 384 numbers to two, so it explains search by meaning but it cannot prove distances.

**Interview question:** Why can two passages lie far apart on a t-SNE map although the search ranks both at the top?

## U1: Hybrid search
Search by meaning is weak at exact names and codes, so a second search counts the exact words with BM25, where rare words weigh more. The two searches give scores that cannot be compared, so only the ranks are merged: a passage gets 1 / (60 + rank) from each list. On our questions this found every needed page for 25 instead of 23 of 28.

**Interview question:** Why do you merge ranks instead of adding the two scores?

## U2: Reranking
The first search compares numbers that were made for the question and the passage separately, so it is fast but rough. A cross-encoder reads the question and one passage together, which is more exact but slow, so it only sorts the 10 best candidates. The right page moved up (MRR 0.79 to 0.87), and every search became about half a second slower.

**Interview question:** Why do you not use the cross-encoder for all passages?

## U3: Corrective search, built, removed and brought back
The idea was to search again with a better query when the passages prove nothing. On the 8 affected questions it rescued none and needed 10 more model calls, because after U1 and U2 the search already found almost every page. So the code was removed and the measurement stayed. After the planner (U5) asked one thing at a time, the same code rescued the last multi-part question, so it came back.

**Interview question:** Tell me about something you built and then took out again. How did you decide?

## U4: Claim check
A small local model reads each claim next to its cited page and says if the page really says it, and plain code checks that every number stands in the source. To test the checker, my code made wrong copies of saved claims: it caught all 29 with a wrong page, but only 20 of 32 with a wrong number. So an unconfirmed claim gets a visible warning, and "confirmed" is a help and not a proof.

**Interview question:** Your checker accepts 37 true claims. Why does that alone say nothing about its quality?

## U5: Planner
The router could pick only one agent, so a question that needs reading and calculating failed. Now the model writes a short plan of at most 5 steps, and each step searches on its own and may use the passages that earlier steps cited. On the 3 multi-part questions this gives 2 right answers instead of 0, and a simple question costs no extra call.

**Interview question:** Why does a later step get the cited passages of an earlier step, and not its answer?

## U6: Tracing
Every step of a run saves its start, its length, its model calls and its tokens, and a small report checks that these parts add up to the whole. For 34 questions the model took 75% of the time, failed calls and pauses 22%, and our own code only 3%. So the next useful step is not a faster search but a better reaction when the provider is slow or fails.

**Interview question:** Your p95 is more than four times your p50. How do you find out why?

## U7: Backup model
When the main model fails twice, or does not answer in 10 seconds, the same prompt goes to a second model, and for one minute new prompts go there first. I tested it with a main model that takes requests and never answers: the question was right after 13 seconds, and before this step it failed after 93 seconds. Both models come from Google, so this does not help when all of Google is down.

**Interview question:** Why does the system remember for one minute that the main model failed?

## U9: Saved answers kept, streaming removed
The same question with the same documents now gets its saved answer in under 10 ms, and the page says that it was saved. I do not reuse answers for similar questions, because "revenue in April" and "revenue in May" look almost the same to an embedding. I also streamed the answer word by word, but the first words came only 13.5% earlier, because most of the waiting happens before the model starts to write, so I took it out.

**Interview question:** How do you make sure that nobody gets an old answer after the documents changed?

## U10: Quality gate
After every push, GitHub runs all test questions through the search and stops the change if the scores fall below the saved ones. A test pull request that only turned the reranker off passed every unit test, but the gate stopped it. The gate also found a real mistake in my own version: passages with equal scores came back in a random order, so one question passed or failed by chance.

**Interview question:** Your test score changed although you changed nothing. Where do you look?

## U11: SQL agent
The model writes one SELECT for a database with about 100,000 real orders, and after an error it may correct it twice. Safety does not depend on the prompt: PostgreSQL itself gives this user only the right to read seven tables, for at most 5 seconds. When a question uses "our own definition", the planner first lets the reading agent find it, and the SQL agent gets that page.

**Interview question:** The model writes `DROP TABLE orders`. Which walls does this query hit, and which one would be enough alone?

## U8: hidden instructions
A model cannot tell the difference between text that informs and text that gives orders, so a PDF can carry an attack. Code removes what a person cannot see, marks what looks like an order, and stops the document from closing its own frame in the prompt. The strongest protection is elsewhere: even a model that obeys can only write in a sandbox without secrets and read from a database without rights.

**Interview question:** Your pattern list finds "ignore your rules". How would an attacker get past it, and what still protects you then?

## Finish: the search page
One number, the moment, decides where every slip of paper lies, so the same code can play, stop and rewind. The positions come from saved ranks of a real search. A test checks that no slip leaves the stage and that only equal passages come together.

**Interview question:** Why does reciprocal rank fusion use ranks and not the scores of the two searches?
