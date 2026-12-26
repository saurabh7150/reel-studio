---
name: ai-visibility
description: Check whether ChatGPT, Gemini, Perplexity and Claude recommend a business, score each out of 10, name the rivals they recommend, give three next steps, and compare month by month. Use for AI search audits, "does ChatGPT know my business", GEO or AEO checks. Not for normal Google ranking.
---

# Does AI recommend this business?

1. `python studio.py audit new "NAME" --type "dentist" --city "Pune" --site example.com -o projects/NAME` (`--hinglish` for two questions in Hinglish, `--also "Other Spelling"`).
2. Get answers, best way first:
   - Keys are set: `python studio.py audit ask projects/NAME`. It costs the person a little on their own accounts, so ask first.
   - No keys: the person asks the 8 questions in the app in a fresh chat and pastes the answers into `answers/chatgpt.md`, `answers/gemini.md` and so on.
   - You have web search: answer yourself, one search for each question, and save it under your own name, such as `answers/claude.md`. Write what a customer would be told. Do not favour the business.
   Never make up an answer from another AI.
3. `python studio.py audit report projects/NAME`. Read the "Named instead" list: keep only real rivals with `--rivals "A,B"`.
4. Open `report.html`, check it, and give it to the person with the score and the three steps in your message.
5. Next month: `python studio.py audit ask projects/NAME`, or `audit again` to paste by hand. The report then shows what changed.
6. Offer `python studio.py sitecheck URL`: it shows why the website is hard for AI to read.
