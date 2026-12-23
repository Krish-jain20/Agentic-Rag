import assert from "node:assert/strict";
import { test } from "node:test";
import { closestUnit, toUnits, unitsWithValues } from "./evidence.ts";

const TEXT = `Synthetic document. Quintal Market is a fictional company.  Page 1
2. Return window
Customers may return an unopened item within 30 days of delivery. The window starts on the day
after the carrier records the delivery. Opened items may be returned within 10 days of delivery.
Kitchen 8,265 R$ 1,334,777 R$ 59,389
Garden 1,995 R$ 352,668 R$ 21,244`;

test("joins cut lines, splits sentences and keeps table rows apart", () => {
  assert.deepEqual(toUnits(TEXT), [
    "2. Return window",
    "Customers may return an unopened item within 30 days of delivery.",
    "The window starts on the day after the carrier records the delivery.",
    "Opened items may be returned within 10 days of delivery.",
    "Kitchen 8,265 R$ 1,334,777 R$ 59,389",
    "Garden 1,995 R$ 352,668 R$ 21,244",
  ]);
});

test("marks the sentence or row a claim comes from", () => {
  const units = toUnits(TEXT);
  assert.equal(closestUnit(units, "Opened items can go back within 10 days."), 3);
  assert.equal(closestUnit(units, "There were 8,265 kitchen orders."), 4);
  assert.equal(closestUnit(units, "zzz"), -1);
});

test("marks the rows that hold the inputs of a calculation", () => {
  const units = toUnits(TEXT);
  assert.deepEqual(unitsWithValues(units, [1334777, 1995]), [4, 5]);
  assert.deepEqual(unitsWithValues(units, [42]), []);
});
