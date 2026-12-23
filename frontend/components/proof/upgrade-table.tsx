type Row = { name: string; asks: string; before: string | null; after: string | null; files: string[] };

function Meter({ value }: { value: string }) {
  const [part = 0, whole = 1] = value.split("/").map(Number);
  return (
    <span className="flex items-center gap-3">
      <span className="w-14 font-semibold tabular-nums">{value}</span>
      <span aria-hidden="true" className="bg-paper-edge h-3 w-24 overflow-hidden rounded-[3px]">
        <span className="bg-ink block h-full" style={{ width: `${(part / whole) * 100}%` }} />
      </span>
    </span>
  );
}

export function UpgradeTable({ rows }: { rows: Row[] }) {
  return (
    <section aria-labelledby="upgrades" className="card mt-5 p-5 sm:p-8">
      <h2 id="upgrades" className="text-3xl sm:text-4xl">What each upgrade changed</h2>
      <p className="text-ink-soft mt-2 max-w-[68ch]">
        Each upgrade was measured alone, on the questions it was made for. These sets are very small. The complete final version
        on all questions: <strong className="text-ink">not measured yet</strong>, because the free model quota was used up.
      </p>
      <div className="mt-5 overflow-x-auto" tabIndex={0} role="region" aria-label="Results of single upgrades">
        <table className="w-full min-w-[680px] text-left">
          <thead>
            <tr className="border-ink border-b [&>th]:py-2 [&>th]:pr-4"><th scope="col">Upgrade</th><th scope="col">Measured on</th><th scope="col">Before</th><th scope="col">After</th></tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.asks} className="border-paper-edge border-b [&>td]:py-3 [&>td]:pr-4">
                <th scope="row" className="py-3 pr-4">{r.name}</th>
                <td>{r.asks}</td>
                <td>{r.before ? <Meter value={r.before} /> : <span className="text-ink-soft">New</span>}</td>
                <td>{r.after && <Meter value={r.after} />}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-ink-soft mt-4 font-mono text-[13px] break-all">{[...new Set(rows.flatMap((r) => r.files))].map((f) => `evals/results/${f}`).join(", ")}</p>
    </section>
  );
}
