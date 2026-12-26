# Reel Studio: notes for Claude

A set of video tools behind one command, `python studio.py`. Run it with no arguments to see everything. Use the skill in `.claude/skills` that fits the job: make-reel, find-clips, video-effects, video-to-skill, ai-visibility, local-site, open-tools.

- Run `python studio.py check` first on a new machine, then `setup` if needed.
- Work in `projects/NAME/`. Never change the person's original file.
- Look at stills with your own eyes before every full render, and at frames of the finished film before you hand it over.
- Compare every number and name on screen with what was said. Automatic listening gets them wrong.
- No sample text, invented numbers, fake reviews or fake follower counts in finished work.
- Keep text off the face, and out of the top tenth and bottom fifth of the frame, where apps put their buttons.
- Never post, send, publish or spend money unless the person asks for that step.
- Rendering uses all cores. Render one thing at a time.
- New effects go in `fx/web/fx/`, following `fx/README.md`. After adding one, run `node fx/catalog.mjs --md` and update `docs/EFFECTS.md`.
