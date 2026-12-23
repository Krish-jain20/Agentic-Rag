"use client";

import { motion, type MotionValue, useTransform } from "motion/react";
import { at, STEP_NAMES, type TracedRun, type TraceStep } from "@/lib/trace";
import type { StepName } from "@/lib/types";
import { day } from "@/lib/words";
import { useClock } from "./use-clock";

const time = (ms: number) => (ms < 1000 ? `${Math.round(ms)} ms` : `${(ms / 1000).toFixed(1)} s`);

/** Plays one saved run on its real clock. The marker pulls every bar while its step was running. */
export function TracePlayer({ run, created }: { run: TracedRun; created: string }) {
  const { box, now, moment, controls } = useClock(run.total_ms);
  const { current, calls, tokens } = at(run, moment);
  const share = useTransform(now, (ms) => `${(ms / run.total_ms) * 100}%`);

  return (
    <section ref={box} aria-label="Trace of one run" className="night bg-night text-paper rounded-card p-4 sm:p-7">
      <div className="flex flex-wrap items-start justify-between gap-x-8 gap-y-4">
        <div className="max-w-[40rem] flex-1 basis-80">
          <h2 className="text-2xl sm:text-3xl">{run.question}</h2>
          <p className="text-night-soft mt-2 text-[15px]">Recorded run, {day(created)}</p>
        </div>
        <dl className="flex gap-x-6 whitespace-nowrap tabular-nums sm:gap-x-8 [&_dd]:text-3xl [&_dd]:font-medium [&_dt]:text-night-soft [&_dt]:text-[15px]">
          <div className="min-w-22"><dt>Time</dt><dd>{(moment / 1000).toFixed(1)} s</dd></div>
          <div className="min-w-16"><dt>Model calls</dt><dd>{calls}</dd></div>
          <div className="min-w-20"><dt>Tokens</dt><dd>{tokens.toLocaleString("en-US")}</dd></div>
        </dl>
      </div>

      <div className="relative mt-7">
        <ol className="grid gap-1.5">
          {run.steps.map((step, i) => (
            <Row key={i} step={step} total={run.total_ms} now={now} state={i === current ? "active" : moment >= Math.min(run.total_ms, step.started_ms + step.duration_ms) ? "done" : "waiting"} />
          ))}
        </ol>
        <div aria-hidden="true" className="pointer-events-none absolute inset-y-0 left-0 w-full overflow-x-clip [overflow-clip-margin:2px] sm:left-[17rem] sm:w-[calc(100%-22rem)]">
          <motion.div className="h-full" style={{ x: share }}>
            <span className="bg-mark block h-full w-0.5" />
          </motion.div>
        </div>
      </div>

      <div className="mt-4 sm:pl-[17rem]">{controls}</div>
      <ul className="text-night-soft mt-3 flex flex-wrap gap-x-6 gap-y-1 text-[15px] sm:pl-[17rem]">
        <Key look="bg-mark" name="Running now" />
        <Key look="bg-paper" name="The model" />
        <Key look="bg-ink-soft" name="Our own code" />
        {run.steps.some((s) => s.retry_ms > 0) && <Key look="bg-bad" name="A failed call and the pause after it" />}
      </ul>
    </section>
  );
}

export const Key = ({ look, name }: { look: string; name: string }) => (
  <li className="flex items-center gap-2"><span aria-hidden="true" className={`${look} block h-3 w-5 rounded-[3px]`} />{name}</li>
);

function Row({ step, total, now, state }: { step: TraceStep; total: number; now: MotionValue<number>; state: "waiting" | "active" | "done" }) {
  const grown = useTransform(now, [step.started_ms, step.started_ms + Math.max(1, step.duration_ms)], [0, 1]);
  const failed = step.duration_ms ? step.retry_ms / step.duration_ms : 0;
  return (
    <li className={`grid items-center gap-x-4 transition-opacity duration-200 sm:grid-cols-[16rem_1fr_4rem] ${state === "waiting" ? "opacity-45" : ""}`}>
      <p className="flex items-baseline justify-between gap-3 leading-tight sm:block">
        <span className="font-semibold">{STEP_NAMES[step.name as StepName]}</span>
        <span className="text-night-soft line-clamp-1 text-[15px]" title={step.words}>{step.words}</span>
      </p>
      <div className="bg-night-up/45 relative h-5 rounded-[4px] max-sm:mt-1 sm:h-9">
        <motion.div
          className="absolute inset-y-0 min-w-[3px] origin-left overflow-hidden rounded-[4px]"
          style={{ left: `${(step.started_ms / total) * 100}%`, width: `${(step.duration_ms / total) * 100}%`, scaleX: grown }}
        >
          <span className={`absolute inset-0 transition-colors duration-300 ${state === "active" ? "bg-mark" : step.calls ? "bg-paper" : "bg-ink-soft"}`} />
          {failed > 0 && <span className="bg-bad absolute inset-y-0 left-0" style={{ width: `${failed * 100}%` }} />}
        </motion.div>
      </div>
      <p className="text-right text-[15px] tabular-nums max-sm:hidden">{time(step.duration_ms)}</p>
    </li>
  );
}
