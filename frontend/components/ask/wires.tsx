"use client";

import { animate, svg } from "animejs";
import { type RefObject, useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";

type Wire = { d: string; from: [number, number]; to: [number, number] };

/** Lines from the selected claim to every sentence that proves it. */
export function Wires({ desk, claim, moved, ready: marks }: { desk: RefObject<HTMLDivElement | null>; claim: number | null; moved: number; ready: unknown }) {
  const [wires, setWires] = useState<Wire[]>([]);
  const drawnFor = useRef<number | null>(null);
  const group = useRef<SVGSVGElement>(null);

  // Pages may still be moving when a claim is selected, so the line waits until they lie still
  const [ready, setReady] = useState<number | null>(null);
  useEffect(() => {
    if (claim === null) return setReady(null);
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const timer = setTimeout(() => setReady(claim), still || ready !== null ? 0 : 950);
    return () => clearTimeout(timer);
  }, [claim, ready]);
  const measure = useCallback(() => {
    const area = desk.current;
    const start = claim === null ? null : area?.querySelector(`[data-claim="${claim}"]`);
    if (!area || !start || ready === null) return setWires([]);
    const zero = area.getBoundingClientRect();
    const a = start.getBoundingClientRect();
    const stacked = matchMedia("(max-width: 1023px)").matches;
    setWires(
      [...area.querySelectorAll("[data-mark]")].flatMap((mark) => {
        const b = mark.getClientRects()[0];
        if (!b) return [];
        if (stacked) {
          const edge = zero.width + 6;
          const [x0, y0] = [a.right - zero.left - 12, a.bottom - zero.top - 8];
          const [x1, y1] = [Math.min(b.right - zero.left, zero.width - 34), b.top - zero.top];
          const d = `M${x0} ${y0}C${edge} ${y0 + 20} ${edge} ${y0 + 40} ${edge} ${y0 + 70}V${y1 - 60}C${edge} ${y1 - 25} ${x1} ${y1 - 30} ${x1} ${y1}`;
          return [{ d, from: [x0, y0], to: [x1, y1] } satisfies Wire];
        }
        const [x0, y0] = [a.right - zero.left, a.top + a.height / 2 - zero.top];
        const [x1, y1] = [b.left - zero.left, b.top + b.height / 2 - zero.top];
        const bend = (x1 - x0) / 2;
        const d = `M${x0} ${y0}C${x0 + bend} ${y0} ${x1 - bend} ${y1} ${x1} ${y1}`;
        return [{ d, from: [x0, y0], to: [x1, y1] } satisfies Wire];
      }),
    );
  }, [desk, claim, ready]);

  useLayoutEffect(measure, [measure, moved, ready, marks]);
  useEffect(() => {
    if (!desk.current) return;
    const observer = new ResizeObserver(measure);
    observer.observe(desk.current);
    return () => observer.disconnect();
  }, [desk, measure]);

  // Draw the line once for each newly selected claim, not after every small move
  useEffect(() => {
    if (!wires.length) {
      drawnFor.current = null;
      return;
    }
    if (drawnFor.current === claim) return;
    drawnFor.current = claim;
    const paths = group.current?.querySelectorAll("path");
    if (!paths?.length || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    animate(svg.createDrawable(paths), { draw: ["0 0", "0 1"], duration: 480, ease: "inOut(3)" });
  }, [wires, claim]);

  return (
    <svg ref={group} aria-hidden="true" className="pointer-events-none absolute inset-0 z-10 h-full w-full overflow-visible">
      {wires.map((wire, index) => (
        <g key={index}>
          {/* Yellow alone is too faint on white paper, so the line has a dark edge */}
          <path d={wire.d} fill="none" className="stroke-ink" strokeWidth={5.5} strokeLinecap="round" />
          <path d={wire.d} fill="none" className="stroke-mark" strokeWidth={3} strokeLinecap="round" />
          {[wire.from, wire.to].map(([x, y], end) => (
            <circle key={end} cx={x} cy={y} r={6} strokeWidth={2} className="fill-mark stroke-ink" />
          ))}
        </g>
      ))}
    </svg>
  );
}
