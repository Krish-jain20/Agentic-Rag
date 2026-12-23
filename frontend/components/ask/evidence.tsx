"use client";

import { LayoutGroup, motion, useReducedMotion } from "motion/react";
import { useState } from "react";
import { closestUnit, shortName, toUnits, unitsWithValues } from "@/lib/evidence";
import type { Calculation, Claim, Passage } from "@/lib/types";

const LAY = { type: "spring", stiffness: 420, damping: 38 } as const;

/** Passages arrive as strips. The ones the answer uses open into pages; the others stay strips. */
export function Evidence(props: { passages: Passage[]; claims: Claim[]; calculation: Calculation | null; selected: number | null; settled: boolean; onMoved: () => void }) {
  const still = useReducedMotion();
  const usedBy = (p: Passage) => props.claims.filter((c) => c.citations.some((s) => s.chunk_id === p.chunk_id));
  const used = props.passages.filter((p) => usedBy(p).length);
  const unused = props.passages.filter((p) => !usedBy(p).length);
  const selectedClaim = props.selected === null ? undefined : props.claims[props.selected];

  const strip = (passage: Passage, index: number) => (
    <motion.li
      key={passage.chunk_id}
      layoutId={passage.chunk_id}
      initial={still ? false : { opacity: 0, y: -40, rotate: index % 2 ? 2 : -2 }}
      animate={{ opacity: 1, y: 0, rotate: 0 }}
      transition={{ ...LAY, delay: props.settled || still ? 0 : index * 0.07 }}
      className="sheet grid grid-cols-[1fr_auto] gap-x-3 px-4 py-2.5"
    >
      <span className="truncate font-semibold">{shortName(passage.file)}</span>
      <span className="font-mono text-[13px] leading-7">page {passage.page}</span>
    </motion.li>
  );

  return (
    <LayoutGroup>
      {used.length > 0 && (
        <ul className="grid gap-5" aria-label="Pages used in the answer">
          {used.map((passage, index) => {
            const claims = usedBy(passage);
            const shown = selectedClaim && claims.includes(selectedClaim) ? selectedClaim : undefined;
            return (
              <motion.li
                key={passage.chunk_id}
                layoutId={passage.chunk_id}
                initial={false}
                animate={{ rotate: still ? 0 : index % 2 ? 0.7 : -0.5 }}
                transition={LAY}
                onLayoutAnimationComplete={props.onMoved}
                className="sheet p-5"
              >
                <PageExcerpt
                  passage={passage}
                  values={(props.calculation?.inputs ?? []).filter((i) => i.file === passage.file && i.page === passage.page).map((i) => i.value)}
                  near={shown ?? claims[0]!} marked={shown} onMoved={props.onMoved} />
              </motion.li>
            );
          })}
        </ul>
      )}
      {unused.length > 0 && (
        <div className={used.length ? "mt-6" : ""}>
          <h2 className="mb-2 text-base">{props.settled ? (used.length ? "Also read, not used" : "Closest passages, none proves an answer") : "Passages found"}</h2>
          <ul className="grid gap-2">{unused.map(strip)}</ul>
        </div>
      )}
    </LayoutGroup>
  );
}

function PageExcerpt(props: { passage: Passage; values: number[]; near: Claim; marked: Claim | undefined; onMoved: () => void }) {
  const [open, setOpen] = useState(false);
  const { passage } = props;
  const units = toUnits(passage.text);
  const inputs = unitsWithValues(units, props.values);
  const near = inputs.length ? inputs : [Math.max(0, closestUnit(units, props.near.text))];
  const marks = props.marked ? near : [];
  const [from, to] = open ? [0, units.length] : [Math.max(0, near[0]! - 2), near.at(-1)! + 2];
  return (
    <motion.article layout="position" transition={LAY}>
      <h3 className="text-[17px]">{shortName(passage.file)}</h3>
      <div className="text-ink-soft mt-2 text-base leading-normal">
        {from > 0 && <p aria-hidden="true">…</p>}
        {units.slice(from, to).map((unit, i) => (
          <p key={`${from + i}`} className="mb-1.5">
            {marks.includes(from + i) ? (
              <mark
                key={props.marked?.text}
                data-mark={from + i === marks[0] ? passage.chunk_id : undefined}
                className="marker text-ink bg-transparent"
              >
                {unit}
              </mark>
            ) : (
              unit
            )}
          </p>
        ))}
        {to < units.length && <p aria-hidden="true">…</p>}
      </div>
      <footer className="border-paper-edge mt-3 flex flex-wrap items-center gap-x-4 border-t border-dashed font-mono text-[13px] font-semibold">
        <span className="mr-auto">page {passage.page}, synthetic</span>
        <button
          type="button"
          className="min-h-11 underline underline-offset-4"
          aria-expanded={open}
          onClick={() => {
            setOpen(!open);
            requestAnimationFrame(props.onMoved);
          }}
        >
          {open ? "Show less" : "Whole passage"}
        </button>
        <a
          className="flex min-h-11 items-center underline underline-offset-4"
          href={`/api/documents/${passage.file}#page=${passage.page}`}
          target="_blank"
          rel="noreferrer"
        >
          Open PDF
        </a>
      </footer>
    </motion.article>
  );
}
