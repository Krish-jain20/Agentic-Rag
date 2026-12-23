/** Finds the part of a cited passage that is closest to a claim, so the page can mark it. */

const FOOTER = /^Synthetic document\..*Page \d+$/;

/** Lines of a PDF are cut at the page width. Joins them again, but keeps table rows apart. */
export function toUnits(text: string): string[] {
  const units: string[] = [];
  let open = "";
  for (const line of text.split("\n").map((l) => l.trim())) {
    if (!line || FOOTER.test(line)) continue;
    open = open ? `${open} ${line}` : line;
    if (line.length >= 72 && !/[.:!?]$/.test(line)) continue;
    units.push(...open.split(/(?<=[^\d\s][.!?])\s+(?=[A-Z])/));
    open = "";
  }
  if (open) units.push(open);
  return units;
}

const SMALL = new Set("a an and are as at be by for from in is it may must of on or that the to was were with".split(" "));

function words(text: string): Set<string> {
  const found = text.toLowerCase().match(/[\p{L}\d][\p{L}\d.,-]*/gu) ?? [];
  return new Set(found.map((w) => w.replace(/[.,]+$/, "")).filter((w) => !SMALL.has(w)));
}

/** Index of the closest unit, or -1 when nothing is shared. Numbers count more than words. */
export function closestUnit(units: string[], claim: string): number {
  const wanted = words(claim);
  let best = -1;
  let bestScore = 0;
  units.forEach((unit, index) => {
    const have = words(unit);
    let shared = 0;
    for (const word of have) if (wanted.has(word)) shared += /\d/.test(word) ? 3 : 1;
    const score = shared / Math.sqrt(have.size || 1);
    if (score > bestScore) [best, bestScore] = [index, score];
  });
  return best;
}

/** Does this unit really say what the claim says? Half of its words must be in the claim. */
export function supports(unit: string, claim: string): boolean {
  const have = [...words(unit)];
  const wanted = words(claim);
  return have.filter((w) => wanted.has(w)).length >= have.length / 2;
}

/** Every number printed in a text, with the place of its first digit. */
export const numbersIn = (text: string) =>
  [...text.matchAll(/\d[\d,]*(?:\.\d+)?/g)].map((m) => ({ value: Number(m[0].replaceAll(",", "")), at: m.index }));

/** Units that hold one of the values a calculation used. These are exact, not a guess. */
export function unitsWithValues(units: string[], values: number[]): number[] {
  const holds = (unit: string, value: number) => numbersIn(unit).some((n) => n.value === value);
  // The same small number can stand in many rows, so each value marks only its best row
  return [...new Set(values.flatMap((value) => {
    const rows = units.flatMap((unit, i) => (holds(unit, value) ? [i] : []));
    return rows.length === 1 ? rows : [];
  }))].sort((a, b) => a - b);
}

export const shortName = (file: string) => file.replace(/\.pdf$/, "").replaceAll("_", " ");
