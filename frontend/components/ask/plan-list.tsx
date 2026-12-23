"use client";

import { motion, useReducedMotion } from "motion/react";
import type { PlanStep } from "@/lib/types";

const AGENT = { retrieval: "Read", code: "Calculate", sql: "Ask the database" } as const;

/** The parts of a question that needs more than one. The marker lies on the part in work and moves on with it. */
export function PlanList({ steps, current, proven, done }: { steps: PlanStep[]; current: number; proven: boolean[]; done: boolean }) {
  const still = useReducedMotion();
  return (
    <ol aria-label="Plan" className="mt-4 grid gap-1.5 lg:auto-cols-fr lg:grid-flow-col">
      {steps.map((step, i) => {
        const now = !done && i === current;
        return (
          <motion.li
            key={i}
            aria-current={now ? "step" : undefined}
            initial={still ? false : { opacity: 0, x: -36 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.42, delay: i * 0.12, ease: [0.22, 0.9, 0.24, 1] }}
            className="bg-night-up relative rounded-[10px] px-4 py-3"
          >
            {now && <motion.span layoutId="part" className="bg-mark absolute inset-0 rounded-[10px]" transition={still ? { duration: 0 } : { type: "spring", stiffness: 300, damping: 34 }} />}
            <span className={`relative block transition-colors duration-200 ${now ? "text-ink" : ""}`}>
              <span className="block text-[15px] font-semibold">
                {i + 1}. {AGENT[step.agent]}
                {(done || i < current) && !proven[i] && <span className="text-night-soft font-normal">, no proof found</span>}
                {(done || i < current) && proven[i] && (
                  <svg viewBox="0 0 16 16" width="15" height="15" role="img" aria-label="done" className="text-mark ml-1.5 inline-block align-[-2px]">
                    <path d="M3 8.5l3.2 3L13 4.5" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                )}
              </span>
              <span className="mt-0.5 block text-[15px] leading-snug">{step.question}</span>
            </span>
          </motion.li>
        );
      })}
    </ol>
  );
}
