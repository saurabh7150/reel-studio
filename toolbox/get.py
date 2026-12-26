#!/usr/bin/env python3
"""Download open tools from their own GitHub pages, at the version that was checked.
  get.py                 list them
  get.py NAME [NAME...]  download to toolbox/tools/NAME
  get.py test [NAME...]  is each downloaded tool whole, is it the checked version, and where does it start?
Read toolbox/README.md first: it says which tool fits which job, and which ones to be careful with.
"""

import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from core import report  # noqa: E402
from core.plan import nearest  # noqa: E402

TOOLS = [
    ('vibha-video-effects', 'Vibha-Ramprakash/claude-video-effects', '0d0b3aae07'),
    ('askeditor-video-effects', 'AskEditor/ai-video-editing-skills', 'e20000b262'),
    ('claude-video-editing-skills', 'justlowys/claude-video-editing-skills', '2be38fb755'),
    ('claude-animation-skills', 'artemnovitckii/claude-animation-skills', 'e225238a71'),
    ('claude-editing-skills', 'artemnovitckii/claude-editing-skills', 'beff6b868a'),
    ('motion-graphics-skills', 'charlie947/motion-graphics-skills', '229022ebca'),
    ('video-shotcraft', 'Vincentwei1021/video-shotcraft', '91678a4e27'),
    ('motion-skills', 'iart-ai/motion-skills', 'eaa73411fc'),
    ('cinematic-skill', 'Moh4696/cinematic-skill', 'bf435561c6'),
    ('awesome-videos-md', 'VideoAEO/awesome-videos-md', '8ebd135c40'),
    ('ffmpeg-skill', 'kajisho5/ffmpeg-skill', '6e452fe4f3'),
    ('earshot', 'Leonxlnx/earshot', '613c86743c'),
    ('lumina-sfx', 'LuminaBench/lumina-sfx', '81939e56b8'),
    ('video-use', 'browser-use/video-use', '43cfc56683'),
    ('video-edit-skill', 'tenfoldmarc/video-edit-skill', '3f01f2ebad'),
    ('claude-video-watch', 'bradautomates/claude-video', '03ceb42f7f'),
    ('openmotion', 'nexu-io/openmotion', 'ce1962a7ff'),
    ('concat', 'jub0t/Concat', '9674a2281f'),
    ('ghost-editor', 'kurbaitaev/ghost-editor', 'daff16f621'),
    ('reels-studio', 'ryansimmpson/reels-studio', '4facb21aed'),
    ('reverse-engineer-marketing', 'dansugc/reverse-engineer-marketing', 'd7b2d97f6d'),
    ('claude-ads', 'AgriciDaniel/claude-ads', 'c2b4bd3f21'),
    ('marketingskills', 'coreyhaines31/marketingskills', '52e78c716a'),
    ('boring-marketing-skills', 'boringmarketer/boring-marketing-skills', 'bd5aaedab4'),
    ('ai-marketing-skills', 'ericosiu/ai-marketing-skills', 'def96745ae'),
    ('anthropic-business-plugins', 'anthropics/knowledge-work-plugins', 'cda82fc853'),
    ('c-level-advisor', 'alirezarezvani/claude-skills', '40b19f35db'),
    ('claude-seo', 'AgriciDaniel/claude-seo', '63e1a5905c'),
    ('last30days-skill', 'mvanhorn/last30days-skill', 'd95277f2d6'),
    ('humanizer', 'blader/humanizer', '772ddef05e'),
    ('claude-youtube', 'AgriciDaniel/claude-youtube', '6b4b9d94c3'),
    ('awesome-design-md', 'VoltAgent/awesome-design-md', '990a5dcc99'),
    ('logo-design-skill', 'kaankiziltug/logo-design-skill', '9e92d677c1'),
    ('logo-designer-skill', 'neonwatty/logo-designer-skill', '589b412081'),
    ('anthropic-skills', 'anthropics/skills', '719bc4d770'),
    ('sellbird', 'ethanplusai/sellbird', 'b9787e43dd'),
    ('postiz', 'gitroomhq/postiz-app', '326cae9e8e'),
    ('meta-ads-mcp', 'pipeboard-co/meta-ads-mcp', '5ba9b7da21'),
    ('google-maps-scraper', 'gosom/google-maps-scraper', '0c97c9234e'),
]


def git(folder, *args):
    return subprocess.run(['git', '-C', str(folder), *args], capture_output=True, text=True)


def fetch(name, repo, commit):
    """Download one tool. -> what happened, as a check for the report"""
    d = HERE / 'tools' / name
    if d.exists():
        return look(name, repo, commit)
    d.mkdir(parents=True)
    git(d, 'init', '-q')
    git(d, 'remote', 'add', 'origin', f'https://github.com/{repo}.git')
    got = git(d, 'fetch', '-q', '--filter=blob:none', 'origin')
    if git(d, 'checkout', '-q', commit).returncode and git(d, 'checkout', '-q', 'FETCH_HEAD').returncode:
        shutil.rmtree(d, ignore_errors=True)  # nothing half done stays behind
        return dict(name=name, ok=False, value='could not download. ' + got.stderr.strip()[:200])
    return look(name, repo, commit)


def look(name, repo, commit):
    """Read a downloaded tool without running it: version, where to start, what it needs."""
    d = HERE / 'tools' / name
    if not d.exists():
        return dict(name=name, ok=False, value=f'not downloaded; run: python studio.py toolbox {name}')
    at = git(d, 'rev-parse', 'HEAD').stdout.strip()
    if git(d, 'status', '--porcelain').stdout.strip():
        return dict(
            name=name, ok=False, value=f'files were changed or lost; delete {d} and download it again'
        )
    files = [Path(f) for f in git(d, 'ls-files').stdout.splitlines()]
    skills = [f for f in files if f.name == 'SKILL.md']
    readme = next((f for f in files if f.name.lower() == 'readme.md' and len(f.parts) == 1), None)
    start = skills[0] if len(skills) == 1 else readme or (skills[0] if skills else None)
    needs = sorted({f.name for f in files if f.name in ('package.json', 'requirements.txt', 'pyproject.toml', 'go.mod')})  # fmt: skip
    value = ('checked version' if at.startswith(commit) else 'newest version, the checked one is gone') + f', start with {d / start}' * bool(start)  # fmt: skip
    if len(skills) > 1:
        value += f', {len(skills)} skills'
    if needs:
        value += ', needs ' + ' and '.join(needs)
    return dict(name=name, ok=bool(start), value=value if start else 'nothing to start from was found')


def main():
    want = sys.argv[1:]
    known = {t[0]: t for t in TOOLS}
    if not want or want[0] in ('-h', '--help'):
        print(__doc__)
        for name, repo, _ in TOOLS:
            print(f'  {name:30} https://github.com/{repo}')
        report.done(tools={name: f'https://github.com/{repo}' for name, repo, _ in TOOLS})
        return 0
    job = look if want[0] == 'test' else fetch
    if want[0] == 'test':
        want = want[1:] or sorted(p.name for p in (HERE / 'tools').glob('*') if p.is_dir())
    if not want:
        raise report.Stop('No tool is downloaded yet', next='python studio.py toolbox NAME')
    for w in want:
        if w not in known:
            near = nearest(w, known)
            raise report.Stop(f'No tool called "{w}"', next='did you mean: ' + ', '.join(near) if near else 'run it with no name to see the list')  # fmt: skip
    ok = report.done(checks=[job(*known[w]) for w in want])
    return 0 if ok else 1


if __name__ == '__main__':
    report.run(main)
