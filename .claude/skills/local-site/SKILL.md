---
name: local-site
description: Build a fast website for a local business from one file of facts, in English, Hindi or both, with prices, hours, questions, WhatsApp and call buttons, and the data AI assistants read. Also checks any website for AI readiness. Use for "make a website for my shop or clinic" or "can AI read my site". Not for web shops or logins.
---

# Local business website

1. `python studio.py site new -o projects/NAME.json`, then fill it with facts the person gave you. `site-kit/example/business.json` and `cafe.json` show full ones. Ask for what is missing. Never invent reviews, numbers or prices.
2. `pages` are the best part: real questions customers ask ("What does a root canal cost in Pune?"), each answered in the first line. Three to six is plenty. `hindi` adds a Hindi side.
3. `python studio.py site build projects/NAME.json -o projects/NAME-site`. `look`: `calm`, `bold`, `classic`, `fresh`, `night`. `layout`: `split`, `cover`, `prices`. `color` sets the brand colour.
4. `python studio.py sitecheck projects/NAME-site` should give 90 or more. Then open `index.html` at phone width and look at it.
5. The folder is plain files, so any host works. Publish only when the person says so.

Worked example: `docs/examples/5-website-from-a-form.md`.
