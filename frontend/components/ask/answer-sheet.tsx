"use client";

import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { useState } from "react";
import { shortName } from "@/lib/evidence";
import type { Calculation, Claim, Run } from "@/lib/types";
import { Numbers } from "./numbers";

const GLIDE = [0.22, 0.9, 0.24, 1] as const;

function CalculationBlock({ calculation }: { calculation: Calculation }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="border-paper-edge mt-2 border-t pt-2">
      <button type="button" aria-expanded={open} onClick={() => setOpen(!open)} className="flex min-h-11 w-full items-center justify-between px-3 text-left font-semibold">
        <span>
          How it was calculated
          {calculation.attempts > 1 && ` (worked on try ${calculation.attempts})`}
        </span>
        <svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true" className={`transition-transform duration-300 ${open ? "rotate-180" : ""}`}>
          <path d="M5 8l5 5 5-5" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </button>
      <AnimatePresence initial={false}>
        {open && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.34, ease: GLIDE }}
            className="overflow-hidden px-3"
          >
            <p className="text-ink-soft mb-3 text-[15px]">
              The model wrote this program. It ran in a sealed sandbox, and every input was checked against its page.
            </p>
            <pre tabIndex={0} className="night bg-night text-paper overflow-x-auto rounded-[10px] p-4 font-mono text-[13px] leading-relaxed">
              {calculation.code.trim()}
            </pre>
            <p className="mt-3 mb-1 text-[15px] font-semibold">Output</p>
            <pre tabIndex={0} className="bg-paper-shade mb-3 overflow-x-auto rounded-[10px] p-3 font-mono text-[13px]">{calculation.output}</pre>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export function AnswerSheet(props: { run: Run; selected: number | null; onSelect: (index: number | null) => void }) {
  const still = useReducedMotion();
  const { answer } = props.run;
  if (!answer) return null;
  const enter = still ? {} : { initial: { opacity: 0, y: 24 }, animate: { opacity: 1, y: 0 }, transition: { duration: 0.42, ease: GLIDE } };
  if (answer.outcome === "not_enough_evidence") {
    return (
      <motion.section {...enter} aria-label="Answer" className="card p-6">
        <h2 className="text-weak text-2xl">Not enough evidence</h2>
        <p className="mt-2 text-lg">{answer.reason}</p>
        <p className="text-ink-soft mt-2 text-[15px]">The system answers only when a document proves it.</p>
      </motion.section>
    );
  }
  return (
    <motion.section {...enter} aria-label="Answer" className="card p-2">
      <ul>
        {answer.claims.map((claim, index) => (
          <li key={claim.text}>
            <ClaimButton claim={claim} index={index} selected={props.selected === index} onSelect={() => props.onSelect(props.selected === index ? null : index)} />
          </li>
        ))}
      </ul>
      {answer.reason && (
        <p className="border-paper-edge mt-2 border-t px-4 py-3 text-lg">
          <strong className="text-weak block text-[15px] font-semibold">One part has no proof</strong>
          {answer.reason}
        </p>
      )}
      {answer.calculation && (
        <>
          <Numbers calculation={answer.calculation} />
          <CalculationBlock calculation={answer.calculation} />
        </>
      )}
    </motion.section>
  );
}

const lower = (text = "") => text.charAt(0).toLowerCase() + text.slice(1);

function ClaimButton(props: { claim: Claim; index: number; selected: boolean; onSelect: () => void }) {
  return (
    <button
      type="button"
      data-claim={props.index}
      aria-pressed={props.selected}
      onClick={props.onSelect}
      className="hover:bg-paper-shade relative block w-full rounded-[10px] px-4 py-3 text-left transition-colors duration-150"
    >
      {props.selected && (
        <motion.span layoutId="claim" className="bg-mark absolute inset-0 rounded-[10px]" transition={{ type: "spring", stiffness: 380, damping: 34 }} />
      )}
      <span className="relative block text-xl leading-snug font-medium tracking-[-0.01em]">{props.claim.text}</span>
      <span className="relative mt-1.5 block text-[15px] break-words">
        {props.claim.citations.map((c) => `${shortName(c.file)}, page ${c.page}`).join(" · ") || "Order database"}
      </span>
      {typeof props.claim.supported === "boolean" && (
        <span className={`relative mt-1 flex items-start gap-1.5 text-[15px] font-semibold ${props.claim.supported ? "text-ok" : "text-weak"}`}>
          <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" className="mt-[3px] shrink-0">
            <path d={props.claim.supported ? "M3 8.5l3.2 3L13 4.5" : "M8 2.5v7M8 12.6v.6"} fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          {props.claim.supported ? (props.claim.citations.length ? "Confirmed by its source" : "Matches the query result") : `Please check: ${lower(props.claim.warning)}`}
        </span>
      )}
    </button>
  );
}
