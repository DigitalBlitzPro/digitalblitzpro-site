# Digital Blitz blog + GBP post playbook

Every scheduled run follows this file. It produces **one blog post** on digitalblitzpro.com and **one matching Google Business Profile post** on the Digital Blitz profile, three times a week (Mon / Wed / Fri).

## Who we write for
Owners and GMs of local pest control companies (usually 1–30 trucks, owner-run). They know pests cold and marketing less well. They're busy, skeptical of agencies, and allergic to fluff. Every post must leave them with something specific they can do or decide this week.

## Voice
- Straight-talking operator who knows pest control. Short sentences. Plain English. No hype, no "in today's digital landscape", no emoji.
- Specific beats general: real numbers, real months, real search terms, real examples from pest jobs.
- Light humor is fine; never at the customer's expense.
- Brand names: **Digital Blitz** (never "Digital Blitz Pro" in public copy), **Blitz Barrier** (never just "Barrier"), **Free Territory Scan**. Never show prices for Local SEO or Paid Ads. Don't name clients.
- Link to our own pages where they genuinely fit: /, /paid-ads, /google-business-profile, /service-and-city-pages, /review-requests, /ai-search, /directory-listings, /missed-call-text-back, /monthly-territory-scan, /new-website, other /blog posts. CTA to the scan is added by the template; don't add a second scan CTA in the body.

## Research rules (non-negotiable)
1. Pick the next topic from `posts/_topics.md` (top unchecked line), unless something timely beats it (Google/LSA change, NPMA release, season starting in 2–4 weeks). Check `posts/` so you never repeat an existing post's angle.
2. Use live data: Semrush (keyword volume, CPC, SERP) through the Semrush connector, plus web search for primary sources (Google docs/announcements, NPMA/PPMA, university extension, PCT/PMP magazine, Ahrefs/BrightLocal/Whitespark studies, FTC/FCC for compliance topics).
3. **Never invent a statistic.** Every number gets a source in the Sources list. If you can't verify it, cut it. Say "about" when data is estimated. State the data month for Semrush numbers.
4. Minimum 5 credible sources. Paraphrase. Never copy more than a short phrase from any source.
5. Translate study numbers for owners: drop method details that don't matter to them (sample filters like "English pages", dataset names), and say when a national stat overstates or understates what a local pest company will see.
6. Things that change fast (Google features, LSA rules, AI search) must be checked against a source from the last 6 months.

## Post structure
- `title` (≤ 70 chars ideal), `seo_title` (≤ 60), `description` (150–160), `dek` (1–2 sentences), `category` (one of: Seasonal planning, Google Maps, AI search, Google Ads & LSA, Reviews, Websites, Operations & follow-up), `date`, `updated`, `read_min` (words / 230, rounded), `hero{file,alt}`, 3 `faq` pairs (real questions owners search; answers 1–3 sentences).
- Body (1,400–2,200 words): `takeaways` box → hook (2–3 short paragraphs) → H2 sections (use `.stat` tiles, `.month` panels, lists, a blockquote at most once) → "bottom line" with one soft Blitz Barrier or Paid Ads mention → `<div class="sources">` list at the very end (the builder moves it under the CTA).
- Use the existing post `posts/pest-control-marketing-calendar-2027/` as the formatting reference.

## Images: 2–3 AI photos + 1–2 infographics per post
**AI photos** (Netlify AI Gateway through our own private function on digitalblitzpro.com — Vercel is no longer used):
- Get the key: Netlify connector `manage-env-vars` with `getAllEnvVars` on site `64ceaa6f-5bf1-4609-bfb6-64389692f6e8`, read `IMAGE_GEN_KEY`. Never print it in messages, logs or commits.
- Generate: `python3 tools/gen_image.py "<prompt>" out.jpg [quality]` (needs `IMAGE_GEN_KEY` in the environment). It starts a background job at `POST https://digitalblitzpro.com/api/gen-image` (model `gpt-image-2`, 1536x1024, quality `medium` by default) and polls `/api/gen-image-result` until the image is ready: about 25–30 s and ~4¢ at `medium`. `high` is allowed now (no 60-second limit; the job can run up to 15 minutes) but costs more, so use it only for the hero image.
- Hero is required; 1–2 more inline photos placed in the relevant sections as `<figure><img ... loading="lazy"><figcaption>`.
- Photorealistic, documentary/editorial style: pest techs, trucks, homes, owners, offices, inspection details, pests close-up. Plain navy uniforms. **No logos, no readable text, no brand names, no real people.** No gore. No children.
- Convert to WebP (quality ~84) with a descriptive filename (e.g. `termite-swarmers-windowsill.webp`) and also save the hero as `.jpg` for the GBP post. Write real alt text.
- If generation fails twice, stop and report. Don't publish a post without its photos, and never use another site's or a client's media library.

**Infographics** (rendered by us, never by an image model, so the text is always right):
- Write an HTML file using the brand system (navy `#07141c`, panels `#0d202c`, cyan `#00d4ff`, green/amber/red only for good/warn/bad; Bebas Neue headings, Public Sans text; 1200px wide; the real Digital Blitz logo bottom right (`<img src="../../public/assets/logo-line.png">`, 44px tall — never type the name as a stand-in logo); source line bottom left). Examples: `tools/infographic-examples/`.
- Render with `python3 tools/render.py in.html out.png` (Playwright + Chrome, 2x), then convert to WebP 1600 wide.
- Look at every rendered image before using it: no clipped text, no overflow, numbers match the article.

## Build, check, deploy
1. Add `posts/<slug>/meta.json`, `body.html`, `img/*`, `gbp.md`. Slug = main keyword, lowercase, hyphens.
2. `python3 tools/build_blog.py` must print "Built N post(s)" with no broken links.
3. Screenshot the post at 1280px and 390px wide (serve `public/` locally) and look at it. Fix anything broken.
4. Commit and push to `main` of DigitalBlitzPro/digitalblitzpro-site.
5. Deploy the `public/` folder to Netlify site `64ceaa6f-5bf1-4609-bfb6-64389692f6e8` (digital-blitz-site) with the Netlify connector's deploy-site operation. Keep `public/_redirects`.
6. Check live: the post URL returns 200, the hero and infographics load, /blog lists it, and /sitemap.xml includes it.

## Google Business Profile post (GHL Social Planner)
- GHL location: **Digital Blitz** `SLKT3cS69kwK14GJePYt`
- GBP account ID: `698ea266b450df0b28e477b0_SLKT3cS69kwK14GJePYt_14612810698247892844`
- userId (Kenny): `AdYG3Nq0itL5ET1yLGnt`
- Operation `create-post`: `type: "post"`, `status: "scheduled"`, `scheduleDate` = today at 10:15 America/Detroit if that's at least 30 minutes away, otherwise the next day at 10:15 (ISO with offset), `media: [{url: <live https URL of the hero .jpg>, type: "image/jpeg"}]`, `gmbPostDetails: {gmbEventType: "STANDARD", actionType: "learn_more", url: <post URL + ?utm_source=google&utm_medium=organic&utm_campaign=gbp-post>}`.
- Copy: 700–1,200 characters, same topic as the post, 2–4 concrete takeaways with numbers, no hashtags, no phone numbers or URLs in the text (Google rejects them; the button carries the link), ends by pointing to the full post. Save it in `gbp.md` with the returned post ID.
- Only after the blog post is live.

## Log
Append one line to `posts/_log.md`: date, slug, sources count, images, GHL post ID, anything that went wrong. Check the topic off in `posts/_topics.md` and add 1–2 new ideas you came across.

## Safety
- Never change other pages on the site, the redirects, or anything in GHL besides creating the one scheduled GBP post.
- If anything fails (image generation, deploy, GHL), finish what you safely can, don't publish half a post, and report exactly what's blocked.
