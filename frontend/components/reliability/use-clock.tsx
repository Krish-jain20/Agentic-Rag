"use client";

import { type AnimationPlaybackControls, animate, useInView, useMotionValue, useMotionValueEvent, useReducedMotion } from "motion/react";
import { useCallback, useEffect, useRef, useState } from "react";

const FAST = 4;

/** Plays a saved run on its real clock, once it is seen. Put `box` on the section and show `controls` in it. */
export function useClock(total: number) {
  const still = useReducedMotion();
  const box = useRef<HTMLElement>(null);
  const seen = useInView(box, { once: true, amount: 0.4 });
  const now = useMotionValue(0);
  const clock = useRef<AnimationPlaybackControls | null>(null);
  const [speed, setSpeed] = useState(FAST);
  const [playing, setPlaying] = useState(false);
  const [moment, setMoment] = useState(0);
  useMotionValueEvent(now, "change", setMoment);

  const stop = useCallback(() => {
    clock.current?.stop();
    setPlaying(false);
  }, []);
  const play = useCallback(
    (rate: number) => {
      clock.current?.stop();
      if (now.get() >= total) now.set(0);
      setPlaying(true);
      clock.current = animate(now, total, { duration: (total - now.get()) / 1000 / rate, ease: "linear", onComplete: () => setPlaying(false) });
    },
    [now, total],
  );
  useEffect(() => {
    if (!seen) return;
    if (still) now.set(total);
    else play(FAST);
    return () => clock.current?.stop();
  }, [seen, still, now, play, total]);

  const controls = (
    <div className="flex flex-wrap items-center gap-3">
      <button type="button" className="btn min-w-28" onClick={() => (playing ? stop() : play(speed))}>
        {playing ? "Pause" : moment >= total ? "Play again" : "Play"}
      </button>
      <button
        type="button"
        className="bg-night-up rounded-control min-h-11 px-4 font-semibold transition-[scale] duration-150 active:scale-[0.96]"
        onClick={() => {
          const next = speed === FAST ? 1 : FAST;
          setSpeed(next);
          if (playing) play(next);
        }}
      >
        {speed === FAST ? "4 times faster" : "Real speed"}
      </button>
      <input
        type="range"
        min={0}
        max={total}
        step={10}
        value={moment}
        aria-label="Moment of the run"
        aria-valuetext={`${(moment / 1000).toFixed(1)} seconds`}
        onChange={(e) => {
          stop();
          const value = Number(e.target.value);
          now.set(value > total - 10 ? total : value);
        }}
        className="h-11 min-w-48 flex-1 cursor-pointer accent-(--color-mark)"
      />
    </div>
  );
  return { box, now, moment, controls };
}
