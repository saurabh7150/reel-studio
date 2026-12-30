"""The sender of a reel: a logo tag in the opening and an end card with the web address.

brand.json, kept outside the studio because it is yours:
  {"name": "Corner Cafe", "logo": "logo.png", "link": "cornercafe.com", "title": "See the full menu",
   "note": "small print", "color": "#17324d", "button": "#f5b72e", "seconds": 2.4, "tag": true}
Only name and link are needed. The logo is a picture with a see-through or white background.
"""

import json
import shutil
from pathlib import Path

from core.plan import COLOUR, nearest
from core.report import Stop

KEYS = {
    'name': 'your name, as people know it',
    'link': 'your web address, short',
    'logo': 'picture file, named from the folder of brand.json',
    'title': 'one line over the button',
    'note': 'small print, such as a disclosure',
    'color': 'colour behind the card',
    'button': 'colour of the button',
    'seconds': 'length of the end card, 1.8 to 5',
    'tag': 'false leaves out the logo tag in the opening',
    'tag_seconds': 'how long the tag stays in the opening',
}


def load(file, project):
    """The brand with every setting filled in, or None. The logo is copied into the project."""
    if not file or file == 'none':
        return None
    path = Path(project) / file
    if path.is_dir():
        path = path / 'brand.json'
    if not path.is_file():
        raise Stop(f'No brand file at {path}', next='see docs/brand.md')
    try:
        data = json.loads(path.read_text(encoding='utf-8-sig'))
    except ValueError as e:
        raise Stop(f'{path.name} is not valid JSON: {e}') from None
    problems = []
    for k in data:
        if k not in KEYS:
            near = nearest(k, KEYS)
            problems.append(dict(where=path.name, problem=f'no setting "{k}"', fix=f'did you mean {near[0]}?' if near else 'it has: ' + ', '.join(KEYS)))  # fmt: skip
    for k in ('name', 'link'):
        if not str(data.get(k, '')).strip():
            problems.append(dict(where=path.name, problem=f'needs "{k}"', fix=KEYS[k]))
    for k in ('color', 'button'):
        if k in data and not COLOUR.match(str(data[k])):
            problems.append(dict(where=path.name, problem=f'"{k}" is {data[k]!r}', fix='use a colour such as #17324d'))  # fmt: skip
    seconds = data.get('seconds', 2.4)
    if not isinstance(seconds, (int, float)) or not 1.8 <= seconds <= 5:
        problems.append(dict(where=path.name, problem=f'"seconds" is {seconds!r}', fix='use 1.8 to 5'))
    logo = path.parent / data['logo'] if data.get('logo') else None
    if logo and not logo.is_file():
        problems.append(dict(where=path.name, problem=f'no logo at {logo}', fix='name it from the folder of brand.json, or leave it out'))  # fmt: skip
    if problems:
        raise Stop('The brand file has mistakes', problems=problems, next='see docs/brand.md')
    out = dict(title='', note='', color='#17324d', button='#f5b72e', tag=True, tag_seconds=2.6)
    out.update(data, seconds=float(seconds), picture=None)
    if logo:
        copy = Path(project) / f'brand-logo{logo.suffix.lower()}'
        if logo.resolve() != copy.resolve():
            shutil.copyfile(logo, copy)
        out['picture'] = copy.name
    return out


def effects(brand, scenes, edges, at, seconds):
    """Plan entries: the tag in the opening and in scenes marked "brand", then the end card."""
    picture = dict(images=brand['picture']) if brand['picture'] else {}
    tag = dict(fx='brand-tag', opts=dict(name=brand['name'], color=brand['color']), sfx='', **picture)
    out = []
    if brand['tag']:
        out.append(dict(tag, start=0, end=round(min(brand['tag_seconds'], at), 3), ready=1.2))
    for i, s in enumerate(scenes):
        a, b = edges[i], edges[i + 1]
        if s.get('brand') and not (out and out[0]['end'] > a):
            out.append(dict(tag, start=round(a + 0.2, 3), end=round(min(b, a + 2.6), 3)))
    card = {k: brand[k] for k in ('name', 'title', 'note', 'color', 'button')}
    out.append(
        dict(fx='brand-card', start=round(at, 3), end=seconds, opts=dict(card, cta=brand['link']), **picture)
    )
    return out
