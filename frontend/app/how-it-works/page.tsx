import type { Metadata } from "next";
import { Diagram } from "@/components/system/diagram";

export const metadata: Metadata = { title: "How the system works" };

const DECISIONS = [
  ["Code checks what code can check", "Numbers, page references and test answers are compared by code. A language model never judges another one here."],
  ["Two searches instead of one", "A search for meaning can miss an exact word. A search for words misses a question that uses other words. The ranks of both are merged."],
  ["The model writes programs, a sealed box runs them", "Language models calculate badly. A program is exact, and the reader can see it."],
  ["A weak claim gets a warning and stays", "The small checking model is sometimes wrong. A deleted claim would be a hidden mistake, a warning is not."],
  ["Showing the answer word by word was removed", "It was built and measured. The first words came too little earlier to be worth the extra code, so it went out again."],
  ["No answer is a good answer", "If no passage proves an answer, the system searches once more and then says that it does not know."],
] as const;
const LIMITS = [
  "The test set has 40 questions, written for this project. A difference of one or two questions can be chance.",
  "The upgrades were measured one by one. The complete final version has no full score yet.",
  "No person has graded the answers by hand yet. All scores are checks by code.",
  "The main model and its backup both come from Google. If Google is down, new questions fail.",
  "The documents are synthetic and in English. Scanned pages and pictures are not read.",
  "Everybody sees all documents. There is no login and there are no rights for single files.",
] as const;

export default function SystemPage() {
  return (
    <div className="mx-auto max-w-[1320px] px-4 pt-14 pb-24 sm:px-[3vw] min-[87.5rem]:px-0">
      <h1 className="max-w-[15ch] text-[clamp(2.6rem,5.6vw,5rem)]">Many small parts, one job each</h1>
      <p className="mt-5 max-w-[58ch] text-lg">Three agents share the work. Everything that must be exact is done by normal code.</p>
      <Diagram />
      <div className="mt-16 grid gap-x-16 gap-y-14 lg:grid-cols-[1.25fr_1fr]">
        <section aria-labelledby="why">
          <h2 id="why" className="text-3xl sm:text-4xl">Why it is built this way</h2>
          <dl className="mt-6">
            {DECISIONS.map(([title, text]) => (
              <div key={title} className="border-ink/20 border-t py-4">
                <dt className="text-lg font-semibold">{title}</dt>
                <dd className="text-ink-soft mt-1 max-w-[62ch]">{text}</dd>
              </div>
            ))}
          </dl>
        </section>
        <section aria-labelledby="limits" className="card self-start p-5 sm:p-8">
          <h2 id="limits" className="text-3xl sm:text-4xl">What it cannot do</h2>
          <ul className="mt-5 list-disc space-y-3 pl-5">
            {LIMITS.map((text) => <li key={text}>{text}</li>)}
          </ul>
        </section>
      </div>
    </div>
  );
}
