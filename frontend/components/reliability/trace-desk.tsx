"use client";

import { useState } from "react";
import { Switch } from "@/components/ui/switch";
import type { TracedRun } from "@/lib/trace";
import { Skyline } from "./skyline";
import { TracePlayer } from "./trace-player";

export type TraceSet = { label: string; name: string; created: string; runs: TracedRun[]; p50: number | null; p95: number | null };

/** One run is played. All runs of the version stand below it, and each one can be chosen. */
export function TraceDesk({ files }: { files: TraceSet[] }) {
  const [label, setLabel] = useState(files[0]?.label ?? "");
  const [id, setId] = useState<string | null>(null);
  const file = files.find((f) => f.label === label);
  if (!file) return <p className="mt-10 text-lg">Not measured yet</p>;
  const run = file.runs.find((r) => r.id === id) ?? file.runs.toSorted((a, b) => b.total_ms - a.total_ms)[0]!;
  return (
    <>
      <div className="mt-10 mb-4 flex flex-wrap items-center gap-x-5 gap-y-3">
        <Switch name="Version" options={files.map((f) => [f.label, f.label] as const)} value={label} onChange={(next) => { setLabel(next); setId(null); }} />
        <p className="text-ink-soft text-[15px]">
          {file.runs.length === 1 ? "One live run. The full measurement comes with the final version." : `${file.runs.length} questions. The slowest one is shown first.`}
        </p>
      </div>
      <TracePlayer key={`${label} ${run.id}`} run={run} created={file.created} />
      {file.runs.length > 1 && <Skyline file={file} chosen={run.id} onChoose={setId} />}
    </>
  );
}
