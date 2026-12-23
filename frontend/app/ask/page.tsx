import type { Metadata } from "next";
import { AskDesk } from "@/components/ask/ask-desk";
import { loadExamples } from "@/lib/results";

export const metadata: Metadata = { title: "Ask" };

export default async function AskPage() {
  return <AskDesk examples={await loadExamples()} />;
}
