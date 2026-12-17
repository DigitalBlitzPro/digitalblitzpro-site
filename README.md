# digitalblitzpro.com

Static site for Digital Blitz, deployed to Netlify (`public/` is the published folder).

- `public/` the live site (HTML pages, assets, `_redirects`)
- `posts/` blog source: one folder per post (`meta.json`, `body.html`, `img/`, `gbp.md`)
- `tools/build_blog.py` builds `/blog`, post pages, RSS, sitemap and robots.txt into `public/`
- `tools/BLOG_PLAYBOOK.md` rules for the scheduled blog + Google Business Profile posts
