"use client";

import { useEffect, useState } from "react";
import type { Run } from "../types.ts";
import { pageIndex } from "./layout.ts";
import { type Box, linesOf, loadLines, proofUnits } from "./marks.ts";

/** The marked lines of every cited page, by page. With `claim`, only the proof of that claim. */
export function useMarks(run: Run | undefined, claim?: number | null): Record<string, Box[]> {
  const [marks, setMarks] = useState<{ of?: Run; claim?: number | null; boxes: Record<string, Box[]> }>({ boxes: {} });
  useEffect(() => {
    if (!run?.answer || claim === null) return;
    let gone = false;
    const answer = run.answer;
    void Promise.all(
      run.passages.map(async (passage) => {
        const units = proofUnits(passage, answer, claim);
        if (!units.length) return null;
        const lines = await loadLines(passage.file, passage.page);
        return [pageIndex(passage.file, passage.page), units.flatMap((u) => linesOf(u, lines))] as const;
      }),
    ).then((found) => {
      if (gone) return;
      const boxes: Record<string, Box[]> = {};
      for (const entry of found) if (entry) boxes[entry[0]] = [...(boxes[entry[0]] ?? []), ...entry[1]];
      setMarks({ of: run, claim, boxes });
    });
    return () => {
      gone = true;
    };
  }, [run, claim]);
  return marks.of === run && marks.claim === claim ? marks.boxes : {};
}

export function findsOf(run: Run): { found: string[]; used: string[]; scores: number[] } {
  const cited = new Set(run.answer?.claims.flatMap((c) => c.citations.map((s) => s.chunk_id)));
  return {
    found: run.passages.map((p) => p.chunk_id),
    used: run.passages.filter((p) => cited.has(p.chunk_id)).map((p) => p.chunk_id),
    scores: run.passages.map((p) => p.score),
  };
}
