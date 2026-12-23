"use client";

import { motion, useReducedMotion } from "motion/react";
import { numbersIn } from "@/lib/evidence";
import type { QueryRun } from "@/lib/types";

type Cell = QueryRun["rows"][number][number];

/** Is this value a part of the claim? */
function usedIn(cell: Cell, claim: string | undefined): boolean {
  if (claim === undefined || cell === null) return false;
  if (typeof cell === "number") return numbersIn(claim).some((n) => n.value === cell);
  return claim.toLowerCase().replaceAll("_", " ").includes(String(cell).toLowerCase().replaceAll("_", " "));
}

const show = (cell: Cell) => (cell === null ? "empty" : typeof cell === "number" ? cell.toLocaleString("en-US", { maximumFractionDigits: 6 }) : String(cell));

/** The proof of a claim from the order database: the query and the rows it returned. */
export function QueryCard({ query, claim, onMoved }: { query: QueryRun; claim: string | undefined; onMoved: () => void }) {
  const still = useReducedMotion();
  const first = query.rows.flatMap((row, r) => row.map((cell, c) => ({ cell, at: `${r} ${c}` }))).find(({ cell }) => usedIn(cell, claim))?.at;
  return (
    <motion.article
      aria-label="Query and result from the order database"
      className="night bg-night text-paper rounded-card shadow-far mb-5 overflow-hidden"
      initial={still ? false : { opacity: 0, y: 26 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, ease: [0.22, 0.9, 0.24, 1] }}
      onAnimationComplete={onMoved}
    >
      <pre tabIndex={0} className="max-h-64 overflow-auto p-5 font-mono text-[13px] leading-relaxed whitespace-pre-wrap">{query.sql.trim()}</pre>
      <div className="bg-paper text-ink overflow-x-auto" tabIndex={0} role="region" aria-label="Rows">
        <table className="w-full text-left tabular-nums">
          <thead>
            <tr className="border-paper-edge border-b">
              {query.columns.map((name) => <th key={name} scope="col" className="px-5 py-2.5 text-[15px]">{name.replaceAll("_", " ")}</th>)}
            </tr>
          </thead>
          <tbody>
            {query.rows.slice(0, 10).map((row, r) => (
              <tr key={r} className="border-paper-edge border-b last:border-0">
                {row.map((cell, c) => {
                  const at = `${r} ${c}`;
                  return (
                    <td key={c} className="px-5 py-3 text-lg">
                      <span className="relative inline-block px-1">
                        {usedIn(cell, claim) && <span key={claim} data-mark={at === first ? "query" : undefined} aria-hidden="true" className="marker absolute inset-0 rounded-[3px]" />}
                        <span className="relative">{show(cell)}</span>
                      </span>
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-night-soft px-5 py-3 text-[15px]">
        Order database: real, anonymised orders from 2016 to 2018 (Olist).
        {query.attempts > 1 && ` The query worked on try ${query.attempts}.`}
        {(query.cut || query.rows.length > 10) && " Only the first rows are shown."}
      </p>
    </motion.article>
  );
}
