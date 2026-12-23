"use client";

import { animate, motion, useReducedMotion } from "motion/react";
import { type RefObject, useLayoutEffect, useRef, useState } from "react";
import type { ArchiveHandle } from "@/components/archive/archive";
import { pageIndex, TALL } from "@/lib/archive/layout";
import { type Box, pageAsset } from "@/lib/archive/marks";
import { shortName } from "@/lib/evidence";
import type { Claim, Passage, QueryRun } from "@/lib/types";
import { QueryCard } from "./query-card";
import type { Places } from "./strips";

const LAY = { type: "spring", stiffness: 260, damping: 32 } as const;

/** Lands once, coming from its strip. Without a strip it comes straight out of the archive. */
function useFlight(target: RefObject<HTMLElement | null>, id: string, order: number, archive: RefObject<ArchiveHandle | null>, places: Places, onLanded?: () => void) {
  const still = useReducedMotion();
  useLayoutEffect(() => {
    const element = target.current;
    const from = places.current.get(id) ?? archive.current?.place(id);
    if (still || !element || !from) return;
    const to = element.getBoundingClientRect();
    const flight = animate(
      element,
      { x: [from.left - to.left, 0], y: [from.top - to.top, 0], scale: [from.width / to.width, 1], rotate: [places.current.has(id) ? -3 : -9, 0] },
      { duration: 0.85, delay: order * 0.11, ease: [0.3, 0, 0.1, 1] },
    );
    if (onLanded) void flight.finished.then(onLanded);
    return () => flight.complete();
    // Only the first landing flies
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
}

/** A passage that was read but proves nothing here. */
function Leftover({ passage, order, quiet, archive, places }: { passage: Passage; order: number; quiet: boolean; archive: RefObject<ArchiveHandle | null>; places: Places }) {
  const item = useRef<HTMLLIElement>(null);
  useFlight(item, passage.chunk_id, order, archive, places);
  return (
    <li ref={item} className="origin-top-left">
      <a href={`/api/documents/${passage.file}#page=${passage.page}`} target="_blank" rel="noreferrer" className={`btn text-[15px] font-medium ${quiet ? "bg-paper-shade" : ""}`}>
        {shortName(passage.file)}, page {passage.page}
      </a>
    </li>
  );
}

/** The pages behind the answer. Each one flies out of the archive, from the place where it was found. */
export function Evidence(props: {
  passages: Passage[];
  claims: Claim[];
  queries: QueryRun[];
  marks: Record<string, Box[]>;
  near: Record<string, Box[]>; // the proof of any claim, so a page always opens at a useful place
  selected: number | null;
  archive: RefObject<ArchiveHandle | null>;
  places: Places;
  onMoved: () => void;
}) {
  const cited = new Set(props.claims.flatMap((c) => c.citations.map((s) => s.chunk_id)));
  const used = props.passages.filter((p) => cited.has(p.chunk_id));
  // Two passages of one page are shown as one page
  const firstOfPage = (p: Passage, i: number, all: Passage[]) => all.findIndex((o) => o.file === p.file && o.page === p.page) === i;
  const pages = used.filter(firstOfPage);
  const unused = props.passages.filter((p) => !cited.has(p.chunk_id)).filter(firstOfPage);
  const proven = pages.length + props.queries.length > 0;
  return (
    <>
      {props.queries.map((query, i) => (
        <QueryCard key={i} query={query} claim={props.selected === null ? undefined : props.claims[props.selected]?.text} onMoved={props.onMoved} />
      ))}
      {pages.length > 0 && (
        <ul className="grid gap-5" aria-label="Pages behind the answer">
          {pages.map((passage, i) => {
            const page = pageIndex(passage.file, passage.page);
            return (
              <li key={passage.chunk_id} style={{ zIndex: pages.length - i }} className="relative">
                <PageCard passage={passage} order={i} marks={props.marks[page] ?? []} near={props.near[page] ?? []} archive={props.archive} places={props.places} onMoved={props.onMoved} />
              </li>
            );
          })}
        </ul>
      )}
      {unused.length > 0 && (
        <section className={proven ? "mt-7" : "card text-ink p-5"}>
          <h2 className="text-lg">{proven ? "Also read, not used" : "Closest passages. None proves an answer"}</h2>
          <ul className="mt-2 flex flex-wrap gap-2">
            {unused.map((p, i) => (
              <Leftover key={p.chunk_id} passage={p} order={pages.length + i} quiet={!proven} archive={props.archive} places={props.places} />
            ))}
          </ul>
        </section>
      )}
    </>
  );
}

const WINDOW = 0.44; // height of the closed window, as a share of its width
const ZOOM = 1.18; // most of the empty side margins of the paper stays outside the window

function PageCard(props: { passage: Passage; order: number; marks: Box[]; near: Box[]; archive: RefObject<ArchiveHandle | null>; places: Places; onMoved: () => void }) {
  const { passage, marks, near, order, archive, places, onMoved } = props;
  const still = useReducedMotion();
  const card = useRef<HTMLElement>(null);
  const [open, setOpen] = useState(false);
  const focus = marks.length ? marks : near;
  const middle = focus.length ? (Math.min(...focus.map((b) => b.y)) + Math.max(...focus.map((b) => b.y + b.h))) / 2 : 0.2;
  const shown = WINDOW / (TALL * ZOOM);
  const top = open ? 0 : Math.min(1 - shown, Math.max(0, middle - shown / 2));

  useFlight(card, passage.chunk_id, order, archive, places, onMoved);

  return (
    <article ref={card} className="card origin-top-left overflow-hidden">
      <motion.div
        className="relative overflow-hidden"
        initial={false}
        animate={{ aspectRatio: open ? 1 / (TALL * ZOOM) : 1 / WINDOW }}
        transition={still ? { duration: 0 } : LAY}
        onAnimationComplete={onMoved}
      >
        <motion.div className="absolute top-0" style={{ width: `${ZOOM * 100}%`, left: `${(-(ZOOM - 1) / 2) * 100}%` }} initial={false} animate={{ y: `${-top * 100}%` }} transition={still ? { duration: 0 } : LAY} onAnimationComplete={onMoved}>
          {/* The pictures are small, local and already the right size */}
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            data-page={`${passage.file} ${passage.page}`}
            src={pageAsset(passage.file, passage.page, "webp")}
            alt={`Page ${passage.page} of ${shortName(passage.file)}. Its text: ${passage.text}`}
            width={860}
            height={1216}
            className="block aspect-[1/1.41421] w-full"
          />
          <div className="absolute inset-0 mix-blend-multiply">
            {marks.map((box, i) => (
              <span
                key={`${box.x} ${box.y} ${box.w}`}
                data-mark={i === 0 ? passage.chunk_id : undefined}
                className="marker absolute"
                style={{
                  left: `${(box.x - 0.006) * 100}%`, top: `${(box.y - 0.002) * 100}%`,
                  width: `${(box.w + 0.012) * 100}%`, height: `${(box.h + 0.004) * 100}%`,
                  animationDelay: `${(still ? 0 : 520) + i * 160}ms`,
                }}
              />
            ))}
          </div>
        </motion.div>
      </motion.div>
      <footer className="border-paper-edge flex flex-wrap items-center gap-x-5 border-t px-5 py-1 text-[15px]">
        <span className="mr-auto font-semibold">{shortName(passage.file)}, page {passage.page}</span>
        <button type="button" className="link min-h-11" aria-expanded={open} onClick={() => setOpen(!open)}>
          {open ? "Show less" : "Whole page"}
        </button>
        <a className="link flex min-h-11 items-center" href={`/api/documents/${passage.file}#page=${passage.page}`} target="_blank" rel="noreferrer">
          Open PDF
        </a>
      </footer>
    </article>
  );
}
