"use client";

import { useCallback, useMemo, useRef, useState } from "react";
import { describe, graphState } from "@/lib/graph";
import { totalSeconds, withoutQueue } from "@/lib/timing";
import type { Example, Passage, Run, Turn } from "@/lib/types";
import { useRun } from "@/lib/use-run";
import { AgentGraph } from "./agent-graph";
import { AnswerSheet } from "./answer-sheet";
import { Evidence } from "./evidence";
import { MessageBox } from "./message-box";
import { Wires } from "./wires";

const answerText = (run: Run) => run.answer?.claims.map((c) => c.text).join(" ") || run.answer?.reason || "";
const day = (iso: string) =>
  new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

/** A code such as PGW-4031 must not break into two lines. */
const keepCodesWhole = (text: string) =>
  text.split(/(\b[A-Z]+-[\w-]+)/).map((part, i) => (i % 2 ? <span key={i} className="whitespace-nowrap">{part}</span> : part));

export function AskDesk({ examples }: { examples: Example[] }) {
  const { desk, ask, play, cancel } = useRun();
  const [chosen, setChosen] = useState<number | null | "first">("first");
  const [moved, setMoved] = useState(0);
  const area = useRef<HTMLDivElement>(null);
  const onMoved = useCallback(() => setMoved((n) => n + 1), []);

  const active = desk.phase === "idle" ? null : desk;
  const run = active?.run;
  const events = active?.events;
  const outcome = run?.answer?.outcome ?? null;
  const graph = useMemo(() => graphState(events ?? [], outcome), [events, outcome]);
  const passages = useMemo(() => {
    const found = events?.findLast((e) => e.name === "search" && e.kind === "end");
    return (found?.detail.passages as Passage[] | undefined) ?? [];
  }, [events]);
  const claims = run?.answer?.claims ?? [];
  const selected = claims.length === 0 ? null : chosen === "first" ? 0 : chosen;
  const example = active?.source === "recorded" ? examples.find((e) => e.run.question === active.question) : undefined;

  const start = (action: () => void) => {
    setChosen("first");
    action();
  };
  const before: Turn[] = active
    ? [
        ...active.history,
        ...(run ? ([{ role: "user", text: active.question }, { role: "assistant", text: answerText(run) }] satisfies Turn[]) : []),
      ]
    : [];

  const status = !active
    ? "Every step below lights up when the system really does it."
    : active.phase === "problem"
      ? "Stopped"
      : run
        ? outcome === "answered"
          ? `Answered in ${totalSeconds(withoutQueue(run)).toFixed(1)} seconds with ${run.calls.length} model calls. Select a claim to see its proof.`
          : "Stopped, because no document proves an answer."
        : describe(events?.at(-1));

  const box = (
    <MessageBox
      busy={active?.phase === "running"}
      followUp={before.length > 0}
      onAsk={(question) => start(() => void ask(question, before))}
      onStop={cancel}
    />
  );

  return (
    <>
      <AgentGraph state={graph} />
      <div className="mt-3 mb-6 flex min-h-11 flex-wrap items-center gap-x-4 gap-y-2">
        <p role="status" className="min-w-0 flex-1 basis-72 text-lg">
          {status}
        </p>
        {example && (
          <>
            <span className="label">Recorded run, {day(example.created)}</span>
            {active?.phase === "running" ? (
              <button type="button" className="btn" onClick={() => play(example, true)}>
                Skip to the answer
              </button>
            ) : (
              <button type="button" className="btn" onClick={() => start(() => play(example))}>
                Replay
              </button>
            )}
          </>
        )}
        {active && active.phase !== "running" && (
          <button type="button" className="btn" onClick={cancel}>
            New question
          </button>
        )}
      </div>

      {!active ? (
        <div className="grid items-start gap-x-16 gap-y-10 lg:grid-cols-[5fr_4fr]">
          <div>
            <h1 className="mb-6 text-4xl sm:text-6xl">Ask the documents. See the proof.</h1>
            {box}
          </div>
          <Examples examples={examples} onPick={(e) => start(() => play(e))} />
        </div>
      ) : (
        <div ref={area} className="relative grid items-start gap-x-24 gap-y-10 lg:grid-cols-[5fr_4fr]">
          <div>
            {active.history.length > 0 && (
              <ol className="border-mat-soft mb-4 border-l-2 pl-4 text-[15px]" aria-label="Earlier in this conversation">
                {active.history.map((turn, i) => (
                  <li key={i} className={turn.role === "user" ? "font-semibold" : "text-mat-soft mb-1"}>
                    {turn.text}
                  </li>
                ))}
              </ol>
            )}
            <h1 className="mb-6 text-[26px] sm:text-4xl">{keepCodesWhole(active.question)}</h1>
            {run && <AnswerSheet run={run} selected={selected} onSelect={setChosen} />}
            {active.problem && (
              <section role="alert" className="sheet border-bad border-l-8 p-5">
                <h2 className="text-bad text-xl">
                  {{ limit_reached: "Limit reached", too_many: "Slow down", unavailable: "Offline", failed: "No answer" }[active.problem.kind]}
                </h2>
                <p className="mt-2 text-lg">{active.problem.message}</p>
              </section>
            )}
            <div className="mt-6">{box}</div>
          </div>
          {active.problem ? (
            <Examples examples={examples} onPick={(e) => start(() => play(e))} />
          ) : (
            <div className="min-h-64">
              <Evidence passages={passages} claims={claims} calculation={run?.answer?.calculation ?? null} selected={selected} settled={!!run} onMoved={onMoved} />
            </div>
          )}
          <Wires desk={area} claim={selected} moved={moved} />
        </div>
      )}
    </>
  );
}

function Examples({ examples, onPick }: { examples: Example[]; onPick: (example: Example) => void }) {
  if (!examples.length) return <p>No recorded runs yet.</p>;
  return (
    <section aria-labelledby="examples">
      <h2 id="examples" className="mb-3 text-xl">
        Or watch a recorded run
      </h2>
      <ul className="grid gap-2">
        {examples.map((example) => (
          <li key={example.id}>
            <button
              type="button"
              onClick={() => onPick(example)}
              className="sheet hover:bg-mark w-full px-4 py-3 text-left leading-snug transition-[background-color,translate] duration-140 hover:translate-x-1.5"
            >
              {example.history.length > 0 && <span className="text-ink-soft block text-[15px]">After: {example.history[0]?.text}</span>}
              <span className="font-semibold">{example.run.question}</span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
