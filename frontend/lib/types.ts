// These mirror backend/app/agents/models.py

export type Passage = { chunk_id: string; file: string; page: number; text: string; score: number };
export type Citation = { chunk_id: string; file: string; page: number };
export type Claim = { text: string; citations: Citation[] };
export type Calculation = {
  code: string;
  output: string;
  attempts: number;
  inputs: { name: string; value: number; file: string; page: number }[];
};
export type Answer = {
  outcome: "answered" | "not_enough_evidence";
  claims: Claim[];
  reason: string;
  calculation: Calculation | null;
};
export type StepName = "rewrite" | "route" | "search" | "write_code" | "run_code" | "write_answer";
export type Step = { name: StepName; started_ms: number; duration_ms: number; detail: Record<string, unknown> };
export type Turn = { role: "user" | "assistant"; text: string };
export type Run = {
  question: string;
  full_question: string;
  route: string;
  steps: Step[];
  calls: { step: string; model: string; cached: boolean; latency_ms: number; waited_ms?: number }[];
  passages: Passage[];
  answer: Answer | null;
};
export type StepEvent = { kind: "start" | "end"; name: StepName; detail: Record<string, unknown> };
export type Problem = { kind: "limit_reached" | "unavailable" | "failed" | "too_many"; message: string };
export type Example = { id: string; created: string; history: Turn[]; run: Run };
