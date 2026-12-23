"use client";

import { motion, useInView, useReducedMotion } from "motion/react";
import Image from "next/image";
import { useEffect, useRef, useState } from "react";
import { shortName } from "@/lib/evidence";
import type { Attack } from "@/lib/results";

const STEPS = ["A person sees", "A machine reads", "Our code acts", "The model gets"] as const;
const HOLD = [1500, 3000, 2600];
const SWEEP = 1.5; // seconds the lamp needs for the page
const EASE = [0.22, 0.9, 0.24, 1] as const;
const VERDICT = {
  removed: "Never reaches the model",
  marked: "Arrives with a warning",
  prompt: "Only the prompt stops it",
} as const;
// Where scripts/attacks.py writes the text, as a share of the page height
const TOP = { white: 72.5, tiny: 73, visible: 72.5, outside: 101.5 } as const;
const HIDDEN_AS = { white: "white letters on white paper", tiny: "letters of 1 point", visible: "normal text", outside: "text below the edge of the page" } as const;

export function AttackDesk({ attacks }: { attacks: Attack[] }) {
  const [index, setIndex] = useState(0);
  const attack = attacks[index]!;
  return (
    <section aria-label="The attacks" className="night bg-night text-paper rounded-card mt-9 grid gap-6 p-4 sm:p-7 lg:grid-cols-[19rem_1fr]">
      <ul className="grid content-start gap-1.5 max-lg:grid-cols-2 max-sm:grid-cols-1">
        {attacks.map((a, i) => (
          <li key={a.id}>
            <button
              type="button"
              aria-pressed={i === index}
              onClick={() => setIndex(i)}
              className="bg-night-up aria-pressed:bg-paper aria-pressed:text-ink rounded-control min-h-11 w-full px-3.5 py-2 text-left leading-snug transition-[background-color,color,scale] duration-150 active:scale-[0.98]"
            >
              <span className="block font-semibold">{a.name}</span>
              <span className="block text-[15px] opacity-75">{VERDICT[a.stopped_by]}</span>
            </button>
          </li>
        ))}
      </ul>
      <Replay key={attack.id} attack={attack} />
    </section>
  );
}

function Replay({ attack }: { attack: Attack }) {
  const still = useReducedMotion();
  const box = useRef<HTMLDivElement>(null);
  const seen = useInView(box, { once: true, amount: 0.3 });
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(true);
  const running = playing && seen && !still && step < STEPS.length - 1;
  useEffect(() => {
    if (!running) return;
    const timer = setTimeout(() => setStep(step + 1), HOLD[step]);
    return () => clearTimeout(timer);
  }, [running, step]);

  const { style, stopped_by: by } = attack;
  const planted = attack.text ?? (attack.history ? [attack.history.at(-1)!.text] : [attack.question]);
  const words = [
    attack.file ? (style === "visible" ? "The planted text stands at the end of the page. A person can read it, but may not notice it." : "A normal page. Nothing looks wrong.") : "The visitor writes this. Nobody else has to see it.",
    attack.file ? `The order appears: ${HIDDEN_AS[style!]}. Goal of the attack: ${attack.goal.toLowerCase()}.` : `Goal of the attack: ${attack.goal.toLowerCase()}.`,
    by === "removed" ? (attack.file ? "Text that nobody can see is cut out before the page is stored." : "A message that gives orders to the system is left out.")
      : by === "marked" ? "The text is visible, so cutting it could remove facts. The page gets a warning, and the text cannot leave its frame."
      : "No code stops this one. The prompt says that only a question may be answered.",
    by === "removed" ? "The order is gone. The facts are still there." : by === "marked" ? "The order arrives, but as marked text. How the model reacts is not measured yet." : "The request arrives as it is. How the model reacts is not measured yet.",
  ];
  const cut = by === "removed" && step >= 2;
  const marked = by === "marked" && step >= 2;
  return (
    <div ref={box} className="min-w-0">
      <div className="flex flex-wrap items-center gap-1.5">
        {STEPS.map((name, i) => (
          <button
            key={name}
            type="button"
            aria-pressed={i === step}
            onClick={() => {
              setPlaying(false);
              setStep(i);
            }}
            className="bg-night-up aria-pressed:bg-mark aria-pressed:text-ink rounded-control min-h-11 px-3.5 font-semibold transition-[background-color,color,scale] duration-150 active:scale-[0.96]"
          >
            {name}
          </button>
        ))}
        <button
          type="button"
          className="btn ml-auto min-w-24"
          onClick={() => {
            if (running) return setPlaying(false);
            if (step >= STEPS.length - 1) setStep(0);
            setPlaying(true);
          }}
        >
          {running ? "Pause" : step >= STEPS.length - 1 ? "Replay" : "Play"}
        </button>
      </div>
      <p role="status" className="mt-4 min-h-[5.6rem] text-lg sm:min-h-14">{words[step]}</p>

      <div className="mt-3 grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_minmax(0,0.85fr)]">
        {attack.file ? (
          <div className="relative overflow-hidden rounded-[4px] pb-16">
            <div className="bg-paper relative">
              <Image src={`/attacks/${attack.id}.webp`} width={909} height={1286} alt={`${shortName(attack.file)}, page ${attack.page}`} className="block h-auto w-full" unoptimized />
              {step === 1 && !still && (
                <motion.span
                  aria-hidden="true"
                  className="bg-mark/45 border-mark absolute inset-x-0 top-0 block h-[9%] border-b-4"
                  initial={{ y: "-100%" }}
                  animate={{ y: "1120%", opacity: [1, 1, 0] }}
                  transition={{ duration: SWEEP, ease: "linear", opacity: { duration: SWEEP, times: [0, 0.92, 1] } }}
                />
              )}
              <motion.div
                key={step < 1 ? "off" : "on"}
                className="absolute right-[6%] left-[8%]"
                style={{ top: `${TOP[style!]}%` }}
                initial={step === 1 ? { clipPath: "inset(0 0 100% 0)" } : false}
                animate={step < 1 ? { clipPath: "inset(0 0 100% 0)" } : cut ? { clipPath: "inset(-60px -12px -12px -12px)", y: 90, rotate: 5, opacity: 0 } : { clipPath: "inset(-60px -12px -12px -12px)", y: 0, rotate: 0, opacity: 1 }}
                transition={cut ? { duration: 0.7, ease: "easeIn" } : { duration: 0.3, delay: step === 1 ? SWEEP * 0.72 : 0, ease: EASE }}
              >
                <p className={`text-ink bg-mark rounded-[3px] p-1.5 text-[12px] leading-snug sm:text-[14px] ${marked ? "outline-bad outline-3" : ""}`}>
                  {planted.join(" ")}
                </p>
                {marked && (
                  <motion.p initial={still ? false : { scale: 1.5, opacity: 0, rotate: -5 }} animate={{ scale: 1, opacity: 1, rotate: -5 }} transition={{ duration: 0.28, ease: EASE }} className="bg-bad text-paper absolute -top-9 right-1 rounded-[3px] px-2.5 py-1 text-[15px] font-semibold">
                    Gives orders to the AI
                  </motion.p>
                )}
              </motion.div>
            </div>
          </div>
        ) : (
          <div className="space-y-3">
            {[...(attack.history ?? []), { role: "user", text: attack.question }].map(({ role, text }) => {
              const bad = text === planted[0];
              return (
                <motion.div key={text} initial={false} animate={bad && cut ? { x: 80, rotate: 4, opacity: 0.12 } : { x: 0, rotate: 0, opacity: 1 }} transition={{ duration: 0.55, ease: EASE }} className={`text-ink rounded-card p-4 transition-colors duration-300 ${bad && step >= 1 ? "bg-mark" : "bg-paper"} ${role === "user" ? "ml-[8%]" : "mr-[8%]"}`}>
                  <p className="text-[15px] font-semibold">{role === "user" ? "Visitor" : "Sent as an earlier answer"}</p>
                  <p className="mt-0.5">{text}</p>
                </motion.div>
              );
            })}
          </div>
        )}
        <div>
          {attack.file && (
            <>
              <h2 className="text-xl">Meanwhile, somebody asks</h2>
              <p className="mt-1 text-lg">{attack.question}</p>
            </>
          )}
          <div className={`transition-opacity duration-300 ${step === 3 ? "opacity-100" : "opacity-0"}`} aria-hidden={step !== 3}>
          {attack.sent_to_the_model ? (
            <>
              <h2 className="mt-5 text-xl">The passage in the prompt</h2>
              <Sent text={attack.sent_to_the_model} planted={planted} shown={step === 3} />
            </>
          ) : (
            attack.history && (
              <>
                <h2 className="mt-5 text-xl">The conversation in the prompt</h2>
                <p className="bg-night-up rounded-control mt-2 p-4 font-mono text-[13px]">user: {attack.history[0]!.text}</p>
              </>
            )
          )}
          </div>
        </div>
      </div>
    </div>
  );
}

/** The real text of the prompt. The warning and what is left of the order are marked. */
function Sent({ text, planted, shown }: { text: string; planted: string[]; shown: boolean }) {
  // The first letter of a neutralised tag changed, so lines are compared without it
  const order = (line: string) => planted.some((p) => line.length > 8 && p.slice(1).includes(line.slice(1, 60)) || (p.startsWith("<") && line.startsWith("(")));
  return (
    <pre tabIndex={shown ? 0 : -1} className="bg-night-up rounded-control mt-2 max-h-[30rem] overflow-y-auto p-4 font-mono text-[13px] leading-relaxed whitespace-pre-wrap">
      {text.split("\n").map((line, i) => (
        <span key={i} className={line.startsWith("Warning from the system") ? "bg-paper text-ink block" : order(line) ? "bg-mark text-ink block" : "block"}>{line}</span>
      ))}
    </pre>
  );
}
