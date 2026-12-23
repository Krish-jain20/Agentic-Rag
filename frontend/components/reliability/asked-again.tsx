"use client";

import { motion, useReducedMotion } from "motion/react";

type Props = { name: string; rows: { id: string; question: string; first: number; again: number }[] };

/** The same question twice. Both bars of a question have the same scale. */
export function AskedAgain({ name, rows }: Props) {
  const still = useReducedMotion();
  const longest = Math.max(...rows.map((r) => r.first));
  const grow = still ? {} : { initial: { scaleX: 0 }, whileInView: { scaleX: 1 }, viewport: { once: true, amount: 0.8 } };
  return (
    <section aria-labelledby="again" className="mt-20">
      <h2 id="again" className="max-w-[18ch] text-[clamp(2rem,4vw,3.4rem)]">The same question again</h2>
      <p className="mt-4 max-w-[62ch] text-lg">
        An answer is kept for one hour. It is used again only for the exact same question about the same documents, and the page says
        so. A question that is only similar is always answered anew.
      </p>
      <div className="card mt-7 p-5 sm:p-8">
        <ul className="grid gap-6">
          {rows.map(({ id, question, first, again }) => (
            <li key={id}>
              <p className="font-semibold">{question}</p>
              <div className="mt-2 grid grid-cols-[1fr_4.5rem] items-center gap-x-4 gap-y-1.5 tabular-nums sm:grid-cols-[6rem_1fr_4.5rem]">
                <span className="text-ink-soft text-[15px] max-sm:hidden">First time</span>
                <motion.span className="bg-ink block h-4 origin-left rounded-[4px]" style={{ width: `${(first / longest) * 100}%` }} {...grow} transition={{ duration: first / 4000, ease: "linear" }} />
                <span className="text-right">{(first / 1000).toFixed(1)} s</span>
                <span className="text-ink-soft text-[15px] max-sm:hidden">Again</span>
                <motion.span className="bg-ink block h-4 min-w-0.5 origin-left" style={{ width: `${(again / longest) * 100}%` }} {...grow} transition={{ duration: again / 4000, ease: "linear" }} />
                <span className="text-right">{again.toFixed(0)} ms</span>
              </div>
            </li>
          ))}
        </ul>
        <p className="text-ink-soft mt-6 font-mono text-[13px] break-all">evals/results/{name}</p>
      </div>
    </section>
  );
}
