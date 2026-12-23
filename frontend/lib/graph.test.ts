import assert from "node:assert/strict";
import { test } from "node:test";
import { graphState, planOf, walked } from "./graph.ts";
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
  assert.equal(nodes.plan, "done");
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
  assert.ok(walked(path, ["plan", "refused"]));
});

test("a second search belongs to the same part", () => {
  const events = both("plan", "search", "write_answer", "better_query", "search", "write_answer").map((e) =>
    e.name === "plan" ? { ...e, detail: { steps: [] } } : e,
  );
  assert.equal(planOf(events).proven.length, 1);
  const { nodes, path } = graphState(events, "answered");
  assert.equal(nodes.search, "done");
  assert.ok(walked(path, ["write_answer", "search"]));
});

test("a corrected query belongs to the same part, and the next query to the next part", () => {
  const step = (name: StepEvent["name"], detail: object = {}) => both(name).map((e) => (e.kind === "end" ? { ...e, detail: { ...detail } } : e));
  const events = [
    ...step("plan", { steps: [] }),
    ...step("write_query"), ...step("run_query", { error: "no such column", rows: [] }),
    ...step("write_query"), ...step("run_query", { error: "", rows: [[1]] }), ...step("write_answer", { outcome: "answered" }),
    ...step("write_query"),
  ];
  assert.deepEqual(planOf(events).proven, [true, false]);
  const { path } = graphState(events, null);
  assert.ok(walked(path, ["run_query", "write_answer"]));
});

test("a question with two parts goes back to the search, and that is no retry", () => {
  const steps = [{ agent: "code", question: "a" }, { agent: "code", question: "b" }];
  const made: StepEvent = { kind: "end", name: "plan", detail: { steps } };
  const part = both("search", "write_code", "run_code", "write_answer");
  const events = [made, ...part, ...part];
  const { path, retries } = graphState(events, "answered");
  assert.ok(walked(path, ["write_answer", "search"]));
  assert.equal(retries, 0);
  assert.deepEqual(planOf([made]), { steps, current: 0, proven: [] });
  const answered: StepEvent = { kind: "end", name: "write_answer", detail: { outcome: "answered" } };
  assert.deepEqual(planOf([made, ...both("search"), answered, ...both("search", "write_code")]).proven, [true, false]);
  assert.equal(planOf(events).current, 1);
});
