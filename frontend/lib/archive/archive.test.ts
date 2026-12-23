import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { between, cut, drawer, PAGES, proof, ranked, STRIPS, tiles } from "./layout.ts";
import { type Line, linesOf, proofUnits } from "./marks.ts";
import type { Run } from "../types.ts";

const site = JSON.parse(readFileSync("../evals/website.json", "utf8")).examples as { file: string; ids: string[] };
const saved = JSON.parse(readFileSync(`../evals/results/${site.file}`, "utf8")).questions as { id: string; run: Run }[];
const runs = saved.filter((q) => site.ids.includes(q.id)).map((q) => q.run);
const region = { x: 0, y: 0, w: 700, h: 700 };

test("the pieces are exactly the passages of the real pages", () => {
  const report = JSON.parse(readFileSync("../data/chunk_report.json", "utf8"));
  assert.equal(STRIPS.length, report.chunks);
  assert.equal(PAGES.length, report.pages);
  assert.ok(STRIPS.every((s) => s.bottom > s.top));
});

test("every scene moves the same pieces and only finite numbers come out", () => {
  const finds = { found: STRIPS.slice(3, 8).map((s) => s.id), used: [STRIPS[4]!.id] };
  const scenes = [drawer(region, finds), cut(region), ranked(region, finds), proof(region, finds), tiles(region)];
  for (const scene of scenes) assert.equal(scene.poses.length, STRIPS.length);
  for (const p of between(scenes[0]!, scenes[1]!, 0.4).poses) assert.ok(Object.values(p).every(Number.isFinite));
});

test("every cited passage of the shown runs has marked lines on its real page", () => {
  for (const run of runs) {
    for (const passage of run.passages) {
      for (const unit of proofUnits(passage, run.answer!)) {
        const lines = JSON.parse(readFileSync(`public/pages/${passage.file.replace(".pdf", "")}-${passage.page}.json`, "utf8")) as Line[];
        const boxes = linesOf(unit, lines);
        assert.ok(boxes.length >= 1 && boxes.length <= 4, `${passage.chunk_id}: ${boxes.length} lines for "${unit}"`);
      }
    }
  }
});

test("a conclusion marks the facts it rests on, not a sentence that only looks similar", () => {
  const run = runs.find((r) => r.question.includes("sofa"))!;
  const passage = run.passages.find((p) => p.file.startsWith("AGR-PRM") && p.page === 1)!;
  const last = run.answer!.claims.length - 1;
  assert.deepEqual(proofUnits(passage, run.answer!, last), ["The premium commission is 11% of the item price."]);
});
