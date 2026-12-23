import type { Passage, Run, StepEvent } from "./types.ts";

export const day = (iso: string) =>
  new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

/** What a run's steps found so far. */
export function passagesIn(events: StepEvent[] | undefined): Passage[] {
  const found = events?.findLast((e) => e.name === "search" && e.kind === "end");
  return (found?.detail.passages as Passage[] | undefined) ?? [];
}
export const answerText = (run: Run) => run.answer?.claims.map((c) => c.text).join(" ") || run.answer?.reason || "";
