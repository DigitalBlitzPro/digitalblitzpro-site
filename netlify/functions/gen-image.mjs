// Private image generator for the blog automation (Netlify AI Gateway).
// POST /api/gen-image  header: x-gen-key: <IMAGE_GEN_KEY>
// body: { prompt, model?, size?, quality?, format? }  -> { b64, format, model, ms, usage }
import OpenAI from "openai";

export default async (req) => {
  if (req.method !== "POST") return new Response("Not found", { status: 404 });
  const key = process.env.IMAGE_GEN_KEY;
  if (!key || req.headers.get("x-gen-key") !== key) return new Response("Not found", { status: 404 });
  if (!process.env.OPENAI_BASE_URL)
    return Response.json({ error: "AI Gateway not active on this site" }, { status: 503 });

  let body;
  try { body = await req.json(); } catch { return Response.json({ error: "Body must be JSON" }, { status: 400 }); }
  const prompt = (body.prompt || "").toString().slice(0, 4000);
  if (!prompt) return Response.json({ error: "prompt required" }, { status: 400 });

  const model = body.model || "gpt-image-2";
  const size = body.size || "1536x1024";
  const quality = body.quality || "medium";
  const format = body.format || "jpeg";
  const t0 = Date.now();
  try {
    const client = new OpenAI();
    const r = await client.images.generate({
      model, prompt, size, quality, n: 1,
      output_format: format,
      ...(format === "png" ? {} : { output_compression: 88 }),
    });
    const b64 = r.data?.[0]?.b64_json;
    if (!b64) return Response.json({ error: "No image returned", raw: r }, { status: 502 });
    return Response.json({ b64, format, model, size, quality, ms: Date.now() - t0, usage: r.usage || null });
  } catch (e) {
    return Response.json({ error: String(e?.message || e), status: e?.status || null, ms: Date.now() - t0 }, { status: 500 });
  }
};

export const config = { path: "/api/gen-image", method: "POST" };
