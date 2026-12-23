import assert from "node:assert/strict";
import { test } from "node:test";
import { graphState, walked } from "./graph.ts";
import type { StepEvent, StepName } from "./types.ts";

const both = (...names: StepName[]): StepEvent[] =>
  names.flatMap((name) => (["start", "end"] as const).map((kind) => ({ kind, name, detail: {} })));

test("nothing is lit before the first event", () => {
  const { nodes, path } = graphState([], null);
  assert.ok(Object.values(nodes).every((s) => s === "waiting"));
  assert.deepEqual(path, []);
});

test("the running step is active and finished steps are done", () => {
  const { nodes } = graphState([...both("rewrite", "route"), { kind: "start", name: "search", detail: {} }], null);
  assert.equal(nodes.route, "done");
  assert.equal(nodes.search, "active");
  assert.equal(nodes.write_code, "waiting");
});

test("a retry is counted and unused agents are marked as skipped", () => {
  const events = both("rewrite", "route", "search", "write_code", "run_code", "write_code", "run_code", "write_answer");
  const { nodes, path, retries } = graphState(events, "answered");
  assert.equal(retries, 1);
  assert.equal(nodes.refused, "skipped");
  assert.ok(walked(path, ["run_code", "write_answer"]));
  assert.ok(!walked(path, ["search", "write_answer"]));
});

test("the claim check is part of the path, and older runs without it still work", () => {
  const events = both("rewrite", "route", "search", "write_answer");
  assert.equal(graphState(events, "answered").nodes.check_claims, "skipped");
  const { path } = graphState([...events, ...both("check_claims")], "answered");
  assert.ok(walked(path, ["write_answer", "check_claims"]));
});

test("an out-of-scope question goes from the router to the refusal", () => {
  const { path } = graphState(both("rewrite", "route"), "not_enough_evidence");
  assert.ok(walked(path, ["route", "refused"]));
});
