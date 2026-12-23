"use client";

import { useState } from "react";
import type { FollowedRun } from "@/lib/pipeline";
import { Player } from "./player";

export function Followed({ runs, rrfK }: { runs: FollowedRun[]; rrfK: number }) {
  const [index, setIndex] = useState(0);
  const run = runs[index];
  if (!run) return <p className="mt-8">No recorded runs yet.</p>;
  return (
    <>
      <ul className="mt-8 grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
        {runs.map((r, i) => (
          <li key={r.id}>
            <button
              type="button"
              aria-pressed={i === index}
              onClick={() => setIndex(i)}
              className="bg-paper rounded-control shadow-near aria-pressed:bg-night aria-pressed:text-paper h-full min-h-11 w-full p-3.5 text-left leading-snug font-semibold transition-[background-color,color,scale] duration-150 active:scale-[0.98]"
            >
              {r.question}
            </button>
          </li>
        ))}
      </ul>
      <Player key={run.id} run={run} rrfK={rrfK} />
    </>
  );
}
