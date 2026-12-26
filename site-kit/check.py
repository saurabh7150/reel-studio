#!/usr/bin/env python3
"""Can AI assistants read and use this website? Checks 14 things and says how to fix each miss.

check.py https://example.com        a live site (reads the home page, robots.txt, llms.txt and sitemap.xml only)
check.py site/                      a folder made by site.py
"""

import json
import re
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import report  # noqa: E402

BOTS = [
    'OAI-SearchBot',
    'GPTBot',
    'ChatGPT-User',
    'ClaudeBot',
    'Claude-SearchBot',
    'Claude-User',
    'PerplexityBot',
    'Google-Extended',
    'Googlebot',
    'Bingbot',
]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text, self.data, self.meta, self.h1, self.links, self.imgs, self.forms, self.lang, self.title = (
            [],
            [],
            {},
            [],
            [],
            [],
            [],
            '',
            '',
        )
        self.stack = []
        self.ld = False

    def handle_starttag(self, t, a):
        a = {k: v or '' for k, v in a}
        if t == 'html':
            self.lang = a.get('lang', '')
        if t == 'meta':
            self.meta[a.get('name') or a.get('property') or ''] = a.get('content', '')
        if t == 'link' and a.get('rel') == 'canonical':
            self.meta['canonical'] = a.get('href', '')
        if t == 'a':
            self.links.append(a.get('href', ''))
        if t == 'img':
            self.imgs.append(a.get('alt'))
        if t in ('input', 'textarea', 'select') and a.get('type') not in ('hidden', 'submit', 'button'):
            self.forms.append(bool(a.get('aria-label') or a.get('id') or a.get('name')))
        if t in ('script', 'style', 'noscript', 'title', 'h1'):
            self.stack.append(t)
            self.ld = t == 'script' and 'ld+json' in a.get('type', '')

    def handle_endtag(self, t):
        if self.stack and self.stack[-1] == t:
            self.stack.pop()

    def handle_data(self, d):
        s = self.stack[-1] if self.stack else ''
        if s == 'title':
            self.title += d
        elif s == 'script':
            if self.ld:
                self.data.append(d)
        elif s not in ('style', 'noscript'):
            if s == 'h1':
                self.h1.append(d)
            if d.strip():
                self.text.append(d.strip())


def get(base, path):
    if not base.startswith('http'):
        p = Path(base) / (path or 'index.html')
        return p.read_text(encoding='utf-8') if p.exists() else None
    try:
        with urllib.request.urlopen(
            urllib.request.Request(
                urljoin(base, '/' + path) if path else base,
                headers={'User-Agent': 'Mozilla/5.0 (compatible; site-check/1.0)'},
            ),
            timeout=25,
        ) as r:
            body = r.read(3_000_000).decode(r.headers.get_content_charset() or 'utf-8', 'replace')
            return None if path and '<html' in body[:600].lower() else body  # a "not found" page served as OK
    except urllib.error.HTTPError as e:
        if path:
            return None
        raise SystemExit(
            f'The site answered {e.code} to an automatic visitor. AI assistants may be blocked the same way: check the firewall or bot protection settings.'
        )
    except OSError as e:
        if path:
            return None
        raise SystemExit(f'Could not open the site: {e}')


def blocked(robots):
    """AI readers that robots.txt keeps away from the whole site"""
    groups, agents, rules, last = {}, [], [], ''
    for ln in (robots or '').splitlines():
        ln = ln.split('#')[0].strip()
        if ':' not in ln:
            continue
        k, v = (x.strip() for x in ln.split(':', 1))
        k = k.lower()
        if k == 'user-agent':
            if last != 'user-agent':
                agents = []
            agents.append(v.lower())
            groups.setdefault(v.lower(), [])
        elif k in ('allow', 'disallow'):
            for g in agents:
                groups[g].append((k, v))
        last = k
    bad = []
    for b in BOTS:
        r = groups.get(b.lower(), groups.get('*', []))
        if ('disallow', '/') in r and ('allow', '/') not in r:
            bad.append(b)
    return bad


def flat(x):
    if isinstance(x, list):
        return [z for y in x for z in flat(y)]
    if isinstance(x, dict):
        return [x] + [z for v in x.values() for z in flat(v)]
    return []


def check(base):
    if base.startswith('http') and base.count('/') < 3:
        base += '/'
    t0 = time.time()
    src = get(base, '')
    took = time.time() - t0
    if src is None:
        raise SystemExit('No index.html there.')
    p = Page()
    p.feed(src)
    robots, llms, smap = (get(base, f) for f in ('robots.txt', 'llms.txt', 'sitemap.xml'))
    nodes, broken = [], 0
    for d in p.data:
        try:
            nodes += flat(json.loads(d))
        except ValueError:
            broken += 1
    types = {
        t for n in nodes for t in ([n['@type']] if isinstance(n.get('@type'), str) else n.get('@type', []))
    }
    biz = next((n for n in nodes if n.get('address') and n.get('name')), {})
    words = len(' '.join(p.text).split())
    body = ' '.join(p.text)
    bad = blocked(robots)
    phone = re.search(r'(\+?\d[\d\s()-]{8,}\d)', body)
    alt = [a for a in p.imgs if a]
    T = [  # points, name, ok, fix
        (
            14,
            'AI readers are allowed in',
            not bad,
            f"robots.txt blocks {', '.join(bad)}. Remove those lines if you want to be recommended.",
        ),
        (
            14,
            'Text is there without running scripts',
            words > 150,
            f'Only {words} words arrive before scripts run. Most AI readers do not run scripts: serve the text in the page itself.',
        ),
        (
            12,
            'Business data (JSON-LD)',
            bool(biz) and not broken,
            'Add LocalBusiness data with name, address, phone and hours.'
            + (' One data block has a typing mistake.' if broken else ''),
        ),
        (
            8,
            'Opening hours in the data',
            'OpeningHoursSpecification' in types or any('openingHours' in n for n in nodes),
            'Add openingHoursSpecification to the business data.',
        ),
        (
            8,
            'Phone readable as text',
            bool(phone) and any(x.startswith(('tel:', 'https://wa.me')) for x in p.links),
            'Write the phone number as text and link it with tel: or a WhatsApp link.',
        ),
        (
            8,
            'Prices or offers named',
            bool(re.search(r'[₹$€£]\s?\d|\bRs\.?\s?\d|\d+\s?(rupees|rupaye)', body)) or 'Offer' in types,
            'Give at least a starting price for each service.',
        ),
        (
            8,
            'Questions answered',
            'FAQPage' in types or body.count('?') >= 3,
            'Add the questions customers ask, each with a direct answer in the first line.',
        ),
        (
            6,
            'One clear headline',
            len([h for h in p.h1 if h.strip()]) >= 1 and src.lower().count('<h1') == 1,
            'Use exactly one H1 that says what you do and where.',
        ),
        (
            6,
            'Title and description',
            15 <= len(p.title.strip()) <= 75 and len(p.meta.get('description', '')) >= 50,
            'Title of 15 to 75 letters with service and city, description of 50 or more.',
        ),
        (4, 'Sitemap', bool(smap), 'Add sitemap.xml and name it in robots.txt.'),
        (
            4,
            'llms.txt',
            bool(llms),
            'Optional: a short plain summary at /llms.txt. Few AI tools say they read it, but it costs nothing.',
        ),
        (
            3,
            'Language and address of the page',
            bool(p.lang) and bool(p.meta.get('canonical')),
            'Set <html lang> and a canonical link.',
        ),
        (
            3,
            'Pictures described',
            len(alt) >= 0.8 * len(p.imgs),
            f'{len(p.imgs) - len(alt)} of {len(p.imgs)} pictures have no description (alt).',
        ),
        (
            2,
            'Form fields have names',
            all(p.forms),
            'Name every form field, so an assistant can fill it in for a customer.',
        ),
    ]
    score = sum(w for w, _, ok, _ in T if ok)
    print(f'{score}/100  {base}' + (f'  ({took:.1f} s to load)' if base.startswith('http') else ''))
    report.done(
        score=score,
        results=[dict(name=n, ok=bool(ok), points=w, fix='' if ok else fix) for w, n, ok, fix in T],
    )
    for w, n, ok, fix in T:
        print(('  ok    ' if ok else '  FIX   ') + n + ('' if ok else f' (+{w}): {fix}'))
    return 0


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        return 0
    return check(sys.argv[1])


if __name__ == '__main__':
    report.run(main)
