"use client";

import { animate, useReducedMotion } from "motion/react";
import { useEffect, useRef } from "react";
import { loadLines, spotOf } from "@/lib/archive/marks";
import { shortName } from "@/lib/evidence";
import type { Calculation } from "@/lib/types";

const AFTER_MARKER = 1500; // the pages have landed and the marker has been pulled

/** The numbers of a calculation. Each one travels from its printed place on the page into the answer. */
export function Numbers({ calculation }: { calculation: Calculation }) {
  const list = useRef<HTMLUListElement>(null);
  const still = useReducedMotion();
  const { inputs } = calculation;

  useEffect(() => {
    const row = list.current;
    if (!row || still) return;
    const values = [...row.querySelectorAll<HTMLElement>("[data-value]")];
    values.forEach((v) => (v.style.opacity = "0"));
    const column = row.closest<HTMLElement>("[data-column]");
    let gone = false;
    const flights: { stop: () => void }[] = [];
    const timer = window.setTimeout(async () => {
      const spots = await Promise.all(inputs.map(async (i) => spotOf(i.value, await loadLines(i.file, i.page))));
      if (gone) return;
      if (column) column.style.zIndex = "20"; // the numbers fly above the pages
      const landed = values.map((element, i) => {
        element.style.opacity = "1";
        const input = inputs[i]!;
        const page = document.querySelector(`[data-page="${CSS.escape(`${input.file} ${input.page}`)}"]`)?.getBoundingClientRect();
        const spot = spots[i];
        if (!page || !spot) return Promise.resolve();
        const to = element.getBoundingClientRect();
        const flight = animate(
          element,
          {
            x: [page.left + spot.x * page.width - to.left, 0],
            y: [page.top + spot.y * page.height - to.top, 0],
            scale: [0.7, 1.25, 1],
          },
          { duration: 0.9, delay: i * 0.16, ease: [0.4, 0, 0.1, 1] },
        );
        flights.push(flight);
        return flight.finished;
      });
      await Promise.all(landed);
      if (column) column.style.zIndex = "";
    }, AFTER_MARKER);
    return () => {
      gone = true;
      clearTimeout(timer);
      flights.forEach((f) => f.stop());
      values.forEach((v) => (v.style.opacity = "1"));
      if (column) column.style.zIndex = "";
    };
  }, [inputs, still]);

  return (
    <div className="px-4 pt-3 pb-1">
      <p className="text-ink-soft text-[15px]">Numbers taken from the pages</p>
      <ul ref={list} className="mt-1.5 flex flex-wrap gap-x-7 gap-y-3">
        {inputs.map((input) => (
          <li key={input.name} title={`${shortName(input.file)}, page ${input.page}`}>
            <span data-value className="bg-mark relative inline-block origin-top-left rounded-[4px] px-1.5 text-xl font-semibold tabular-nums">
              {input.value.toLocaleString("en-GB", { maximumFractionDigits: 6 })}
            </span>
            <span className="text-ink-soft block text-[15px]">{input.name.replaceAll("_", " ")}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
