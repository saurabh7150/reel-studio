#!/usr/bin/env python3
"""A fast website for a local business from one file.

  site.py new -o business.json                 an empty form to fill in
  site.py build business.json -o site          write the website (plain files, host them anywhere)

Everything on the page comes from business.json. Nothing is invented: an empty field is left out and listed as missing.
Looks: "calm" (clinic, salon, tutor), "bold" (gym, repair, food), "classic" (lawyer, jewellery, stay).
"""
import argparse
import datetime
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote

FORM = dict(name='', type='', schema_type='LocalBusiness', tagline='', about='', look='calm', color='', language='en', url='', phone='', whatsapp='', email='',
            address=dict(street='', city='', region='', postcode='', country='IN'), map_link='', areas=[], since='',
            hours={d: '' for d in ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')}, booking_link='',
            services=[dict(name='', what='', price='')], proof=[dict(number='', label='', source='')], reviews=[dict(text='', who='', source='')],
            photos=[dict(file='', alt='')], faq=[dict(q='', a='')], pages=[dict(question='', answer='', more=[])], social=[])
LOOKS = dict(
    calm=dict(color='#1f6f5c', bg='#f7f8f4', ink='#18231f', head="'Bricolage Grotesque'", body="'Figtree'", weight=600, radius='18px', fonts='Bricolage+Grotesque:opsz,wght@12..96,500..700&family=Figtree:wght@400;500;600'),
    bold=dict(color='#d8401f', bg='#ffffff', ink='#141414', head="'Archivo'", body="'Archivo'", weight=800, radius='4px', fonts='Archivo:wdth,wght@75..125,400..900'),
    classic=dict(color='#6b2737', bg='#fbf8f3', ink='#221a17', head="'Newsreader'", body="'Instrument Sans'", weight=500, radius='2px', fonts='Newsreader:opsz,wght@6..72,400..600&family=Instrument+Sans:wght@400..600'))
DAYS = dict(Mon='Monday', Tue='Tuesday', Wed='Wednesday', Thu='Thursday', Fri='Friday', Sat='Saturday', Sun='Sunday')
e = lambda s: html.escape(str(s or ''))
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:60] or 'page'


def clean(x):
    """drop empty fields, so nothing half filled reaches the page"""
    if isinstance(x, dict):
        d = {k: clean(v) for k, v in x.items()}
        return {k: v for k, v in d.items() if v not in ('', None, [], {})}
    if isinstance(x, list):
        return [y for y in map(clean, x) if y not in ('', None, [], {})]
    return x.strip() if isinstance(x, str) else x


def luminance(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def hours_24(t):
    """'10 am - 7:30 pm' or '10:00-19:30' to ('10:00', '19:30')"""
    out = []
    for h, m, ap in re.findall(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?', t.lower()):
        h = int(h) % 12 + (12 if ap == 'pm' else 0) if ap else int(h)
        out.append(f'{h:02}:{m or "00"}')
    return [tuple(out[i:i + 2]) for i in range(0, len(out) - 1, 2)]


def schema(b):
    a = b.get('address', {})
    d = {'@context': 'https://schema.org', '@type': b.get('schema_type', 'LocalBusiness'), 'name': b['name'], 'description': b.get('about') or b.get('tagline'), 'url': b.get('url'), 'telephone': b.get('phone'), 'email': b.get('email'),
         'address': {'@type': 'PostalAddress', 'streetAddress': a.get('street'), 'addressLocality': a.get('city'), 'addressRegion': a.get('region'), 'postalCode': a.get('postcode'), 'addressCountry': a.get('country')},
         'hasMap': b.get('map_link'), 'areaServed': b.get('areas'), 'foundingDate': b.get('since'), 'sameAs': b.get('social'),
         'image': [b.get('url', '').rstrip('/') + '/' + Path(p['file']).name for p in b.get('photos', [])] if b.get('url') else None,
         'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': DAYS[k], 'opens': o, 'closes': c} for k, v in b.get('hours', {}).items() for o, c in hours_24(v)],
         'makesOffer': [clean({'@type': 'Offer', 'itemOffered': clean({'@type': 'Service', 'name': s['name'], 'description': s.get('what')}), 'description': s.get('price')}) for s in b.get('services', [])]}
    return clean(d)


def faq_schema(items):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}


def ld(x):
    return '<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def css(L, color):
    on = '#fff' if luminance(color) < .4 else '#111'
    link = color if luminance(color) < .3 else L['ink']
    return f""":root{{--c:{color};--on:{on};--link:{link};--bg:{L['bg']};--ink:{L['ink']};--dim:color-mix(in srgb,var(--ink) 68%,var(--bg));--line:color-mix(in srgb,var(--ink) 14%,var(--bg));--tint:color-mix(in srgb,var(--c) 9%,var(--bg));--r:{L['radius']}}}
*{{box-sizing:border-box}}html{{scroll-behavior:smooth;scroll-padding-top:84px}}body{{margin:0;background:var(--bg);color:var(--ink);font:400 17px/1.6 {L['body']},"Noto Sans Devanagari",system-ui,sans-serif}}
h1,h2,h3{{font-family:{L['head']},"Noto Sans Devanagari",system-ui,sans-serif;font-weight:{L['weight']};line-height:1.08;text-wrap:balance;margin:0}}h1{{font-size:clamp(40px,7.4vw,84px);letter-spacing:-.025em}}h2{{font-size:clamp(28px,4vw,44px);letter-spacing:-.015em}}h3{{font-size:20px;line-height:1.25}}p{{margin:0;max-width:62ch}}a{{color:var(--link)}}
.w{{max-width:1120px;margin:auto;padding:0 22px}}header{{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}}header .w{{display:flex;align-items:center;gap:26px;height:64px}}header b{{font-family:{L['head']};font-weight:{L['weight']};font-size:20px;margin-right:auto}}header a{{text-decoration:none;color:var(--ink);font-size:15px}}
.btn{{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border-radius:var(--r);background:var(--c);color:var(--on)!important;font-weight:600;text-decoration:none}}.btn.alt{{background:none;color:var(--ink)!important;box-shadow:inset 0 0 0 1.5px var(--ink)}}header .btn{{min-height:40px;padding:0 16px}}.row{{display:flex;flex-wrap:wrap;gap:12px;margin-top:30px}}:focus-visible{{outline:3px solid var(--c);outline-offset:3px}}
.hero{{padding:clamp(48px,9vw,112px) 0 clamp(40px,6vw,72px)}}.hero .w{{display:grid;gap:48px;align-items:end}}.hero.pic .w{{grid-template-columns:1.15fr 1fr}}.hero p{{font-size:20px;margin-top:22px;color:var(--dim)}}.hero img{{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:var(--r)}}.now{{display:inline-block;margin-bottom:20px;font-size:15px;font-weight:600}}.now::before{{content:"";display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--c);margin-right:9px}}.now.shut::before{{background:var(--dim)}}
section{{padding:clamp(44px,7vw,88px) 0;border-top:1px solid var(--line)}}.split{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:32px 56px}}.list{{list-style:none;padding:0;margin:0}}.list li{{display:grid;grid-template-columns:1fr auto;gap:2px 24px;padding:20px 0;border-top:1px solid var(--line)}}.list li:first-child{{border:0;padding-top:4px}}.list p{{color:var(--dim)}}.price{{font-weight:600;white-space:nowrap;font-variant-numeric:tabular-nums}}
.nums{{background:var(--c);color:var(--on);border:0}}.nums .w{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:32px}}.nums b{{display:block;font:{L['weight']} clamp(40px,6vw,64px)/1 {L['head']},sans-serif;letter-spacing:-.02em;margin-bottom:8px}}.photos{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}}.photos img{{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:var(--r)}}
.says{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:36px}}blockquote{{margin:0;font:{min(500, L['weight'])} 21px/1.45 {L['head']},sans-serif}}cite{{display:block;margin-top:12px;font:400 15px {L['body']},sans-serif;color:var(--dim)}}details{{border-top:1px solid var(--line);padding:18px 0}}details:first-child{{border:0;padding-top:4px}}summary{{cursor:pointer;font-weight:600;font-size:18px}}details p{{margin-top:10px;color:var(--dim)}}
.hours{{border-collapse:collapse}}.hours td{{padding:5px 28px 5px 0;font-variant-numeric:tabular-nums}}.hours .today{{font-weight:700}}.find{{background:var(--tint)}}.find .split>div>*+*{{margin-top:14px}}footer{{padding:30px 0 110px;color:var(--dim);font-size:15px;border-top:1px solid var(--line)}}.bar{{display:none}}
@media(max-width:760px){{header a:not(.btn){{display:none}}.hero.pic .w,.split{{grid-template-columns:1fr}}.hero img{{aspect-ratio:4/3}}.bar{{display:flex;gap:10px;position:fixed;inset:auto 0 0;padding:10px 14px calc(10px + env(safe-area-inset-bottom));background:var(--bg);border-top:1px solid var(--line);z-index:6}}.bar .btn{{flex:1;justify-content:center}}.list li{{grid-template-columns:1fr}}}}@media(prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}}}"""


def wrap(b, L, color, title, desc, body, data, path=''):
    url = b.get('url', '').rstrip('/')
    act = actions(b)
    home = '' if not path else 'index.html'
    return f"""<!doctype html>
<html lang="{e(b.get('language', 'en'))}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc[:160])}">
{f'<link rel="canonical" href="{e(url)}/{path}">' if url else ''}<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc[:160])}"><meta name="theme-color" content="{color}">
<link rel="icon" href="data:image/svg+xml,{quote(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="{color}"/><text x="16" y="23" font-size="20" font-family="sans-serif" font-weight="700" text-anchor="middle" fill="white">{b["name"][0]}</text></svg>')}">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={L['fonts']}&family=Noto+Sans+Devanagari:wght@400..700&display=swap"><style>{css(L, color)}</style>{''.join(ld(x) for x in data)}</head>
<body><header><div class="w"><b>{e(b['name'])}</b>{f'<a href="{home}#services">Services</a>' if b.get('services') else ''}{f'<a href="{home}#questions">Questions</a>' if b.get('faq') else ''}<a href="{home}#find">Find us</a>{act[0].replace('class="btn', 'class="btn', 1) if act else ''}</div></header><main>{body}</main>
<footer><div class="w">{e(b['name'])}{', since ' + e(b['since']) if b.get('since') else ''}. {' '.join(f'<a href="{e(s)}">{e(re.sub(r"^(https?://)?(www[.])?", "", s).split("/")[0].split(".")[0].title())}</a>' for s in b.get('social', []))}</div></footer>{f'<div class="bar">{re.sub(r">Call [^<]+<", ">Call<", "".join(act[:2]))}</div>' if act else ''}
<script>(()=>{{const H={json.dumps({k: hours_24(v) for k, v in b.get('hours', {}).items()})},n=new Date(),d=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][n.getDay()],t=n.toTimeString().slice(0,5),el=document.querySelector('.now');document.querySelector(`[data-d=${{d}}]`)?.classList.add('today');if(el){{const o=(H[d]||[]).find(([a,b])=>a<=t&&t<b),l=(H[d]||[]).find(([a])=>t<a);el.textContent=o?'Open now, until '+o[1]:l?'Opens today at '+l[0]:'Closed now';el.classList.toggle('shut',!o)}}}})()</script></body></html>"""


def actions(b):
    A = []
    if b.get('booking_link'): A.append(f'<a class="btn" href="{e(b["booking_link"])}">Book a time</a>')
    if b.get('whatsapp'): A.append(f'<a class="btn{" alt" if A else ""}" href="https://wa.me/{re.sub(r"[^0-9]", "", b["whatsapp"])}?text={quote("Hello, I found you on your website. ")}">WhatsApp us</a>')
    if b.get('phone'): A.append(f'<a class="btn{" alt" if A else ""}" href="tel:{re.sub(r"[^0-9+]", "", b["phone"])}">Call {e(b["phone"])}</a>')
    return A


def build(src, out):
    raw = json.loads(src.read_text(encoding='utf-8'))
    b = clean(raw)
    if not b.get('name') or not b.get('type'):
        raise SystemExit('business.json needs at least "name" and "type".')
    L = LOOKS[b.get('look', 'calm')]; color = b.get('color') or L['color']
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', color): raise SystemExit('"color" must look like #1f6f5c')
    out.mkdir(parents=True, exist_ok=True)
    pics = []
    for p in b.get('photos', []):
        f = src.parent / p['file']
        if f.exists(): shutil.copy(f, out / f.name); pics.append((f.name, p.get('alt', '')))
        else: print('  photo not found, left out:', p['file'])
    a = b.get('address', {}); city = a.get('city', ''); act = ''.join(actions(b))
    where = ', '.join(x for x in (a.get('street'), city, a.get('region'), a.get('postcode')) if x)
    img = f'<img src="{e(pics[0][0])}" alt="{e(pics[0][1])}" fetchpriority="high">' if pics else ''
    B = f'<div class="hero{" pic" if img else ""}"><div class="w"><div>{"<span class=now>See opening hours</span>" if b.get("hours") else ""}<h1>{e(b.get("tagline") or b["name"])}</h1><p>{e(b["name"])} is a {e(b["type"])}{" in " + e(city) if city else ""}. {e(b.get("about"))}</p><div class="row">{act}</div></div>{img}</div></div>'
    if b.get('proof'): B += '<section class="nums"><div class="w">' + ''.join(f'<div><b>{e(p["number"])}</b>{e(p.get("label"))}</div>' for p in b['proof'] if p.get('number')) + '</div></section>'
    if b.get('services'): B += '<section id="services"><div class="w split"><h2>Services and prices</h2><ul class="list">' + ''.join(f'<li><h3>{e(s["name"])}</h3><span class="price">{e(s.get("price"))}</span><p>{e(s.get("what"))}</p></li>' for s in b['services'] if s.get('name')) + '</ul></div></section>'
    if len(pics) > 1: B += '<section><div class="w photos">' + ''.join(f'<img loading="lazy" src="{e(f)}" alt="{e(t)}">' for f, t in pics[1:]) + '</div></section>'
    if b.get('reviews'): B += '<section><div class="w says">' + ''.join(f'<blockquote>{e(r["text"])}<cite>{e(r.get("who"))}{", " + e(r["source"]) if r.get("source") else ""}</cite></blockquote>' for r in b['reviews'] if r.get('text')) + '</div></section>'
    pages = [p for p in b.get('pages', []) if p.get('question') and p.get('answer')]
    if b.get('faq') or pages: B += '<section id="questions"><div class="w split"><h2>Questions people ask</h2><div>' + ''.join(f'<details><summary>{e(q["q"])}</summary><p>{e(q["a"])}</p></details>' for q in b.get('faq', []) if q.get('a')) + ''.join(f'<details><summary>{e(p["question"])}</summary><p>{e(p["answer"])} <a href="{slug(p["question"])}.html">Read more</a></p></details>' for p in pages) + '</div></div></section>'
    H = b.get('hours', {})
    B += '<section id="find" class="find"><div class="w split"><h2>Find us</h2><div>' + (f'<p>{e(where)}' + (f'<br><a href="{e(b["map_link"])}">Open in Maps</a>' if b.get('map_link') else '') + '</p>' if where else '') + ('<table class="hours">' + ''.join(f'<tr data-d="{k}"><td>{DAYS[k]}</td><td>{e(H.get(k) or "Closed")}</td></tr>' for k in DAYS) + '</table>' if H else '') + (f'<p>We serve {e(", ".join(b["areas"]))}.</p>' if b.get('areas') else '') + (f'<p><a href="mailto:{e(b["email"])}">{e(b["email"])}</a></p>' if b.get('email') else '') + f'<div class="row">{act}</div></div></div></section>'
    desc = f"{b['name']}, {b['type']}{' in ' + city if city else ''}. {b.get('about', '')}"
    data = [schema(b)] + ([faq_schema([(q['q'], q['a']) for q in b['faq'] if q.get('a')])] if b.get('faq') else [])
    (out / 'index.html').write_text(wrap(b, L, color, f"{b['name']}: {b['type']}{' in ' + city if city else ''}", desc, B, data), encoding='utf-8')
    files = ['']
    for p in pages:
        n = slug(p['question']) + '.html'; files.append(n)
        body = f'<div class="hero"><div class="w"><div><h1 style="font-size:clamp(34px,5vw,58px)">{e(p["question"])}</h1><p style="color:var(--ink)">{e(p["answer"])}</p>' + ''.join(f'<p>{e(x)}</p>' for x in p.get('more', [])) + f'<div class="row">{act}</div></div></div></div>'
        (out / n).write_text(wrap(b, L, color, f"{p['question']} | {b['name']}", p['answer'], body, [faq_schema([(p['question'], ' '.join([p['answer'], *p.get('more', [])]))])], n), encoding='utf-8')
    url = b.get('url', '').rstrip('/')
    (out / 'robots.txt').write_text('# Everyone may read this site, AI assistants included.\nUser-agent: *\nAllow: /\n' + (f'\nSitemap: {url}/sitemap.xml\n' if url else ''))
    if url: (out / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{e(url)}/{f}</loc><lastmod>{datetime.date.today()}</lastmod></url>' for f in files) + '</urlset>\n')
    facts = [f"# {b['name']}", f"> {b['type'].capitalize()}{' in ' + city if city else ''}. {b.get('about', '')}", '## Facts'] + [f'- {k}: {v}' for k, v in (('Address', where), ('Phone', b.get('phone')), ('WhatsApp', b.get('whatsapp')), ('Email', b.get('email')), ('Hours', '; '.join(f'{k} {v}' for k, v in H.items())), ('Areas', ', '.join(b.get('areas', []))), ('Since', b.get('since')), ('Booking', b.get('booking_link'))) if v]
    if b.get('services'): facts += ['## Services'] + ['- ' + ': '.join(x for x in (s['name'], s.get('what')) if x) + (f" ({s['price']})" if s.get('price') else '') for s in b['services'] if s.get('name')]
    if b.get('faq'): facts += ['## Questions'] + [f"- {q['q']} {q['a']}" for q in b['faq'] if q.get('a')]
    if pages: facts += ['## Pages'] + [f"- [{p['question']}]({url}/{slug(p['question'])}.html)" for p in pages]
    (out / 'llms.txt').write_text('\n'.join(facts) + '\n', encoding='utf-8')
    miss = [k for k in ('tagline', 'about', 'url', 'phone', 'address', 'hours', 'services', 'faq', 'photos', 'reviews', 'map_link') if not b.get(k)]
    print(f'{len(files)} page(s) in {out}: ' + ', '.join(sorted(x.name for x in out.iterdir())))
    if miss: print('Left out because the form is empty:', ', '.join(miss))
    for p in b.get('proof', []):
        if not p.get('source'): print(f'  No source given for "{p.get("number")} {p.get("label", "")}". Check it is true.')


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('cmd', choices=['new', 'build']); a.add_argument('file', nargs='?', default='business.json'); a.add_argument('-o', '--out')
    z = a.parse_args()
    if z.cmd == 'new':
        p = Path(z.out or 'business.json')
        if p.exists(): raise SystemExit(f'{p} is already there, not touched.')
        p.write_text(json.dumps(FORM, indent=1)); print('fill in', p)
    else: build(Path(z.file), Path(z.out or 'site'))
