#!/usr/bin/env python3
"""A fast website for a local business from one file.

  site.py new -o business.json                 an empty form to fill in
  site.py build business.json -o site          write the website (plain files, host them anywhere)

Everything on the page comes from business.json. Nothing is invented: an empty field is left out and listed as missing.
look      calm (clinic, tutor), bold (gym, repair), classic (lawyer, jewellery), fresh (cafe, salon), night (studio, lounge)
layout    split (words beside a photo), cover (a photo fills the first screen), prices (the price list comes first)
language  en or hi. For both, keep "en" and fill "hindi" with the same fields in Hindi: the site gets a /hi/ side.
"""

import argparse
import datetime
import html
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'editor')]
from hinglish import romanise  # noqa: E402

from core import report  # noqa: E402
from core.plan import nearest  # noqa: E402
from core.report import Stop  # noqa: E402

FORM = dict(
    name='',
    type='',
    schema_type='LocalBusiness',
    tagline='',
    about='',
    look='calm',
    layout='split',
    color='',
    language='en',
    url='',
    phone='',
    whatsapp='',
    email='',
    address=dict(street='', city='', region='', postcode='', country='IN'),
    timezone='Asia/Kolkata',
    map_link='',
    areas=[],
    since='',
    hours={d: '' for d in ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')},
    booking_link='',
    services=[dict(name='', what='', price='')],
    proof=[dict(number='', label='', source='')],
    reviews=[dict(text='', who='', source='')],
    photos=[dict(file='', alt='')],
    faq=[dict(q='', a='')],
    pages=[dict(question='', answer='', more=[], file='')],
    social=[],
    hindi=dict(name='', type='', tagline='', about='', address=dict(street='', city='', region=''), areas=[], services=[], proof=[], reviews=[], faq=[], pages=[]),
)  # fmt: skip
LOOKS = dict(
    calm=dict(color='#1f6f5c', bg='#f7f8f4', ink='#18231f', head='Bricolage Grotesque', body='Figtree', weight=600, radius='18px',
              fonts='Bricolage+Grotesque:opsz,wght@12..96,500..700&family=Figtree:wght@400;500;600'),
    bold=dict(color='#d8401f', bg='#ffffff', ink='#141414', head='Archivo', body='Archivo', weight=800, radius='4px',
              fonts='Archivo:wdth,wght@75..125,400..900'),
    classic=dict(color='#6b2737', bg='#fbf8f3', ink='#221a17', head='Newsreader', body='Instrument Sans', weight=500, radius='2px',
                 fonts='Newsreader:opsz,wght@6..72,400..600&family=Instrument+Sans:wght@400..600'),
    fresh=dict(color='#ffc53d', bg='#fdfdf9', ink='#1c2a1a', head='Rethink Sans', body='Rethink Sans', weight=700, radius='28px',
               fonts='Rethink+Sans:wght@400..800'),
    night=dict(color='#c8f04a', bg='#101211', ink='#f1f3ee', head='Familjen Grotesk', body='Familjen Grotesk', weight=600, radius='10px',
               fonts='Familjen+Grotesk:wght@400..700'),
)  # fmt: skip
LAYOUTS = ('split', 'cover', 'prices')
DAYS = dict(Mon='Monday', Tue='Tuesday', Wed='Wednesday', Thu='Thursday', Fri='Friday', Sat='Saturday', Sun='Sunday')  # fmt: skip
SAY = dict(
    en=dict(
        days=DAYS,
        services='Services and prices',
        services_link='Services',
        menu='Menu and prices',
        menu_link='Menu',
        questions='Questions people ask',
        questions_link='Questions',
        find='Find us',
        maps='Open in Maps',
        more='Read more',
        closed='Closed',
        book='Book a time',
        whatsapp='WhatsApp us',
        hello='Hello, I found you on your website. ',
        call='Call',
        see_hours='See opening hours',
        open='Open now, until {t}',
        later='Opens today at {t}',
        shut='Closed now',
        since='since {x}',
        serve='We serve {x}.',
        intro=lambda n, t, c: f'{n} is {"an" if t[:1].lower() in "aeiou" else "a"} {t}{" in " + c if c else ""}.',
        other='हिंदी',
    ),
    hi=dict(
        days=dict(Mon='सोमवार', Tue='मंगलवार', Wed='बुधवार', Thu='गुरुवार', Fri='शुक्रवार', Sat='शनिवार', Sun='रविवार'),  # fmt: skip
        services='सेवाएँ और दाम',
        services_link='सेवाएँ',
        menu='मेन्यू और दाम',
        menu_link='मेन्यू',
        questions='लोग अक्सर पूछते हैं',
        questions_link='सवाल',
        find='हमारा पता',
        maps='मैप में खोलें',
        more='और पढ़ें',
        closed='बंद',
        book='समय बुक करें',
        whatsapp='WhatsApp करें',
        hello='नमस्ते, मुझे आपका नंबर आपकी वेबसाइट से मिला। ',
        call='कॉल करें',
        see_hours='खुलने का समय देखें',
        open='अभी खुला है, {t} तक',
        later='आज {t} बजे खुलेगा',
        shut='अभी बंद है',
        since='{x} से',
        serve='हम यहाँ सेवा देते हैं: {x}।',
        intro=lambda n, t, c: f'{n}{", " + c if c else ""}: {t}।',
        other='English',
    ),
)


def e(s):
    return html.escape(str(s or ''))


def wording(b):
    """The fixed words of the page. A place that serves food has a menu, not services."""
    say = dict(SAY[b.get('language', 'en')])
    if re.search('cafe|coffee|restaurant|bakery|food|barorpub|icecream', b.get('schema_type', ''), re.I):
        say.update(services=say['menu'], services_link=say['menu_link'])
    return say


def slug(s):
    s = ' '.join(romanise(w) for w in s.split())
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:60].strip('-') or 'page'


def clean(x):
    """Drop empty fields, so nothing half filled reaches the page."""
    if isinstance(x, dict):
        d = {k: clean(v) for k, v in x.items()}
        return {k: v for k, v in d.items() if v not in ('', None, [], {})}
    if isinstance(x, list):
        return [y for y in map(clean, x) if y not in ('', None, [], {})]
    return x.strip() if isinstance(x, str) else x


def digits(s):
    return re.sub(r'[^0-9]', '', s)


# ---- checking the form ---------------------------------------------------------------------------------------------
def hours_24(text):
    """'10 am - 7:30 pm' or '10:00-19:30' to [('10:00', '19:30')]; two spans in a day give two pairs."""
    out = []
    for h, m, ap in re.findall(r'(\d{1,2})(?:[:.](\d{2}))?\s*(am|pm)?', str(text).lower()):
        h = int(h) % 12 + (12 if ap == 'pm' else 0) if ap else int(h)
        out.append(f'{h:02}:{m or "00"}')
    return [tuple(out[i : i + 2]) for i in range(0, len(out) - 1, 2)]


def mistakes(raw):
    """Everything in the form that would come out wrong on the page."""
    found = []

    def add(where, problem, fix):
        found.append(dict(level='error', where=where, problem=problem, fix=fix))

    def keys(where, got, allowed):
        for k in got:
            if k not in allowed:
                near = nearest(k, allowed)
                add(
                    where,
                    f'no field "{k}"',
                    f'did you mean {near[0]}?' if near else 'it has: ' + ', '.join(allowed),
                )

    def lists(where, d):
        for name in ('services', 'proof', 'reviews', 'photos', 'faq', 'pages'):
            rows = d.get(name) or []
            if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
                add(where + name, 'must be a list of entries', f'like {json.dumps(FORM[name])}')
                continue
            for i, r in enumerate(rows):
                keys(f'{where}{name}[{i}]', r, FORM[name][0])

    keys('business.json', raw, FORM)
    keys('hindi', raw.get('hindi') or {}, FORM['hindi'])
    keys('address', raw.get('address') or {}, FORM['address'])
    keys('hours', raw.get('hours') or {}, DAYS)
    lists('', raw)
    lists('hindi.', raw.get('hindi') or {})
    b = clean(raw)
    for k in ('name', 'type'):
        if not b.get(k):
            add(k, 'is empty', 'the page cannot be made without it')
    for k, allowed in (('look', LOOKS), ('layout', LAYOUTS), ('language', SAY)):
        if b.get(k) and b[k] not in allowed:
            add(k, f'"{b[k]}" is not known', 'choose one: ' + ', '.join(allowed))
    if b.get('color') and not re.fullmatch(r'#[0-9a-fA-F]{6}', b['color']):
        add('color', f'"{b["color"]}" is not a colour code', 'write it like #1f6f5c')
    for k in ('phone', 'whatsapp'):
        if b.get(k) and not 10 <= len(digits(b[k])) <= 15:
            add(
                k,
                f'"{b[k]}" does not have 10 to 15 digits',
                'write it with the country code, like +91 98765 43210',
            )
    if b.get('whatsapp') and len(digits(b['whatsapp'])) == 10:
        add('whatsapp', 'has no country code, so the link would not open', 'write +91 in front')
    for k in ('url', 'map_link', 'booking_link'):
        if b.get(k) and not re.match(r'https?://[^\s/]+\.[^\s/]+', b[k]):
            add(k, f'"{b[k]}" is not a web address', 'start it with https://')
    for k, v in (b.get('hours') or {}).items():
        spans = hours_24(v)
        if not spans or any(not ('00:00' <= t <= '24:00') for s in spans for t in s):
            add(
                f'hours.{k}',
                f'"{v}" was not understood',
                'write it like 10 am - 7:30 pm, or leave it empty for closed',
            )
    return found


# ---- facts for machines --------------------------------------------------------------------------------------------
def schema(b):
    a = b.get('address', {})
    url = b.get('url', '').rstrip('/')
    offers = [
        {
            '@type': 'Offer',
            'itemOffered': {'@type': 'Service', 'name': s['name'], 'description': s.get('what')},
            'description': s.get('price'),
        }
        for s in b.get('services', [])
        if s.get('name')
    ]
    return clean(
        {
            '@context': 'https://schema.org',
            '@type': b.get('schema_type', 'LocalBusiness'),
            'name': b['name'],
            'description': b.get('about') or b.get('tagline'),
            'url': url,
            'telephone': b.get('phone'),
            'email': b.get('email'),
            'address': {
                '@type': 'PostalAddress',
                'streetAddress': a.get('street'),
                'addressLocality': a.get('city'),
                'addressRegion': a.get('region'),
                'postalCode': a.get('postcode'),
                'addressCountry': a.get('country'),
            },
            'hasMap': b.get('map_link'),
            'areaServed': b.get('areas'),
            'foundingDate': b.get('since'),
            'sameAs': b.get('social'),
            'image': [f"{url}/{Path(p['file']).name}" for p in b.get('photos', [])] if url else None,
            'openingHoursSpecification': [
                {'@type': 'OpeningHoursSpecification', 'dayOfWeek': DAYS[k], 'opens': o, 'closes': c}
                for k, v in b.get('hours', {}).items()
                for o, c in hours_24(v)
            ],
            'makesOffer': offers,
        }
    )


def faq_schema(items):
    return {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
            for q, a in items
        ],
    }


def data_block(x):
    text = json.dumps(x, ensure_ascii=False).replace('</', '<\\/')
    return f'<script type="application/ld+json">{text}</script>'


def plain_facts(b, pages, folder):
    """llms.txt: the business in plain lines."""
    a = b.get('address', {})
    city = a.get('city')
    out = [f"# {b['name']}", f"> {b['type'].capitalize()}{' in ' + city if city else ''}. {b.get('about', '')}", '## Facts']  # fmt: skip
    rows = dict(
        Address=place(a),
        Phone=b.get('phone'),
        WhatsApp=b.get('whatsapp'),
        Email=b.get('email'),
        Hours='; '.join(f'{k} {v}' for k, v in b.get('hours', {}).items()),
        Areas=', '.join(b.get('areas', [])),
        Since=b.get('since'),
        Booking=b.get('booking_link'),
    )
    out += [f'- {k}: {v}' for k, v in rows.items() if v]
    if b.get('services'):
        out.append('## Services')
        for s in b['services']:
            if s.get('name'):
                what = ': '.join(x for x in (s['name'], s.get('what')) if x)
                out.append(f'- {what}' + (f" ({s['price']})" if s.get('price') else ''))
    if b.get('faq'):
        out += ['## Questions'] + [f"- {q['q']} {q['a']}" for q in b['faq'] if q.get('q') and q.get('a')]
    if pages:
        out += ['## Pages'] + [f"- [{p['question']}]({folder}{p['file']})" for p in pages]
    return '\n'.join(out) + '\n'


# ---- the page ------------------------------------------------------------------------------------------------------
def luminance(c):
    v = [int(c[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def style(look, color):
    """The colours and fonts of this business, then style.css."""
    on = max(('#ffffff', '#111111'), key=lambda c: contrast(c, color))
    link = color if contrast(color, look['bg']) >= 4.5 else look['ink']
    own = {
        'c': color,
        'on': on,
        'link': link,
        'bg': look['bg'],
        'ink': look['ink'],
        'r': look['radius'],
        'head': f"'{look['head']}'",
        'body': f"'{look['body']}'",
        'weight': look['weight'],
        'quote': min(500, look['weight']),
    }
    return (
        ':root {'
        + ' '.join(f'--{k}: {v};' for k, v in own.items())
        + '}\n'
        + (HERE / 'style.css').read_text()
    )


def place(a):
    return ', '.join(a[k] for k in ('street', 'city', 'region', 'postcode') if a.get(k))


def buttons(b, say):
    """[(web address, words, short words)], the most useful first."""
    out = []
    if b.get('booking_link'):
        out.append((b['booking_link'], say['book'], say['book']))
    if b.get('whatsapp'):
        link = f"https://wa.me/{digits(b['whatsapp'])}?text={quote(say['hello'])}"
        out.append((link, say['whatsapp'], 'WhatsApp'))
    if b.get('phone'):
        out.append((f"tel:{re.sub(r'[^0-9+]', '', b['phone'])}", f"{say['call']} {b['phone']}", say['call']))
    return out


def button_row(b, say, short=False, most=9):
    return ''.join(
        f'<a class="btn{" alt" if i else ""}" href="{e(link)}">{e(few if short else words)}</a>'
        for i, (link, words, few) in enumerate(buttons(b, say)[:most])
    )


def price_list(b):
    rows = ''.join(
        f'<li><h3>{e(s["name"])}</h3><span class="price">{e(s.get("price"))}</span><p>{e(s.get("what"))}</p></li>'
        for s in b.get('services', [])
        if s.get('name')
    )
    return f'<ul class="list">{rows}</ul>' if rows else ''


def hero(b, say, pics):
    city = b.get('address', {}).get('city', '')
    layout = b.get('layout', 'split')
    if layout == 'cover' and not pics:
        layout = 'split'
    words = (
        '<div class="words">'
        + (f'<span class="now">{e(say["see_hours"])}</span>' if b.get('hours') else '')
        + f'<h1>{e(b.get("tagline") or b["name"])}</h1>'
        + f'<p>{e(say["intro"](b["name"], b["type"], city))} {e(b.get("about"))}</p>'
        + f'<div class="row">{button_row(b, say)}</div></div>'
    )
    photo = f'<img src="{e(pics[0][0])}" alt="{e(pics[0][1])}" fetchpriority="high">' if pics else ''
    if layout == 'prices' and price_list(b):
        return f'<div class="hero prices" id="services"><div class="w">{words}<div class="board"><h2>{e(say["services"])}</h2>{price_list(b)}</div></div></div>'
    if layout == 'cover':
        return f'<div class="hero cover">{photo}<div class="w">{words}</div></div>'
    return f'<div class="hero{" pic" if photo else ""}"><div class="w">{words}{photo}</div></div>'


def sections(b, say, pics, pages):
    out = []
    numbers = ''.join(f'<div><b>{e(p["number"])}</b>{e(p.get("label"))}</div>' for p in b.get('proof', []) if p.get('number'))  # fmt: skip
    if numbers:
        out.append(f'<section class="nums"><div class="w">{numbers}</div></section>')
    if price_list(b) and b.get('layout') != 'prices':
        out.append(f'<section id="services"><div class="w split"><h2>{e(say["services"])}</h2>{price_list(b)}</div></section>')  # fmt: skip
    shown = pics if b.get('layout') == 'prices' else pics[1:]
    if shown:
        out.append('<section><div class="w photos">' + ''.join(f'<img loading="lazy" src="{e(f)}" alt="{e(t)}">' for f, t in shown) + '</div></section>')  # fmt: skip
    said = ''.join(
        f'<blockquote>{e(r["text"])}<cite>{e(", ".join(x for x in (r.get("who"), r.get("source")) if x))}</cite></blockquote>'
        for r in b.get('reviews', [])
        if r.get('text')
    )
    if said:
        out.append(f'<section><div class="w says">{said}</div></section>')
    asked = ''.join(f'<details><summary>{e(q["q"])}</summary><p>{e(q["a"])}</p></details>' for q in b.get('faq', []) if q.get('q') and q.get('a'))  # fmt: skip
    asked += ''.join(
        f'<details><summary>{e(p["question"])}</summary><p>{e(p["answer"])} <a href="{p["file"]}">{e(say["more"])}</a></p></details>'
        for p in pages
    )
    if asked:
        out.append(f'<section id="questions"><div class="w split"><h2>{e(say["questions"])}</h2><div>{asked}</div></div></section>')  # fmt: skip
    where = place(b.get('address', {}))
    find = []
    if where:
        maps = f'<br><a href="{e(b["map_link"])}">{e(say["maps"])}</a>' if b.get('map_link') else ''
        find.append(f'<p>{e(where)}{maps}</p>')
    if b.get('hours'):
        rows = ''.join(f'<tr data-d="{k}"><td>{e(name)}</td><td>{e(b["hours"].get(k) or say["closed"])}</td></tr>' for k, name in say['days'].items())  # fmt: skip
        find.append(f'<table class="hours">{rows}</table>')
    if b.get('areas'):
        find.append(f'<p>{e(say["serve"].format(x=", ".join(b["areas"])))}</p>')
    if b.get('email'):
        find.append(f'<p><a href="mailto:{e(b["email"])}">{e(b["email"])}</a></p>')
    if find or buttons(b, say):
        out.append(f'<section id="find" class="find"><div class="w split"><h2>{e(say["find"])}</h2><div>{"".join(find)}<div class="row">{button_row(b, say)}</div></div></div></section>')  # fmt: skip
    return ''.join(out)


# "Open now, until 19:00", worked out with the clock of the place, also for hours past midnight
OPEN_NOW = """(() => {
  const H = %(hours)s, S = %(say)s, D = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: %(zone)s, weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date()).map((x) => [x.type, x.value]));
  const t = p.hour + ':' + p.minute, today = H[p.weekday] || [], last = H[D[(D.indexOf(p.weekday) + 6) %% 7]] || [];
  document.querySelector(`[data-d=${p.weekday}]`)?.classList.add('today');
  const el = document.querySelector('.now');
  if (!el) return;
  const open = last.find(([a, b]) => b <= a && t < b) || today.find(([a, b]) => a <= t && (t < b || b <= a)), later = today.find(([a]) => t < a);
  el.textContent = open ? S.open.replace('{t}', open[1]) : later ? S.later.replace('{t}', later[0]) : S.shut;
  el.classList.toggle('shut', !open);
})();"""


def page(b, say, title, about, body, data, file, languages):
    """One whole HTML file. languages: {'en': address, 'hi': address} when the site has both."""
    look = LOOKS[b.get('look', 'calm')]
    color = b.get('color') or look['color']
    lang = b.get('language', 'en')
    home = '' if file == 'index.html' else 'index.html'
    url = b.get('url', '').rstrip('/')
    folder = b.get('_folder', '')
    on = max(('#ffffff', '#111111'), key=lambda c: contrast(c, color))
    mark = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="{color}"/><text x="16" y="23" font-size="20" font-family="sans-serif" font-weight="700" text-anchor="middle" fill="{on}">{e(b["name"][0])}</text></svg>'
    head = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        f'<title>{e(title)}</title>',
        f'<meta name="description" content="{e(about[:160])}">',
        f'<link rel="canonical" href="{e(url)}/{folder}{file if home else ""}">' if url else '',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(about[:160])}">',
        f'<meta name="theme-color" content="{color}">',
        f'<link rel="icon" href="data:image/svg+xml,{quote(mark)}">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={look["fonts"]}&amp;family=Noto+Sans+Devanagari:wght@400..700&amp;display=swap">',
        *([f'<link rel="alternate" hreflang="{k}" href="{e(url)}/{v}">' for k, v in languages.items()] if url and not home else []),
        f'<style>\n{style(look, color)}</style>',
        *map(data_block, data),
    ]  # fmt: skip
    menu = []
    if b.get('services'):
        menu.append(f'<a href="{home}#services">{e(say["services_link"])}</a>')
    if b.get('faq') or b.get('pages'):
        menu.append(f'<a href="{home}#questions">{e(say["questions_link"])}</a>')
    menu.append(f'<a href="{home}#find">{e(say["find"])}</a>')
    if len(languages) > 1:
        other = 'hi' if lang == 'en' else 'en'
        menu.append(f'<a class="lang" lang="{other}" href="{"hi/index.html" if other == "hi" else "../index.html"}">{say["other"]}</a>')  # fmt: skip
    social = ' '.join(f'<a href="{e(s)}">{e(re.sub(r"^(https?://)?(www[.])?", "", s).split("/")[0].split(".")[0].title())}</a>' for s in b.get('social', []))  # fmt: skip
    since = ', ' + say['since'].format(x=b['since']) if b.get('since') else ''
    bar = button_row(b, say, short=True, most=2)
    hours = {k: hours_24(v) for k, v in b.get('hours', {}).items()}
    script = OPEN_NOW % dict(
        hours=json.dumps(hours),
        say=json.dumps({k: say[k] for k in ('open', 'later', 'shut')}, ensure_ascii=False),
        zone=json.dumps(b.get('timezone', 'Asia/Kolkata')),
    )
    return f"""<!doctype html>
<html lang="{lang}">
<head>
{chr(10).join(x for x in head if x)}
</head>
<body>
<header><div class="w"><b>{e(b['name'])}</b>{''.join(menu)}{button_row(b, say, short=True, most=1)}</div></header>
<main>{body}</main>
<footer><div class="w">{e(b['name'])}{e(since)}. {social}</div></footer>
{f'<div class="bar">{bar}</div>' if bar else ''}
{f'<script>{script}</script>' if hours else ''}
</body>
</html>
"""


# ---- building ------------------------------------------------------------------------------------------------------
def write_side(b, out, pics, languages):
    """All pages in one language. Returns the entries of "pages", each with its file name."""
    lang = b.get('language', 'en')
    say = wording(b)
    out.mkdir(parents=True, exist_ok=True)
    pages = [dict(p, file=slug(p.get('file') or p['question']) + '.html') for p in b.get('pages', []) if p.get('question') and p.get('answer')]  # fmt: skip
    b = dict(b, pages=pages)
    city = b.get('address', {}).get('city', '')
    what = (
        f"{b['type']} in {city}" if city and lang == 'en' else f"{b['type']}, {city}" if city else b['type']
    )
    faq = [(q['q'], q['a']) for q in b.get('faq', []) if q.get('q') and q.get('a')]
    data = [schema(b)] + ([faq_schema(faq)] if faq else [])
    body = hero(b, say, pics) + sections(b, say, pics, pages)
    about = f"{b['name']}, {what}. {b.get('about', '')}".strip()
    (out / 'index.html').write_text(page(b, say, f"{b['name']}: {what}", about, body, data, 'index.html', languages), encoding='utf-8')  # fmt: skip
    for p in pages:
        text = f'<div class="hero answer"><div class="w"><div class="words"><h1>{e(p["question"])}</h1><p class="first">{e(p["answer"])}</p>' + ''.join(f'<p>{e(x)}</p>' for x in p.get('more', [])) + f'<div class="row">{button_row(b, say)}</div></div></div></div>'  # fmt: skip
        full = ' '.join([p['answer'], *p.get('more', [])])
        (out / p['file']).write_text(page(b, say, f"{p['question']} | {b['name']}", p['answer'], text, [faq_schema([(p['question'], full)])], p['file'], languages), encoding='utf-8')  # fmt: skip
    return pages


def build(src, out):
    try:
        raw = json.loads(src.read_text(encoding='utf-8-sig'))
    except ValueError as x:
        raise Stop(f'{src.name} is not valid JSON: {x}') from None
    wrong = mistakes(raw)
    if wrong:
        raise Stop('The form has mistakes', problems=wrong, next=f'fix them in {src.name} and build again')
    b = clean(raw)
    out.mkdir(parents=True, exist_ok=True)
    pics = []
    for p in b.get('photos', []):
        f = src.parent / p.get('file', '')
        if p.get('file') and f.is_file():
            shutil.copy(f, out / f.name)
            pics.append((f.name, p.get('alt', '')))
        else:
            report.warn(f'photo not found, left out: {p.get("file")}')
    if b.get('layout') == 'cover' and not pics:
        report.warn('the cover layout needs a photo; the split layout is used')
    both = b.get('language', 'en') == 'en' and bool(b.get('hindi'))
    languages = dict(en='', hi='hi/') if both else {}
    pages = write_side(b, out, pics, languages)
    files = [''] + [p['file'] for p in pages]
    if both:
        words = b['hindi']
        side = {**b, **words, 'language': 'hi', '_folder': 'hi/'}
        side['address'] = {**b.get('address', {}), **words.get('address', {})}
        for k in ('services', 'faq', 'pages', 'proof', 'reviews', 'tagline', 'about'):
            if b.get(k) and not words.get(k):
                side.pop(k)  # English text on the Hindi side would only confuse
                report.warn(f'hindi.{k} is empty, so the Hindi page leaves it out')
        if len(words.get('services') or []) not in (0, len(b.get('services') or [])):
            report.warn('the Hindi price list has another number of services than the English one')
        more = write_side(side, out / 'hi', [('../' + f, t) for f, t in pics], languages)
        files += ['hi/'] + ['hi/' + p['file'] for p in more]
    url = b.get('url', '').rstrip('/')
    robots = '# Everyone may read this site, AI assistants included.\nUser-agent: *\nAllow: /\n'
    (out / 'robots.txt').write_text(robots + (f'\nSitemap: {url}/sitemap.xml\n' if url else ''))
    if url:
        today = datetime.date.today()
        rows = '\n'.join(f'<url><loc>{e(url)}/{f}</loc><lastmod>{today}</lastmod></url>' for f in files)
        (out / 'sitemap.xml').write_text(
            f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}\n</urlset>\n'
        )
    (out / 'llms.txt').write_text(plain_facts(b, pages, url + '/' if url else ''), encoding='utf-8')
    wanted = ('tagline', 'about', 'url', 'phone', 'address', 'hours', 'services', 'faq', 'photos', 'reviews', 'map_link')  # fmt: skip
    missing = [k for k in wanted if not b.get(k)]
    if missing:
        report.warn('left out because the form is empty: ' + ', '.join(missing))
    for p in b.get('proof', []):
        if not p.get('source'):
            report.warn(
                f'no source given for "{p.get("number")} {p.get("label", "")}"; check that it is true'
            )
    return files, missing


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('cmd', choices=['new', 'build'])
    a.add_argument('file', nargs='?', default='business.json')
    a.add_argument('-o', '--out')
    z = a.parse_args()
    if z.cmd == 'new':
        p = Path(z.out or 'business.json')
        if p.exists():
            raise Stop(f'{p} is already there, not touched')
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(FORM, indent=1, ensure_ascii=False), encoding='utf-8')
        report.done(
            files=dict(form=p), next=f'fill it in with true facts, then: python studio.py site build {p}'
        )
        return 0
    out = Path(z.out or 'site')
    files, missing = build(Path(z.file), out)
    report.done(
        files=dict(site=out, home=out / 'index.html'),
        pages=['/' + f for f in files],
        missing=missing,
        next=f'open index.html, then: python studio.py sitecheck "{out}"',
    )
    return 0


if __name__ == '__main__':
    report.run(main)
