"use client";

import { animate, useReducedMotion } from "motion/react";
import { type RefObject, useLayoutEffect, useRef } from "react";
import type { ArchiveHandle } from "@/components/archive/archive";
import { shortName } from "@/lib/evidence";
import type { Passage } from "@/lib/types";

/** Where each strip lay when the answer arrived, so its page can start from there. */
export type Places = RefObject<Map<string, DOMRect>>;

/** The found passages, best first. Each one is pulled out of the drawer and laid on the pile. */
export function Strips(props: { passages: Passage[]; archive: RefObject<ArchiveHandle | null>; places: Places }) {
  const { passages, archive, places } = props;
  const list = useRef<HTMLOListElement>(null);
  const still = useReducedMotion();

  useLayoutEffect(() => {
    const strips = [...(list.current?.children ?? [])] as HTMLElement[];
    const kept = places.current;
    const flights: { stop: () => void }[] = [];
    // The pages rise in the drawer first, so every strip starts from a page that is already up
    const timers = still
      ? []
      : strips.map((strip, i) => {
          strip.style.opacity = "0";
          return window.setTimeout(() => {
            const from = archive.current?.place(passages[i]!.chunk_id);
            const to = strip.getBoundingClientRect();
            strip.style.opacity = "1";
            if (!from) return;
            flights.push(
              animate(
                strip,
                { x: [from.left - to.left, 0], y: [from.top - to.top, 0], scale: [from.width / to.width, 1], rotate: [i % 2 ? 7 : -7, 0] },
                { duration: 0.62, ease: [0.3, 0, 0.1, 1] },
              ),
            );
          }, 260 + i * 85);
        });
    return () => {
      timers.forEach(clearTimeout);
      kept.clear();
      // A strip that has not left the drawer yet has no place of its own
      strips.forEach((strip, i) => strip.style.opacity !== "0" && kept.set(passages[i]!.chunk_id, strip.getBoundingClientRect()));
      flights.forEach((f) => f.stop());
    };
  }, [passages, archive, places, still]);

  return (
    <section aria-label="Passages found" className="relative z-[5] mb-5">
      <ol ref={list} className="grid grid-cols-1 gap-1.5">
        {passages.map((passage, i) => (
          <li key={passage.chunk_id} className="bg-paper shadow-near flex origin-top-left items-baseline gap-3 rounded-[6px] px-4 py-2.5">
            <span className="text-ink-soft w-4 tabular-nums">{i + 1}</span>
            <span className="min-w-0 flex-1 truncate font-semibold">{shortName(passage.file)}</span>
            <span className="text-ink-soft text-[15px] whitespace-nowrap">page {passage.page}</span>
          </li>
        ))}
      </ol>
    </section>
  );
}
