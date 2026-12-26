"""One way for every tool to say what it did.

A tool ends with report.done(...). A person sees short lines; with `python studio.py COMMAND ... --json`
an AI gets the same facts as one JSON object:

  {"ok": true, "files": {...}, "checks": [...], "warnings": [...], "next": "...", ...}
  {"ok": false, "error": "...", "problems": [...], "next": "..."}
"""

import json
import os
import subprocess
import sys
import traceback

_warnings = []


class Stop(Exception):
    """A clear stop: what is wrong, what to do next, and the full list of problems if there is one."""

    def __init__(self, message, next=None, problems=None, **facts):
        super().__init__(message)
        self.next = next
        self.problems = problems or []
        self.facts = facts


def warn(message):
    _warnings.append(message)
    print('! ' + message, file=sys.stderr, flush=True)


def _write(result):
    path = os.environ.get('STUDIO_RESULT')
    if path:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, default=str)


def done(files=None, checks=None, next=None, **facts):
    """Finish well. files: {name: path}. checks: [{name, ok, value}]. next: the command or step that follows."""
    files = {k: str(v) for k, v in (files or {}).items() if v}
    checks = checks or []
    ok = all(c['ok'] for c in checks)
    _write(dict(ok=ok, files=files, checks=checks, warnings=_warnings, next=next, **facts))
    for c in checks:
        print(('  ok   ' if c['ok'] else '  FIX  ') + f"{c['name']}: {c['value']}")
    for k, v in files.items():
        print(f'{k}: {v}')
    if next:
        print('next: ' + next)
    return ok


def run(main):
    """Start a tool. Every failure becomes one plain sentence; set STUDIO_DEBUG=1 for the full trace."""
    try:
        code = main()
    except Stop as e:
        _write(dict(ok=False, error=str(e), problems=e.problems, warnings=_warnings, next=e.next, **e.facts))
        print('STOPPED: ' + str(e), file=sys.stderr)
        for p in e.problems:
            print('  - ' + (p if isinstance(p, str) else line(p)), file=sys.stderr)
        if e.next:
            print('next: ' + e.next, file=sys.stderr)
        sys.exit(2)
    except KeyboardInterrupt:
        _write(dict(ok=False, error='stopped by the person'))
        sys.exit(130)
    except SystemExit as e:
        if isinstance(e.code, str):
            _write(dict(ok=False, error=e.code, warnings=_warnings))
            print('STOPPED: ' + e.code, file=sys.stderr)
            sys.exit(2)
        raise
    except BrokenPipeError:  # the reader stopped early, as in `effects | head`
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(0)
    except Exception as e:
        if os.environ.get('STUDIO_DEBUG'):
            traceback.print_exc()
        text = f'{type(e).__name__}: {e}'
        if isinstance(e, subprocess.CalledProcessError):
            text = f'{os.path.basename(str(e.cmd[0]))} failed; its own message is above'
        elif isinstance(e, FileNotFoundError):
            text = f'Not found: {e.filename}'
        _write(dict(ok=False, error=text, warnings=_warnings, next='set STUDIO_DEBUG=1 to see where'))
        print('STOPPED: ' + text, file=sys.stderr)
        sys.exit(1)
    sys.exit(code if isinstance(code, int) and not isinstance(code, bool) else 1 if code is False else 0)


def line(p):
    """One problem as text: where, what, how to fix it."""
    return f"{p['where']}: {p['problem']}" + (f". {p['fix']}" if p.get('fix') else '')
