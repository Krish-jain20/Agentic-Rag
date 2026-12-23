"use client";

import { motion, type MotionValue, useTransform } from "motion/react";
import { type Lane, STEP_NAMES, type Stretch } from "@/lib/trace";
import type { StepName } from "@/lib/types";
import { day } from "@/lib/words";
import { useClock } from "./use-clock";

type Side = { answered: boolean; total_ms: number; requests: number };
type Props = {
  name: string;
  created: string;
  question: string;
  answer: string;
  correct: boolean;
  backup: string;
  timeout: number;
  before: Side;
  after: Side;
  stretches: Stretch[];
};

const LANES: [Lane, string][] = [["main", "Main model"], ["own", "Our own code"], ["backup", "Backup model"]];
const seconds = (ms: number) => `${(ms / 1000).toFixed(1)} s`;

/** The question is a sheet of paper. It waits at the silent model, then changes to the lane of the backup. */
export function Fallback({ name, created, question, answer, correct, backup, timeout, before, after, stretches }: Props) {
  const total = after.total_ms;
  const { box, now, moment, controls } = useClock(total);
  const share = useTransform(now, (ms) => `${(ms / total) * 100}%`);
  const here = stretches.findLast((s) => s.from <= moment) ?? stretches[0]!;
  const row = LANES.findIndex(([lane]) => lane === here.lane);
  const failed = stretches.find((s) => s.problem);
  const over = moment >= total;
  const status = over
    ? `Answered: ${answer}`
    : here.lane === "main"
      ? "The main model has the question and stays silent"
      : here.lane === "backup"
        ? `The backup is working: ${STEP_NAMES[here.step as StepName].toLowerCase()}`
        : "Our own code is working";
  return (
    <section ref={box} aria-labelledby="fallback" className="mt-20">
      <h2 id="fallback" className="max-w-[18ch] text-[clamp(2rem,4vw,3.4rem)]">The main model goes silent</h2>
      <p className="mt-4 max-w-[62ch] text-lg">
        For this test the main model was replaced on purpose by a server that takes every request and never answers. After{" "}
        {timeout} seconds the question moves to the backup, <span className="whitespace-nowrap">{backup.split("/")[1]}</span>. The next
        request goes there directly.
      </p>

      <div className="night bg-night text-paper rounded-card mt-7 p-4 sm:p-7">
        <div className="flex flex-wrap items-start justify-between gap-x-8 gap-y-3">
          <div className="max-w-[40rem] flex-1 basis-80">
            <h3 className="text-2xl">{question}</h3>
            <p className="text-night-soft mt-2 text-[15px]">Recorded run, {day(created)}. The failure was made on purpose</p>
          </div>
          <p className="text-3xl font-medium whitespace-nowrap tabular-nums">{seconds(moment)}</p>
        </div>

        <div className="mt-6 grid sm:grid-cols-[9rem_1fr]">
          <ul className="hidden sm:block">
            {LANES.map(([lane, label]) => (
              <li key={lane} className={`flex h-16 items-center font-semibold transition-colors duration-200 ${!over && lane === here.lane ? "text-mark" : ""}`}>{label}</li>
            ))}
          </ul>
          <div className="-mx-3 overflow-x-clip px-3"><div className="relative">
            {LANES.map(([lane, label]) => (
              <div key={lane} className="relative h-16">
                <span className="text-night-soft absolute top-0 left-0 text-[13px] leading-none sm:hidden">{label}</span>
                <span aria-hidden="true" className="bg-night-up absolute inset-x-0 top-1/2 h-0.5" />
                {stretches.filter((s) => s.lane === lane).map((s) => (
                  <Bar key={s.from} stretch={s} total={total} now={now} />
                ))}
              </div>
            ))}
            {failed && moment >= failed.to && (
              <p className="text-paper pointer-events-none absolute top-8 left-3 -translate-y-1/2 text-[15px] font-semibold">
                No answer after {seconds(failed.to - failed.from)}
              </p>
            )}
            <motion.div aria-hidden="true" className="pointer-events-none absolute inset-x-0 top-0" style={{ x: share }}>
              <motion.span
                className="bg-mark border-ink absolute top-[17px] -left-[11px] block h-[30px] w-[22px] rounded-[3px] border-2"
                initial={false}
                animate={{ y: row * 64, rotate: over ? 0 : [0, 9, 0] }}
                transition={{ type: "spring", stiffness: 210, damping: 24, rotate: { duration: 0.4 } }}
              />
            </motion.div>
          </div></div>
        </div>

        <p role="status" className="mt-3 min-h-14 text-lg sm:pl-36">
          {status}
          {over && correct && <span className="text-night-soft block text-[15px]">Right, checked by code against the known answer</span>}
        </p>
        <div className="mt-2 sm:pl-36">{controls}</div>
      </div>

      <div className="card mt-5 p-5 sm:p-8">
        <h3 className="text-2xl">The same failure without a backup</h3>
        <dl className="mt-5 grid gap-4">
          <Compare name="With the backup" side={after} longest={before.total_ms} />
          <Compare name="Without it, as before" side={before} longest={before.total_ms} />
        </dl>
        <p className="text-ink-soft mt-5 max-w-[68ch]">
          Both models come from Google, because the project has only one key. So this helps when one model is slow, broken or out of
          quota, and it does not help when all of Google is down.
        </p>
        <p className="text-ink-soft mt-4 font-mono text-[13px] break-all">evals/results/{name}</p>
      </div>
    </section>
  );
}

function Bar({ stretch: { lane, from, to, problem }, total, now }: { stretch: Stretch; total: number; now: MotionValue<number> }) {
  const grown = useTransform(now, [from, Math.max(from + 1, to)], [0, 1]);
  const look = problem ? "bg-bad" : lane === "own" ? "bg-ink-soft" : "bg-paper";
  return (
    <motion.span
      className={`${look} absolute top-1/2 -mt-[17px] h-[34px] min-w-[3px] origin-left rounded-[4px]`}
      style={{ left: `${(from / total) * 100}%`, width: `${((to - from) / total) * 100}%`, scaleX: grown }}
    />
  );
}

function Compare({ name, side, longest }: { name: string; side: Side; longest: number }) {
  return (
    <div>
      <dt className="font-semibold">{name}</dt>
      <dd>
        <span aria-hidden="true" className="bg-paper-edge mt-1.5 block h-4 overflow-hidden rounded-[4px]">
          <span className={`block h-full ${side.answered ? "bg-ink" : "bg-bad"}`} style={{ width: `${(side.total_ms / longest) * 100}%` }} />
        </span>
        <span className="mt-1 block">
          {side.answered ? `Answered after ${seconds(side.total_ms)}` : `Gave up after ${seconds(side.total_ms)}, no answer`},{" "}
          {side.requests === 1 ? "1 request" : `${side.requests} requests`} to the silent model
        </span>
      </dd>
    </div>
  );
}
