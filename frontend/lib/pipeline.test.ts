import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { code, poseAt, SCENES, type Search, slipsOf } from "./pipeline.ts";
import type { Answer } from "./types.ts";

const read = (path: string) => JSON.parse(readFileSync(new URL(`../../evals/${path}`, import.meta.url), "utf8"));
const { questions } = read(`results/${read("website.json").ranks}`) as { questions: { id: string; searches: Search[] }[] };
const none: Answer = { outcome: "not_enough_evidence", claims: [], reason: "", calculation: null };

for (const width of [1200, 311]) {
  test(`no slip leaves the stage and no two lie on each other at ${width} px`, () => {
    const stage = { width, height: 600, narrow: width < 720 };
    for (const { searches } of questions) {
      const search = searches[0]!;
      const slips = slipsOf({ search, answer: none });
      for (let scene = 1; scene < SCENES.length; scene++) {
        const places = new Map<string, string>();
        for (const slip of slips) {
          const p = poseAt(slip, scene, stage, search.kept, search.passages[slip.chunk]!);
          if (!p.alpha) continue;
          assert.ok(p.x >= 0 && p.x + p.w <= width + 0.01 && p.y >= 0 && p.y + p.h <= 600, `${slip.key} in scene ${scene}`);
          const place = `${p.x} ${p.y}`;
          // Only the two slips of the same passage come together
          assert.ok((places.get(place) ?? slip.chunk) === slip.chunk);
          places.set(place, slip.chunk);
        }
        assert.equal(places.size, [0, new Set(slips.map((s) => s.key)).size, 10, 10, 5, 5][scene]);
      }
    }
  });
}

test("every merged passage comes from a list that is on the screen", () => {
  for (const { searches } of questions) {
    const slips = slipsOf({ search: searches[0]!, answer: none });
    for (const { chunk_id } of searches[0]!.merged) assert.ok(slips.some((s) => s.chunk === chunk_id && s.merged >= 0));
  }
});

test("short names keep the version", () => {
  assert.equal(code("POL-RET-014_returns-policy_v1-2023.pdf", 2), "POL-RET-014 v1, p. 2");
  assert.equal(code("HBK-SUP_support-handbook.pdf", 4), "HBK-SUP, p. 4");
});
