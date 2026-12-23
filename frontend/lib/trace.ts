import type { Run, StepName } from "./types.ts";

/** Mirrors backend/app/agents/trace.py. `words` is one sentence made from the saved details. */
export type TraceStep = {
  name: string;
  started_ms: number;
  duration_ms: number;
  model_ms: number;
  retry_ms: number;
  calls: number;
  input_tokens: number;
  output_tokens: number;
  retries: number;
  words: string;
};
export type TracedRun = { id: string; question: string; outcome: string | null; total_ms: number; steps: TraceStep[] };

export const STEP_NAMES: Record<StepName, string> = {
  rewrite: "Rewrite",
  route: "Router",
  plan: "Planner",
  search: "Search",
  better_query: "Better search",
  write_code: "Write code",
  run_code: "Sandbox",
  write_query: "Write query",
  run_query: "Order database",
  write_answer: "Answer",
  check_claims: "Check",
};

/** What had happened at one moment of the run. Calls and tokens count when their step has ended. */
export function at(run: TracedRun, now: number) {
  const ended = run.steps.filter((s) => now >= run.total_ms || s.started_ms + s.duration_ms <= now);
  const sum = (key: "calls" | "input_tokens" | "output_tokens") => ended.reduce((n, s) => n + s[key], 0);
  return {
    current: now >= run.total_ms ? -1 : run.steps.findLastIndex((s) => s.started_ms <= now && s.started_ms + s.duration_ms > now),
    calls: sum("calls"),
    tokens: sum("input_tokens") + sum("output_tokens"),
  };
}

/** Shares of the whole time of these runs: the model, failed tries with their pauses, and our own code. */
export function shares(runs: TracedRun[]) {
  const steps = runs.flatMap((r) => r.steps);
  const total = runs.reduce((n, r) => n + r.total_ms, 0);
  const model = steps.reduce((n, s) => n + s.model_ms, 0) / total;
  const retry = steps.reduce((n, s) => n + s.retry_ms, 0) / total;
  return { model, retry, own: 1 - model - retry };
}

export type Lane = "own" | "main" | "backup";
export type Stretch = { lane: Lane; from: number; to: number; step: string; problem: string };

/** Who had the question at which time: our own code, the main model or the backup. */
export function stretches(steps: Omit<TraceStep, "words">[], calls: Run["calls"], main: string): Stretch[] {
  const left = [...calls];
  return steps.flatMap(({ name, started_ms, duration_ms }) => {
    let time = started_ms;
    const found: Stretch[] = [];
    while (left[0]?.step === name) {
      for (const { model, problem, latency_ms } of left.shift()!.tries ?? []) {
        found.push({ lane: model === main ? "main" : "backup", from: time, to: time + latency_ms, step: name, problem });
        time += latency_ms;
      }
    }
    return found.length ? found : [{ lane: "own" as const, from: started_ms, to: started_ms + duration_ms, step: name, problem: "" }];
  });
}
