#!/usr/bin/env python3
"""Build the Digital Blitz blog into public/.

Each post lives in posts/<slug>/:
  meta.json   title, seo_title, description, dek, category, date, updated, read_min, hero{file,alt}
  body.html   the article body (HTML fragment; images reference /blog/img/<slug>/<file>)
  img/        images for the post (copied to public/blog/img/<slug>/)
  gbp.md      the matching Google Business Profile post (not published on the site)

Run from the repo root:  python3 tools/build_blog.py
Writes public/blog/<slug>.html, public/blog/index.html, public/blog/feed.xml,
public/sitemap.xml and public/robots.txt.
"""
import json, os, shutil, html, glob, datetime, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "public")
SITE = "https://digitalblitzpro.com"
AUTHOR = "Kenny Pedersen"
HEADER = open(os.path.join(ROOT, "tools/partials/header.html")).read()
FOOTER = open(os.path.join(ROOT, "tools/partials/footer.html")).read()
SCAN = "https://barrier.digitalblitzpro.com/territory-scan"


def head(title, desc, canonical, og_image=None, og_type="website", extra=""):
    og = f'<meta property="og:image" content="{SITE}{og_image}">\n<meta name="twitter:image" content="{SITE}{og_image}">' if og_image else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
}})(window,document,'script','dataLayer','GTM-5285V495');</script>
<!-- End Google Tag Manager -->
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="Digital Blitz">
<meta name="twitter:card" content="summary_large_image">
{og}
<link rel="alternate" type="application/rss+xml" title="Digital Blitz blog" href="{SITE}/blog/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Public+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/blog.css">
<link rel="icon" type="image/png" href="/assets/favicon.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
{extra}
</head>
<body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-5285V495"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
"""


def nav_current(h):
    return h.replace("<li><a href='/blog'>Blog</a></li>", "<li><a aria-current='page' href='/blog'>Blog</a></li>")


def tail():
    return FOOTER + '\n<script src="/assets/site.js"></script>\n</body>\n</html>\n'


def nice_date(d):
    dt = datetime.date.fromisoformat(d)
    return dt.strftime("%B ") + str(dt.day) + dt.strftime(", %Y")


def load_posts():
    posts = []
    for m in sorted(glob.glob(os.path.join(ROOT, "posts/*/meta.json"))):
        meta = json.load(open(m))
        d = os.path.dirname(m)
        meta["dir"] = d
        meta["slug"] = meta.get("slug") or os.path.basename(d)
        if meta.get("draft"):
            continue
        meta["body"] = open(os.path.join(d, "body.html")).read()
        posts.append(meta)
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def build_post(p, all_posts):
    slug = p["slug"]
    url = f"{SITE}/blog/{slug}"
    imgdir = os.path.join(PUB, "blog/img", slug)
    src_img = os.path.join(p["dir"], "img")
    if os.path.isdir(src_img):
        shutil.rmtree(imgdir, ignore_errors=True)
        shutil.copytree(src_img, imgdir)
    hero = p.get("hero") or {}
    hero_src = f"/blog/img/{slug}/{hero['file']}" if hero.get("file") else None
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BlogPosting",
                "headline": p["title"],
                "description": p["description"],
                "datePublished": p["date"],
                "dateModified": p.get("updated", p["date"]),
                "author": {"@type": "Person", "name": AUTHOR, "url": f"{SITE}/about"},
                "publisher": {"@type": "Organization", "name": "Digital Blitz", "url": SITE,
                              "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/logo-line.png"}},
                "mainEntityOfPage": url,
                **({"image": f"{SITE}{hero_src}"} if hero_src else {}),
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                    {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog"},
                    {"@type": "ListItem", "position": 3, "name": p["title"], "item": url},
                ],
            },
        ],
    }
    if p.get("faq"):
        ld["@graph"].append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]})
    extra = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"
    out = head(p.get("seo_title", p["title"]) + " | Digital Blitz", p["description"], url, hero_src, "article", extra)
    out += nav_current(HEADER)
    hero_html = ""
    if hero_src:
        hero_html = f'<figure class="hero-img"><img src="{hero_src}" alt="{html.escape(hero.get("alt",""))}" width="1536" height="1024" fetchpriority="high"></figure>'
    upd = ""
    if p.get("updated") and p["updated"] != p["date"]:
        upd = f"<span>Updated {nice_date(p['updated'])}</span>"
    faq_html = ""
    if p.get("faq"):
        faq_html = '<h2 id="faq">Quick answers</h2>' + "".join(
            f"<h3>{html.escape(q)}</h3><p>{html.escape(a)}</p>" for q, a in p["faq"])
    body, sources = p["body"], ""
    if '<div class="sources">' in body:
        i = body.index('<div class="sources">')
        body, sources = body[:i], body[i:]
    body += faq_html
    others = [o for o in all_posts if o["slug"] != slug][:3]
    more = ""
    if others:
        more = '<h2 style="margin-top:56px">Keep reading</h2><div class="cards" style="margin-top:18px">' + "".join(card(o) for o in others) + "</div>"
    out += f"""<article class="post"><div class="wrap">
<div class="crumbs"><a href='/'>Home</a> / <a href='/blog'>Blog</a></div>
<span class="kick">{html.escape(p.get('category','Marketing'))}</span>
<h1>{html.escape(p['title'])}</h1>
<p class="dek">{html.escape(p.get('dek',''))}</p>
<div class="byline"><span>By <b>{AUTHOR}</b></span><span>{nice_date(p['date'])}</span>{upd}<span>{p.get('read_min',8)} min read</span></div>
{hero_html}
<div class="body">
{body}
<div class="cta-box"><h2>See where you rank before the season does</h2>
<p>Your free Territory Scan maps where you show up on Google Maps across your service area, block by block, and who beats you where you don't. Takes about two minutes to request.</p>
<a class="btn btn-c" href="{SCAN}">Get my free Territory Scan</a></div>
<div class="author"><img src="/assets/favicon.png" alt="" width="48" height="48" style="border-radius:10px"><div><b>{AUTHOR}</b>Owner of Digital Blitz. Has run Google Ads, Local Services Ads and local SEO for pest control companies for years. One pest company per city.</div></div>
{sources}
{more}
</div>
</div></article>
"""
    out += tail()
    os.makedirs(os.path.join(PUB, "blog"), exist_ok=True)
    open(os.path.join(PUB, "blog", slug + ".html"), "w").write(out)


def card(p):
    hero = p.get("hero") or {}
    img = f'<img src="/blog/img/{p["slug"]}/{hero["file"]}" alt="{html.escape(hero.get("alt",""))}" loading="lazy" width="600" height="400">' if hero.get("file") else ""
    return f"""<a class="card" href="/blog/{p['slug']}">{img}<div class="in"><span class="tag">{html.escape(p.get('category','Marketing'))}</span><h2>{html.escape(p['title'])}</h2><p>{html.escape(p['description'])}</p><span class="meta">{nice_date(p['date'])} · {p.get('read_min',8)} min read</span></div></a>"""


def build_index(posts):
    desc = "Marketing playbooks for pest control owners: Google Maps, AI search, Google Ads, Local Services Ads, reviews and seasonal planning. Researched, specific, no fluff."
    out = head("Pest Control Marketing Blog | Digital Blitz", desc, f"{SITE}/blog")
    out += nav_current(HEADER)
    out += f"""<section class="bindex"><div class="wrap">
<div class="crumbs"><a href='/'>Home</a> / Blog</div>
<h1>The Pest Control Marketing Blog</h1>
<p class="dek">Playbooks for pest control owners who want more calls from Google Maps, AI search and ads. Real numbers, plain English, nothing generic.</p>
<div class="cards">{''.join(card(p) for p in posts)}</div>
</div></section>
"""
    out += tail()
    open(os.path.join(PUB, "blog", "index.html"), "w").write(out)


def build_feed(posts):
    items = ""
    for p in posts[:30]:
        dt = datetime.datetime.fromisoformat(p["date"] + "T12:00:00").strftime("%a, %d %b %Y %H:%M:%S -0500")
        items += f"""<item><title>{html.escape(p['title'])}</title><link>{SITE}/blog/{p['slug']}</link><guid>{SITE}/blog/{p['slug']}</guid><pubDate>{dt}</pubDate><description>{html.escape(p['description'])}</description></item>\n"""
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Digital Blitz: Pest Control Marketing Blog</title><link>{SITE}/blog</link><description>Marketing playbooks for pest control owners.</description><language>en-us</language>
{items}</channel></rss>
"""
    open(os.path.join(PUB, "blog", "feed.xml"), "w").write(feed)


def build_sitemap(posts):
    today = datetime.date.today().isoformat()
    urls = []
    for f in sorted(glob.glob(os.path.join(PUB, "*.html"))):
        name = os.path.basename(f)[:-5]
        loc = SITE + "/" if name == "index" else f"{SITE}/{name}"
        urls.append((loc, None))
    urls.append((f"{SITE}/blog", posts[0]["date"] if posts else today))
    for p in posts:
        urls.append((f"{SITE}/blog/{p['slug']}", p.get("updated", p["date"])))
    body = "".join(f"<url><loc>{u}</loc>" + (f"<lastmod>{m}</lastmod>" if m else "") + "</url>\n" for u, m in urls)
    open(os.path.join(PUB, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n")
    open(os.path.join(PUB, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")


def check(posts):
    """Fail loudly on broken local links or missing images."""
    bad = []
    for f in glob.glob(os.path.join(PUB, "blog", "*.html")):
        s = open(f).read()
        for ref in re.findall(r'(?:src|href)="(/[^"#?]*)"', s):
            path = ref.rstrip("/")
            cands = [PUB + path, PUB + path + ".html", PUB + path + "/index.html"]
            if path == "" or any(os.path.exists(c) for c in cands):
                continue
            bad.append((os.path.basename(f), ref))
    if bad:
        raise SystemExit("Broken links/images: " + repr(bad))


if __name__ == "__main__":
    posts = load_posts()
    for p in posts:
        build_post(p, posts)
    build_index(posts)
    build_feed(posts)
    build_sitemap(posts)
    check(posts)
    print(f"Built {len(posts)} post(s): " + ", ".join(p["slug"] for p in posts))
