import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { test } from "node:test";
import { IDS, JOURNEYS, LINKS, PARTS } from "./system.ts";

test("every journey follows lines that are drawn", () => {
  const drawn = new Set(LINKS.flatMap(([a, b]) => [`${a} ${b}`, `${b} ${a}`]));
  for (const { path } of JOURNEYS) path.slice(1).forEach((to, i) => assert.ok(drawn.has(`${path[i]} ${to}`), `${path[i]} to ${to}`));
});

test("every part names a file that exists", () => {
  for (const id of IDS) assert.ok(existsSync(new URL(`../../${PARTS[id][3]}`, import.meta.url)), PARTS[id][3]);
});
