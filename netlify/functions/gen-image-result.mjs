// Result lookup for the gen-image background function.
// GET /api/gen-image-result?id=<id>   header: x-gen-key: <IMAGE_GEN_KEY>
//   404 -> unknown id (or the job hasn't written its first status yet)
//   202 -> { status: "running" }
//   200 -> { status: "done", b64, format, model, ms, usage }   (entry is deleted once read)
//   500 -> { status: "error", error }                          (entry is deleted once read)
import { getStore } from "@netlify/blobs";

const ID_RE = /^[A-Za-z0-9_-]{8,64}$/;

export default async (req) => {
  const key = process.env.IMAGE_GEN_KEY;
  if (!key || req.headers.get("x-gen-key") !== key) return new Response("Not found", { status: 404 });

  const id = new URL(req.url).searchParams.get("id") || "";
  if (!ID_RE.test(id)) return Response.json({ error: "bad id" }, { status: 400 });

  const store = getStore("gen-image");
  const job = await store.get(id, { type: "json", consistency: "strong" });
  if (!job) return Response.json({ status: "unknown" }, { status: 404 });
  if (job.status === "running") return Response.json({ status: "running", updated: job.updated }, { status: 202 });

  await store.delete(id);
  return Response.json(job, { status: job.status === "done" ? 200 : 500 });
};

export const config = { path: "/api/gen-image-result", method: "GET" };
