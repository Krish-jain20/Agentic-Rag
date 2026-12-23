import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { between, cut, cutAt, drawer, PAGES, proof, ranked, STRIPS, tiles } from "./layout.ts";
import { type Line, linesOf, proofUnits, spotOf } from "./marks.ts";
import type { Run } from "../types.ts";

type Saved = { id: string; run: Run }[];
const groups = JSON.parse(readFileSync("../evals/website.json", "utf8")).examples as { file: string; ids: string[] }[];
const runs = groups.flatMap(({ file, ids }) => {
  const saved = JSON.parse(readFileSync(`../evals/results/${file}`, "utf8")).questions as Saved;
  return saved.filter((q) => ids.includes(q.id)).map((q) => q.run);
});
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

test("the blade opens a page only after it has passed the cut", () => {
  const [whole, open] = [cut(region, true), cut(region)];
  assert.deepEqual(cutAt(whole, open, -9999), whole);
  assert.deepEqual(cutAt(whole, open, 9999), open);
  const half = cutAt(whole, open, 0);
  STRIPS.forEach((s, i) => {
    const page = half.poses.filter((_, n) => STRIPS[n]!.page === s.page);
    assert.equal(new Set(page.map((p) => p.roll === 0)).size, 1, `page ${s.page} is only half open`);
    if (s.nth && whole.poses[i]!.y < -100) assert.equal(half.poses[i], open.poses[i]);
  });
});

test("a number flies from its printed place, and only when that place is certain", () => {
  const inputs = runs.flatMap((r) => r.answer?.calculation?.inputs ?? []);
  assert.ok(inputs.length > 0);
  for (const { value, file, page } of inputs) {
    const lines = JSON.parse(readFileSync(`public/pages/${file.replace(".pdf", "")}-${page}.json`, "utf8")) as Line[];
    const printed = lines.filter((l) => l[4].includes(value.toLocaleString("en-GB")));
    assert.ok(printed.length > 0, `${value} is not on ${file} page ${page}`);
    const spot = spotOf(value, lines);
    if (spot) assert.ok(printed.some((l) => l[1] === spot.y && spot.x >= l[0] && spot.x < l[2]));
  }
  assert.equal(spotOf(7, [[0, 0, 1, 1, "7 and 7"]]), null);
});
