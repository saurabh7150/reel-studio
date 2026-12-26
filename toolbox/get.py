#!/usr/bin/env python3
"""Download open tools from their own GitHub pages, at the version that was checked.
  get.py                 list them
  get.py NAME [NAME...]  download to toolbox/tools/NAME
Read toolbox/README.md first: it says which tool fits which job, and which ones to be careful with.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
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


def fetch(name, repo, commit):
    d = HERE / 'tools' / name
    if d.exists(): print(name, 'is already in', d); return
    d.mkdir(parents=True)
    git = lambda *a: subprocess.run(['git', '-C', str(d), *a], capture_output=True, text=True)
    git('init', '-q'); git('remote', 'add', 'origin', f'https://github.com/{repo}.git')
    full = subprocess.run(['git', '-C', str(d), 'fetch', '-q', '--filter=blob:none', 'origin'], capture_output=True, text=True)
    if git('checkout', '-q', commit).returncode == 0: print(f'{name}: {d} (checked version {commit})')
    elif full.returncode == 0 and git('checkout', '-q', 'FETCH_HEAD').returncode == 0: print(f'{name}: {d} (newest version, the checked one is gone)')
    else: print(f'{name}: could not download. {full.stderr.strip()[:200]}')


if __name__ == '__main__':
    want = sys.argv[1:]
    if not want or want[0] in ('-h', '--help'):
        print(__doc__)
        for n, r, _ in TOOLS: print(f'  {n:30} https://github.com/{r}')
    for w in want if want and want[0][0] != '-' else []:
        t = next((t for t in TOOLS if t[0] == w), None)
        fetch(*t) if t else print('No tool called', w)
