"use client";

import { AnimatePresence, motion } from "motion/react";
import { useCallback, useMemo, useRef, useState } from "react";
import { Archive, type ArchiveHandle } from "@/components/archive/archive";
import type { Region } from "@/lib/archive/layout";
import { findsOf, useMarks } from "@/lib/archive/use-marks";
import { describe, graphState, planOf } from "@/lib/graph";
import { totalSeconds, withoutQueue } from "@/lib/timing";
import type { Example, Run, Turn } from "@/lib/types";
import { useRun } from "@/lib/use-run";
import { answerText, clock, day, passagesIn } from "@/lib/words";
import { AgentGraph } from "./agent-graph";
import { AnswerSheet } from "./answer-sheet";
import { Evidence } from "./evidence";
import { MessageBox } from "./message-box";
import { PlanList } from "./plan-list";
import { Strips } from "./strips";
import { Wires } from "./wires";

const region = (w: number, h: number): Region => ({ x: w * 0.5, y: h * 0.55, w: w * 0.85, h: h * 0.84 });

/** A code such as PGW-4031 must not break into two lines. */
const keepCodesWhole = (text: string) =>
  text.split(/(\b[A-Z]+-[\w-]+)/).map((part, i) => (i % 2 ? <span key={i} className="whitespace-nowrap">{part}</span> : part));

function howAnswered(run: Run): string {
  if (run.saved_at) return `Saved answer, first given at ${clock(run.saved_at)}.`;
  if (run.calls.some((c) => c.cached)) return "Answered with saved model answers, so the time is not real.";
  return `Answered in ${totalSeconds(withoutQueue(run)).toFixed(1)} seconds with ${run.calls.length} model calls.`;
}

export function AskDesk({ examples }: { examples: Example[] }) {
  const { desk, ask, play, cancel } = useRun();
  const [chosen, setChosen] = useState<number | null | "first">("first");
  const [moved, setMoved] = useState(0);
  const area = useRef<HTMLDivElement>(null);
  const scene = useRef(0);
  const archive = useRef<ArchiveHandle>(null);
  const places = useRef(new Map<string, DOMRect>());
  const onMoved = useCallback(() => setMoved((n) => n + 1), []);

  const active = desk.phase === "idle" ? null : desk;
  const run = active?.run;
  const events = active?.events;
  const outcome = run?.answer?.outcome ?? null;
  const graph = useMemo(() => graphState(events ?? [], outcome), [events, outcome]);
  const plan = useMemo(() => planOf(events ?? []), [events]);
  const passages = useMemo(() => passagesIn(events), [events]);
  const claims = run?.answer?.claims ?? [];
  const selected = claims.length === 0 ? null : chosen === "first" ? 0 : chosen;
  const near = useMarks(run);
  const marks = useMarks(run, selected);
  const live = useMemo(() => ({ found: passages.map((p) => p.chunk_id), used: run ? findsOf(run).used : [] }), [passages, run]);
  const example = active?.source === "recorded" ? examples.find((e) => e.run.question === active.question) : undefined;

  const start = (action: () => void) => {
    setChosen("first");
    scrollTo({ top: 0, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth" });
    action();
  };
  const before: Turn[] = active
    ? [
        ...active.history,
        ...(run ? ([{ role: "user", text: active.question }, { role: "assistant", text: answerText(run) }] satisfies Turn[]) : []),
      ]
    : [];

  const status = !active
    ? "Every step lights up when the system really does it."
    : active.phase === "problem"
      ? "Stopped"
      : run
        ? outcome === "answered"
          ? `${howAnswered(run)} Select a claim to see its proof.`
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
  const answered = outcome === "answered";

  return (
    <div className="mx-auto max-w-[1320px] px-4 pt-6 pb-20 sm:px-[3vw] min-[87.5rem]:px-0">
      <section aria-label="What the system is doing" className="night bg-night text-paper rounded-card p-4 sm:p-6">
        <AgentGraph state={graph} />
        {plan.steps.length > 1 && <PlanList key={active?.question} steps={plan.steps} current={plan.current} proven={plan.proven} done={!!run} />}
        <div className="mt-4 flex min-h-11 flex-wrap items-center gap-x-3 gap-y-2">
          <p role="status" className="min-w-0 flex-1 basis-72 text-lg">{status}</p>
          {example && (
            <>
              <span className="text-night-soft text-[15px]">Recorded run, {day(example.created)}</span>
              {active?.phase === "running" ? (
                <button type="button" className="btn" onClick={() => play(example, true)}>Skip to the answer</button>
              ) : (
                <button type="button" className="btn" onClick={() => start(() => play(example))}>Replay</button>
              )}
            </>
          )}
          {active && active.phase !== "running" && <button type="button" className="btn" onClick={cancel}>New question</button>}
        </div>
      </section>

      <div ref={area} className="relative mt-8 grid items-start gap-x-20 gap-y-8 lg:grid-cols-[5fr_6fr]">
        <div data-column className="relative min-w-0">
          {active && active.history.length > 0 && (
            <ol className="border-ink-soft/40 mb-5 border-l-2 pl-4 text-[15px]" aria-label="Earlier in this conversation">
              {active.history.map((turn, i) => (
                <li key={i} className={turn.role === "user" ? "font-semibold" : "text-ink-soft mb-1"}>{turn.text}</li>
              ))}
            </ol>
          )}
          <h1 className={active ? "mb-6 text-[clamp(1.7rem,2.9vw,2.6rem)]" : "mb-7 text-[clamp(2.4rem,4.6vw,4.2rem)]"}>
            {active ? keepCodesWhole(active.question) : "What do you need to know?"}
          </h1>
          {active?.phase === "running" && passages.length > 0 && <Strips passages={passages} archive={archive} places={places} />}
          {run && <AnswerSheet key={`${active?.source} ${run.question}`} run={run} selected={selected} onSelect={setChosen} />}
          {active?.problem && (
            <section role="alert" className="card p-6">
              <h2 className="text-bad text-2xl">
                {{ limit_reached: "Limit reached", too_many: "Slow down", unavailable: "Offline", failed: "No answer" }[active.problem.kind]}
              </h2>
              <p className="mt-2 text-lg">{active.problem.message}</p>
            </section>
          )}
          <div className={active ? "mt-5" : ""}>{box}</div>
          {(!active || active.problem) && <Examples examples={examples} onPick={(e) => start(() => play(e))} />}
        </div>

        <div className="relative min-h-[380px] sm:min-h-[560px]">
          <motion.div
            className="absolute inset-x-0 top-0 h-[380px] sm:h-[560px]"
            initial={false}
            animate={{ opacity: answered ? 0 : 1 }}
            transition={{ duration: 0.5, delay: answered ? 0.25 : 0 }}
          >
            <Archive scene={scene} region={region} live={live} handle={archive} className="h-full w-full" />
          </motion.div>
          <AnimatePresence>
            {run && (
              <motion.div key={`${active?.source} ${run.question}`} exit={{ opacity: 0 }} transition={{ duration: 0.2 }} className={`relative ${answered ? "" : "pt-[380px] sm:pt-[560px]"}`}>
                <Evidence passages={passages} claims={claims} queries={run.answer?.queries ?? []} marks={marks} near={near} selected={selected} archive={archive} places={places} onMoved={onMoved} />
              </motion.div>
            )}
          </AnimatePresence>
        </div>
        <Wires desk={area} claim={selected} moved={moved} ready={marks} />
      </div>
    </div>
  );
}

function Examples({ examples, onPick }: { examples: Example[]; onPick: (example: Example) => void }) {
  if (!examples.length) return null;
  return (
    <section aria-labelledby="examples" className="mt-8">
      <h2 id="examples" className="text-lg">Or watch a recorded run</h2>
      <ul className="border-ink/20 mt-2 border-t">
        {examples.map((example) => (
          <li key={example.id} className="border-ink/20 border-b">
            <button type="button" onClick={() => onPick(example)} className="group flex w-full items-center gap-4 py-3 text-left leading-snug">
              <span className="flex-1 transition-transform duration-300 ease-(--ease-glide) group-hover:translate-x-2">
                {example.history.length > 0 && <span className="text-ink-soft block text-[15px]">After: {example.history[0]?.text}</span>}
                <span className="font-medium">{example.run.question}</span>
              </span>
              <span aria-hidden="true" className="bg-paper group-hover:bg-mark grid size-9 shrink-0 place-items-center rounded-full transition-colors duration-200">
                <svg viewBox="0 0 12 14" width="11" height="13"><path d="M1 1l10 6-10 6z" fill="currentColor" /></svg>
              </span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
