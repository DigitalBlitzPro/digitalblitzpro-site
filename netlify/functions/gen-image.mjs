// Private image generator for the blog automation (Netlify AI Gateway).
// Background function: runs up to 15 minutes, so quality "high" no longer hits the 60 s limit.
//
// POST /api/gen-image   header: x-gen-key: <IMAGE_GEN_KEY>
//   body: { id, prompt, model?, size?, quality?, format? }
//   -> empty 202 right away (always, even on a bad key; Netlify answers before this code runs)
// The result is written to the "gen-image" Blobs store under <id>; read it with
// GET /api/gen-image-result?id=<id> (see gen-image-result.mjs).
import OpenAI from "openai";
import { getStore } from "@netlify/blobs";

const ID_RE = /^[A-Za-z0-9_-]{8,64}$/;

export default async (req) => {
  const key = process.env.IMAGE_GEN_KEY;
  if (!key || req.headers.get("x-gen-key") !== key) return;

  let body;
  try { body = await req.json(); } catch { return; }
  const id = (body.id || "").toString();
  if (!ID_RE.test(id)) return;

  const store = getStore("gen-image");
  const save = (data) => store.setJSON(id, { ...data, updated: new Date().toISOString() });

  // Never throw from here: Netlify retries a failed background run (1 and 3 minutes later),
  // which would bill a second and third image. Errors are saved as the result instead.
  const t0 = Date.now();
  try {
    if (!process.env.OPENAI_BASE_URL) return await save({ status: "error", error: "AI Gateway not active on this site" });
    const prompt = (body.prompt || "").toString().slice(0, 4000);
    if (!prompt) return await save({ status: "error", error: "prompt required" });

    const model = body.model || "gpt-image-2";
    const size = body.size || "1536x1024";
    const quality = body.quality || "medium";
    const format = body.format || "jpeg";
    await save({ status: "running", model, size, quality });

    const client = new OpenAI({ timeout: 13 * 60 * 1000, maxRetries: 0 });
    const r = await client.images.generate({
      model, prompt, size, quality, n: 1,
      output_format: format,
      ...(format === "png" ? {} : { output_compression: 88 }),
    });
    const b64 = r.data?.[0]?.b64_json;
    if (!b64) return await save({ status: "error", error: "No image returned", ms: Date.now() - t0 });
    await save({ status: "done", b64, format, model, size, quality, ms: Date.now() - t0, usage: r.usage || null });
  } catch (e) {
    try {
      await save({ status: "error", error: String(e?.message || e), code: e?.status || null, ms: Date.now() - t0 });
    } catch { /* nothing left to do; the poller will time out */ }
  }
};

export const config = { path: "/api/gen-image", method: "POST", background: true };
