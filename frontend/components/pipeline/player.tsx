"use client";

import { animate, type JSAnimation } from "animejs";
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { PAGES, STRIPS } from "@/lib/archive/layout";
import { shortName } from "@/lib/evidence";
import { code, type FollowedRun, gridOf, poseAt, SCENES, type Slip, slipsOf, type Stage, stageHeight } from "@/lib/pipeline";
import { day } from "@/lib/words";

const LAST = SCENES.length - 1;
const HOLD = 2100; // time to read a scene before the next one starts
const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

/** One number, the moment, places everything. So it can be played, stepped and moved by hand. */
export function Player({ run, rrfK }: { run: FollowedRun; rrfK: number }) {
  const { search, answer } = run;
  const slips = useMemo(() => slipsOf(run), [run]);
  const box = useRef<HTMLDivElement>(null);
  const boxes = useRef(new Map<string, HTMLElement>());
  const lines = useRef(new Map<string, SVGPathElement>());
  const pages = useRef<HTMLDivElement>(null);
  const claims = useRef<HTMLDivElement>(null);
  const range = useRef<HTMLInputElement>(null);
  const moment = useRef({ t: 0 });
  const motion = useRef<JSAnimation | null>(null);
  const pause = useRef<ReturnType<typeof setTimeout>>(undefined);
  const [stage, setStage] = useState<Stage>({ width: 1200, height: stageHeight(false), narrow: false });
  const [scene, setScene] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [open, setOpen] = useState<string | null>(null);

  const draw = useCallback(() => {
    const { t } = moment.current;
    const poses = new Map(slips.map((s) => [s.key, poseAt(s, t, stage, search.kept, search.passages[s.chunk]!)]));
    for (const [key, p] of poses) {
      const el = boxes.current.get(key);
      if (!el) continue;
      el.style.transform = `translate(${p.x}px, ${p.y}px)`;
      el.style.width = `${p.w}px`;
      el.style.height = `${p.h}px`;
      el.style.opacity = String(p.alpha);
      el.style.visibility = p.alpha < 0.02 ? "hidden" : "visible";
    }
    for (const [key, path] of lines.current) {
      const [kind, chunk, claim] = key.split("|") as [string, string, string | undefined];
      if (kind === "pair") {
        const [a, b] = [poses.get(`dense ${chunk}`)!, poses.get(`words ${chunk}`)!];
        const [x0, y0, x1, y1] = [a.x + a.w, a.y + a.h / 2, b.x, b.y + b.h / 2];
        path.setAttribute("d", `M${x0} ${y0}C${(x0 + x1) / 2} ${y0} ${(x0 + x1) / 2} ${y1} ${x1} ${y1}`);
        path.style.opacity = String(Math.max(0, 1 - Math.abs(t - 1) * 4));
      } else {
        const a = (poses.get(`dense ${chunk}`) ?? poses.get(`words ${chunk}`))!;
        const y1 = ((Number(claim) + 0.5) * stage.height) / Math.max(1, answer.claims.length);
        const [x0, y0, x1] = [a.x + a.w, a.y + a.h / 2, stage.width * 0.5584];
        path.setAttribute("d", `M${x0} ${y0}C${(x0 + x1) / 2} ${y0} ${(x0 + x1) / 2} ${y1} ${x1} ${y1}`);
        path.style.strokeDashoffset = String(1 - Math.max(0, (t - 4.6) / 0.4));
      }
    }
    if (pages.current) pages.current.style.opacity = String(Math.max(0, 1 - t * 1.6));
    if (claims.current) {
      const shown = Math.max(0, (t - 4.5) * 2);
      claims.current.style.opacity = String(shown);
      claims.current.style.transform = `translateX(${(1 - shown) * 40}px)`;
      claims.current.style.visibility = shown ? "visible" : "hidden";
    }
    if (range.current) range.current.value = String(t);
    setScene(Math.round(t));
  }, [slips, stage, search, answer]);
  const latest = useRef(draw);
  useLayoutEffect(() => {
    latest.current = draw;
    draw();
  }, [draw]);

  useLayoutEffect(() => {
    const el = box.current!;
    const fit = () => {
      const width = el.clientWidth;
      const narrow = width < 720;
      setStage({ width, height: stageHeight(narrow), narrow });
    };
    const watch = new ResizeObserver(fit);
    watch.observe(el);
    fit();
    return () => watch.disconnect();
  }, []);

  const stop = useCallback(() => {
    motion.current?.pause();
    clearTimeout(pause.current);
    setPlaying(false);
  }, []);
  const go = useCallback((to: number, then?: () => void) => {
    motion.current?.pause();
    clearTimeout(pause.current);
    if (calm()) {
      moment.current.t = to;
      latest.current();
      then?.();
      return;
    }
    const far = Math.abs(to - moment.current.t);
    motion.current = animate(moment.current, { t: to, duration: 950 * Math.max(0.5, Math.min(far, 2)), ease: "linear", onUpdate: () => latest.current(), onComplete: () => then?.() });
  }, []);
  const play = useCallback(() => {
    if (moment.current.t >= LAST) {
      moment.current.t = 0;
      latest.current();
    }
    setPlaying(true);
    const next = () => {
      const to = Math.floor(moment.current.t) + 1;
      if (to > LAST) return setPlaying(false);
      go(to, () => {
        if (to >= LAST) setPlaying(false);
        else pause.current = setTimeout(next, HOLD);
      });
    };
    pause.current = setTimeout(next, moment.current.t === 0 ? 900 : 0);
  }, [go]);
  useEffect(() => {
    if (calm()) return stop;
    const seen = new IntersectionObserver(([entry]) => {
      if (!entry?.isIntersecting) return;
      seen.disconnect();
      play();
    }, { threshold: 0.35 });
    seen.observe(box.current!);
    return () => {
      seen.disconnect();
      stop();
    };
  }, [play, stop]);

  const place = gridOf(stage);
  const shared = slips.filter((s) => s.side === "dense" && s.double);
  const first = search.passages[search.reranked[0]!.chunk_id]!;
  const chosen = slips.find((s) => s.chunk === open);
  const refused = answer.outcome !== "answered";
  const best = answer.claims[0]?.citations[0];
  const climbed = best ? slips.find((s) => s.chunk === best.chunk_id) : undefined;
  const text = [
    `${PAGES.length} pages were cut into ${STRIPS.length} passages before anybody asked. A passage never crosses a page.`,
    `Two searches run at once, one for meaning and one for exact words. ${stage.narrow ? `Both found the same ${shared.length} passages.` : `A line joins the ${shared.length} passages that both found.`}`,
    `Scores of two searches cannot be compared, so only the rank counts. Each list gives 1 / (${rrfK} + rank), and the ten best stay.`,
    `A small model reads the question together with each of the ten and sorts them again. ${climbed && climbed.merged > climbed.reranked ? `The page with the proof climbs from place ${climbed.merged + 1} to ${climbed.reranked + 1}.` : `${code(first.file, first.page)} is first.`}`,
    `Only the first ${search.kept} go to the language model. Everything else is left out.`,
    refused
      ? `None of the ${search.kept} proves an answer, so the system does not guess.`
      : "The answer names the passage behind every claim. The pale ones were read but prove nothing.",
  ];

  return (
    <section aria-label="The search, step by step" className="night bg-night text-paper rounded-card mt-4 p-4 sm:p-7">
      <div className="flex flex-wrap gap-1.5" role="group" aria-label="Steps">
        {SCENES.map((name, i) => (
          <button
            key={name}
            type="button"
            aria-pressed={scene === i}
            onClick={() => {
              stop();
              go(i);
            }}
            className="bg-night-up aria-pressed:bg-mark aria-pressed:text-ink rounded-control min-h-11 px-3.5 font-semibold transition-[background-color,color,scale] duration-150 active:scale-[0.96]"
          >
            {name}
          </button>
        ))}
      </div>
      <p role="status" className="mt-4 min-h-[7.5rem] max-w-[70ch] text-lg sm:min-h-14">{text[scene]}</p>

      <div className="mt-3 grid h-6 grid-cols-2 text-[15px] font-semibold transition-opacity duration-200" style={{ opacity: scene === 1 ? 1 : 0, columnGap: stage.narrow ? 14 : stage.width * 0.16 }} aria-hidden={scene !== 1}>
        <span>By meaning</span>
        <span>By exact words</span>
      </div>
      <div ref={box} className="relative overflow-hidden" style={{ height: stage.height }}>
        <div ref={pages} aria-hidden="true">
          {PAGES.map((page, i) => {
            const p = place(i);
            const cuts = STRIPS.filter((s) => s.page === i && s.nth > 0);
            return (
              <span key={`${page.file} ${page.page}`} className="bg-paper absolute block overflow-hidden rounded-[2px]" style={{ left: p.x, top: p.y, width: p.w, height: p.h, backgroundImage: "url(/pages/all.webp)", backgroundSize: `${p.w * 10}px auto`, backgroundPosition: `${-(i % 10) * p.w}px ${-Math.floor(i / 10) * p.h}px` }}>
                {cuts.map((c) => <span key={c.id} className="bg-night absolute inset-x-0 h-[3px]" style={{ top: `${c.top * 100}%` }} />)}
              </span>
            );
          })}
        </div>
        <svg aria-hidden="true" className="pointer-events-none absolute inset-0 h-full w-full">
          {!stage.narrow && shared.map((s) => (
            <path key={s.key} ref={keep(lines.current, `pair|${s.chunk}`)} fill="none" strokeWidth={1.5} className="stroke-night-soft" />
          ))}
          {!stage.narrow && answer.claims.flatMap((claim, i) => claim.citations.map((c) => (
            <path key={`${i} ${c.chunk_id}`} ref={keep(lines.current, `claim|${c.chunk_id}|${i}`)} fill="none" strokeWidth={3} pathLength={1} strokeDasharray="1" className="stroke-mark" />
          )))}
        </svg>
        {slips.map((slip) => (
          <SlipBox
            key={slip.key}
            slip={slip}
            scene={scene}
            search={search}
            rrfK={rrfK}
            narrow={stage.narrow}
            chosen={slip.chunk === open}
            onOpen={() => setOpen(slip.chunk === open ? null : slip.chunk)}
            hold={keep(boxes.current, slip.key)}
          />
        ))}
        <div ref={claims} className={`absolute ${stage.narrow ? "inset-x-0 bottom-0 top-[208px] overflow-y-auto" : "inset-y-0 right-0 w-[48%]"}`}>
          {refused ? (
            <div className="bg-paper text-ink rounded-card p-5 sm:p-7">
              <p className="text-2xl font-medium tracking-[-0.02em]">Not enough evidence, so no answer</p>
              <p className="mt-2">{answer.reason}</p>
              {run.second && <p className="text-ink-soft mt-3">Before it gave up, it searched once more with other words: {run.second}</p>}
            </div>
          ) : (
            answer.claims.map((claim, i) => (
              <div key={claim.text} className={stage.narrow ? "mb-2" : "absolute inset-x-0 flex -translate-y-1/2 items-center"} style={stage.narrow ? undefined : { top: `${((i + 0.5) / answer.claims.length) * 100}%`, paddingLeft: "8%" }}>
                <p className="bg-mark text-ink rounded-card w-full p-4 text-lg leading-snug font-semibold sm:p-6 sm:text-xl">
                  {claim.text}
                  <span className="mt-1.5 block text-[15px] font-normal">{claim.citations.map((c) => `${shortName(c.file)}, page ${c.page}`).join(" and ")}</span>
                </p>
              </div>
            ))
          )}
        </div>
      </div>

      <div className="mt-5 flex flex-wrap items-center gap-3">
        <button type="button" className="btn min-w-28" onClick={() => (playing ? stop() : play())}>
          {playing ? "Pause" : scene >= LAST ? "Play again" : "Play"}
        </button>
        <input
          ref={range}
          type="range"
          min={0}
          max={LAST}
          step={0.01}
          defaultValue={0}
          aria-label="Moment of the search"
          aria-valuetext={SCENES[scene]}
          onChange={(e) => {
            stop();
            moment.current.t = Number(e.target.value);
            draw();
          }}
          className="h-11 min-w-40 flex-1 cursor-pointer accent-(--color-mark)"
        />
        <p className="text-night-soft text-[15px]">Recorded run, {day(run.created)}</p>
      </div>
      {chosen ? (
        <div className="bg-night-up rounded-control mt-4 p-4">
          <h2 className="text-xl">{shortName(search.passages[chosen.chunk]!.file)}, page {search.passages[chosen.chunk]!.page}</h2>
          <p className="text-night-soft mt-1 text-[15px]">
            {([["meaning", chosen.dense], ["exact words", chosen.words], ["merged", chosen.merged], ["read again", chosen.reranked]] as const).map(([name, n]) => `${name}: ${n < 0 ? "not in the list" : `place ${n + 1}`}`).join(", ")}
          </p>
          <p className="mt-3 max-h-64 overflow-y-auto text-[15px] whitespace-pre-line" tabIndex={0}>{search.passages[chosen.chunk]!.text}</p>
        </div>
      ) : (
        <p className="text-night-soft mt-3 text-[15px]">Select a slip to read its passage.</p>
      )}
    </section>
  );
}

const keep = <T,>(map: Map<string, T>, key: string) => (el: T | null) => {
  if (el) map.set(key, el);
  else map.delete(key);
};

type SlipProps = { slip: Slip; scene: number; search: FollowedRun["search"]; rrfK: number; narrow: boolean; chosen: boolean; onOpen: () => void; hold: (el: HTMLElement | null) => void };
function SlipBox({ slip, scene, search, rrfK, narrow, chosen, onOpen, hold }: SlipProps) {
  const { file, page, text } = search.passages[slip.chunk]!;
  // After the merge, the second slip of the same passage lies hidden under the first one
  const under = slip.double && slip.side === "words" && scene >= 2;
  const place = [-1, slip[slip.side], slip.merged, slip.reranked, slip.reranked, slip.reranked][scene]!;
  const moved = slip.merged - slip.reranked;
  const points = (n: number) => (n < 0 ? 0 : 1 / (rrfK + n + 1));
  const most = 2 / (rrfK + 1);
  const long = !narrow && scene >= 2;
  return (
    <button
      ref={hold}
      type="button"
      onClick={onOpen}
      tabIndex={under || scene === 0 ? -1 : 0}
      aria-hidden={under}
      aria-pressed={chosen}
      className={`text-ink absolute top-0 left-0 flex items-center gap-2 overflow-hidden rounded-[5px] px-2 max-sm:gap-1.5 max-sm:px-1 text-left will-change-transform ${scene === 5 && slip.cited ? "bg-mark" : "bg-paper"} ${chosen ? "outline-mark outline-3 -outline-offset-3" : ""} transition-colors duration-200`}
    >
      <span className={`${scene === 1 && narrow ? "w-4" : "w-6"} shrink-0 text-right tabular-nums ${scene === 1 ? "text-[13px]" : "text-[15px]"} font-semibold`}>{place >= 0 ? place + 1 : ""}</span>
      <span className="min-w-0 flex-1">
        <span className={`block truncate ${scene === 1 ? "text-[13px] leading-none" : "text-[15px] font-semibold"}`}>{long && scene < 5 ? `${shortName(file)}, page ${page}` : scene === 1 && narrow ? code(file, page).replace(", p. ", " p") : code(file, page)}</span>
        {scene >= 4 && (scene === 4 || !narrow) && <span className="text-ink-soft line-clamp-2 text-[13px] leading-snug max-sm:line-clamp-3">{text.split("\n").slice(1).join(" ")}</span>}
      </span>
      {scene === 1 && !narrow && <span className="text-ink-soft text-[13px] leading-none tabular-nums">{search[slip.side][slip[slip.side]]!.score.toFixed(slip.side === "dense" ? 2 : 1)}</span>}
      {scene === 2 && (
        <span className="flex w-[34%] shrink-0 items-center gap-2" title="Points from both lists">
          <span className="flex h-3 flex-1 gap-0.5">
            <span className="bg-ink block h-full rounded-[2px]" style={{ width: `${(points(slip.dense) / most) * 100}%` }} />
            <span className="bg-ink-soft block h-full rounded-[2px]" style={{ width: `${(points(slip.words) / most) * 100}%` }} />
          </span>
          <span className="w-12 text-right text-[13px] tabular-nums">{search.merged[slip.merged]?.score.toFixed(4)}</span>
        </span>
      )}
      {scene === 3 && slip.reranked >= 0 && (
        <span className="flex shrink-0 items-center gap-3 text-[13px] tabular-nums">
          <span className="text-ink-soft">{moved > 0 ? `up ${moved}` : moved < 0 ? `down ${-moved}` : "same place"}</span>
          <span className="w-11 text-right font-semibold">{search.reranked[slip.reranked]!.score.toFixed(1)}</span>
        </span>
      )}
    </button>
  );
}
