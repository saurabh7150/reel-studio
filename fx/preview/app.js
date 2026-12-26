// The preview page: draws the reel live with the same engine that makes the film, and edits plan.json.
const $ = (id) => document.getElementById(id);
const api = async (path, body) => {
  const r = await fetch('/api/' + path, body ? { method: 'POST', headers: { 'x-studio': '1' }, body: JSON.stringify(body) } : {}); // prettier-ignore
  const answer = await r.json();
  if (!r.ok) throw Error(answer.error || 'That did not work');
  return answer;
};
const node = (tag, props = {}, ...kids) => {
  const n = Object.assign(document.createElement(tag), props);
  n.append(...kids.filter((k) => k !== null));
  return n;
};
const near = (n) => Math.round(n * 1000) / 1000;

let film; // what the server knows: {name, plan, words, total, effects: {id: facts}, page, problems}
let past = []; // earlier versions, for Undo
let saved = '';
let tab = 'effects';
let playing = false;
let busy = null; // the drawing under way
let wanted = null; // the time to draw next
let sound = null;
const player = new Audio();
const open = new Set(); // entries unfolded in the list

const now = () => +$('scrub').value;
const FX = () => $('stage').contentWindow.FX;
const copy = (x) => JSON.parse(JSON.stringify(x));
const state = () => JSON.stringify([film.plan.effects, film.words]);

// ---------- the picture ----------
/** Load the stage again with the effects as they are now. */
async function build() {
  $('wait').hidden = false;
  const frame = $('stage');
  await new Promise((ok) => {
    frame.onload = ok;
    frame.src = '/stage.html?' + performance.now();
  });
  while (!frame.contentWindow.ready) await new Promise((ok) => setTimeout(ok, 20));
  const effects = film.plan.effects.map((e) => ({
    ...copy(e),
    words: (e.words || film.words)
      .filter((w) => e.words || ((w.s + w.e) / 2 >= e.start && (w.s + w.e) / 2 < e.end))
      .map((w) => (e.words ? w : { ...w, s: near(w.s - e.start), e: near(w.e - e.start) })),
  }));
  try {
    await FX().init({ ...film.page, effects, keep: true });
    $('wait').hidden = true;
  } catch (e) {
    $('wait').textContent = 'This cannot be drawn: ' + e.message.split('\n')[0];
    return;
  }
  busy = null;
  await draw(now());
}
/** Draw one moment; while a picture is being made, only the newest request waits. */
async function draw(t) {
  wanted = t;
  if (busy) return busy;
  busy = (async () => {
    while (wanted !== null) {
      const at = wanted;
      wanted = null;
      await FX()?.draw(Math.min(at, film.total - 0.001));
    }
  })();
  try {
    await busy;
  } finally {
    busy = null;
  }
}
function fit() {
  const box = $('view').getBoundingClientRect();
  const k = Math.min((box.width - 24) / 1080, (box.height - 24) / 1920);
  $('screen').style.width = 1080 * k + 'px';
  $('screen').style.height = 1920 * k + 'px';
  $('stage').style.transform = `scale(${k})`;
}

// ---------- the player ----------
function show(t) {
  $('scrub').value = t;
  $('time').textContent = `${t.toFixed(1)} / ${film.total.toFixed(1)} s`;
  for (const d of document.querySelectorAll('[data-from]'))
    d.classList.toggle('now', t >= +d.dataset.from && t < +d.dataset.to);
}
async function play() {
  playing = !playing;
  $('play').textContent = playing ? 'Stop' : 'Play';
  if (!playing) return player.pause();
  if (now() >= film.total - 0.1) show(0);
  let t0 = now();
  if (sound) {
    player.currentTime = t0;
    await player.play().catch(() => (sound = null));
  }
  const began = performance.now();
  while (playing) {
    const t = sound ? player.currentTime : t0 + (performance.now() - began) / 1000;
    if (t >= film.total - 0.03 || (sound && player.ended)) break;
    show(t);
    await draw(t);
    await new Promise(requestAnimationFrame);
  }
  player.pause();
  playing = false;
  $('play').textContent = 'Play';
}
function seek(t) {
  if (playing) play();
  show(Math.max(0, Math.min(film.total, t)));
  draw(now());
}

// ---------- changes ----------
let timer;
function change(edit, redraw = true) {
  past.push(copy([film.plan.effects, film.words]));
  if (past.length > 60) past.shift();
  edit();
  mark();
  clearTimeout(timer);
  if (redraw) timer = setTimeout(build, 350);
}
function mark() {
  const dirty = state() !== saved;
  $('save').disabled = !dirty;
  $('undo').disabled = !past.length;
  $('state').textContent = dirty ? 'Changed, not saved' : 'Saved';
}
function undo() {
  [film.plan.effects, film.words] = past.pop();
  mark();
  list();
  build();
}
async function save() {
  $('state').textContent = 'Saving and checking';
  const answer = await api('save', { effects: film.plan.effects, words: film.words });
  film.problems = answer.problems;
  saved = state();
  mark();
  problems();
  await fetchSound();
  if (tab === 'check') list();
}
async function fetchSound() {
  const r = await fetch('/api/sound');
  sound = r.ok ? URL.createObjectURL(await r.blob()) : null;
  if (sound) player.src = sound;
}

// ---------- the lists ----------
const label = (key) => (key[0].toUpperCase() + key.slice(1)).replace(/([a-z])(\d)/, '$1 $2');
function field(e, key, fact) {
  const value = String(e.opts?.[key] ?? fact.default);
  const set = (v) => change(() => ((e.opts ??= {})[key] = v));
  const id = `f${film.plan.effects.indexOf(e)}-${key}`;
  let input;
  if (fact.kind === 'choice')
    input = node('select', { id, onchange: () => set(input.value) }, ...fact.choices.map((c) => node('option', { value: c, selected: c === value }, c || 'automatic'))); // prettier-ignore
  else if (fact.kind === 'color' && /^#[0-9a-f]{6}$/i.test(value)) {
    const text = node('input', { id, value, onchange: () => ((pick.value = text.value), set(text.value)) });
    const pick = node('input', { type: 'color', value, onchange: () => ((text.value = pick.value), set(pick.value)) }); // prettier-ignore
    pick.setAttribute('aria-label', label(key) + ' picker');
    input = node('div', { className: 'color' }, pick, text);
  } else input = node('input', { id, value, onchange: () => set(input.value) });
  const help = [fact.help, fact.kind === 'number' ? `${fact.min} to ${fact.max}` : ''].filter(Boolean);
  return [
    node('label', { htmlFor: id }, label(key)),
    input,
    help.length ? node('p', { className: 'help' }, help.join(', ')) : null,
  ];
}
function entry(e) {
  const facts = film.effects[e.fx];
  const said = Object.entries(facts.options).find(([, o]) => o.shown);
  const title = said ? String(e.opts?.[said[0]] ?? said[1].default).replace(/\|/g, ' / ') : facts.does;
  const time = (key) => {
    const i = node('input', {
      type: 'number',
      step: 0.1,
      min: 0,
      max: near(film.total),
      value: near(e[key]),
    });
    i.setAttribute('aria-label', key);
    i.onchange = () => change(() => ((e[key] = +i.value), delete e.on));
    return i;
  };
  const d = node(
    'details',
    { open: open.has(e) },
    node('summary', {}, node('span', {}, node('b', {}, e.fx), '  ' + title), node('small', {}, `${e.start.toFixed(1)} to ${e.end.toFixed(1)}`)), // prettier-ignore
  );
  d.dataset.from = e.start;
  d.dataset.to = e.end;
  const fill = () => {
    if (d.children.length > 1) return;
    const shown = Object.entries(facts.options).sort((a, b) => !!b[1].shown - !!a[1].shown);
    d.append(
      node(
        'div',
        { className: 'fields' },
        ...shown.flatMap(([k, o]) => field(e, k, o)),
        node('label', {}, 'From, to'),
        node('div', { className: 'pair' }, time('start'), time('end')),
        node(
          'div',
          { className: 'row' },
          node('button', { onclick: () => change(() => ((e.start = near(now())), delete e.on)) || list() }, 'Start here'),
          node('button', { onclick: () => change(() => (e.end = near(now()))) || list() }, 'End here'),
          node('button', { onclick: () => change(() => film.plan.effects.splice(film.plan.effects.indexOf(e), 1)) || list() }, 'Remove'),
        ),
      ),
    ); // prettier-ignore
  };
  if (d.open) fill();
  d.ontoggle = () => {
    if (!d.open) return open.delete(e);
    open.add(e);
    fill();
    const settled = e.start + Math.min(1.2, (e.end - e.start) * 0.62); // by then it has come in
    if (now() < settled || now() >= e.end) seek(settled);
  };
  return d;
}
const VIEWS = {
  effects() {
    const all = [...film.plan.effects].sort((a, b) => a.start - b.start || a.end - b.end);
    const scenes = film.plan.scenes || [];
    if (!scenes.length) return all.map(entry);
    const long = all.filter(
      (e) => film.effects[e.fx].kind === 'caption' || e.end - e.start > film.total * 0.6,
    );
    const out = scenes.flatMap((s, i) => [
      node('h2', {}, `Scene ${i + 1}: ${s.say}`),
      ...all.filter((e) => !long.includes(e) && e.start >= s.start - 0.4 && (e.start < s.end - 0.4 || i === scenes.length - 1) && !(i && e.start < s.start - 0.4)).map(entry),
    ]); // prettier-ignore
    return [...out, node('h2', {}, 'Captions and whole film'), ...long.map(entry)];
  },
  words() {
    const p = node('p', { className: 'words' });
    for (const w of film.words) {
      const i = node('input', { value: w.w, size: Math.max(2, w.w.length) });
      i.setAttribute('aria-label', `word at ${w.s.toFixed(1)} seconds`);
      i.dataset.from = w.s;
      i.dataset.to = w.e;
      i.onfocus = () => seek(w.s + 0.12);
      i.onchange = () => change(() => (w.w = i.value.trim() || w.w));
      p.append(i, ' ');
    }
    return [node('p', {}, 'These words are the captions. Correct a spelling here; put *stars* around a word to colour it.'), p]; // prettier-ignore
  },
  check() {
    const rows = film.problems.map((q) =>
      node(
        'div',
        { className: 'problem ' + q.level },
        node('b', {}, q.level === 'error' ? 'Must be fixed' : 'Look at this'),
        ` ${q.where}`,
        node('p', {}, `${q.problem}. ${q.fix || ''}`),
      ),
    );
    return rows.length
      ? rows
      : [node('p', {}, 'No problems found. The check runs again each time you save.')];
  },
};
function list() {
  $('list').replaceChildren(...VIEWS[tab]());
  for (const t of ['effects', 'words', 'check']) $('tab-' + t).setAttribute('aria-selected', t === tab);
  show(now());
}
function problems() {
  $('count').textContent = film.problems.length || '';
}
function marks() {
  const at = (t, cls) => {
    const i = node('i', { className: cls });
    i.style.left = (100 * t) / film.total + '%';
    return i;
  };
  const scenes = film.plan.scenes || film.plan.effects.filter((e) => film.effects[e.fx].kind === 'graphic');
  $('marks').replaceChildren(
    ...(film.plan.beats || []).filter((t) => t < film.total).map((t) => at(t, 'beat')),
    ...scenes.map((s) => at(s.start, 'scene')),
  );
}

// ---------- drawing the real film ----------
async function drawFilm() {
  if (!$('save').disabled) await save();
  if (film.problems.some((q) => q.level === 'error')) {
    tab = 'check';
    return list();
  }
  $('draw').disabled = true;
  await api('render', {});
  for (;;) {
    await new Promise((ok) => setTimeout(ok, 1500));
    const r = await api('render');
    $('state').textContent = r.running ? `Drawing the film, ${r.seconds} s so far` : r.message;
    if (r.running) continue;
    $('draw').disabled = false;
    if (r.ok) $('list').replaceChildren(node('p', {}, 'The film is ready: '), node('a', { href: '/api/film', target: '_blank' }, r.file)); // prettier-ignore
    return;
  }
}

// ---------- start ----------
$('play').onclick = play;
$('scrub').oninput = () => seek(now());
$('undo').onclick = undo;
$('save').onclick = () => save().catch((e) => ($('state').textContent = e.message));
$('draw').onclick = () =>
  drawFilm().catch((e) => (($('state').textContent = e.message), ($('draw').disabled = false)));
for (const t of ['effects', 'words', 'check'])
  $('tab-' + t).onclick = () => {
    tab = t;
    list();
  };
addEventListener('resize', fit);
addEventListener('beforeunload', (e) => !$('save').disabled && e.preventDefault());
addEventListener('keydown', (e) => {
  if (/INPUT|TEXTAREA|SELECT|BUTTON|SUMMARY/.test(e.target.tagName) && e.target.id !== 'scrub') return;
  if (e.key === ' ') {
    e.preventDefault();
    play();
  } else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    e.preventDefault();
    seek(now() + (e.key === 'ArrowLeft' ? -1 : 1) * (e.shiftKey ? 1 : 1 / 30));
  }
});
(async () => {
  film = await api('plan');
  $('name').textContent = film.name;
  document.title = film.name + ' preview';
  $('scrub').max = near(film.total);
  saved = state();
  problems();
  marks();
  list();
  fit();
  await fetchSound();
  await build();
  document.body.dataset.ready = '1';
})();
