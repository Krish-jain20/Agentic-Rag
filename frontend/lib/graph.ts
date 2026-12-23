import type { PlanStep, StepEvent, StepName } from "./types.ts";

export type NodeId = "question" | Exclude<StepName, "route" | "better_query"> | "refused";
export type NodeState = "waiting" | "active" | "done" | "skipped";
export type Edge = readonly [NodeId, NodeId];

export const NODES: Record<NodeId, string> = {
  question: "Question",
  rewrite: "Rewrite",
  plan: "Planner",
  search: "Search",
  write_code: "Write code",
  run_code: "Sandbox",
  write_query: "Write query",
  run_query: "Order database",
  write_answer: "Answer",
  check_claims: "Check",
  refused: "Not enough evidence",
};

export const EDGES: Edge[] = [
  ["question", "rewrite"],
  ["rewrite", "plan"],
  ["plan", "search"],
  ["search", "write_answer"],
  ["search", "write_code"],
  ["write_code", "run_code"],
  ["run_code", "write_answer"],
  ["write_answer", "check_claims"],
  ["plan", "write_query"],
  ["write_query", "run_query"],
  ["run_query", "write_answer"],
  ["write_answer", "write_query"],
  ["write_query", "refused"],
  ["plan", "refused"],
  ["write_answer", "search"],
  ["write_code", "search"],
  ["write_code", "refused"],
  ["write_answer", "refused"],
];

/** The planner took the place of the router. A better query is a part of searching again. */
const nodeOf = (name: StepName): NodeId => (name === "route" ? "plan" : name === "better_query" ? "search" : name);

export type GraphState = { nodes: Record<NodeId, NodeState>; path: NodeId[]; retries: number };

/** Works out the picture only from events the backend really sent. */
export function graphState(events: StepEvent[], outcome: "answered" | "not_enough_evidence" | null): GraphState {
  const nodes = Object.fromEntries(Object.keys(NODES).map((id) => [id, "waiting"])) as Record<NodeId, NodeState>;
  const path: NodeId[] = [];
  if (events.length) {
    nodes.question = "done";
    path.push("question");
  }
  for (const event of events) {
    const node = nodeOf(event.name);
    nodes[node] = event.kind === "start" ? "active" : "done";
    if (event.kind === "start" && path.at(-1) !== node) path.push(node);
  }
  if (outcome === "not_enough_evidence") {
    nodes.refused = "done";
    path.push("refused");
  }
  if (outcome) {
    for (const id of Object.keys(nodes) as NodeId[]) if (nodes[id] === "waiting") nodes[id] = "skipped";
  }
  return { nodes, path, retries: path.filter((id, i) => id === "run_code" && path[i - 2] === "run_code").length };
}

/** The parts of a question and the one that is being worked on. A part starts with a search or a query, and may search once more. */
export function planOf(events: StepEvent[]): { steps: PlanStep[]; current: number; proven: boolean[] } {
  const made = events.find((e) => e.name === "plan" && e.kind === "end");
  // A part ends with its answer, or earlier when the program lacks a value
  const proven: boolean[] = [];
  let part = -1;
  let again = false;
  let retry = false; // a corrected query belongs to the same part
  for (const { name, kind, detail } of events) {
    if (name === "better_query") again = true;
    if (name === "write_query" && kind === "start" && !retry) proven[++part] = false;
    if (name === "run_query" && kind === "end") retry = !!detail.error;
    if (name === "search" && kind === "start") {
      if (!again) proven[++part] = false;
      again = false;
    }
    if (name === "write_answer" && kind === "end") proven[part] = detail.outcome === "answered";
  }
  return { steps: (made?.detail.steps as PlanStep[] | undefined) ?? [], current: Math.max(0, part), proven };
}

export function walked(path: NodeId[], [from, to]: Edge): boolean {
  return path.some((id, i) => id === from && path[i + 1] === to);
}

/** One sentence about the step that is running, with its real details. */
export function describe(event: StepEvent | undefined): string {
  if (!event) return "Sending the question";
  const { kind, name, detail } = event;
  if (kind === "start") {
    return {
      rewrite: "Checking if the question depends on the conversation",
      route: "Choosing who should answer",
      plan: "Planning who should answer",
      search: "Searching the documents",
      better_query: "No proof yet. Writing a better search",
      write_code: "Writing a small program",
      write_query: "Writing a query for the order database",
      run_query: "Asking the order database, with the right to read only",
      run_code: "Running the program in the sealed sandbox",
      write_answer: "Writing the answer from the passages",
      check_claims: "Comparing every claim with its page",
    }[name];
  }
  if (name === "rewrite") return detail.changed ? `Understood as: ${detail.question}` : "The question is complete as it is";
  if (name === "route") {
    if (detail.route === "out_of_scope") return "This is not about company documents";
    return detail.route === "code" ? "This needs a calculation" : "The answer should be in a document";
  }
  if (name === "plan") {
    const steps = detail.steps as PlanStep[];
    if (!steps.length) return "This is not about company documents";
    if (steps.length > 1) return `Split into ${steps.length} parts`;
    return { code: "This needs a calculation", sql: "This needs the order database", retrieval: "The answer should be in a document" }[steps[0]!.agent];
  }
  if (name === "better_query") return `Searching again for: ${detail.query}`;
  if (name === "search") return `Found ${(detail.passages as unknown[]).length} passages`;
  if (name === "write_query") return detail.can_answer === false ? "The order database does not hold this" : "The query is ready";
  if (name === "run_query") {
    if (detail.error) return "The query failed";
    const rows = (detail.rows as unknown[]).length;
    return rows === 1 ? "The database returned 1 row" : `The database returned ${rows} rows`;
  }
  if (name === "run_code") return detail.status === "ok" ? "The program finished" : "The program failed, trying again";
  if (name === "check_claims") {
    const open = (detail.verdicts as { supported: boolean }[]).filter((v) => !v.supported).length;
    return open ? `${open} of the claims could not be confirmed` : "Every claim is confirmed by its page";
  }
  if (name === "write_code") return detail.enough_evidence === false ? "A value is missing in the passages" : "The program is ready";
  return detail.outcome === "not_enough_evidence" ? "The passages do not prove an answer" : "The answer is written";
}
