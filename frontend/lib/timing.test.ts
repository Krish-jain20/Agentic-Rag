import assert from "node:assert/strict";
import { test } from "node:test";
import { totalSeconds, withoutQueue } from "./timing.ts";
import type { Run } from "./types.ts";

const step = (name: string, started_ms: number, duration_ms: number) => ({ name, started_ms, duration_ms, detail: {} });
const call = (name: string, waited_ms: number) => ({ step: name, model: "m", cached: false, latency_ms: 500, waited_ms });

test("queue time is taken out and later steps move forward", () => {
  const run = {
    steps: [step("route", 0, 1500), step("search", 1500, 100), step("write_answer", 1600, 20700)],
    calls: [call("route", 1000), call("write_answer", 20000)],
  } as unknown as Run;
  const steps = withoutQueue(run);
  assert.deepEqual(steps.map((s) => [s.started_ms, s.duration_ms]), [[0, 500], [500, 100], [600, 700]]);
  assert.equal(totalSeconds(steps), 1.3);
});
