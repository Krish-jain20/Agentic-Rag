"use client";

import { AnimatePresence, motion } from "motion/react";
import Link from "next/link";
import { type ReactNode, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Archive, type Verdict } from "@/components/archive/archive";
import { FILES, PAGES, type Region, STRIPS } from "@/lib/archive/layout";
import { findsOf, useMarks } from "@/lib/archive/use-marks";
import { shortName } from "@/lib/evidence";
import { describe } from "@/lib/graph";
import { totalSeconds, withoutQueue } from "@/lib/timing";
import type { Example } from "@/lib/types";
import { useRun } from "@/lib/use-run";
import { answerText, day, passagesIn } from "@/lib/words";

const NOTHING = { found: [], used: [] };
const GLIDE = [0.22, 0.9, 0.24, 1] as const;

const region = (width: number, height: number): Region =>
  width < 1024
    ? { x: width / 2, y: height * 0.29, w: width * 0.86, h: height * 0.42 }
    : { x: width * 0.72, y: height * 0.53, w: Math.min(width * 0.5, 860), h: height * 0.84 };

/** The map and the five passages are shown by night, so the found pages shine. */
const night = (scene: number) => Math.min(1, Math.max(0, (scene - 1.35) * 4, 0)) * Math.min(1, Math.max(0, (3.6 - scene) * 4));

type Exam = { correct: string; refusals: string; file: string } | null;

/** The page is one scene. Scrolling moves the same 112 passages from step to step. */
export function Story({ examples, verdicts, exam }: { examples: Example[]; verdicts: Verdict[]; exam: Exam }) {
  const [index, setIndex] = useState(0);
  const { desk, play, cancel } = useRun();
  const scene = useRef(0);
  const story = useRef<HTMLDivElement>(null);
  const example = examples[index];
  const run = example?.run;
  const full = useMemo(() => (run && example ? { ...findsOf(run), questionId: example.id } : undefined), [run, example]);
  const marks = useMarks(run);

  useEffect(() => {
    // A scene changes between two texts and is quiet while a text is read
    const read = () => {
      const steps = [...(story.current?.querySelectorAll<HTMLElement>("[data-step]") ?? [])];
      const line = innerHeight * 0.5;
      let value = 0;
      steps.forEach((step, i) => {
        const box = step.getBoundingClientRect();
        const middle = box.top + box.height / 2;
        const arrived = Math.min(1, Math.max(0, (line + innerHeight * 0.72 - middle) / (innerHeight * 0.62)));
        if (i > 0 && arrived > 0) value = i - 1 + arrived;
      });
      scene.current = value;
    };
    read();
    addEventListener("scroll", read, { passive: true });
    addEventListener("resize", read);
    return () => {
      removeEventListener("scroll", read);
      removeEventListener("resize", read);
    };
  }, []);

  // The first run starts by itself, unless the visitor is faster or wants no motion
  const greeted = useRef(false);
  useEffect(() => {
    if (!example || greeted.current || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const timer = setTimeout(() => {
      if (!greeted.current && scrollY < 80) play(example);
      greeted.current = true;
    }, 2300);
    return () => clearTimeout(timer);
  }, [example, play]);

  const choose = useCallback(
    (step: number) => {
      greeted.current = true;
      cancel();
      setIndex((i) => (i + step + examples.length) % examples.length);
    },
    [cancel, examples.length],
  );

  if (!example || !run || !full) return <p className="p-10">No recorded runs yet.</p>;
  const active = desk.phase === "idle" ? null : desk;
  const live = !active ? NOTHING : { found: passagesIn(active.events).map((p) => p.chunk_id), used: active.phase === "done" ? full.used : [] };
  const pages = new Set(run.answer?.claims.flatMap((c) => c.citations.map((s) => `${s.file} ${s.page}`))).size;
  const answered = run.answer?.outcome === "answered";

  return (
    <div ref={story} className="relative -mt-[64px] bg-(--ground) text-(--print)">
      <div className="sticky top-0 h-dvh overflow-hidden">
        <Archive scene={scene} region={region} live={live} full={full} marks={marks} verdicts={verdicts} night={night} className="h-full w-full" />
      </div>
      <div className="relative z-10 -mt-[100dvh]">
        <Step first>
          <h1 className="text-[clamp(2.5rem,min(5.4vw,8.4vh),5.4rem)]">Ask {PAGES.length} pages. See the one that answers.</h1>
          <p className="mt-5 max-w-[46ch] text-lg">
            Agents search a company&rsquo;s documents, calculate when needed and point to the exact line. If nothing proves an
            answer, they say so.
          </p>
          <div className="card text-ink mt-7 max-w-[560px] p-2">
            <div className="p-3 pb-2">
              <p className="text-ink-soft text-[15px]">Recorded run, {day(example.created)}</p>
              <div className="relative mt-1 min-h-[5.2rem]">
                <AnimatePresence mode="popLayout" initial={false}>
                  <motion.p
                    key={example.id}
                    initial={{ opacity: 0, y: 18 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -18 }}
                    transition={{ duration: 0.32, ease: GLIDE }}
                    className="text-xl leading-snug font-semibold tracking-[-0.015em] text-balance"
                  >
                    {run.full_question}
                  </motion.p>
                </AnimatePresence>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <button type="button" className="btn w-11 px-0" aria-label="Previous question" onClick={() => choose(-1)}><Arrow back /></button>
              <button type="button" className="btn w-11 px-0" aria-label="Next question" onClick={() => choose(1)}><Arrow /></button>
              <button type="button" className="btn btn-main ml-auto" onClick={() => {
                  greeted.current = true;
                  play(example, active?.phase === "running");
                }}>
                {active?.phase === "running" ? "Skip to the answer" : active ? "Run it again" : "Run this question"}
              </button>
            </div>
            <AnimatePresence initial={false}>
              {active && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: "auto", opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  transition={{ duration: 0.38, ease: GLIDE }}
                  className="overflow-hidden"
                >
                  <div role="status" className="bg-paper-shade mt-2 rounded-[10px] p-4">
                    {active.phase === "running" ? (
                      <p className="flex items-center gap-3">
                        <span className="bg-mark block size-3 rounded-full" />
                        {describe(active.events.at(-1))}
                      </p>
                    ) : (
                      <>
                        <p className="text-lg leading-snug font-semibold">{answered ? answerText(run) : "Not enough evidence, so no answer."}</p>
                        <p className="text-ink-soft mt-1.5 text-[15px]">
                          {answered ? [...new Set(run.answer?.claims.flatMap((c) => c.citations.map((s) => `${shortName(s.file)}, page ${s.page}`)))].join(" and ") : run.answer?.reason}
                        </p>
                        <p className="text-ink-soft mt-1.5 text-[15px]">
                          {totalSeconds(withoutQueue(run)).toFixed(1)} seconds, {run.calls.length} model calls. Scroll to see how it went.
                        </p>
                      </>
                    )}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </Step>

        <Step>
          <h2 className="text-[clamp(2rem,3.9vw,3.6rem)]">Every page is cut into passages</h2>
          <p>
            {FILES.length} documents become {STRIPS.length} passages. A passage never crosses a page, so each source stays exact.
          </p>
        </Step>
        <Step>
          <h2 className="text-[clamp(2rem,3.9vw,3.6rem)]">Passages with a similar meaning lie together</h2>
          <p>
            A small local model turns every passage into 384 numbers. This map flattens them to two, so distances are a guide.
            The yellow point is the question.
          </p>
          <p className="font-semibold">{run.full_question}</p>
        </Step>
        <Step>
          <h2 className="text-[clamp(2rem,3.9vw,3.6rem)]">The question pulls out five</h2>
          <p>These are the closest passages of the recorded run, in order. The small number says how close each one is.</p>
        </Step>
        <Step>
          <h2 className="text-[clamp(2rem,3.9vw,3.6rem)]">
            {answered ? (pages === 1 ? "One page proves the answer" : `${["", "", "Two", "Three", "Four", "Five"][pages]} pages prove the answer together`) : "None of them proves an answer"}
          </h2>
          <p className="text-xl leading-snug font-semibold">{answerText(run)}</p>
          {run.answer?.calculation && <p>The model wrote a small program for this. It ran in a sealed sandbox, with inputs checked against these pages.</p>}
          {!answered && <p>So the system says that it does not know. It does not guess.</p>}
        </Step>
        <Step>
          <h2 className="text-[clamp(2rem,3.9vw,3.6rem)]">Then it sat an exam</h2>
          {exam ? (
            <>
              <p>
                <strong className="text-xl">{exam.correct} right</strong>, checked by code. It refused {exam.refusals} questions that no
                document answers. The pale tiles are not measured yet.
              </p>
              <p className="flex flex-wrap gap-2 pt-2">
                <Link href="/proof" className="btn btn-main">See every question</Link>
                <Link href="/ask" className="btn">Ask your own</Link>
              </p>
              <p className="text-ink-soft font-mono text-[13px] break-all">evals/results/{exam.file}</p>
            </>
          ) : (
            <p>Not measured yet</p>
          )}
        </Step>
      </div>
    </div>
  );
}

function Step({ first = false, children }: { first?: boolean; children: ReactNode }) {
  return (
    <section
      data-step
      className={`mx-auto flex max-w-[1320px] flex-col px-4 sm:px-[3vw] lg:justify-center lg:pt-0 min-[87.5rem]:px-0 ${first ? "min-h-dvh justify-end pt-[50dvh] pb-6 lg:pt-20 lg:pb-6" : "min-h-[150dvh] justify-center"}`}
    >
      {first ? (
        <div className="lg:max-w-[44%]">{children}</div>
      ) : (
        <div className="max-lg:bg-paper max-lg:text-ink max-lg:rounded-card max-lg:shadow-far mt-[46dvh] space-y-4 text-lg max-lg:p-5 lg:mt-0 lg:max-w-[36%]">{children}</div>
      )}
    </section>
  );
}

function Arrow({ back = false }: { back?: boolean }) {
  return (
    <svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true" className={back ? "-scale-x-100" : ""}>
      <path d="M4 10h12M11 5l5 5-5 5" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
