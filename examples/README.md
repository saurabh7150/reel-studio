# Examples

Every example runs as it is. The studio writes into the folder it works on, so results go to `projects/`, and these files stay clean.

| Folder | What it shows | Try it |
|---|---|---|
| [bold](bold) | A 30 second reel made of type and graphics, thirteen scenes, Hinglish | `python studio.py make examples/bold/scenes.json --stills` |
| [paper-cut](paper-cut) | A 30 second story with cut-paper people and things, twelve scenes, Hinglish | `python studio.py make examples/paper-cut/scenes.json --stills` |
| [small-scenes](small-scenes) | The shortest complete `scenes.json`, four scenes | `python studio.py make examples/small-scenes/scenes.json --stills` |
| [small-plan](small-plan) | The shortest complete `plan.json`, with words, captions and a cue | copy the folder to `projects/small-plan`, then `python studio.py stills projects/small-plan` |

Leave out `--stills` to draw the film. Worked examples with what to look at: [docs/examples](../docs/examples). The formats: [plan.json](../docs/plan-format.md), [scenes.json](../docs/scenes-format.md).
