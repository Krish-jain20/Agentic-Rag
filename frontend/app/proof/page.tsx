import type { Metadata } from "next";
import { ProofBoard, type BoardVersion, type Tile } from "@/components/proof/proof-board";
import { RetrievalTable } from "@/components/proof/retrieval-table";
import { UpgradeTable } from "@/components/proof/upgrade-table";
import { type AnswerFile, loadProof, loadUpgrades } from "@/lib/results";

export const metadata: Metadata = { title: "Proof" };

const fraction = (text: string): [number, number] => {
  const [part, whole] = text.split("/").map(Number);
  return [part ?? 0, whole ?? 0];
};

/** Only what the page shows goes to the browser, because a results file holds every passage. */
function board(entry: { id: string; label: string; built: string; answers: string; file: AnswerFile }): BoardVersion {
  const { file } = entry;
  const [wrongRefusals, answerable] = fraction(file.metrics.wrong_refusals);
  const bars: BoardVersion["bars"] = [
    { name: "Correct answers", note: "right behaviour, number and key words, checked by code", value: fraction(file.metrics.correct_by_code) },
    { name: "Refused when it should", note: "questions no document answers", value: fraction(file.metrics.correct_refusals) },
    { name: "Answered when it should", note: "did not refuse a question it could answer", value: [answerable - wrongRefusals, answerable] },
    { name: "Sent to the right agent", note: "questions that need exactly one agent", value: file.metrics.routing ? fraction(file.metrics.routing) : null },
  ];
  return {
    id: entry.id,
    label: entry.label,
    built: entry.built,
    created: file.created,
    fileName: entry.answers,
    model: file.config.llm_model,
    bars,
    byHand: { correct: file.metrics.correct_by_hand, faithful: file.metrics.faithful_by_hand },
    speed: {
      p50: file.metrics.latency_ms_p50,
      p95: file.metrics.latency_ms_p95,
      calls: file.metrics.llm_calls_per_question,
      tokens: file.metrics.tokens_per_question,
    },
    results: Object.fromEntries(
      file.questions.map((q) => [
        q.id,
        {
          correct: q.correct,
          refused: q.run.answer?.outcome === "not_enough_evidence",
          answer: q.run.answer?.claims.map((c) => c.text).join(" ") || q.run.answer?.reason || q.error || "",
          sources: [...new Set(q.run.answer?.claims.flatMap((c) => c.citations.map((s) => `${s.file}, page ${s.page}`)) ?? [])],
          missing: q.missing,
          recall: q.recall_at_5,
          route: q.route ?? "",
          calls: q.llm_calls,
        },
      ]),
    ),
  };
}

export default async function ProofPage() {
  const [{ cases, versions, retrieval }, upgrades] = await Promise.all([loadProof(), loadUpgrades()]);
  const tiles: Tile[] = cases.map(({ id, type, question, expected_answer }) => ({ id, type, question, expected: expected_answer }));
  return (
    <div className="mx-auto max-w-[1320px] px-4 pt-14 pb-24 sm:px-[3vw] min-[87.5rem]:px-0">
      <ProofBoard tiles={tiles} versions={versions.map(board)}>
        <div>
          <h1 className="max-w-[13ch] text-[clamp(2.6rem,5.6vw,5rem)]">40 questions, failures included</h1>
          <p className="mt-5 max-w-[54ch] text-lg">
            Each tile is one test question with a known answer and page. The test set is small: one question is about 3%, so a
            difference of a few questions can be chance.
          </p>
        </div>
      </ProofBoard>
      <RetrievalTable rows={retrieval} />
      <UpgradeTable rows={upgrades} />
    </div>
  );
}
