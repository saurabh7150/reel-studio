#!/usr/bin/env python3
"""Reel Studio: one front door for every tool.

  python studio.py setup                          install what the tools need (about 2 GB with the speech model)
  python studio.py check                          see what is installed and what is missing

  python studio.py reel talk.mp4 --style glass    talking video to finished reel
  python studio.py clips podcast.mp4              long video to scored vertical clips
  python studio.py reframe wide.mp4 out.mp4       wide video to 9:16 that follows the speaker
  python studio.py style liked.mp4                copy the feel of a reel you like
  python studio.py styles                         the 14 whole-reel looks
  python studio.py effects [word]                 search the effects and caption styles
  python studio.py sheet                          a picture of effects, to choose by eye
  python studio.py sounds                         make the 18 sound effects as .wav files

  python studio.py skill draft tutorial.srt       YouTube video or transcript to a Claude skill
  python studio.py audit new "Shop" --type cafe --city Pune      does AI recommend this business?
  python studio.py site build business.json       website for a local business
  python studio.py sitecheck https://example.com  can AI read this website?
  python studio.py toolbox [name]                 list or download the open tools

Add --help after any command for its options. Finished work goes to projects/, which git ignores.
"""
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / '.venv'
PY = VENV / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
MODEL = 'mobiuslabsgmbh/faster-whisper-large-v3-turbo'
TOOLS = dict(reel=('editor/reel.py', []), clips=('editor/clips.py', []), reframe=('editor/reframe.py', []), style=('editor/reference.py', []), styles=('editor/reel.py', ['--styles']),
             sounds=('sound/sfx.py', ['make']), skill=('yt-to-skill/yt2skill.py', []), audit=('ai-visibility/audit.py', []), site=('site-kit/site.py', []), sitecheck=('site-kit/check.py', []),
             toolbox=('toolbox/get.py', []), prep=('fx/prep.py', []))
NODE = dict(effects='fx/catalog.mjs', sheet='fx/sheet.mjs', render='fx/render.mjs', gallery='fx/gallery.mjs')
CHROMES = ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', 'C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Google/Chrome/Application/chrome.exe']
HELP = dict(ffmpeg=dict(Windows='winget install Gyan.FFmpeg', Darwin='brew install ffmpeg', Linux='sudo apt install ffmpeg'),
            node=dict(Windows='winget install OpenJS.NodeJS.LTS', Darwin='brew install node', Linux='https://nodejs.org (version 20 or newer)'),
            chrome=dict(Windows='winget install Google.Chrome', Darwin='brew install --cask google-chrome', Linux='https://www.google.com/chrome'))


def sh(*cmd, **k):
    print('>', ' '.join(map(str, cmd)))
    subprocess.run([str(c) for c in cmd], check=True, **k)


def have():
    chrome = os.environ.get('CHROME') or next((c for c in CHROMES if Path(c).exists()), None)
    return dict(ffmpeg=bool(shutil.which('ffmpeg') and shutil.which('ffprobe')), node=bool(shutil.which('node') and shutil.which('npm')), chrome=bool(chrome),
                python_packages=PY.exists() and subprocess.run([PY, '-c', 'import cv2, faster_whisper, scipy, onnxruntime'], capture_output=True).returncode == 0,
                fonts_and_3d=(ROOT / 'fx/node_modules/three').exists(), cutout_model=(ROOT / 'fx/models/modnet.onnx').exists())


def check():
    H = have()
    for k, ok in H.items():
        print(('  ok       ' if ok else '  MISSING  ') + k.replace('_', ' ') + ('' if ok else '   ' + HELP.get(k, {}).get(platform.system(), 'run: python studio.py setup')))
    return all(H.values())


def setup():
    if sys.version_info < (3, 10): raise SystemExit('Python 3.10 or newer is needed.')
    if not PY.exists(): sh(sys.executable, '-m', 'venv', VENV)
    sh(PY, '-m', 'pip', 'install', '-q', '-r', ROOT / 'requirements.txt')
    if shutil.which('npm'): sh(shutil.which('npm'), 'install', '--no-fund', '--no-audit', cwd=ROOT / 'fx')
    print('Speech model (1.6 GB, once). Skip with Ctrl+C if you bring your own word times or subtitles.')
    try:
        sh(PY, '-c', f'from faster_whisper.utils import download_model; download_model("{MODEL}")', env={**os.environ, 'HF_HUB_DISABLE_XET': '1'})
    except (KeyboardInterrupt, subprocess.CalledProcessError):
        print('Not downloaded. It is fetched the first time a tool needs to listen to a video.')
    print(); check() and print('\nReady. Try: python studio.py reel your-video.mp4 --style clean')


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help', 'help'): print(__doc__); return
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == 'setup': return setup()
    if cmd == 'check': sys.exit(0 if check() else 1)
    if cmd in NODE:
        if cmd == 'sheet' and not args: args = ['-', 'effects.jpg', 'tight-type,golden-slam,stamp-slam,glass-pill,rising-checklist,money-bars-3d,globe-flight,flow-sticky,graph-peak,price-blurred,cloud-slam,month-flip,comment-keyword,whiteboard,paper-headline,bento']
        call = ['node', ROOT / NODE[cmd], *args]
    elif cmd in TOOLS:
        f, extra = TOOLS[cmd]
        if cmd in ('reel', 'clips', 'style') and args and not args[0].startswith('-') and not {'-o', '--out'} & set(args): args += ['-o', str(ROOT / 'projects' / (Path(args[0]).stem + '-' + cmd))]
        if cmd == 'sounds' and not args: args = [str(ROOT / 'projects/sounds')]
        call = [PY if PY.exists() else sys.executable, ROOT / f, *extra, *args]
    else: raise SystemExit(f'No command called "{cmd}".\n{__doc__}')
    # UTF-8 everywhere: Windows would otherwise trip over Hindi and the rupee sign
    sys.exit(subprocess.run([str(c) for c in call], env={**os.environ, 'PYTHONUTF8': '1'}).returncode)


if __name__ == '__main__': main()
