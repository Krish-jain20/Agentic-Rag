import type { Metadata } from "next";
import { Story } from "@/components/home/story";
import { loadExamples, loadProof } from "@/lib/results";
import type { Verdict } from "@/components/archive/archive";

export const metadata: Metadata = { title: { absolute: "Quintal knowledge desk" } };

export default async function Home() {
  const [examples, { cases, versions }] = await Promise.all([loadExamples(), loadProof()]);
  const latest = versions.at(-1);
  const verdicts = cases.map(({ id }): Verdict => {
    const row = latest?.file.questions.find((q) => q.id === id);
    return row ? (row.correct ? "right" : "wrong") : "open";
  });
  return (
    <Story
      examples={examples}
      verdicts={verdicts}
      exam={latest ? { correct: latest.file.metrics.correct_by_code, refusals: latest.file.metrics.correct_refusals, file: latest.answers } : null}
    />
  );
}
