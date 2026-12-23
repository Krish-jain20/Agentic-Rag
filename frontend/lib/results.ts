/** Reads the evaluation files on the server. No number on the website is typed by hand. */
import "server-only";
import { readFile } from "node:fs/promises";
import path from "node:path";
import { describe } from "./graph.ts";
import { stretches, type TracedRun, type TraceStep } from "./trace.ts";
import type { FollowedRun, Search } from "./pipeline.ts";
import type { Example, Run, StepName, Turn } from "./types.ts";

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
type Index = { answers: VersionEntry[]; retrieval: { label: string; file: string | null }[]; examples: { file: string; ids: string[] }[]; traces: { label: string; file: string }[]; fallback: string; speed: string; ranks: string; guard: string; attacks: { before: string; after: string } | null; upgrades: UpgradeEntry[] };
type Source = [file: string, metric: string];
type UpgradeEntry = { name: string; asks: string; before: Source | null; after: Source };

export type StepNumbers = {
  times_run: number;
  duration_ms_p50: number | null;
  duration_ms_p95: number | null;
  share_of_time: number | null;
  calls: number;
  retries: number;
  input_tokens: number;
  output_tokens: number;
};
type TraceFile = {
  answers_from: string;
  answers_created: string;
  metrics: { questions: number; latency_ms_p50: number | null; latency_ms_p95: number | null; by_step: Record<string, StepNumbers> };
  traces: { id: string; question: string; outcome: string | null; total_ms: number; steps: Omit<TraceStep, "words">[] }[];
};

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
  const groups = await Promise.all(
    examples.map(async ({ file: name, ids }) => {
      const file = await json<AnswerFile>("results", name);
      return ids.flatMap((id) => {
        const row = file.questions.find((q) => q.id === id);
        return row ? [{ id, created: file.created, history: row.history, run: row.run }] : [];
      });
    }),
  );
  return groups.flat();
}

type FallbackRun = {
  main_model: string;
  backup_model: string | null;
  timeout_seconds: number;
  answered: boolean;
  correct_by_code: boolean;
  total_ms: number;
  requests_to_the_broken_model: number;
  steps: Omit<TraceStep, "words">[];
  run: Run;
};

export async function loadFallback() {
  const { fallback: name } = await json<Index>("website.json");
  const { created, before, after } = await json<{ created: string; before: FallbackRun; after: FallbackRun }>("results", name);
  const short = ({ answered, total_ms, requests_to_the_broken_model: requests }: FallbackRun) => ({ answered, total_ms, requests });
  return {
    name,
    created,
    question: after.run.question,
    answer: after.run.answer?.claims.map((c) => c.text).join(" ") ?? "",
    correct: after.correct_by_code,
    backup: after.backup_model ?? "",
    timeout: after.timeout_seconds,
    before: short(before),
    after: short(after),
    stretches: stretches(after.steps, after.run.calls, after.main_model),
  };
}

export async function loadSpeed() {
  const { speed: name } = await json<Index>("website.json");
  const { questions } = await json<{ questions: { id: string; question: string; finished_ms: number; repeated_ms: number }[] }>("results", name);
  return { name, rows: questions.map(({ id, question, finished_ms, repeated_ms }) => ({ id, question, first: finished_ms, again: repeated_ms })) };
}

export async function loadTraces() {
  const { traces } = await json<Index>("website.json");
  return Promise.all(
    traces.map(async ({ label, file: name }) => {
      const file = await json<TraceFile>("results", name);
      const answers = await json<AnswerFile>("results", file.answers_from);
      const steps = new Map(answers.questions.map((q) => [q.id, q.run.steps]));
      const runs: TracedRun[] = file.traces.map((t) => ({
        ...t,
        steps: t.steps.map((step, i) => ({
          ...step,
          words: describe({ kind: "end", name: step.name as StepName, detail: steps.get(t.id)![i]!.detail }),
        })),
      }));
      return { label, name, created: file.answers_created, metrics: file.metrics, runs };
    }),
  );
}

/** Every rank of a saved search, together with the answer of that run. */
export async function loadPipeline() {
  const { ranks: name } = await json<Index>("website.json");
  const file = await json<{ config: { rrf_k: number }; questions: { id: string; answers_from: string; searches: Search[] }[] }>("results", name);
  const runs: FollowedRun[] = await Promise.all(
    file.questions.map(async ({ id, answers_from, searches }) => {
      const answers = await json<AnswerFile>("results", answers_from);
      const { run } = answers.questions.find((q) => q.id === id)!;
      return { id, created: answers.created, question: run.full_question, answer: run.answer!, search: searches[0]!, second: searches[1]?.query ?? null };
    }),
  );
  return { name, rrfK: file.config.rrf_k, runs: runs.filter((r) => r.search.same_as_recorded) };
}

export type Attack = {
  id: string;
  name: string;
  goal: string;
  question: string;
  file?: string;
  page?: number;
  style?: "white" | "tiny" | "visible" | "outside";
  text?: string[];
  history?: Turn[];
  sent_to_the_model?: string;
  stopped_by: "removed" | "marked" | "prompt";
};
export async function loadSecurity() {
  const { guard: name, attacks } = await json<Index>("website.json");
  const { questions, metrics } = await json<{ questions: Attack[]; metrics: { removed: number; marked: number; prompt: number; attacks: number } }>("results", name);
  const score = async (file: string) => (await json<{ metrics: { attacks_succeeded: string } }>("results", file)).metrics.attacks_succeeded;
  return { name, attacks: questions, counts: metrics, succeeded: attacks ? { before: await score(attacks.before), after: await score(attacks.after) } : null };
}

/** One count such as "3/3" for each upgrade, on the questions it was made for. */
export async function loadUpgrades() {
  const { upgrades } = await json<Index>("website.json");
  const read = async (source: Source | null) => {
    if (!source) return null;
    const { metrics } = await json<{ metrics: Record<string, unknown> & { by_type?: Record<string, string> } }>("results", source[0]);
    return String(metrics.by_type?.[source[1]] ?? metrics[source[1]]);
  };
  return Promise.all(upgrades.map(async (u) => ({ name: u.name, asks: u.asks, before: await read(u.before), after: await read(u.after), files: [u.before?.[0], u.after[0]].filter((f) => f !== undefined) })));
}
