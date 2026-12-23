"use client";

import { LayoutGroup, motion, useReducedMotion } from "motion/react";
import { type ReactNode, useRef, useState } from "react";

export type Tile = { id: string; type: string; question: string; expected: string };
type Result = {
  correct: boolean;
  refused: boolean;
  answer: string;
  sources: string[];
  missing: string[];
  recall: number | null;
  route: string;
  calls: number;
};
export type BoardVersion = {
  id: string;
  label: string;
  built: string;
  created: string;
  fileName: string;
  model: string;
  bars: { name: string; note: string; value: [number, number] | null }[];
  byHand: { correct: string; faithful: string };
  speed: { p50: number | null; p95: number | null; calls: number; tokens: number };
  results: Record<string, Result>;
};

const TYPES: Record<string, string> = {
  single_fact: "Single fact",
  calculation: "Calculation",
  follow_up: "Follow-up",
  unanswerable: "No answer exists",
  sql: "Order database",
  exact_code: "Exact code",
  similar_documents: "Similar documents",
  multi_part: "Needs two agents",
  old_vs_new: "Old and new version",
};
const NONE = "Not measured yet";

type Face = { word: string; look: string };
function faceOf(result: Result | undefined): Face {
  if (!result) return { word: "Not yet", look: "bg-desk-deep text-ink" };
  if (result.correct) return { word: result.refused ? "Refused, right" : "Right", look: "bg-paper text-ok shadow-near" };
  return { word: result.refused ? "Refused, wrong" : "Wrong", look: "bg-bad text-paper" };
}

/** Rounded up, so that "under" stays true. */
const underSeconds = (ms: number) => `under ${(Math.ceil(ms / 100) / 10).toFixed(1)} s`;

const GLIDE = { type: "spring", stiffness: 260, damping: 32 } as const;
const ORDERS = [["kind", "By kind"], ["result", "By result"]] as const;

/** Buttons in one bar. The dark piece slides to the chosen one. */
function Switch<T extends string>(props: { name: string; options: readonly (readonly [T, string])[]; value: T; onChange: (value: T) => void }) {
  return (
    <fieldset className="bg-paper shadow-near flex w-fit flex-wrap rounded-[14px] p-1">
      <legend className="sr-only">{props.name}</legend>
      {props.options.map(([value, label]) => (
        <button
          key={value}
          type="button"
          aria-pressed={value === props.value}
          onClick={() => props.onChange(value)}
          className="aria-pressed:text-paper relative min-h-11 rounded-[10px] px-4 font-semibold transition-colors duration-200"
        >
          {value === props.value && <motion.span layoutId={props.name} className="bg-night absolute inset-0 rounded-[10px]" transition={GLIDE} />}
          <span className="relative">{label}</span>
        </button>
      ))}
    </fieldset>
  );
}

export function ProofBoard({ tiles, versions, children }: { tiles: Tile[]; versions: BoardVersion[]; children: ReactNode }) {
  const still = useReducedMotion();
  const [current, setCurrent] = useState(versions.length - 1);
  const [order, setOrder] = useState<"kind" | "result">("kind");
  const [open, setOpen] = useState<Tile | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const version = versions[current];
  if (!version) return <p className="text-lg">{NONE}</p>;

  const show = (tile: Tile) => {
    setOpen(tile);
    dialog.current?.showModal();
  };
  const groupOf = (tile: Tile) => {
    if (order === "kind") return TYPES[tile.type]!;
    const result = version.results[tile.id];
    if (!result) return NONE;
    return result.correct ? (result.refused ? "Refused, and that was right" : "Right") : "Wrong";
  };
  const names = order === "kind" ? [...new Set(tiles.map(groupOf))] : ["Wrong", "Right", "Refused, and that was right", NONE];
  const groups = names.map((name) => ({ name, tiles: tiles.filter((t) => groupOf(t) === name) })).filter((g) => g.tiles.length);

  return (
    <>
      <div className="grid items-end gap-8 lg:grid-cols-[1fr_auto]">
        {children}
        <div>
          <Switch name="Version" options={versions.map((v) => [v.id, v.label] as const)} value={version.id} onChange={(id) => setCurrent(versions.findIndex((v) => v.id === id))} />
          <p aria-live="polite" className="mt-3 max-w-[44ch] text-[15px]">{version.built}</p>
        </div>
      </div>

      <section aria-label="Scores" className="night bg-night text-paper rounded-card mt-10 p-5 sm:p-8">
        <ul className="grid gap-x-10 gap-y-8 sm:grid-cols-2 lg:grid-cols-4">
          {version.bars.map((bar) => (
            <Bar key={bar.name} {...bar} />
          ))}
        </ul>
        <dl className="border-night-up mt-8 grid grid-cols-2 gap-x-6 gap-y-5 border-t pt-6 sm:grid-cols-3 lg:grid-cols-6 [&_dd]:font-semibold [&_dt]:text-night-soft [&_dt]:text-[15px] [&_dt]:leading-snug">
          <div><dt>Correct, graded by a person</dt><dd>{version.byHand.correct}</dd></div>
          <div><dt>True to its sources, by a person</dt><dd>{version.byHand.faithful}</dd></div>
          <div><dt>Half of the answers took</dt><dd>{version.speed.p50 === null ? NONE : underSeconds(version.speed.p50)}</dd></div>
          <div><dt>95% of the answers took</dt><dd>{version.speed.p95 === null ? NONE : underSeconds(version.speed.p95)}</dd></div>
          <div><dt>Model calls per question</dt><dd>{version.speed.calls}</dd></div>
          <div><dt>Tokens per question</dt><dd>{version.speed.tokens.toLocaleString("en-US")}</dd></div>
        </dl>
        <p className="text-night-soft mt-6 font-mono text-[13px] break-all">
          evals/results/{version.fileName}, {version.model}
        </p>
      </section>

      <section aria-labelledby="questions" className="mt-16">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
          <h2 id="questions" className="text-3xl sm:text-4xl">Every question</h2>
          <Switch name="Order" options={ORDERS} value={order} onChange={setOrder} />
        </div>
        <LayoutGroup>
          <div className="flex flex-wrap gap-x-8 gap-y-7">
            {groups.map(({ name, tiles: group }) => (
              <div key={name}>
                <h3 className="mb-2.5 text-lg">
                  {name}{" "}
                  <span className="text-ink-soft font-medium">
                    {order === "result"
                      ? group.length
                      : group.some((t) => version.results[t.id])
                        ? `${group.filter((t) => version.results[t.id]?.correct).length}/${group.length}`
                        : NONE.toLowerCase()}
                  </span>
                </h3>
                <ul className="flex flex-wrap gap-2">
                  {group.map((tile) => (
                    <motion.li key={tile.id} layoutId={tile.id} transition={still ? { duration: 0 } : { ...GLIDE, delay: (tiles.indexOf(tile) % 12) * 0.012 }}>
                      <FlipTile tile={tile} result={version.results[tile.id]} version={current} delay={tiles.indexOf(tile) * 0.014} onOpen={() => show(tile)} />
                    </motion.li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </LayoutGroup>
      </section>

      <dialog
        ref={dialog}
        aria-labelledby="tile-title"
        onClick={(event) => event.target === dialog.current && dialog.current.close()}
        className="card text-ink m-auto max-h-[88dvh] w-[min(680px,calc(100vw-32px))] overflow-y-auto p-0"
      >
        {open && <Details tile={open} result={version.results[open.id]} version={version.label} onClose={() => dialog.current?.close()} />}
      </dialog>
    </>
  );
}

/** Turns over when the version changes, and only if the visitor allows motion. */
function FlipTile(props: { tile: Tile; result: Result | undefined; version: number; delay: number; onOpen: () => void }) {
  const still = useReducedMotion();
  const face = faceOf(props.result);
  // Two faces: the hidden one gets the new result, then the tile turns to it
  const [faces, setFaces] = useState({ version: props.version, side: 0, front: face, back: face });
  if (faces.version !== props.version) {
    const side = faces.side + 1;
    setFaces({ version: props.version, side, front: side % 2 ? faces.front : face, back: side % 2 ? face : faces.back });
  }
  return (
    <button
      type="button"
      onClick={props.onOpen}
      aria-label={`${props.tile.question} Result: ${face.word}. Show details`}
      className="block h-[76px] w-[98px] transition-transform duration-300 ease-(--ease-glide) [perspective:600px] hover:-translate-y-1.5"
    >
      <motion.span
        aria-hidden="true"
        className="relative block h-full w-full [transform-style:preserve-3d]"
        initial={false}
        animate={{ rotateX: faces.side * 180 }}
        transition={still ? { duration: 0 } : { duration: 0.6, delay: props.delay, ease: [0.3, 0, 0.1, 1] }}
      >
        {([faces.front, faces.back] as const).map((side, i) => (
          <span
            key={i}
            className={`absolute inset-0 flex flex-col items-start justify-between rounded-[10px] px-2.5 py-2 text-left [backface-visibility:hidden] ${side.look} ${i ? "[transform:rotateX(180deg)]" : ""}`}
          >
            <span className="text-[13px] leading-tight">{props.tile.id}</span>
            <span className="text-[14px] leading-tight font-semibold">{side.word}</span>
          </span>
        ))}
      </motion.span>
    </button>
  );
}

/** One segment per question, so the picture is the count itself. */
function Bar({ name, note, value }: BoardVersion["bars"][number]) {
  const still = useReducedMotion();
  const [part, whole] = value ?? [0, 0];
  return (
    <li>
      <p className="text-5xl font-semibold tracking-[-0.04em]">
        {value ? <>{part}<span className="text-night-soft text-3xl">/{whole}</span></> : <span className="text-2xl tracking-normal">{NONE}</span>}
      </p>
      <div className="mt-4 flex h-8 gap-[3px]" aria-hidden="true">
        {Array.from({ length: whole || 1 }, (_, i) => (
          <span key={i} className="bg-night-up relative flex-1 overflow-hidden rounded-[2px]">
            <motion.span
              className="bg-mark absolute inset-0 origin-bottom"
              initial={still ? false : { scaleY: 0 }}
              animate={{ scaleY: i < part ? 1 : 0 }}
              transition={still ? { duration: 0 } : { duration: 0.42, delay: i * 0.016, ease: [0.22, 0.9, 0.24, 1] }}
            />
          </span>
        ))}
      </div>
      <h2 className="mt-3 text-lg tracking-[-0.01em]">{name}</h2>
      <p className="text-night-soft mt-0.5 text-[15px] leading-snug">{note}</p>
    </li>
  );
}

function Details(props: { tile: Tile; result: Result | undefined; version: string; onClose: () => void }) {
  const { tile, result } = props;
  const face = faceOf(result);
  return (
    <article className="p-6 sm:p-8">
      <div className="mb-3 flex items-center justify-between gap-4">
        <p className="text-ink-soft text-[15px]">{tile.id}, {TYPES[tile.type]?.toLowerCase()}</p>
        <button type="button" className="btn bg-paper-shade" onClick={props.onClose}>Close</button>
      </div>
      <h2 id="tile-title" className="text-2xl">{tile.question}</h2>
      <dl className="mt-5 grid gap-4 [&_dt]:font-semibold">
        <div><dt>Expected</dt><dd>{tile.expected}</dd></div>
        {result ? (
          <>
            <div>
              <dt className={result.correct ? "text-ok" : "text-bad"}>{props.version}: {face.word.toLowerCase()}</dt>
              <dd>{result.answer}</dd>
            </div>
            {result.missing.length > 0 && <div><dt>Missing in the answer</dt><dd>{result.missing.join(", ")}</dd></div>}
            {result.sources.length > 0 && (
              <div><dt>Cited pages</dt><dd><ul className="break-words">{result.sources.map((s) => <li key={s}>{s}</li>)}</ul></dd></div>
            )}
            <div>
              <dt>How it went</dt>
              <dd>
                {[
                  result.route && `Sent to: ${result.route.replaceAll("_", " ")}.`,
                  result.recall !== null && `The search found ${Math.round(result.recall * 100)}% of the needed pages.`,
                  `Model calls: ${result.calls}.`,
                ].filter(Boolean).join(" ")}
              </dd>
            </div>
          </>
        ) : (
          <div><dt>{props.version}</dt><dd>{NONE}. This question needs the agent for the order database, which comes in the last upgrade.</dd></div>
        )}
      </dl>
    </article>
  );
}
