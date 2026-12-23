"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { withoutQueue } from "./timing.ts";
import type { Example, Problem, Run, StepEvent, Turn } from "./types.ts";

export type Desk =
  | { phase: "idle" }
  | {
      phase: "running" | "done" | "problem";
      source: "live" | "recorded";
      question: string;
      history: Turn[];
      created?: string;
      events: StepEvent[];
      run?: Run;
      problem?: Problem;
    };

const OFFLINE: Problem = { kind: "unavailable", message: "The live system is not running. The recorded examples still work." };

/** Reads server-sent events from a normal response body. */
async function* readEvents(body: ReadableStream<Uint8Array>) {
  const reader = body.getReader();
  const decoder = new TextDecoder();
  let text = "";
  for (;;) {
    const { done, value } = await reader.read();
    if (done) return;
    text += decoder.decode(value, { stream: true });
    const blocks = text.split("\n\n");
    text = blocks.pop() ?? "";
    for (const block of blocks) {
      const [first = "", second = ""] = block.split("\n");
      yield { name: first.slice(7), data: JSON.parse(second.slice(6)) as unknown };
    }
  }
}

export function useRun() {
  const [desk, setDesk] = useState<Desk>({ phase: "idle" });
  const stop = useRef<AbortController | null>(null);

  const begin = useCallback((start: Omit<Exclude<Desk, { phase: "idle" }>, "phase" | "events">) => {
    stop.current?.abort();
    const controller = new AbortController();
    stop.current = controller;
    setDesk({ ...start, phase: "running", events: [] });
    const update = (change: (d: Exclude<Desk, { phase: "idle" }>) => Desk) => {
      if (!controller.signal.aborted) setDesk((d) => (d.phase === "idle" ? d : change(d)));
    };
    return { signal: controller.signal, update };
  }, []);

  const ask = useCallback(
    async (question: string, history: Turn[]) => {
      const { signal, update } = begin({ source: "live", question, history });
      const fail = (problem: Problem) => update((d) => ({ ...d, phase: "problem", problem }));
      try {
        const reply = await fetch("/api/ask", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question, history: history.slice(-6) }),
          signal,
        });
        if (reply.status === 429) {
          const { detail } = (await reply.json()) as { detail: string };
          return fail({ kind: "too_many", message: detail });
        }
        if (!reply.ok || !reply.body) return fail(OFFLINE);
        let finished = false;
        for await (const { name, data } of readEvents(reply.body)) {
          if (name === "step") update((d) => ({ ...d, events: [...d.events, data as StepEvent] }));
          if (name === "run") update((d) => ({ ...d, phase: "done", run: data as Run }));
          if (name === "problem") fail(data as Problem);
          finished = name !== "step";
        }
        if (!finished) fail(OFFLINE);
      } catch {
        fail(OFFLINE);
      }
    },
    [begin],
  );

  /** Plays a saved run with the times it really took. `instant` shows the end at once. */
  const play = useCallback(
    (example: Example, instant = false) => {
      const { run, history, created } = example;
      const { signal, update } = begin({ source: "recorded", question: run.question, history, created });
      const events = withoutQueue(run).flatMap((s) => [
        { at: s.started_ms, event: { kind: "start", name: s.name, detail: {} } as StepEvent },
        { at: s.started_ms + s.duration_ms, event: { kind: "end", name: s.name, detail: s.detail } as StepEvent },
      ]);
      const finish = () => update((d) => ({ ...d, phase: "done", events: events.map((e) => e.event), run }));
      if (instant) return finish();
      const zero = events[0]?.at ?? 0;
      const timers = events.map(({ at, event }) =>
        window.setTimeout(() => update((d) => ({ ...d, events: [...d.events, event] })), at - zero),
      );
      timers.push(window.setTimeout(finish, (events.at(-1)?.at ?? 0) - zero + 60));
      signal.addEventListener("abort", () => timers.forEach(clearTimeout));
    },
    [begin],
  );

  const cancel = useCallback(() => {
    stop.current?.abort();
    setDesk({ phase: "idle" });
  }, []);

  useEffect(() => () => stop.current?.abort(), []);
  return { desk, ask, play, cancel };
}
