"use client";

import { motion, useReducedMotion } from "motion/react";
import type { TraceSet } from "./trace-desk";

const seconds = (ms: number) => `${(ms / 1000).toFixed(1)} s`;

/** Every question as one bar, fastest first. A bar starts at zero and is as high as its real time. */
export function Skyline({ file, chosen, onChoose }: { file: TraceSet; chosen: string; onChoose: (id: string) => void }) {
  const still = useReducedMotion();
  const runs = file.runs.toSorted((a, b) => a.total_ms - b.total_ms);
  const top = runs.at(-1)!.total_ms;
  const lines = ([["Half took at most", file.p50], ["95% took at most", file.p95]] as const).flatMap(([name, ms]) => (ms === null ? [] : [{ name, ms }]));
  return (
    <section aria-labelledby="all" className="card mt-5 p-5 sm:p-8">
      <h2 id="all" className="text-3xl sm:text-4xl">All {runs.length} questions</h2>
      <p className="text-ink-soft mt-2 max-w-[60ch]">Each bar is one question, and its height is the time it took. Choose one to play it above.</p>
      <div className="mt-6 overflow-x-auto pb-1">
        <div className="relative min-w-[840px] pt-6">
          <ul className="border-ink flex h-64 items-end gap-1 border-b">
            {runs.map((run, i) => (
              <li key={run.id} className="h-full flex-1">
                <button
                  type="button"
                  aria-pressed={run.id === chosen}
                  aria-label={`${run.question} ${seconds(run.total_ms)}`}
                  title={`${run.question} ${seconds(run.total_ms)}`}
                  onClick={() => onChoose(run.id)}
                  className="group flex h-full w-full items-end"
                >
                  <motion.span
                    className={`block w-full origin-bottom rounded-t-[4px] transition-colors duration-150 ${run.id === chosen ? "bg-mark outline-ink outline-2 -outline-offset-2" : "bg-ink group-hover:bg-ink-soft"}`}
                    style={{ height: `${(run.total_ms / top) * 100}%` }}
                    initial={still ? false : { scaleY: 0 }}
                    whileInView={{ scaleY: 1 }}
                    viewport={{ once: true }}
                    transition={{ type: "spring", stiffness: 170, damping: 26, delay: i * 0.012 }}
                  />
                </button>
              </li>
            ))}
          </ul>
          {lines.map(({ name, ms }) => (
            <p key={name} className="border-ink-soft pointer-events-none absolute inset-x-0 border-t border-dashed text-[15px]" style={{ bottom: `${(ms / top) * 16}rem` }}>
              <span className="bg-paper absolute bottom-0.5 left-0 pr-2">{name} {(Math.ceil(ms / 100) / 10).toFixed(1)} s</span>
            </p>
          ))}
        </div>
      </div>
      <p className="text-ink-soft mt-4 font-mono text-[13px] break-all">evals/results/{file.name}</p>
    </section>
  );
}
