import { redirect } from "next/navigation";

// The home page is built in the finish step
export default function Home() {
  redirect("/ask");
}
