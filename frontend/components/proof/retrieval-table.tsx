import type { RetrievalFile } from "@/lib/results";

type Row = { label: string; name: string | null; file: RetrievalFile | null };

export function RetrievalTable({ rows }: { rows: Row[] }) {
  return (
    <section aria-labelledby="search" className="sheet mt-14 p-5 sm:p-8">
      <h2 id="search" className="text-2xl sm:text-3xl">The search on its own</h2>
      <p className="text-ink-soft mt-2 max-w-[68ch]">
        Does the search find the right pages? No language model is involved. Recall@5 is the share of needed pages among the
        first five passages. MRR shows how high the first right page stands: 1 means always first. Follow-up questions are
        searched without rewriting here.
      </p>
      <div className="mt-5 overflow-x-auto" tabIndex={0} role="region" aria-label="Search results by version">
        <table className="w-full min-w-[560px] text-left">
          <thead>
            <tr className="border-ink border-b-2 [&>th]:py-2 [&>th]:pr-4">
              <th scope="col">Search</th>
              <th scope="col">Every page found</th>
              <th scope="col">Recall@5</th>
              <th scope="col">MRR</th>
              <th scope="col">Time p95</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(({ label, file }) => (
              <tr key={label} className="border-paper-edge border-b [&>td]:py-3 [&>td]:pr-4 [&>td]:font-mono [&>td]:text-[15px]">
                <th scope="row" className="py-3 pr-4">{label}</th>
                {file ? (
                  <>
                    <td>{file.metrics.all_pages_found}/{file.metrics.questions}</td>
                    <td>{file.metrics.recall_at_5.toFixed(2)}</td>
                    <td>{file.metrics.mrr.toFixed(2)}</td>
                    <td>{Math.round(file.metrics.latency_ms_p95)} ms</td>
                  </>
                ) : (
                  <td colSpan={4} className="text-ink-soft">Not measured yet</td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-ink-soft mt-4 font-mono text-[13px] break-all">
        {rows.filter((r) => r.name).map((r) => `evals/results/${r.name}`).join(", ")}
      </p>
    </section>
  );
}
