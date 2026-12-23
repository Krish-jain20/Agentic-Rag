"use client";

import { shortName } from "@/lib/evidence";
import type { Calculation, Claim, Run } from "@/lib/types";

function CalculationBlock({ calculation }: { calculation: Calculation }) {
  return (
    <details className="border-paper-edge mt-3 border-t border-dashed pt-3">
      <summary className="min-h-11 cursor-pointer content-center font-semibold">
        How it was calculated
        {calculation.attempts > 1 && ` (worked on try ${calculation.attempts})`}
      </summary>
      <p className="text-ink-soft mb-2 text-[15px]">
        The model wrote this program. It ran in a sealed sandbox, and every input was checked against its page.
      </p>
      <pre tabIndex={0} className="bg-mat-deep text-mat-ink rounded-cut overflow-x-auto p-4 font-mono text-[13px] leading-relaxed">
        {calculation.code.trim()}
      </pre>
      <p className="mt-3 text-[15px] font-semibold">Output</p>
      <pre tabIndex={0} className="bg-paper-shade rounded-cut overflow-x-auto p-3 font-mono text-[13px]">{calculation.output}</pre>
    </details>
  );
}

export function AnswerSheet(props: { run: Run; selected: number | null; onSelect: (index: number | null) => void }) {
  const { answer } = props.run;
  if (!answer) return null;
  if (answer.outcome === "not_enough_evidence") {
    return (
      <section aria-label="Answer" className="sheet border-weak border-l-8 p-5">
        <h2 className="text-weak text-xl">Not enough evidence</h2>
        <p className="mt-2 text-lg">{answer.reason}</p>
        <p className="text-ink-soft mt-2 text-[15px]">The system answers only when a document proves it.</p>
      </section>
    );
  }
  return (
    <section aria-label="Answer" className="sheet p-3 sm:p-4">
      <ul>
        {answer.claims.map((claim, index) => (
          <li key={claim.text}>
            <ClaimButton
              claim={claim}
              index={index}
              selected={props.selected === index}
              onSelect={() => props.onSelect(props.selected === index ? null : index)}
            />
          </li>
        ))}
      </ul>
      {answer.calculation && (
        <div className="px-3">
          <CalculationBlock calculation={answer.calculation} />
        </div>
      )}
    </section>
  );
}

function ClaimButton(props: { claim: Claim; index: number; selected: boolean; onSelect: () => void }) {
  return (
    <button
      type="button"
      data-claim={props.index}
      aria-pressed={props.selected}
      onClick={props.onSelect}
      className="hover:bg-paper-shade aria-pressed:bg-mark rounded-cut block w-full px-3 py-2.5 text-left transition-colors duration-140"
    >
      <span className="block text-lg leading-snug sm:text-xl">{props.claim.text}</span>
      <span className="mt-1 block font-mono text-[13px] font-semibold break-words">
        {props.claim.citations.map((c) => `${shortName(c.file)}, page ${c.page}`).join(" · ")}
      </span>
    </button>
  );
}
