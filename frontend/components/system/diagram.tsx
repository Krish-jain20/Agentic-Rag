"use client";

import { animate, stagger, svg, utils } from "animejs";
import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { IDS, JOURNEYS, LINKS, NARROW, type Part, PARTS, WIDE } from "@/lib/system";

const REPO = "https://github.com/Krish-jain20/Agentic-Rag/blob/main/";
const NARROW_SCREEN = "(max-width: 1023px)";
const subscribe = (notify: () => void) => {
  const query = matchMedia(NARROW_SCREEN);
  query.addEventListener("change", notify);
  return () => query.removeEventListener("change", notify);
};
const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const HOP = 620;

/** The lines draw themselves once. Then a sheet of paper takes the way of a question. */
export function Diagram() {
  const narrow = useSyncExternalStore(subscribe, () => matchMedia(NARROW_SCREEN).matches, () => false);
  const at = narrow ? NARROW : WIDE;
  const box = useRef<HTMLDivElement>(null);
  const sheet = useRef<HTMLSpanElement>(null);
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
  const [part, setPart] = useState<Part>("planner");
  const [journey, setJourney] = useState<number | null>(null);
  const [hop, setHop] = useState(-1);

  useEffect(() => {
    if (!box.current || calm()) return;
    const lines = box.current.querySelectorAll<SVGPathElement>("[data-line]");
    const boxes = box.current.querySelectorAll("[data-part]");
    const appear = animate(boxes, { opacity: [0, 1], scale: [0.86, 1], duration: 420, delay: stagger(75), ease: "out(3)" });
    const drawing = animate(svg.createDrawable(lines), { draw: ["0 0", "0 1"], duration: 620, delay: stagger(75, { start: 150 }), ease: "inOut(2)" });
    return () => {
      appear.revert();
      drawing.revert();
    };
  }, [narrow]);

  const path = journey === null ? [] : JOURNEYS[journey]!.path;
  const here = path[hop];
  useEffect(() => () => clearTimeout(timer.current), []);
  useEffect(() => {
    if (!here || !sheet.current) return;
    const [x, y] = at[here];
    if (hop === 0 || calm()) utils.set(sheet.current, { left: `${x}%`, top: `${y}%`, opacity: 1 });
    else animate(sheet.current, { left: `${x}%`, top: `${y}%`, rotate: [0, 8, 0], duration: HOP * 0.8, ease: "inOut(2)" });
  }, [here, hop, at]);

  const start = (index: number) => {
    clearTimeout(timer.current);
    setJourney(index);
    const { path: way } = JOURNEYS[index]!;
    if (calm()) return setHop(way.length - 1);
    const step = (n: number) => {
      setHop(n);
      setPart(way[n]!);
      if (n < way.length - 1) timer.current = setTimeout(() => step(n + 1), HOP + 380);
    };
    step(0);
  };
  const walked = (a: Part, b: Part) => path.slice(1, hop + 1).some((to, i) => (path[i] === a && to === b) || (path[i] === b && to === a));
  const [name, what, tool, file] = PARTS[part];

  return (
    <section aria-label="The parts of the system" className="night bg-night text-paper rounded-card mt-9 p-4 sm:p-7">
      <div className="flex flex-wrap items-center gap-2">
        <p className="mr-2 font-semibold max-sm:w-full">Follow a question</p>
        {JOURNEYS.map((j, i) => (
          <button key={j.name} type="button" aria-pressed={journey === i} onClick={() => start(i)} className="bg-night-up aria-pressed:bg-mark aria-pressed:text-ink rounded-control min-h-11 px-4 font-semibold transition-[background-color,color,scale] duration-150 active:scale-[0.96]">
            {j.name}
          </button>
        ))}
      </div>
      <p className="text-night-soft mt-3 min-h-7">{journey === null ? "Or select a part to see what it does." : `For example: ${JOURNEYS[journey]!.question}`}</p>
      <div ref={box} className={`relative mt-4 ${narrow ? "h-[620px]" : "h-[440px]"}`}>
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true" className="absolute inset-0 h-full w-full">
          {LINKS.map(([a, b]) => {
            const [[ax, ay], [bx, by]] = [at[a], at[b]];
            const middle = (ax + bx) / 2;
            const d = Math.abs(ax - bx) < 1 || Math.abs(ay - by) < 1 ? `M${ax} ${ay}L${bx} ${by}` : `M${ax} ${ay}C${middle} ${ay} ${middle} ${by} ${bx} ${by}`;
            const lit = walked(a, b);
            return <path key={`${a} ${b} ${narrow}`} data-line d={d} fill="none" vectorEffect="non-scaling-stroke" strokeWidth={lit ? 4 : 2} className={`${lit ? "stroke-mark" : a === part || b === part ? "stroke-paper" : "stroke-night-up"} transition-[stroke] duration-200`} />;
          })}
        </svg>
        {IDS.map((id) => (
          <button
            key={id}
            data-part
            type="button"
            aria-pressed={id === part}
            onClick={() => {
              clearTimeout(timer.current);
              setPart(id);
            }}
            style={{ left: `${at[id][0]}%`, top: `${at[id][1]}%` }}
            className={`rounded-control absolute min-h-12 w-[8.9rem] lg:w-[10.2rem] -translate-x-1/2 -translate-y-1/2 px-2 font-semibold transition-[background-color,color] duration-200 max-[23.5rem]:w-[8.6rem] ${here === id ? "bg-mark text-ink" : id === part ? "bg-paper text-ink" : "bg-night-up text-paper"}`}
          >
            {PARTS[id][0]}
          </button>
        ))}
        <span ref={sheet} aria-hidden="true" className={`bg-paper border-ink pointer-events-none absolute -mt-[42px] -ml-[11px] block h-[30px] w-[22px] rounded-[3px] border-2 ${journey === null ? "opacity-0" : ""}`} />
      </div>
      <div role="status" className="bg-night-up rounded-control mt-5 min-h-36 p-5">
        <h2 className="text-2xl">{name}</h2>
        <p className="mt-2 max-w-[70ch] text-lg">{what}</p>
        <p className="text-night-soft mt-2 text-[15px]">
          {tool}. Code: <a href={REPO + file} className="link font-mono text-[13px] break-all">{file}</a>
        </p>
      </div>
    </section>
  );
}
