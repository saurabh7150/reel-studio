---
name: ai-visibility
description: Check whether ChatGPT, Gemini, Perplexity and Claude recommend a business, score each out of 10, name the rivals they recommend, and give three next steps. Use for AI search audits, "does ChatGPT know my business", GEO or AEO checks.
---

# Does AI recommend this business?

1. `python studio.py audit new "NAME" --type "dentist" --city "Pune" --site example.com -o projects/NAME` (`--hinglish` for two questions in Hinglish, `--also "Other Spelling"`).
2. Get answers, best way first:
   - Keys are set: `python studio.py audit ask projects/NAME`. It costs the person a little on their own accounts, so say so first.
   - No keys: the person asks the 8 questions in the app in a fresh chat and pastes the answers into `answers/chatgpt.md`, `answers/gemini.md` and so on.
   - You can answer as Claude with web search yourself. Save it as `answers/claude.md`, one search per question, and write what a customer would be told. Do not favour the business.
   Never make up an answer from another AI.
3. `python studio.py audit report projects/NAME`. Read the "Named instead" list: take out names that are not real rivals with `--rivals "A,B"`.
4. Open `report.html`, check it, and give it to the person with the score and the three steps in your message.
5. Offer `python studio.py sitecheck URL`: it shows why the website is hard for AI to read.
