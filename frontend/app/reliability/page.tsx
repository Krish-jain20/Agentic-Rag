import type { Metadata } from "next";
import { Fallback } from "@/components/reliability/fallback";
import { AskedAgain } from "@/components/reliability/asked-again";
import { StepTable } from "@/components/reliability/step-table";
import { TraceDesk } from "@/components/reliability/trace-desk";
import { loadFallback, loadSpeed, loadTraces } from "@/lib/results";
import { shares } from "@/lib/trace";

export const metadata: Metadata = { title: "Reliability" };

const percent = (share: number) => `${Math.round(share * 100)}%`;

export default async function ReliabilityPage() {
  const [files, fallback, speed] = await Promise.all([loadTraces(), loadFallback(), loadSpeed()]);
  const full = files.find((f) => f.metrics.questions > 1);
  const { model, retry, own } = shares(full?.runs ?? []);
  return (
    <div className="mx-auto max-w-[1320px] px-4 pt-14 pb-24 sm:px-[3vw] min-[87.5rem]:px-0">
      <h1 className="max-w-[15ch] text-[clamp(2.6rem,5.6vw,5rem)]">Where every second goes</h1>
      {full && (
        <p className="mt-5 max-w-[58ch] text-lg">
          In {full.metrics.questions} questions to the base version, the language model took {percent(model)} of the time. Failed
          calls and the pauses after them took {percent(retry)}, and our own code {percent(own)}. Time in our own queue for the free
          model quota is left out.
        </p>
      )}
      <TraceDesk files={files.map(({ label, name, created, metrics, runs }) => ({ label, name, created, runs, p50: metrics.latency_ms_p50, p95: metrics.latency_ms_p95 }))} />
      {full && <StepTable label={full.label} name={full.name} questions={full.metrics.questions} steps={full.metrics.by_step} />}
      <Fallback {...fallback} />
      <AskedAgain {...speed} />
    </div>
  );
}
