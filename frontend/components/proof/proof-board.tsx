"use client";

import { motion, useReducedMotion } from "motion/react";
import { useRef, useState } from "react";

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
  if (!result) return { word: "Not yet", look: "bg-mat-deep text-mat-ink border-mat-soft border border-dashed" };
  if (result.correct) return { word: result.refused ? "Refused, right" : "Right", look: "bg-paper text-ok" };
  return { word: result.refused ? "Refused, wrong" : "Wrong", look: "bg-bad text-paper" };
}

/** Rounded up, so that "under" stays true. */
const underSeconds = (ms: number) => `under ${(Math.ceil(ms / 100) / 10).toFixed(1)} s`;

export function ProofBoard({ tiles, versions }: { tiles: Tile[]; versions: BoardVersion[] }) {
  const [current, setCurrent] = useState(versions.length - 1);
  const [open, setOpen] = useState<Tile | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const version = versions[current];
  if (!version) return <p className="text-lg">{NONE}</p>;

  const show = (tile: Tile) => {
    setOpen(tile);
    dialog.current?.showModal();
  };
  const groups = [...new Set(tiles.map((t) => t.type))].map((type) => ({ type, tiles: tiles.filter((t) => t.type === type) }));

  return (
    <>
      <fieldset className="mb-6 flex flex-wrap gap-2">
        <legend className="mb-2 font-semibold">Version</legend>
        {versions.map((v, i) => (
          <button key={v.id} type="button" className="btn" aria-pressed={i === current} onClick={() => setCurrent(i)}>
            {v.label}
          </button>
        ))}
      </fieldset>
      <p aria-live="polite" className="mb-6 max-w-[68ch]">{version.built}</p>

      <div className="grid items-start gap-x-12 gap-y-10 lg:grid-cols-[7fr_5fr]">
        <section aria-label="Test questions" className="grid grid-cols-1 gap-x-6 gap-y-5 sm:grid-cols-2">
          {groups.map(({ type, tiles: group }) => (
            <div key={type} className={group.length > 3 ? "sm:col-span-2" : ""}>
              <h2 className="mb-2 text-base">
                {TYPES[type]}{" "}
                <span className="font-mono text-[13px] font-semibold">
                  {group.some((t) => version.results[t.id])
                    ? `${group.filter((t) => version.results[t.id]?.correct).length}/${group.length}`
                    : NONE.toLowerCase()}
                </span>
              </h2>
              <ul className="grid grid-cols-[repeat(auto-fill,minmax(96px,1fr))] gap-2">
                {group.map((tile, i) => (
                  <li key={tile.id}>
                    <FlipTile tile={tile} result={version.results[tile.id]} version={current} delay={i * 0.035} onOpen={() => show(tile)} />
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </section>

        <section aria-label="Scores" className="sheet p-5 sm:p-7">
          <ul className="grid gap-5">
            {version.bars.map((bar) => (
              <Bar key={bar.name} {...bar} />
            ))}
          </ul>
          <dl className="border-paper-edge mt-6 grid grid-cols-2 gap-x-4 gap-y-3 border-t border-dashed pt-5 [&_dd]:font-mono [&_dd]:text-[15px] [&_dd]:font-semibold [&_dt]:text-ink-soft [&_dt]:text-[15px]">
            <div><dt>Correct, graded by a person</dt><dd>{version.byHand.correct}</dd></div>
            <div><dt>True to its sources, by a person</dt><dd>{version.byHand.faithful}</dd></div>
            <div><dt>Time, half of the questions</dt><dd>{version.speed.p50 === null ? NONE : underSeconds(version.speed.p50)}</dd></div>
            <div><dt>Time, 95% of the questions</dt><dd>{version.speed.p95 === null ? NONE : underSeconds(version.speed.p95)}</dd></div>
            <div><dt>Model calls per question</dt><dd>{version.speed.calls}</dd></div>
            <div><dt>Tokens per question</dt><dd>{version.speed.tokens.toLocaleString("en-US")}</dd></div>
          </dl>
          <p className="text-ink-soft mt-5 font-mono text-[13px] break-all">
            evals/results/{version.fileName}, {version.model}
          </p>
        </section>
      </div>

      <dialog
        ref={dialog}
        aria-labelledby="tile-title"
        onClick={(event) => event.target === dialog.current && dialog.current.close()}
        className="sheet backdrop:bg-mat-deep/80 m-auto max-h-[88dvh] w-[min(680px,calc(100vw-32px))] overflow-y-auto p-0"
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
      className="block h-16 w-full transition-transform duration-140 [perspective:500px] hover:-translate-y-1"
    >
      <motion.span
        aria-hidden="true"
        className="relative block h-full w-full [transform-style:preserve-3d]"
        initial={false}
        animate={{ rotateX: faces.side * 180 }}
        transition={still ? { duration: 0 } : { duration: 0.45, delay: props.delay, ease: [0.4, 0, 0.2, 1] }}
      >
        {([faces.front, faces.back] as const).map((side, i) => (
          <span
            key={i}
            className={`rounded-cut shadow-lift1 absolute inset-0 flex flex-col items-start justify-between px-2 py-1.5 text-left [backface-visibility:hidden] ${side.look} ${i ? "[transform:rotateX(180deg)]" : ""}`}
          >
            <span className="font-mono text-[13px] leading-tight">{props.tile.id}</span>
            <span className="text-[14px] leading-tight font-bold">{side.word}</span>
          </span>
        ))}
      </motion.span>
    </button>
  );
}

function Bar({ name, note, value }: BoardVersion["bars"][number]) {
  const still = useReducedMotion();
  const share = value && value[1] ? value[0] / value[1] : 0;
  return (
    <li>
      <div className="flex items-baseline justify-between gap-4">
        <h3 className="text-base">{name}</h3>
        <p className="font-mono text-lg font-semibold whitespace-nowrap">{value ? `${value[0]}/${value[1]}` : NONE}</p>
      </div>
      <div className="bg-paper-shade mt-1.5 h-5 overflow-hidden" aria-hidden="true">
        <motion.div
          className="bg-ink h-full origin-left"
          initial={still ? false : { scaleX: 0 }}
          animate={{ scaleX: share }}
          transition={still ? { duration: 0 } : { type: "spring", stiffness: 120, damping: 24 }}
        />
      </div>
      <p className="text-ink-soft mt-1 text-[15px]">{note}</p>
    </li>
  );
}

function Details(props: { tile: Tile; result: Result | undefined; version: string; onClose: () => void }) {
  const { tile, result } = props;
  const face = faceOf(result);
  return (
    <article className="p-5 sm:p-7">
      <div className="mb-3 flex items-center justify-between gap-4">
        <p className="font-mono text-[13px] font-semibold">{tile.id}, {TYPES[tile.type]?.toLowerCase()}</p>
        <button type="button" className="btn" onClick={props.onClose}>Close</button>
      </div>
      <h2 id="tile-title" className="text-2xl">{tile.question}</h2>
      <dl className="mt-5 grid gap-4 [&_dt]:font-bold">
        <div><dt>Expected</dt><dd>{tile.expected}</dd></div>
        {result ? (
          <>
            <div>
              <dt className={result.correct ? "text-ok" : "text-bad"}>{props.version}: {face.word.toLowerCase()}</dt>
              <dd>{result.answer}</dd>
            </div>
            {result.missing.length > 0 && <div><dt>Missing in the answer</dt><dd>{result.missing.join(", ")}</dd></div>}
            {result.sources.length > 0 && (
              <div><dt>Cited pages</dt><dd><ul className="font-mono text-[13px] break-words">{result.sources.map((s) => <li key={s}>{s}</li>)}</ul></dd></div>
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
