import assert from "node:assert/strict";
import { test } from "node:test";
import { at, shares, stretches, type TracedRun } from "./trace.ts";

const step = (started_ms: number, duration_ms: number, calls: number, model_ms = 0, retry_ms = 0) => ({
  name: "search", started_ms, duration_ms, model_ms, retry_ms, calls, input_tokens: calls * 100, output_tokens: calls * 10, retries: 0, words: "",
});
const run: TracedRun = { id: "a", question: "q", outcome: "answered", total_ms: 1000, steps: [step(0, 600, 1, 500, 100), step(600, 400, 0)] };

test("calls and tokens count only when their step has ended", () => {
  assert.deepEqual(at(run, 599), { current: 0, calls: 0, tokens: 0 });
  assert.deepEqual(at(run, 600), { current: 1, calls: 1, tokens: 110 });
  assert.deepEqual(at(run, 1000), { current: -1, calls: 1, tokens: 110 });
});

test("the three shares are the whole time", () => {
  const { model, retry, own } = shares([run]);
  assert.deepEqual([model, retry, Math.round(own * 10) / 10], [0.5, 0.1, 0.4]);
});

test("a failed call goes from the main model to the backup, and later calls start there", () => {
  const one = (name: string, started_ms: number, duration_ms: number) => ({ ...step(started_ms, duration_ms, 1), name });
  const call = (name: string, ...tries: [string, string, number][]) => ({
    step: name, model: "", cached: false, latency_ms: 0, tries: tries.map(([model, problem, latency_ms]) => ({ model, problem, latency_ms })),
  });
  const got = stretches(
    [one("plan", 0, 1100), one("search", 1100, 50), one("write_answer", 1150, 70)],
    [call("plan", ["m", "Timeout", 1000], ["b", "", 100]), call("write_answer", ["b", "", 70])],
    "m",
  );
  assert.deepEqual(got.map((s) => [s.lane, s.from, s.to, s.problem]), [
    ["main", 0, 1000, "Timeout"], ["backup", 1000, 1100, ""], ["own", 1100, 1150, ""], ["backup", 1150, 1220, ""],
  ]);
});
