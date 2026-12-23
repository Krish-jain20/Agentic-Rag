/** Passes the question to the backend and streams its events back unchanged. */
import { BACKEND, SITE_TOKEN, visitor } from "@/lib/backend";

export async function POST(request: Request): Promise<Response> {
  try {
    const reply = await fetch(`${BACKEND}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Visitor": visitor(request), "X-Site-Token": SITE_TOKEN },
      body: await request.text(),
      signal: request.signal,
      cache: "no-store",
    });
    return new Response(reply.body, {
      status: reply.status,
      headers: {
        "Content-Type": reply.headers.get("content-type") ?? "application/json",
        "Cache-Control": "no-cache, no-transform",
      },
    });
  } catch {
    return Response.json({ detail: "backend offline" }, { status: 503 });
  }
}
