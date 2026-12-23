/** Shows a synthetic PDF from the backend. */
import { BACKEND } from "@/lib/backend";

export async function GET(_: Request, { params }: { params: Promise<{ file: string }> }): Promise<Response> {
  const { file } = await params;
  if (!/^[\w.-]+\.pdf$/.test(file)) return new Response("Not found", { status: 404 });
  try {
    const reply = await fetch(`${BACKEND}/documents/${encodeURIComponent(file)}`);
    if (!reply.ok) return new Response("Not found", { status: 404 });
    return new Response(reply.body, { headers: { "Content-Type": "application/pdf" } });
  } catch {
    return new Response("The document server is offline", { status: 503 });
  }
}
