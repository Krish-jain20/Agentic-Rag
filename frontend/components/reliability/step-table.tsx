import type { StepNumbers } from "@/lib/results";
import { STEP_NAMES } from "@/lib/trace";
import type { StepName } from "@/lib/types";

const seconds = (ms: number | null) => (ms === null ? "Not measured yet" : ms < 1000 ? `${Math.round(ms)} ms` : `${(ms / 1000).toFixed(1)} s`);

export function StepTable(props: { label: string; name: string; questions: number; steps: Record<string, StepNumbers> }) {
  return (
    <section aria-labelledby="steps" className="card mt-16 p-5 sm:p-8">
      <h2 id="steps" className="text-3xl sm:text-4xl">Step by step</h2>
      <p className="text-ink-soft mt-2 max-w-[68ch]">
        All {props.questions} questions to the {props.label.toLowerCase()} version together. A step does not run for every question. p50 is the time
        that half of the runs did not pass, p95 the time that 95% did not pass.
      </p>
      <div className="mt-5 overflow-x-auto" tabIndex={0} role="region" aria-label="Time, calls and tokens by step">
        <table className="w-full min-w-[760px] text-left whitespace-nowrap tabular-nums">
          <thead>
            <tr className="border-ink border-b [&>th]:py-2 [&>th]:pr-4">
              <th scope="col">Step</th>
              <th scope="col">Times run</th>
              <th scope="col">p50</th>
              <th scope="col">p95</th>
              <th scope="col">Share of the time</th>
              <th scope="col">Model calls</th>
              <th scope="col">Failed calls</th>
              <th scope="col">Tokens in / out</th>
            </tr>
          </thead>
          <tbody>
            {Object.entries(props.steps).map(([name, s]) => (
              <tr key={name} className="border-paper-edge border-b [&>td]:py-3 [&>td]:pr-4">
                <th scope="row" className="py-3 pr-4">{STEP_NAMES[name as StepName]}</th>
                <td>{s.times_run}</td>
                <td>{seconds(s.duration_ms_p50)}</td>
                <td>{seconds(s.duration_ms_p95)}</td>
                <td>
                  {s.share_of_time === null ? "Not measured yet" : (
                    <span className="flex items-center gap-2.5">
                      <span aria-hidden="true" className="bg-paper-edge block h-2 w-24 overflow-hidden rounded-full">
                        <span className="bg-ink block h-full" style={{ width: `${s.share_of_time * 100}%` }} />
                      </span>
                      {(s.share_of_time * 100).toFixed(1)}%
                    </span>
                  )}
                </td>
                <td>{s.calls}</td>
                <td>{s.retries}</td>
                <td>{s.input_tokens.toLocaleString("en-US")} / {s.output_tokens.toLocaleString("en-US")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-ink-soft mt-4 font-mono text-[13px] break-all">evals/results/{props.name}</p>
    </section>
  );
}
