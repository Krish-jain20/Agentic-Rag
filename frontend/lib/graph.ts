import type { PlanStep, StepEvent, StepName } from "./types.ts";

export type NodeId = "question" | Exclude<StepName, "route"> | "refused";
export type NodeState = "waiting" | "active" | "done" | "skipped";
export type Edge = readonly [NodeId, NodeId];

export const NODES: Record<NodeId, string> = {
  question: "Question",
  rewrite: "Rewrite",
  plan: "Planner",
  search: "Search",
  write_code: "Write code",
  run_code: "Sandbox",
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
  ["plan", "refused"],
  ["write_answer", "search"],
  ["write_code", "search"],
  ["write_code", "refused"],
  ["write_answer", "refused"],
];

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
    const node = event.name === "route" ? "plan" : event.name; // the planner took the place of the router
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

/** The parts of a question and the one that is being worked on. Every part starts with a search. */
export function planOf(events: StepEvent[]): { steps: PlanStep[]; current: number; proven: boolean[] } {
  const made = events.find((e) => e.name === "plan" && e.kind === "end");
  const searches = events.filter((e) => e.name === "search" && e.kind === "start").length;
  // A part ends with its answer, or earlier when the program lacks a value
  const proven: boolean[] = [];
  let part = -1;
  for (const { name, kind, detail } of events) {
    if (name === "search" && kind === "start") proven[++part] = false;
    if (name === "write_answer" && kind === "end") proven[part] = detail.outcome === "answered";
  }
  return { steps: (made?.detail.steps as PlanStep[] | undefined) ?? [], current: Math.max(0, searches - 1), proven };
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
      write_code: "Writing a small program",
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
    return steps[0]!.agent === "code" ? "This needs a calculation" : "The answer should be in a document";
  }
  if (name === "search") return `Found ${(detail.passages as unknown[]).length} passages`;
  if (name === "run_code") return detail.status === "ok" ? "The program finished" : "The program failed, trying again";
  if (name === "check_claims") {
    const open = (detail.verdicts as { supported: boolean }[]).filter((v) => !v.supported).length;
    return open ? `${open} of the claims could not be confirmed` : "Every claim is confirmed by its page";
  }
  if (name === "write_code") return "The program is ready";
  return "Done";
}
