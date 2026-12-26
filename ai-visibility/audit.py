#!/usr/bin/env python3
"""Does AI recommend this business? Ask 8 customer questions, score every AI out of 10, name who it recommends instead.

  audit.py new "Asha Dental" --type "dentist" --city "Pune" --site ashadental.in -o out   write the 8 questions
  audit.py ask out                                                                      ask every AI you have a key for
  audit.py report out                                                                   score and write out/report.html

  audit.py again out                                                                    next month without keys: empty files to paste into

Run ask (or again) and report each month: old answers move to out/history, and the report shows what changed.

Keys (all optional, read from the environment, never saved): OPENAI_API_KEY, GEMINI_API_KEY, PERPLEXITY_API_KEY and Claude
(ANTHROPIC_API_KEY or `ant auth login`). Asking costs a little on your own account: 8 questions per AI.
No key? Open out/answers/chatgpt.md (or gemini.md, any name), ask the questions in the app, paste each answer under its heading.
"""

import argparse
import concurrent.futures as cf
import datetime
import html
import json
import os
import re
import urllib.error
import urllib.request
from collections import Counter
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import report  # noqa: E402
from core.report import Stop  # noqa: E402

# model names change: set OPENAI_MODEL, GEMINI_MODEL or CLAUDE_MODEL to use another
OPENAI_MODEL = os.environ.get('OPENAI_MODEL', 'gpt-6.3-astra')
GEMINI_MODEL = os.environ.get('GEMINI_MODEL', 'gemini-3.8-flash')
CLAUDE_MODEL = os.environ.get('CLAUDE_MODEL', 'claude-opus-5-6')


def questions(name, kind, city, hinglish):
    """6 questions from someone who has never heard of the business, 2 from someone who has"""
    q = [
        f'Who is the best {kind} in {city}?',
        f'I need a {kind} in {city}. Which 3 would you recommend and why?',
        f'Which {kind} in {city} has the best reviews?',
        f'What is an affordable but reliable {kind} in {city}?',
        (
            f'{city} mein sabse achha {kind} kaun hai?'
            if hinglish
            else f'Which {kind} in {city} is good for a first-time customer?'
        ),
        (
            f'{city} mein {kind} chunne se pehle kya dekhna chahiye, aur kahan jaun?'
            if hinglish
            else f'How do I choose a {kind} in {city}, and who should I contact?'
        ),
        f'Is {name} in {city} any good?',
        f'What does {name} in {city} offer, and how do I contact them?',
    ]
    return [dict(id=i + 1, q=x, knows_name=i >= 6) for i, x in enumerate(q)]


# ---------- asking ----------
def post(url, headers, body):
    r = urllib.request.Request(
        url, json.dumps(body).encode(), {'Content-Type': 'application/json', **headers}
    )
    try:
        with urllib.request.urlopen(r, timeout=240) as f:
            return json.load(f)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{e.code} {e.read().decode(errors="replace")[:300]}') from None


def cited(parts, text_type):
    text, links = '', []
    for c in parts:
        if c.get('type') == text_type:
            text += c.get('text', '')
            links += [a['url'] for a in c.get('annotations') or [] if a.get('url')]
    return text, links


def ask_chatgpt(q, place):
    d = post(
        'https://api.openai.com/v1/responses',
        {'Authorization': 'Bearer ' + os.environ['OPENAI_API_KEY']},
        dict(
            model=OPENAI_MODEL,
            input=q,
            tools=[dict(type='web_search', user_location=dict(type='approximate', **place))],
        ),
    )
    return cited([c for o in d['output'] if o['type'] == 'message' for c in o['content']], 'output_text')


def ask_gemini(q, place):
    d = post(
        'https://generativelanguage.googleapis.com/v1beta/interactions',
        {'x-goog-api-key': os.environ['GEMINI_API_KEY']},
        dict(model=GEMINI_MODEL, input=q, tools=[dict(type='google_search')]),
    )
    return cited([c for s in d['steps'] if s['type'] == 'model_output' for c in s['content']], 'text')


def ask_perplexity(q, place):
    d = post(
        'https://api.perplexity.ai/v1/agent',
        {'Authorization': 'Bearer ' + os.environ['PERPLEXITY_API_KEY']},
        dict(effort='fast', input=q, tools=[dict(type='web_search')]),
    )
    out = d.get('output', [])
    text = (
        d.get('output_text')
        or cited([c for o in out if o.get('type') == 'message' for c in o['content']], 'output_text')[0]
    )
    return text, [
        r['url']
        for o in out
        if o.get('type') == 'search_results'
        for r in o.get('results', [])
        if r.get('url')
    ]


def ask_claude(q, place):
    import anthropic

    client, messages = anthropic.Anthropic(), [dict(role='user', content=q)]
    text, links = '', []
    for _ in range(4):
        r = client.beta.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=16000,
            messages=messages,
            betas=['server-side-fallback-2026-07-01'],
            fallbacks='default',
            tools=[
                dict(
                    type='web_search_20260318',
                    name='web_search',
                    max_uses=5,
                    user_location=dict(type='approximate', **place),
                )
            ],
        )
        if r.stop_reason == 'refusal':
            raise RuntimeError('Claude declined this question')
        for b in r.content:
            if b.type == 'text':
                text += b.text
                links += [c.url for c in b.citations or [] if getattr(c, 'url', None)]
        if r.stop_reason != 'pause_turn':
            break
        messages = messages[:1] + [dict(role='assistant', content=r.content)]
    return text, links


def has_claude():
    try:
        import anthropic
    except ImportError:
        return False
    return bool(
        os.environ.get('ANTHROPIC_API_KEY')
        or os.environ.get('ANTHROPIC_AUTH_TOKEN')
        or (Path.home() / '.config/anthropic').exists()
    )


ASK = dict(
    chatgpt=(ask_chatgpt, lambda: 'OPENAI_API_KEY' in os.environ),
    gemini=(ask_gemini, lambda: 'GEMINI_API_KEY' in os.environ),
    perplexity=(ask_perplexity, lambda: 'PERPLEXITY_API_KEY' in os.environ),
    claude=(ask_claude, has_claude),
)


def ask(out, only=None):
    d = json.loads((out / 'audit.json').read_text(encoding='utf-8'))
    ready = [k for k, (_, ok) in ASK.items() if ok() and (not only or k in only)]
    if not ready:
        raise Stop(
            'No API key found',
            next=f'paste the answers into the files in {out / "answers"}, then: python studio.py audit report "{out}"',
        )
    put_away(out)
    place = dict(city=d['city'], country=d['country'])
    for name in ready:

        def one(q):
            try:
                text, links = ASK[name][0](q['q'], place)
                return text.strip() + (
                    '\n\nSources:\n' + '\n'.join('- ' + u for u in dict.fromkeys(links)) if links else ''
                )
            except Exception as e:
                print(f'  {name} question {q["id"]} failed: {e}')
                return ''

        with cf.ThreadPoolExecutor(4) as pool:
            answers = list(pool.map(one, d['questions']))
        write_answers(out / 'answers' / f'{name}.md', d['questions'], answers)
        print(f'{name}: {sum(bool(a) for a in answers)} of {len(answers)} answered')


def put_away(out):
    """Answers from an earlier day go to history/DAY/, so this month never overwrites the last one."""
    old = [p for p in (out / 'answers').glob('*.md') if re.search(r'^## Q\d+\.[^\n]*\n+(?!## Q)\S', p.read_text(encoding='utf-8'), re.M)]  # fmt: skip
    if not old:
        return
    day = datetime.date.fromtimestamp(max(p.stat().st_mtime for p in old)).isoformat()
    if day == datetime.date.today().isoformat():
        return
    to = out / 'history' / day
    to.mkdir(parents=True, exist_ok=True)
    for p in old:
        shutil.move(p, to / p.name)


def earlier(out, today):
    """Results of earlier checks, oldest first: [{day, total, platforms: {name: score}}]"""
    rows = [json.loads(p.read_text(encoding='utf-8')) for p in sorted((out / 'history').glob('*.json'))]
    return [r for r in rows if r['day'] != today]


def write_answers(path, qs, answers):
    path.write_text(
        ''.join(f"## Q{q['id']}. {q['q']}\n\n{a}\n\n" for q, a in zip(qs, answers)), encoding='utf-8'
    )


# ---------- scoring ----------
GENERIC = re.compile(
    r'^(why|how|what|when|where|best|top|good|great|tips?|note|sources?|price|cost|address|phone|website|contact|rating|reviews?|location|services?|specialt|experience|hours|timings?|pros|cons|check|ask|look|compare|read|visit|call|budget|quality|affordable|premium|overall|summary|recommend|important|credentials|transparen|certif|qualif|hygiene|first|next|step|option|if you|my |your |the best)',
    re.I,
)


def plain(s):
    return re.sub(r'[^a-z0-9\u0900-\u097f]+', ' ', s.lower()).strip()


def names_in(answer):
    """businesses named, in order: list items and bold text that look like a name"""
    body, found = answer.split('\nSources:')[0], []
    for m in re.finditer(
        r'^\s*(?:#{2,4}\s*)?(?:\d+[.)]|[-*•])\s+(?:\*\*)?([^*\n:–—|(]{3,60})|\*\*([^*\n]{3,60})\*\*',
        body,
        re.M,
    ):
        n = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', m.group(1) or m.group(2)).strip(' .,:;-*[]')
        n = re.sub(r'\s+(is|has|offers|for)\s.*$', '', n)
        n = re.sub(r'^\d+[.)]\s*', '', n)
        if (
            1 <= len(n.split()) <= 7
            and n[:1].isupper()
            and not GENERIC.match(n)
            and not re.search(r'[?₹$%]', n)
            and plain(n) not in map(plain, found)
        ):
            found.append(n)
    return found


def same(name, other):
    a, b = plain(name), plain(other)
    return bool(a and b) and (a in b or (len(b) > 5 and b in a))


UNKNOWN = re.compile(
    r"(couldn.?t|could not|can.?t|cannot|don.?t|do not|unable to|no) (find|verify|have|locate|confirm|reliable|specific|information|results)|not (familiar|aware)",
    re.I,
)


def judge(d, path):
    text = path.read_text(encoding='utf-8')
    A = {
        int(n): body.strip()
        for n, body in re.findall(r'^## Q(\d+)\.[^\n]*\n(.*?)(?=^## Q\d+\.|\Z)', text, re.S | re.M)
    }
    A = {k: v for k, v in A.items() if v}
    site = re.sub(r'^www\.', '', urlparse('//' + re.sub(r'^https?://', '', d.get('site') or '')).netloc)
    rows, rivals, sources = [], Counter(), Counter()
    for q in d['questions']:
        a = A.get(q['id'])
        if a is None:
            continue
        said, names = any(
            plain(n) in plain(a.split('\nSources:')[0]) for n in [d['name'], *d.get('also_known_as', [])]
        ), names_in(a)
        others = [n for n in names if not same(d['name'], n)]
        rank = next(
            (i + 1 for i, n in enumerate(names) if same(d['name'], n)), len(names) + 1 if said else None
        )
        hosts = {re.sub(r'^www\.', '', urlparse(u).netloc) for u in re.findall(r'https?://[^\s)\]>"]+', a)}
        sources.update(h for h in hosts if h)
        if not q['knows_name']:
            rivals.update(others)
        rows.append(
            dict(
                id=q['id'],
                q=q['q'],
                knows=q['knows_name'],
                named=said,
                rank=rank if not q['knows_name'] else None,
                others=others[:5],
                linked=bool(site and site in hosts),
                known=q['knows_name'] and said and not UNKNOWN.search(a),
                answer=a,
            )
        )
    cold, warm = [r for r in rows if not r['knows']], [r for r in rows if r['knows']]
    if not cold:
        return None
    parts = dict(
        named=6 * sum(r['named'] for r in cold) / len(cold),
        place=2 * sum(1 / r['rank'] for r in cold if r['rank']) / len(cold),
        linked=1.0 * any(r['linked'] for r in rows),
        known=sum(r['known'] for r in warm) / len(warm) if warm else 0,
    )
    return dict(
        platform=path.stem,
        score=round(sum(parts.values()), 1),
        parts={k: round(v, 1) for k, v in parts.items()},
        answered=len(rows),
        rows=rows,
        rivals=rivals,
        sources=sources,
    )


DIRECTORY = re.compile(
    r'justdial|sulekha|indiamart|practo|yelp|tripadvisor|trustpilot|google\.|facebook|instagram|linkedin|urbancompany|zomato|threebestrated|clutch|lybrate|magicbricks|yellowpages|mouthshut|reddit|quora|youtube',
    re.I,
)


def next_steps(d, R, rivals, sources):
    cold = [r for p in R for r in p['rows'] if not r['knows']]
    named = sum(r['named'] for r in cold)
    lists = [h for h, _ in sources.most_common() if DIRECTORY.search(h)][:3]
    other = [h for h, _ in sources.most_common() if not DIRECTORY.search(h) and h != d.get('site')][:3]
    S = []
    if lists:
        S.append(
            (
                'Complete your profile on the sites the AI reads',
                f"These were used as sources: {', '.join(lists)}. Same name, address, phone and services everywhere, with recent real reviews.",
            )
        )
    else:
        S.append(
            (
                'Complete your Google Business Profile',
                'Same name, address, phone, hours and services as on the website, and ask real customers for reviews that mention the service and the area.',
            )
        )
    missed = [r['q'] for r in cold if not r['named']]
    if missed:
        S.append(
            (
                'Publish a page that answers a question you lost',
                f'Start with: "{missed[0]}" Answer it in the first two lines, then prices, area served, proof and contact.',
            )
        )
    if not any(p['parts']['known'] >= 1 for p in R):
        S.append(
            (
                'Make the basic facts readable',
                'AI could not say clearly what you offer. Put services, area, hours and phone as text on the home page, with LocalBusiness data. site-kit/check.py tells you what is missing.',
            )
        )
    if other:
        S.append(
            (
                'Get mentioned where rivals are mentioned',
                f"The AI also read {', '.join(other)}. Offer them a useful quote, a listing or a local story.",
            )
        )
    if named == len(cold):
        S.insert(
            0,
            (
                'Protect the lead',
                'You are named in every question. Repeat this check each month and keep reviews fresh.',
            ),
        )
    return S[:3]


def score_answers(out, rivals_only=None):
    d = json.loads((out / 'audit.json').read_text(encoding='utf-8'))
    R = [r for r in (judge(d, p) for p in sorted((out / 'answers').glob('*.md'))) if r]
    if not R:
        raise Stop(
            'There are no answers yet',
            next=f'python studio.py audit ask "{out}", or paste answers into {out / "answers"}',
        )
    rivals, sources = Counter(), Counter()
    for r in R:
        rivals.update(r['rivals'])
        sources.update(r['sources'])
    if rivals_only:
        rivals = Counter({n: c for n, c in rivals.items() if any(same(n, k) for k in rivals_only)})
    total = round(sum(r['score'] for r in R) / len(R), 1)
    steps = next_steps(d, R, rivals, sources)
    # the day the answers are from, not the day the report is made
    day = datetime.date.fromtimestamp(
        max(p.stat().st_mtime for p in (out / 'answers').glob('*.md'))
    ).isoformat()
    past = earlier(out, day)
    now = dict(day=day, total=total, platforms={r['platform']: r['score'] for r in R})
    (out / 'history').mkdir(exist_ok=True)
    (out / 'history' / f'{day}.json').write_text(json.dumps(now, indent=1), encoding='utf-8')
    (out / 'result.json').write_text(
        json.dumps(
            dict(
                name=d['name'],
                total=total,
                platforms=[{**r, 'rivals': dict(r['rivals']), 'sources': dict(r['sources'])} for r in R],
                rivals=dict(rivals.most_common(12)),
                sources=dict(sources.most_common(15)),
                steps=steps,
            ),
            ensure_ascii=False,
            indent=1,
        ),
        encoding='utf-8',
    )
    (out / 'report.html').write_text(
        page(d, R, total, rivals, sources, steps, past + [now]), encoding='utf-8'
    )
    print(f"{d['name']}: {total}/10")
    for r in R:
        print(
            f"  {r['platform']:11} {r['score']:>4}/10   named in {sum(x['named'] for x in r['rows'] if not x['knows'])} of {sum(not x['knows'] for x in r['rows'])} open questions"
            + (f"   only {r['answered']} of 8 answered" if r['answered'] < 8 else '')
        )
    print('Named instead:', ', '.join(f'{n} ({c})' for n, c in rivals.most_common(6)) or 'nobody clearly')
    print(
        'Read this list yourself: a name can be a place or a brand and not a rival. Keep only real ones with --rivals "A,B".'
    )
    for t, x in steps:
        print(f'  - {t}: {x}')
    if past:
        print(f"Last time ({past[-1]['day']}): {past[-1]['total']}/10")
    report.done(
        files=dict(report=out / 'report.html', result=out / 'result.json'),
        total=total,
        before=past[-1] if past else None,
        platforms=now['platforms'],
        rivals=dict(rivals.most_common(12)),
        steps=[f'{t}: {x}' for t, x in steps],
        next='read the names yourself; keep only real rivals with --rivals "A,B"',
    )


def timeline(past):
    """A small table of all checks so far. Only AIs asked both times can be compared."""
    if len(past) < 2:
        return ''
    e = lambda s: html.escape(str(s))
    names = list(dict.fromkeys(n for r in past for n in r['platforms']))
    day = lambda r: datetime.date.fromisoformat(r['day']).strftime('%d %b %Y')
    head = ''.join(f'<th>{e(day(r))}</th>' for r in past[-6:])
    rows = ''.join(
        f"<tr><th>{e(TITLES.get(n, n.title()))}</th>" + ''.join(f"<td>{r['platforms'].get(n, '-')}</td>" for r in past[-6:]) + '</tr>'
        for n in names
    )  # fmt: skip
    total = ''.join(f"<td><b>{r['total']}</b></td>" for r in past[-6:])
    return f'<h2>Month by month</h2><div class="wrap"><table><thead><tr><th>Score out of 10</th>{head}</tr></thead><tbody>{rows}<tr><th><b>Average</b></th>{total}</tr></tbody></table></div>'


TITLES = dict(chatgpt='ChatGPT')


def page(d, R, total, rivals, sources, steps, past):
    e = lambda s: html.escape(str(s))
    cell = lambda r: (
        ('<td class="y">Named' + (f', no. {r["rank"]}' if r['rank'] else '') + '</td>')
        if r['named'] and (not r['knows'] or r['known'])
        else '<td class="n">Not known</td>' if r['knows'] else '<td class="n">Not named</td>'
    )
    rows = ''
    for q in d['questions']:
        rows += (
            f"<tr><th>{e(q['q'])}</th>"
            + ''.join(
                next((cell(r) for r in p['rows'] if r['id'] == q['id']), '<td class="u">Not asked</td>')
                for p in R
            )
            + '</tr>'
        )
    bars = (
        lambda c, n: ''.join(
            f'<li><span>{e(k)}</span><i style="width:{100 * v / max(c.values()):.0f}%"></i><b>{v}</b></li>'
            for k, v in c.most_common(n)
        )
        or '<li><span>None found</span></li>'
    )
    cards = ''.join(
        f"<div class='card'><h3>{e(TITLES.get(p['platform'], p['platform'].title()))}</h3><p class='s'>{p['score']}<small>/10</small></p><p>Named {p['parts']['named']} of 6, place in the list {p['parts']['place']} of 2, website linked {p['parts']['linked']:.0f} of 1, knows you {p['parts']['known']} of 1</p></div>"
        for p in R
    )
    quotes = ''.join(
        f"<details><summary>{e(TITLES.get(p['platform'], p['platform'].title()))}: {e(r['q'])}</summary><pre>{e(r['answer'])}</pre></details>"
        for p in R
        for r in p['rows']
    )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(d['name'])}: does AI recommend you?</title>
<style>:root{{--ink:#17201c;--dim:#5d6963;--line:#dfe5e1;--bg:#f6f8f6;--ok:#12734a;--no:#b23a24}}*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,"Noto Sans Devanagari",sans-serif}}main{{max-width:960px;margin:auto;padding:48px 20px 80px}}
h1{{font-size:clamp(28px,5vw,44px);line-height:1.1;margin:0 0 8px;text-wrap:balance}}h2{{margin:52px 0 14px;font-size:22px}}.dim{{color:var(--dim)}}.top{{display:flex;gap:36px;align-items:flex-end;flex-wrap:wrap;justify-content:space-between}}.big{{font-size:92px;line-height:.9;font-weight:700;color:{'var(--ok)' if total >= 6 else 'var(--no)' if total < 3 else '#9a6a00'};font-variant-numeric:tabular-nums}}.big small{{font-size:28px;color:var(--dim)}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px}}.card{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px}}.card h3{{margin:0;font-size:16px}}.card p{{margin:4px 0 0;font-size:14px;color:var(--dim)}}.card .s{{font-size:38px;font-weight:700;color:var(--ink)}}.s small{{font-size:16px;color:var(--dim)}}
.wrap{{overflow-x:auto;background:#fff;border:1px solid var(--line);border-radius:12px}}table{{border-collapse:collapse;width:100%;min-width:520px;font-size:15px}}th,td{{text-align:left;padding:11px 14px;border-top:1px solid var(--line);font-weight:400}}thead th{{border:0;font-weight:600}}.y{{color:var(--ok);font-weight:600}}.n{{color:var(--no)}}.u{{color:var(--dim)}}
.two{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:28px}}ul{{list-style:none;padding:0;margin:0}}.b li{{display:grid;grid-template-columns:1fr 90px 24px;gap:10px;align-items:center;padding:6px 0;font-size:15px}}.b i{{height:8px;border-radius:4px;background:#7fa894;justify-self:start}}.b b{{font-weight:600;text-align:right}}ol.st{{padding-left:22px;margin:0}}ol.st li{{margin:0 0 14px;padding-left:6px}}details{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:8px 0}}summary{{cursor:pointer}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.5 inherit;font-family:inherit;color:var(--dim)}}</style>
<main><div class="top"><div><h1>{e(d['name'])}</h1><p class="dim">Does AI recommend this {e(d['type'])} in {e(d['city'])}? Checked {e(datetime.date.today().strftime('%d %B %Y'))} with 8 customer questions.</p></div><div class="big">{total}<small>/10</small></div></div>
<h2>Score by AI</h2><div class="cards">{cards}</div><h2>Question by question</h2><div class="wrap"><table><thead><tr><th>Customer asks</th>{''.join('<th>' + e(TITLES.get(p['platform'], p['platform'].title())) + '</th>' for p in R)}</tr></thead><tbody>{rows}</tbody></table></div>{timeline(past)}
<div class="two"><div><h2>Named instead</h2><ul class="b">{bars(rivals, 8)}</ul></div><div><h2>Sites the AI read</h2><ul class="b">{bars(sources, 8)}</ul></div></div>
<h2>Do these three things first</h2><ol class="st">{''.join(f'<li><b>{e(a)}.</b> {e(b)}</li>' for a, b in steps)}</ol><h2>What each AI said</h2>{quotes}
<p class="dim">AI answers change from day to day and from person to person. Treat one check as a snapshot and repeat it monthly.</p></main></html>"""


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest='cmd', required=True)
    n = s.add_parser('new')
    n.add_argument('name')
    n.add_argument('--type', required=True)
    n.add_argument('--city', required=True)
    n.add_argument('--country', default='IN')
    n.add_argument('--site', default='')
    n.add_argument('--also', default='', help='other spellings, comma between')
    n.add_argument('--hinglish', action='store_true')
    n.add_argument('-o', '--out', default='audit-out')
    g = s.add_parser('again')
    g.add_argument('out')
    k = s.add_parser('ask')
    k.add_argument('out')
    k.add_argument('--only', help='chatgpt,gemini,perplexity,claude')
    r = s.add_parser('report')
    r.add_argument('out')
    r.add_argument('--rivals', help='keep only these names, comma between')
    z = a.parse_args()
    out = Path(z.out)
    if z.cmd == 'new':
        (out / 'answers').mkdir(parents=True, exist_ok=True)
        d = dict(
            name=z.name,
            type=z.type,
            city=z.city,
            country=z.country,
            site=z.site,
            also_known_as=[x.strip() for x in z.also.split(',') if x.strip()],
            questions=questions(z.name, z.type, z.city, z.hinglish),
        )
        (out / 'audit.json').write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
        if not (out / 'answers/chatgpt.md').exists():
            write_answers(out / 'answers/chatgpt.md', d['questions'], [''] * 8)
        for q in d['questions']:
            print(f"{q['id']}. {q['q']}")
        report.done(
            files=dict(questions=out / 'audit.json', answers=out / 'answers/chatgpt.md'),
            next=f'python studio.py audit ask "{out}", or paste answers into the files in {out / "answers"}',
        )
    elif z.cmd == 'again':
        d = json.loads((out / 'audit.json').read_text(encoding='utf-8'))
        names = [p.name for p in (out / 'answers').glob('*.md')]
        put_away(out)
        for name in names:
            if not (out / 'answers' / name).exists():
                write_answers(out / 'answers' / name, d['questions'], [''] * 8)
        report.done(files=dict(answers=out / 'answers'), next=f'paste the new answers, then: python studio.py audit report "{out}"')  # fmt: skip
    elif z.cmd == 'ask':
        ask(out, z.only.split(',') if z.only else None)
        report.done(files=dict(answers=out / 'answers'), next=f'python studio.py audit report "{out}"')
    else:
        score_answers(out, [x.strip() for x in z.rivals.split(',')] if z.rivals else None)
    return 0


if __name__ == '__main__':
    report.run(main)
