"""Copies the skills from .claude/skills, their only home, to .agents/skills.

Claude Code, GitHub Copilot and Cursor read .claude/skills. Codex and Gemini CLI read .agents/skills. A link would do,
but Windows does not make links without extra rights, so the files are copied and this keeps the copy exact.

  python core/skills.py             copy what changed, delete what is gone
  python core/skills.py --check     change nothing; exit code 1 when the two folders differ

sync(check=False) returns the list of files that differ. Edit only .claude/skills.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from core import report  # noqa: E402

HOME = ROOT / '.claude/skills'
COPY = ROOT / '.agents/skills'


def files(folder):
    """{path inside the folder: content}, with the line ends of Windows and Linux counted as the same."""
    if not folder.exists():
        return {}
    return {
        f.relative_to(folder).as_posix(): f.read_bytes().replace(b'\r\n', b'\n')
        for f in sorted(folder.rglob('*'))
        if f.is_file() and f.name != '.DS_Store'
    }


def sync(check=False):
    """Make the copy equal to the home. Returns what differed before."""
    home, copy = files(HOME), files(COPY)
    different = [name for name in sorted({*home, *copy}) if home.get(name) != copy.get(name)]
    if check or not home:
        return different
    for name in different:
        target = COPY / name
        if name in home:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(home[name])
            continue
        target.unlink()
        folder = target.parent
        while folder != COPY and not any(folder.iterdir()):
            folder.rmdir()
            folder = folder.parent
    return different


def main():
    args = sys.argv[1:]
    if '-h' in args or '--help' in args:
        print(__doc__)
        return 0
    check = '--check' in args
    different = sync(check)
    for name in different:
        print(('differs: ' if check else 'copied: ' if (COPY / name).exists() else 'removed: ') + name)
    ok = report.done(
        checks=(
            [
                dict(
                    name='skills',
                    ok=not (check and different),
                    value=f'{len(files(HOME))} files, same in both',
                )
            ]
            if not (check and different)
            else [dict(name='skills', ok=False, value=f'{len(different)} files differ')]
        ),
        next='python core/skills.py' if check and different else None,
    )
    return 0 if ok else 1


if __name__ == '__main__':
    report.run(main)
