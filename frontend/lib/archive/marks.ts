/** Finds the printed lines of a page that hold the proof, so the marker lies on the real text. */
import { closestUnit, numbersIn, supports, toUnits, unitsWithValues } from "../evidence.ts";
import type { Answer, Passage } from "../types.ts";

export type Line = [left: number, top: number, right: number, bottom: number, text: string];
export type Box = { x: number; y: number; w: number; h: number };

const squash = (text: string) => text.replace(/\s+/g, "");

/** How many letters at the end of `a` are also the start of `b`. */
function overlap(a: string, b: string): number {
  for (let n = Math.min(a.length, b.length); n > 0; n--) if (a.endsWith(b.slice(0, n))) return n;
  return 0;
}

/** A sentence often starts or ends in the middle of a line, so a box may cover a part of it. */
export function linesOf(unit: string, lines: Line[]): Box[] {
  const wanted = squash(unit);
  return lines.flatMap(([left, y, right, bottom, text]) => {
    const line = squash(text);
    const box = (from: number, to: number): Box[] => [
      { x: left + (right - left) * (from / line.length), y, w: (right - left) * ((to - from) / line.length), h: bottom - y },
    ];
    if (line.length < 3) return [];
    if (wanted.includes(line)) return box(0, line.length);
    const inside = line.indexOf(wanted);
    if (inside >= 0) return box(inside, inside + wanted.length);
    const start = overlap(line, wanted);
    if (start >= 8) return box(line.length - start, line.length);
    const end = overlap(wanted, line);
    return end >= 8 ? box(0, end) : [];
  });
}

/** The printed place of a number on its page. Null when it stands there twice, because then we cannot know which one was read. */
export function spotOf(value: number, lines: Line[]): { x: number; y: number } | null {
  const spots = lines.flatMap(([left, top, right, , text]) =>
    numbersIn(text).filter((n) => n.value === value).map((n) => ({ x: left + (right - left) * (n.at / text.length), y: top })),
  );
  return spots.length === 1 ? spots[0]! : null;
}

/** The sentences or table rows of one passage behind a claim. All claims when none is named. */
export function proofUnits(passage: Passage, answer: Answer, claim?: number): string[] {
  const units = toUnits(passage.text);
  const claims = answer.claims.filter((c, i) => (claim === undefined || i === claim) && c.citations.some((s) => s.chunk_id === passage.chunk_id));
  if (!claims.length) return [];
  const values = (answer.calculation?.inputs ?? []).filter((i) => i.file === passage.file && i.page === passage.page).map((i) => i.value);
  const exact = unitsWithValues(units, values);
  if (exact.length) return exact.map((i) => units[i]!);
  const closest = [...new Set(claims.map((c) => ({ i: closestUnit(units, c.text), text: c.text })))].filter(({ i }) => i >= 0);
  const clear = closest.filter(({ i, text }) => supports(units[i]!, text));
  if (clear.length) return [...new Set(clear.map(({ i }) => units[i]!))];
  // A conclusion such as "8% of R$ 2,000 is R$ 160" stands on no page. It rests on what the other claims took from this page
  if (claim !== undefined) return proofUnits(passage, answer);
  return closest.slice(0, 1).map(({ i }) => units[i]!);
}

export const pageAsset = (file: string, page: number, kind: "webp" | "json") => `/pages/${file.replace(/\.pdf$/, "")}-${page}.${kind}`;

const loaded = new Map<string, Promise<Line[]>>();
export function loadLines(file: string, page: number): Promise<Line[]> {
  const url = pageAsset(file, page, "json");
  if (!loaded.has(url)) {
    loaded.set(url, fetch(url).then((r) => (r.ok ? (r.json() as Promise<Line[]>) : [])).catch(() => []));
  }
  return loaded.get(url)!;
}
