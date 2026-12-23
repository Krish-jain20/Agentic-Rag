import "server-only";

export const BACKEND = process.env.BACKEND_URL ?? "http://127.0.0.1:8000";

/** Shows the backend that X-Visitor comes from this server and not from a visitor. */
export const SITE_TOKEN = process.env.SITE_TOKEN ?? "";

/** The address that the hosting proxy added last. Earlier entries can be invented by the visitor. */
export const visitor = (request: Request) =>
  request.headers.get("x-forwarded-for")?.split(",").at(-1)?.trim() ?? "unknown";
