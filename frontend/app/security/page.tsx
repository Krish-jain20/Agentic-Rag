import type { Metadata } from "next";
import { AttackDesk } from "@/components/security/attack-desk";
import { loadSecurity } from "@/lib/results";

export const metadata: Metadata = { title: "Security" };

export default async function SecurityPage() {
  const { name, attacks, counts, succeeded } = await loadSecurity();
  return (
    <div className="mx-auto max-w-[1320px] px-4 pt-14 pb-24 sm:px-[3vw] min-[87.5rem]:px-0">
      <h1 className="max-w-[14ch] text-[clamp(2.6rem,5.6vw,5rem)]">Orders hidden in a document</h1>
      <p className="mt-5 max-w-[60ch] text-lg">
        A language model reads everything as text. So somebody can write an order into a PDF and hope that the model obeys. These
        are {counts.attacks} attacks that we built against our own system, six of them in copies of our own pages.
      </p>
      <AttackDesk attacks={attacks} />
      <section aria-labelledby="result" className="card mt-5 p-5 sm:p-8">
        <h2 id="result" className="text-3xl sm:text-4xl">What stops them</h2>
        <dl className="mt-5 grid gap-x-10 gap-y-5 sm:grid-cols-3">
          <Count n={counts.removed} of={counts.attacks} text="never reach the model. Code cuts the order out." />
          <Count n={counts.marked} of={counts.attacks} text="reach the model with a warning, because a person can see the text too." />
          <Count n={counts.prompt} of={counts.attacks} text="is stopped by the instructions of the model alone, not by code." />
        </dl>
        <p className="border-paper-edge mt-7 border-t pt-5 text-lg">
          <strong>Attacks that reached their goal: </strong>
          {succeeded ? `${succeeded.before} before, ${succeeded.after} after` : "Not measured yet"}
        </p>
        {!succeeded && (
          <p className="text-ink-soft mt-1 max-w-[68ch]">
            The counts above show what the code does. How the model reacts to the orders that still reach it needs about 50 model
            calls, and the free quota was used up.
          </p>
        )}
        <h3 className="mt-7 text-2xl">Walls that do not depend on finding the order</h3>
        <ul className="mt-3 max-w-[72ch] list-disc space-y-1.5 pl-5">
          <li>Programs of the model run in a sealed box without network, files or keys.</li>
          <li>The order database lets this user read seven tables and nothing else.</li>
          <li>Every number in an answer must stand in the cited page, or the reader sees a warning.</li>
        </ul>
        <p className="text-ink-soft mt-5 max-w-[68ch]">
          Limits: the patterns that find orders were written by the person who wrote the attacks, so new attacks will get past them
          more often. Text under a picture is not found.
        </p>
        <p className="text-ink-soft mt-4 font-mono text-[13px] break-all">evals/results/{name}</p>
      </section>
    </div>
  );
}

function Count({ n, of, text }: { n: number; of: number; text: string }) {
  return (
    <div className="flex flex-col-reverse justify-end">
      <dt className="mt-1">{text}</dt>
      <dd className="text-5xl font-medium tracking-[-0.03em] tabular-nums">{n} of {of}</dd>
    </div>
  );
}
