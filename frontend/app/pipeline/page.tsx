import type { Metadata } from "next";
import { Followed } from "@/components/pipeline/followed";
import { loadPipeline } from "@/lib/results";

export const metadata: Metadata = { title: "How the search works" };

export default async function PipelinePage() {
  const { name, rrfK, runs } = await loadPipeline();
  return (
    <div className="mx-auto max-w-[1320px] px-4 pt-14 pb-24 sm:px-[3vw] min-[87.5rem]:px-0">
      <h1 className="max-w-[16ch] text-[clamp(2.6rem,5.6vw,5rem)]">Follow one question to its page</h1>
      <p className="mt-5 max-w-[58ch] text-lg">
        Pick a question. Every slip is a real passage of a real search, with the rank and the score it had.
      </p>
      <Followed runs={runs} rrfK={rrfK} />
      <p className="text-ink-soft mt-5 max-w-[68ch]">
        The answers come from recorded runs. The searches were repeated later to save every rank, and they found the same five
        passages in the same order.
      </p>
      <p className="text-ink-soft mt-3 font-mono text-[13px] break-all">evals/results/{name}</p>
    </div>
  );
}
