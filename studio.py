#!/usr/bin/env python3
"""Reel Studio: one front door for every tool.

Add --help after a command for its options, and --json for the answer as data (for an AI or a script).
New projects go to projects/, which git ignores. Guide for any AI: AGENTS.md
"""

import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from core import report
from core.commands import COMMANDS, GROUPS
from core.report import Stop

ROOT = Path(__file__).resolve().parent
WINDOWS = os.name == 'nt'
VENV = ROOT / '.venv'
PY = VENV / ('Scripts/python.exe' if WINDOWS else 'bin/python')
MODEL = 'mobiuslabsgmbh/faster-whisper-large-v3-turbo'
INSTALL = {
    'ffmpeg': dict(
        Windows='winget install Gyan.FFmpeg', Darwin='brew install ffmpeg', Linux='sudo apt install ffmpeg'
    ),
    'node': dict(
        Windows='winget install OpenJS.NodeJS.LTS',
        Darwin='brew install node',
        Linux='install version 20 or newer from https://nodejs.org',
    ),
    'chrome': dict(
        Windows='winget install Google.Chrome',
        Darwin='brew install --cask google-chrome',
        Linux='install it from https://www.google.com/chrome',
    ),
    'blender': dict(
        Windows='winget install BlenderFoundation.Blender',
        Darwin='brew install --cask blender',
        Linux='install it from https://www.blender.org/download/',
    ),
}


def help_text():
    out = [__doc__.strip(), '']
    for key, title in GROUPS.items():
        out.append(title)
        out += [f"  {n:10} {c['does']}" for n, c in COMMANDS.items() if c['group'] == key]
        out.append('')
    out.append('Start here:  python studio.py setup')
    return '\n'.join(out)


def version(*cmd):
    """First line a program prints about itself, or None when it does not run."""
    try:
        r = subprocess.run(
            [str(c) for c in cmd], capture_output=True, encoding='utf-8', errors='replace', timeout=60
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return (r.stdout.strip() or r.stderr.strip()).split('\n')[0] if r.returncode == 0 else None


def parts():
    """[(name, needed, what was found or None, how to get it)]"""
    system = platform.system()
    node = version('node', '--version')
    old = node and int(node.lstrip('v').split('.')[0]) < 18
    chrome = node and version('node', ROOT / 'fx/lib/where-chrome.mjs')
    packages = PY.exists() and version(
        PY, '-c', 'import cv2, faster_whisper, scipy, onnxruntime; print("ready")'
    )
    setup = 'python studio.py setup'
    modules = (ROOT / 'fx/node_modules/playwright-core').exists()  # the search for Chrome needs it
    return [
        (
            'ffmpeg',
            True,
            shutil.which('ffprobe') and version('ffmpeg', '-version'),
            INSTALL['ffmpeg'][system],
        ),
        ('node', True, None if old else node, INSTALL['node'][system]),
        (
            'chrome',
            True,
            chrome,
            (
                INSTALL['chrome'][system]
                if node and modules
                else 'install node first, then check again' if not node else setup
            ),
        ),
        ('python packages', True, packages, setup),
        ('fonts and 3D', True, (ROOT / 'fx/node_modules/three').exists() and 'ready', setup),
        (
            'cut-out model',
            True,
            (ROOT / 'fx/models/modnet.onnx').exists() and 'ready',
            'download the project again',
        ),
        (
            'speech model',
            False,
            packages and speech_model(),
            'fetched the first time a tool listens (1.6 GB)',
        ),
        (
            'film paper',
            False,
            packages and film_ready(),
            'optional, for the look film-paper: python studio.py setup --film (about 430 MB)',
        ),
    ]


def film_ready():
    """Which Blender the look film-paper would use, or None."""
    code = 'import camera, shapely; b = camera.blender(); print("Blender" if b else "")'
    return version(PY, '-c', f'import sys; sys.path.insert(0, {str(ROOT / "paperfilm")!r}); {code}')


def setup_film():
    """Blender for the look film-paper: as a Python package where there is one, else the app."""
    if not PY.exists():
        raise Stop('Set up the studio first', next='python studio.py setup')
    sh(PY, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', 'shapely>=2')
    if not film_ready():
        try:
            sh(PY, '-m', 'pip', 'install', '--disable-pip-version-check', '--only-binary', ':all:', 'bpy')
        except subprocess.CalledProcessError:
            pass
    if not film_ready():
        raise Stop(
            'Blender is not offered as a package for this Python version',
            next=f"install the Blender app, then run this again: {INSTALL['blender'][platform.system()]}",
        )
    check()


def speech_model():
    found = version(
        PY,
        '-c',
        f'from faster_whisper.utils import download_model; download_model("{MODEL}", local_files_only=True); print("ready")',
    )
    return found


def check():
    rows = parts()
    for name, needed, found, how in rows:
        mark = '  ok       ' if found else '  MISSING  ' if needed else '  later    '
        print(f"{mark}{name:16}{found if found else how}")
    missing = [
        dict(where=n, problem='missing', fix=how) for n, needed, found, how in rows if needed and not found
    ]
    if missing:
        raise Stop(f'{len(missing)} missing', problems=missing, next=missing[0]['fix'])
    report.done(next='python studio.py selftest', found={n: f for n, _, f, _ in rows})


def sh(*cmd, **k):
    print('>', ' '.join(Path(str(c)).name if os.sep in str(c) else str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **k)


def setup():
    if sys.version_info < (3, 10):
        raise Stop(
            f'Python 3.10 or newer is needed, this is {platform.python_version()}',
            next='install it from https://www.python.org/downloads/',
        )
    if not PY.exists():
        sh(sys.executable, '-m', 'venv', VENV)
    sh(PY, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', '-r', ROOT / 'requirements.txt')
    npm = shutil.which('npm')
    if npm:
        sh(npm, 'install', '--no-fund', '--no-audit', '--loglevel=error', cwd=ROOT / 'fx')
    from core import skills

    skills.sync()  # .agents/skills is a copy, for the AIs that look there
    sys.stdout.flush()
    if not speech_model():
        print('Speech model: 1.6 GB, once. Ctrl+C skips it; it is then fetched when a tool first listens.')
        try:
            sh(
                PY,
                '-c',
                f'from faster_whisper.utils import download_model; download_model("{MODEL}")',
                env={**os.environ, 'HF_HUB_DISABLE_XET': '1'},
            )
        except (KeyboardInterrupt, subprocess.CalledProcessError):
            print('Skipped.')
    check()


def call(name, args):
    """Run a tool in the studio's own Python (or Node), with UTF-8 everywhere."""
    c = COMMANDS[name]
    args = list(args)
    wants_help = {'-h', '--help'} & set(args)
    if c.get('project') and args and not args[0].startswith('-') and not {'-o', '--out'} & set(args):
        first = Path(args[0]).resolve()
        if not (first.is_dir() or first.name == 'scenes.json' and ROOT / 'projects' in first.parents):
            title = first.parent.name if first.name == 'scenes.json' else first.stem
            args += ['-o', str(ROOT / 'projects' / f"{title}-{c['project']}")]
    if c['tool'].endswith('.mjs'):
        cmd = ['node', ROOT / c['tool'], *args]
    else:
        if not PY.exists() and name not in ('describe', 'effects', 'toolbox', 'selftest') and not wants_help:
            try:
                import cv2, scipy  # noqa: E401, F401 - someone's own Python that already has the packages
            except ImportError:
                raise Stop('The studio is not set up on this computer yet', next='python studio.py setup')
        cmd = [PY if PY.exists() else sys.executable, ROOT / c['tool'], *c.get('extra', []), *args]
    env = {**os.environ, 'PYTHONUTF8': '1', 'STUDIO_NAME': name}
    return [str(x) for x in cmd], env


def empty_file():
    """A new empty file for a tool's report, closed again: Windows will not delete a file that is still open."""
    handle, name = tempfile.mkstemp(suffix='.json')
    os.close(handle)
    return Path(name)


def run_json(name, args):
    """Run a tool and print one JSON object; the tool's own lines go to stderr."""
    file = empty_file()
    try:
        cmd, env = call(name, args)
        r = subprocess.run(cmd, env={**env, 'STUDIO_RESULT': str(file)}, stdout=sys.stderr)
        text = file.read_text(encoding='utf-8')
        result = json.loads(text) if text else dict(ok=r.returncode == 0)
        if not result['ok'] and not result.get('error') and not result.get('checks'):
            result['error'] = 'it stopped; the reason is in the lines above'
        code = r.returncode
    except Stop as e:
        result, code = dict(ok=False, error=str(e), problems=e.problems, next=e.next), 2
    finally:
        file.unlink(missing_ok=True)
    print(json.dumps(dict(command=name, **result), ensure_ascii=False, indent=1))
    return code


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(
            encoding='utf-8', errors='replace'
        )  # Windows would trip over Hindi and the rupee sign
    args = sys.argv[1:]
    as_json = '--json' in args
    args = [a for a in args if a != '--json']
    if not args or args[0] in ('-h', '--help', 'help'):
        print(help_text())
        return 0
    name, args = args[0], args[1:]
    if name not in COMMANDS:
        import difflib

        near = difflib.get_close_matches(name, COMMANDS, 3, 0.5)
        problem = Stop(
            f'No command called "{name}"',
            next=f"did you mean: {', '.join(near)}?" if near else 'python studio.py --help',
        )
        if as_json:
            print(
                json.dumps(
                    dict(command=name, ok=False, error=str(problem), next=problem.next), ensure_ascii=False
                )
            )
            return 2
        raise problem
    if name in ('setup', 'check'):
        film = name == 'setup' and '--film' in args
        job = setup_film if film else setup if name == 'setup' else check
        if not as_json:
            return job()
        file = empty_file()
        env = {**os.environ, 'STUDIO_RESULT': str(file)}
        code = subprocess.run([sys.executable, __file__, name, *args], env=env, stdout=sys.stderr).returncode
        print(file.read_text(encoding='utf-8') or json.dumps(dict(ok=code == 0)))
        file.unlink()
        return code
    if as_json:
        return run_json(name, args)
    cmd, env = call(name, args)
    return subprocess.run(cmd, env=env).returncode


if __name__ == '__main__':
    report.run(main)
