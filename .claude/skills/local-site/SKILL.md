---
name: local-site
description: Build a fast website for a local business from one file of facts, with prices, hours, questions, WhatsApp and call buttons, and the data AI assistants read. Also checks any website for AI readiness. Use for "make a website for my shop/clinic" or "can AI read my site".
---

# Local business website

1. `python studio.py site new -o projects/NAME/business.json`, then fill it with facts the person gave you. `site-kit/example/business.json` shows a full one. Ask for what is missing, never invent it: no made-up reviews, numbers or prices.
2. `pages` are the best part: real questions customers ask ("What does a root canal cost in Pune?"), each answered in the first line. Three to six is plenty.
3. `python studio.py site build projects/NAME/business.json -o projects/NAME/site`. Looks: `calm`, `bold`, `classic`; `color` sets the brand colour.
4. `python studio.py sitecheck projects/NAME/site` should give 90 or more. Then open `index.html` at phone width and look at it.
5. The folder is plain files: any host works (Netlify Drop, Cloudflare Pages, GitHub Pages). Publish only when the person says so.
