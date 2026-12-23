/** Where every slip of a search lies in each scene. Pure geometry, so every moment between two scenes is defined. */
import { pageIndex } from "./archive/layout.ts";
import type { Answer } from "./types.ts";

type Place = { chunk_id: string; score: number };
export type Search = {
  query: string;
  dense: Place[];
  words: Place[];
  merged: Place[];
  reranked: Place[];
  kept: number;
  same_as_recorded: boolean;
  passages: Record<string, { file: string; page: number; text: string }>;
};
export type FollowedRun = { id: string; created: string; question: string; answer: Answer; search: Search; second: string | null };

export const SCENES = ["Cut", "Search twice", "Merge", "Read again", "Keep five", "Answer"] as const;
export type Side = "dense" | "words";
export type Slip = {
  key: string;
  chunk: string;
  side: Side;
  /** Places count from 0. -1: not in this list */
  dense: number;
  words: number;
  merged: number;
  reranked: number;
  cited: boolean;
  double: boolean; // the other list found it too
};
export type Pose = { x: number; y: number; w: number; h: number; alpha: number };
export type Stage = { width: number; height: number; narrow: boolean };

export function slipsOf({ search, answer }: Pick<FollowedRun, "search" | "answer">): Slip[] {
  const at = (list: Place[], id: string) => list.findIndex((p) => p.chunk_id === id);
  const cited = new Set(answer.claims.flatMap((c) => c.citations.map((s) => s.chunk_id)));
  return (["dense", "words"] as const).flatMap((side) =>
    search[side].map(({ chunk_id: chunk }) => {
      const [dense, words] = [at(search.dense, chunk), at(search.words, chunk)];
      return {
        key: `${side} ${chunk}`, chunk, side, dense, words,
        merged: at(search.merged, chunk),
        reranked: at(search.reranked, chunk),
        cited: cited.has(chunk),
        double: dense >= 0 && words >= 0,
      };
    }),
  );
}

export const stageHeight = (narrow: boolean) => (narrow ? 580 : 620);

/** The 85 pages side by side. Every slip starts on its own page. */
export function gridOf({ width, height, narrow }: Stage) {
  const [columns, rows] = narrow ? [11, 8] : [17, 5];
  const step = Math.min(width / columns, height / rows / 1.46);
  const left = (width - step * columns) / 2;
  return (index: number) => ({ x: left + (index % columns) * step, y: Math.floor(index / columns) * step * 1.46, w: step * 0.86, h: step * 0.86 * Math.SQRT2 });
}

export function pose(slip: Slip, scene: number, stage: Stage, kept: number, page: { file: string; page: number }): Pose {
  const { width, height, narrow } = stage;
  const gone = (from: Pose): Pose => ({ ...from, y: from.y + 26, alpha: 0 });
  if (scene === 0) return { ...gridOf(stage)(pageIndex(page.file, page.page)), alpha: 0 };
  if (scene === 1) {
    const gap = narrow ? 14 : width * 0.16;
    const w = (width - gap) / 2;
    const row = height / 20;
    return { x: slip.side === "dense" ? 0 : w + gap, y: slip[slip.side] * row, w, h: row - 3, alpha: 1 };
  }
  const list = (place: number, of: number): Pose => ({ x: 0, y: (place * height) / of, w: width, h: height / of - 8, alpha: 1 });
  if (scene === 2) return slip.merged < 0 ? gone(pose(slip, 1, stage, kept, page)) : list(slip.merged, 10);
  if (slip.merged < 0) return pose(slip, 2, stage, kept, page);
  if (scene === 3) return list(slip.reranked, 10);
  if (scene === 4) return slip.reranked < kept ? list(slip.reranked, kept) : gone(list(slip.reranked, 10));
  if (slip.reranked >= kept) return pose(slip, 4, stage, kept, page);
  const still = slip.cited ? 1 : 0.42;
  return narrow
    ? { x: 0, y: slip.reranked * 40, w: width, h: 35, alpha: still }
    : { x: 0, y: (slip.reranked * height) / kept, w: width * 0.4, h: height / kept - 8, alpha: still };
}

const glide = (t: number) => (t < 0.5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2);
export function poseAt(slip: Slip, t: number, stage: Stage, kept: number, page: { file: string; page: number }): Pose {
  const from = Math.min(SCENES.length - 1, Math.floor(t));
  const a = pose(slip, from, stage, kept, page);
  const part = t - from;
  if (part <= 0) return a;
  const b = pose(slip, from + 1, stage, kept, page);
  const k = glide(part);
  const mix = (key: keyof Pose) => a[key] + (b[key] - a[key]) * k;
  // Slips leave their page visible at once, so the eye can follow them
  return { x: mix("x"), y: mix("y"), w: mix("w"), h: mix("h"), alpha: from === 0 ? Math.min(1, part * 5) : mix("alpha") };
}

/** "POL-RET-014 v1, page 2": short enough for a phone. */
export function code(file: string, page: number): string {
  const version = /_v(\d)/.exec(file);
  return `${file.replace(/\.pdf$/, "").split("_")[0]}${version ? ` v${version[1]}` : ""}, p. ${page}`;
}
