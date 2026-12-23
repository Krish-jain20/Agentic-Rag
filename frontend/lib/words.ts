import type { Passage, Run, StepEvent } from "./types.ts";

export const day = (iso: string) =>
  new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

/** In the visitor's own time zone. */
export const clock = (iso: string) => new Date(iso).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });

/** What all searches of a run found so far. A passage that is found twice counts once. */
export function passagesIn(events: StepEvent[] | undefined): Passage[] {
  const found = new Map<string, Passage>();
  for (const { name, kind, detail } of events ?? []) {
    if (name !== "search" || kind !== "end") continue;
    for (const p of detail.passages as Passage[]) if (!found.has(p.chunk_id)) found.set(p.chunk_id, p);
  }
  return [...found.values()];
}
export const answerText = (run: Run) => run.answer?.claims.map((c) => c.text).join(" ") || run.answer?.reason || "";
