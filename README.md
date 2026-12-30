# digitalblitzpro.com

Static site for Digital Blitz, deployed to Netlify (`public/` is the published folder).

- `public/` the live site (HTML pages, assets, `_redirects`)
- `posts/` blog source: one folder per post (`meta.json`, `body.html`, `img/`, `gbp.md`)
- `tools/build_blog.py` builds `/blog`, post pages, RSS, sitemap and robots.txt into `public/`
- `tools/BLOG_PLAYBOOK.md` rules for the scheduled blog + Google Business Profile posts
- `public/ghl/` page code for GHL funnel pages. Each GHL page holds only `<script src="https://digitalblitzpro.com/ghl/<name>.js"></script>`; edit the file here and deploy. `owners.js` is the Blitz Barrier owner landing page (Sales Page split test, variation B).
