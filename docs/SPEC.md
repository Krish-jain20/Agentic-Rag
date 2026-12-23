# Specification

## Base flow
question -> rewrite using history -> router -> retrieval agent OR code agent -> cited answer | "not enough evidence"

## Flow after the upgrades
question -> rewrite -> planner -> retrieval / code / SQL agents -> claim check -> cited answer | "not enough evidence"
Retrieval inside: hybrid search -> rerank -> grade -> (one more search if weak)

## Agents
| Agent | Step | Rules |
|---|---|---|
| Query rewriter | B5 | Turns "what about 2024?" into a full question. Leaves complete questions unchanged |
| Router | B5 | Returns a typed choice: retrieval, code or out of scope |
| Retrieval agent | B3 | Every claim cites file and page. Uses only the retrieved text |
| Code agent | B4 | Gets its input data from cited passages; shows the code and result; max 2 retries |
| Planner | U5 | Returns a typed plan with at most 5 steps |
| Verifier | U4 | Checks each claim against its cited passage; removes or flags unsupported claims |
| SQL agent | U11 | Read-only role, single SELECT, statement timeout, row limit, max 2 retries |

Agent inputs and outputs are Pydantic models from the start. If output is invalid, retry once, then fail clearly. Set a graph step limit.

## Documents
Topic: internal documents of a fictional e-commerce company. This fits the SQL agent (U11), where the Olist order data is added.

Generate 25 to 30 synthetic PDFs, labelled synthetic: policies, monthly reviews with number tables, incident notes, seller agreements, a glossary. Make them realistically hard:
- similar documents that are easy to confuse
- exact codes and names (policy IDs, product codes)
- tables, and facts split across two documents
- two versions of some policies
- facts that are deliberately missing

Keep the generator script and a fixed seed. Write the planted facts to `data/documents/facts.yaml` and use it only to check answers, never as system input.

The owner may add real public PDFs. Check their licence before committing them.

## Retrieval
- One small retriever interface: `search(query, k) -> passages with file, page, score`
- Base: about 400-token chunks, small overlap, never crossing a page. Check the embedding model's input limit so text is not cut off
- Use Qdrant from the start, so hybrid search in U1 needs no database change
- Pick small local models that run on a CPU (embedding, reranker, NLI). Check the model card for limits and licence

## LLM layer
One function for all calls. Provider and model come from config. Every call logs model, tokens, latency and retries from the start, because U6 needs it. Base has a timeout and simple retry; automatic fallback comes in U7. With one Gemini key, the fallback is a second Gemini model. State in the README that this does not cover a full provider outage.

## Olist data (U11 only)
The owner downloads it into `data/raw/`. If it is missing, finish the other steps first and then ask.

Kaggle `olistbr/brazilian-ecommerce`: about 100,000 anonymised orders, 2016 to 2018. Check the licence on Kaggle (reported as CC BY-NC-SA 4.0, non-commercial). It has **no refunds table**; if we need one, generate it, label it synthetic, and record the planted causes.
