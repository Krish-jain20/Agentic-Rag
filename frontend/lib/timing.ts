import type { Run, Step } from "./types.ts";

/** Takes out the time a question waited in our own free-tier queue. The rest is the real speed. */
export function withoutQueue(run: Run): Step[] {
  let next = 0;
  let removed = 0;
  return run.steps.map((step) => {
    let waited = 0;
    while (run.calls[next]?.step === step.name) waited += run.calls[next++]?.waited_ms ?? 0;
    const shorter = { ...step, started_ms: step.started_ms - removed, duration_ms: Math.max(0, step.duration_ms - waited) };
    removed += waited;
    return shorter;
  });
}

export const totalSeconds = (steps: Step[]) => Math.max(0, ...steps.map((s) => s.started_ms + s.duration_ms)) / 1000;
