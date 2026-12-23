// These mirror backend/app/agents/models.py

export type Passage = { chunk_id: string; file: string; page: number; text: string; score: number };
export type Citation = { chunk_id: string; file: string; page: number };
/** `supported` is missing in runs from before the claim check (U4) */
export type Claim = { text: string; citations: Citation[]; supported?: boolean | null; warning?: string };
export type Calculation = {
  code: string;
  output: string;
  attempts: number;
  inputs: { name: string; value: number; file: string; page: number }[];
};
/** A query on the order database and what it returned */
export type QueryRun = { sql: string; columns: string[]; rows: (string | number | boolean | null)[][]; cut: boolean; attempts: number };
export type Answer = {
  outcome: "answered" | "not_enough_evidence";
  claims: Claim[];
  reason: string;
  calculation: Calculation | null;
  /** Missing in runs from before the SQL agent (U11) */
  queries?: QueryRun[];
};
/** `route` stands only in runs from before the planner (U5) */
export type StepName = "rewrite" | "route" | "plan" | "better_query" | "search" | "write_code" | "run_code" | "write_query" | "run_query" | "write_answer" | "check_claims";
export type PlanStep = { agent: "retrieval" | "code" | "sql"; question: string };
export type Step = { name: StepName; started_ms: number; duration_ms: number; detail: Record<string, unknown> };
export type Turn = { role: "user" | "assistant"; text: string };
/** One request to one model. No problem means that it answered. */
export type Try = { model: string; problem: string; latency_ms: number };
export type Run = {
  question: string;
  full_question: string;
  route: string;
  steps: Step[];
  calls: { step: string; model: string; cached: boolean; latency_ms: number; waited_ms?: number; tries?: Try[] }[];
  passages: Passage[];
  answer: Answer | null;
  /** Set when the same question was answered before */
  saved_at?: string;
};
export type StepEvent = { kind: "start" | "end"; name: StepName; detail: Record<string, unknown> };
export type Problem = { kind: "limit_reached" | "unavailable" | "failed" | "too_many"; message: string };
export type Example = { id: string; created: string; history: Turn[]; run: Run };
