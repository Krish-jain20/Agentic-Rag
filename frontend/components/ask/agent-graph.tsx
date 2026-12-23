"use client";

import { animate, svg } from "animejs";
import { useEffect, useRef, useSyncExternalStore } from "react";
import { EDGES, type Edge, type GraphState, NODES, type NodeId, walked } from "@/lib/graph";

type Place = [x: number, y: number, width: number];
type Layout = { box: string; height: number; at: Record<NodeId, Place> };

const WIDE: Layout = {
  box: "0 0 1220 176",
  height: 44,
  at: {
    question: [54, 34, 106], rewrite: [226, 34, 106], route: [398, 34, 106], search: [590, 34, 110],
    write_code: [772, 104, 126], run_code: [946, 104, 112], write_answer: [1118, 34, 120], refused: [1114, 152, 208],
  },
};
const NARROW: Layout = {
  box: "0 0 343 262",
  height: 38,
  at: {
    question: [48, 22, 94], rewrite: [172, 22, 94], route: [295, 22, 94], search: [295, 94, 94],
    write_code: [172, 94, 106], run_code: [50, 94, 96], write_answer: [172, 166, 106], refused: [172, 240, 196],
  },
};

const subscribe = (notify: () => void) => {
  const query = matchMedia("(max-width: 760px)");
  query.addEventListener("change", notify);
  return () => query.removeEventListener("change", notify);
};

function line({ at, height }: Layout, [from, to]: Edge): string {
  const [ax, ay, aw] = at[from];
  const [bx, by, bw] = at[to];
  if (ay === by) {
    const right = bx > ax ? 1 : -1;
    return `M${ax + (right * aw) / 2} ${ay}H${bx - (right * bw) / 2}`;
  }
  if (Math.abs(ax - bx) > 130 && bx > ax && at.search[0] > 400) {
    const [x0, x1] = [ax + aw / 2, bx - bw / 2];
    const middle = (x0 + x1) / 2;
    return `M${x0} ${ay}C${middle} ${ay} ${middle} ${by} ${x1} ${by}`;
  }
  const down = by > ay ? 1 : -1;
  const [y0, y1] = [ay + (down * height) / 2, by - (down * height) / 2];
  const middle = (y0 + y1) / 2;
  return `M${ax} ${y0}C${ax} ${middle} ${bx} ${middle} ${bx} ${y1}`;
}

const LOOK = {
  waiting: ["fill-mat-deep stroke-mat-soft", "fill-mat-ink"],
  active: ["fill-mark stroke-mark", "fill-ink"],
  done: ["fill-paper stroke-paper", "fill-ink"],
  skipped: ["fill-mat stroke-mat-line", "fill-mat-soft"],
} as const;

/** A lit line. It draws itself once, when the backend really went this way. */
function LitLine({ d }: { d: string }) {
  const ref = useRef<SVGPathElement>(null);
  useEffect(() => {
    if (!ref.current || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const drawing = animate(svg.createDrawable(ref.current), { draw: ["0 0", "0 1"], duration: 380, ease: "inOut(2)" });
    return () => void drawing.revert();
  }, [d]);
  return <path ref={ref} d={d} fill="none" className="stroke-mark" strokeWidth={5} />;
}

export function AgentGraph({ state }: { state: GraphState }) {
  const narrow = useSyncExternalStore(subscribe, () => matchMedia("(max-width: 760px)").matches, () => false);
  const layout = narrow ? NARROW : WIDE;
  const names = state.path.map((id) => NODES[id]);
  return (
    <svg
      viewBox={layout.box}
      role="img"
      aria-label={names.length ? `Steps so far: ${names.join(", then ")}` : "The steps of the system. Nothing is running."}
      className="block w-full overflow-visible"
    >
      {EDGES.map((edge) => (
        <path key={edge.join()} d={line(layout, edge)} fill="none" className="stroke-mat-line" strokeWidth={2} />
      ))}
      {EDGES.filter((edge) => walked(state.path, edge)).map((edge) => (
        <LitLine key={edge.join()} d={line(layout, edge)} />
      ))}
      {(Object.keys(NODES) as NodeId[]).map((id) => {
        const [x, y, width] = layout.at[id];
        const [box, text] = LOOK[state.nodes[id]];
        const again = id === "run_code" && state.retries > 0 ? ` (${state.retries + 1}x)` : "";
        return (
          <g key={id}>
            <rect
              x={x - width / 2}
              y={y - layout.height / 2}
              width={width}
              height={layout.height}
              rx={3}
              strokeWidth={1.5}
              className={`${box} transition-[fill,stroke] duration-200`}
            />
            <text
              x={x}
              y={y}
              textAnchor="middle"
              dominantBaseline="central"
              className={`${text} text-[15px] font-semibold transition-[fill] duration-200`}
            >
              {NODES[id] + again}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
