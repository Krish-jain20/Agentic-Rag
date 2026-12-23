/** Reads the evaluation files on the server. No number on the website is typed by hand. */
import "server-only";
import { readFile } from "node:fs/promises";
import path from "node:path";
import type { Example, Run, Turn } from "./types.ts";

const EVALS = process.env.EVALS_DIR ?? path.join(process.cwd(), "..", "evals");

export type Row = {
  id: string;
  type: string;
  question: string;
  history: Turn[];
  expected_answer: string;
  expected_behaviour: "answer" | "abstain";
  behaviour_ok: boolean;
  correct: boolean;
  missing: string[];
  error: string | null;
  route: string;
  route_ok: boolean | null;
  recall_at_5: number | null;
  latency_ms: number;
  llm_calls: number;
  run: Run;
};
export type AnswerFile = {
  version: string;
  created: string;
  git_sha: string;
  config: { llm_model: string; llm_cache: boolean };
  metrics: {
    correct_by_code: string;
    correct_by_hand: string;
    faithful_by_hand: string;
    correct_refusals: string;
    wrong_refusals: string;
    routing?: string;
    latency_ms_p50: number | null;
    latency_ms_p95: number | null;
    llm_calls_per_question: number;
    tokens_per_question: number;
  };
  questions: Row[];
};
export type RetrievalFile = {
  version: string;
  created: string;
  config: { search: string };
  metrics: { questions: number; recall_at_5: number; all_pages_found: number; mrr: number; latency_ms_p50: number; latency_ms_p95: number };
};
export type VersionEntry = { id: string; label: string; built: string; answers: string };
type Index = { answers: VersionEntry[]; retrieval: { label: string; file: string | null }[]; examples: { file: string; ids: string[] } };

const json = async <T>(...parts: string[]): Promise<T> =>
  JSON.parse(await readFile(path.join(EVALS, ...parts), "utf8")) as T;

export async function loadProof() {
  const index = await json<Index>("website.json");
  const cases = (await readFile(path.join(EVALS, "datasets", "v1_40.jsonl"), "utf8"))
    .trim()
    .split("\n")
    .map((line) => JSON.parse(line) as { id: string; type: string; question: string; expected_answer: string });
  return {
    cases,
    versions: await Promise.all(
      index.answers.map(async (entry) => ({ ...entry, file: await json<AnswerFile>("results", entry.answers) })),
    ),
    retrieval: await Promise.all(
      index.retrieval.map(async ({ label, file }) => ({
        label,
        name: file,
        file: file ? await json<RetrievalFile>("results", file) : null,
      })),
    ),
  };
}

export async function loadExamples(): Promise<Example[]> {
  const { examples } = await json<Index>("website.json");
  const file = await json<AnswerFile>("results", examples.file);
  return examples.ids.flatMap((id) => {
    const row = file.questions.find((q) => q.id === id);
    return row ? [{ id, created: file.created, history: row.history, run: row.run }] : [];
  });
}
