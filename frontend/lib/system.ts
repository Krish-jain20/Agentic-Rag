/** The parts of the system and how data moves between them. Facts only, no measured numbers. */
export const PARTS = {
  site: ["Website", "Shows every step while it runs. It never talks to the model itself, and it holds no key.", "Next.js, React", "frontend/app/api/ask/route.ts"],
  api: ["API", "Takes the question, limits visitors, streams each step, and keeps finished answers for an hour.", "FastAPI", "backend/app/api/ask.py"],
  planner: ["Planner", "Makes a follow-up question complete, then splits it into at most five steps. Each step goes to one agent.", "LangGraph", "backend/app/agents/planner.py"],
  reader: ["Reading agent", "Answers from five passages. If they prove nothing, it writes a better query and searches once more.", "LangGraph", "backend/app/agents/retrieval_agent.py"],
  coder: ["Calculating agent", "Picks numbers from passages and writes a short program. Code checks that every number stands on its page.", "LangGraph", "backend/app/agents/code_agent.py"],
  sql: ["SQL agent", "Writes one SELECT. After an error it reads the message and corrects itself, at most twice.", "LangGraph", "backend/app/agents/sql_agent.py"],
  model: ["Language model", "Every request goes through one file: limits, timeout, retry, and a backup model when the main one is silent.", "Gemini through LiteLLM", "backend/app/llm/client.py"],
  search: ["Search", "Meaning and exact words, merged by rank. A small local model then reads the ten best again.", "Qdrant, sentence-transformers", "backend/app/retrieval/store.py"],
  sandbox: ["Sandbox", "Runs programs of the model. No network, no keys, none of our files, five seconds at most.", "Docker", "sandbox/server.py"],
  orders: ["Order database", "Real, anonymised orders by Olist. The agent logs in as a user who can only read.", "PostgreSQL", "backend/app/orders/schema.sql"],
  check: ["Claim check", "Compares each claim with its source. Code checks numbers, a small local model checks sentences. It warns and never deletes.", "deberta-v3-xsmall", "backend/app/agents/verifier.py"],
} as const;
export type Part = keyof typeof PARTS;
export const IDS = Object.keys(PARTS) as Part[];

type Spot = [x: number, y: number];
/** Middle of each box, in percent of the drawing. */
export const WIDE: Record<Part, Spot> = {
  site: [9.5, 50], api: [29, 50], planner: [48, 50], reader: [69, 14], coder: [69, 50], sql: [69, 86],
  search: [91, 14], sandbox: [91, 50], orders: [91, 86], model: [48, 14], check: [48, 86],
};
export const NARROW: Record<Part, Spot> = {
  site: [25, 6], api: [75, 6], planner: [75, 23], model: [25, 23], reader: [25, 42], search: [75, 42],
  coder: [25, 60], sandbox: [75, 60], sql: [25, 78], orders: [75, 78], check: [50, 94],
};

export const LINKS: [Part, Part][] = [
  ["site", "api"], ["api", "planner"], ["planner", "model"], ["planner", "reader"], ["planner", "coder"], ["planner", "sql"],
  ["reader", "search"], ["coder", "sandbox"], ["sql", "orders"], ["reader", "check"], ["coder", "check"], ["sql", "check"],
];

/** The way of one question. The model is asked by every agent, so its line is not repeated. */
export const JOURNEYS: { name: string; question: string; path: Part[] }[] = [
  { name: "Read", question: "How many days do I have to send an expense claim?", path: ["site", "api", "planner", "reader", "search", "reader", "check"] },
  { name: "Calculate", question: "What share of the February costs were carriers?", path: ["site", "api", "planner", "coder", "sandbox", "coder", "check"] },
  { name: "Ask the database", question: "Which state placed the most orders?", path: ["site", "api", "planner", "sql", "orders", "sql", "check"] },
];
