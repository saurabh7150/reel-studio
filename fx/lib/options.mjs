// What every effect option means, so a person or an AI can fill it in without guessing.
//   kind   text     words on screen; "|" starts a new line
//          list     several entries split by "|"; "::" splits an entry in two (label::value)
//          color    #rrggbb or any CSS colour        colors   several, split by "|"
//          number   with min and max                 choice   one of `choices`
//          data     a technical value, see `help`
//   shown  true when the value appears on screen, so it must be real and is checked against the script
import { F, ICON } from '../web/kit.js';
import { MOODS, POSES, WHO } from '../web/people.js';
import { PROPS } from '../web/props.js';

const text = (help = 'words on screen') => ({ kind: 'text', shown: true, help });
const list = (help = 'entries split by |') => ({ kind: 'list', shown: true, help });
const color = (help = 'colour') => ({ kind: 'color', help });
const number = (min, max, help) => ({ kind: 'number', min, max, help });
const choice = (choices, help) => ({ kind: 'choice', choices, help });
const data = (help) => ({ kind: 'data', help });
const LOOKS = ['clean', 'warm', 'cool', 'moody', 'mono', 'soft', 'film', 'vivid'];
const FONTS = Object.keys(F);
const PEOPLE = Object.keys(WHO).join(', '),
  MOVES = Object.keys(POSES).join(', '),
  FEEL = Object.keys(MOODS).join(', ');
const icons = () => choice(Object.keys(ICON), 'picture');

const COMMON = {
  text: text('words on screen; | starts a new line where the effect has lines'),
  title: text('heading'),
  sub: text('small line under the main words'),
  label: text('small label'),
  name: text('name or handle shown'),
  num: text('the number shown'),
  price: text('the price shown'),
  part: text('what a part is called'),
  place: text('a place'),
  items: list(),
  lead: text('words before the main word'),
  tag: text('small tag'),
  cta: text('button words'),
  reply: text('the answer shown'),
  clock: text('time shown, hh:mm:ss'),
  file: text('file name shown'),
  bar: text('words over the bar'),
  by: text('source line; use your own page, never a newspaper that did not write it'),
  me: text('your handle'),
  month: text('heading of the calendar'),
  keep: text('the one that stays'),
  no: text('the other button'),
  yes: text('the button that is pressed'),
  left: text('title::line for the left side'),
  right: text('title::line for the right side'),
  ticks: list('labels under the graph, split by |'),
  from: text('start value or place'),
  to: text('end value or place'),
  done: text('words when finished'),
  color: color('main colour'),
  color2: color('second colour'),
  color3: color('third colour'),
  colors: { kind: 'colors', help: 'colours split by |' },
  accent: color('accent colour'),
  hl: color('highlight colour'),
  bg: color('background colour'),
  ink: color('ink colour'),
  ink1: color('first ink'),
  ink2: color('second ink'),
  paper: color('paper colour'),
  border: color('border colour'),
  good: color('colour of the right answer'),
  top: color('colour at the top'),
  bottom: color('colour at the bottom'),
  icon: icons(),
  side: choice(['left', 'right'], 'side of the screen'),
  look: choice(LOOKS, 'colour look'),
  font: choice(FONTS, 'letter style'),
  fit: choice(['cover', 'contain'], 'fill the frame, or show the whole picture'),
  size: number(0.4, 2, 'size, 1 is normal'),
  y: number(0, 1, 'height on screen, 0 top to 1 bottom; empty places it below the face'),
  x: number(0, 1, 'across the screen, 0 left to 1 right'),
  words: number(1, 8, 'words shown at a time; empty uses the style'),
  zoom: number(0.5, 3, 'how close, 1 is the full frame'),
  push: number(0, 0.3, 'slow extra zoom while it is held'),
  angle: number(-45, 45, 'tilt in degrees'),
  amount: number(0, 2, 'strength'),
  grain: number(0, 1, 'film grain'),
  vignette: number(0, 1, 'darker corners'),
  speed: number(0.1, 5, 'speed, 1 is normal'),
  width: number(2, 60, 'line width in pixels'),
  steps: number(1, 5, 'how many punches'),
  count: number(1, 60, 'how many'),
  pick: number(1, 12, 'which entry is chosen, counted from 1'),
  r: number(60, 500, 'radius in pixels'),
  chars: data('letters from dark to light'),
  before: data('CSS filter for the first look'),
  spot: data('box to zoom on: left,top,width,height, each 0 to 1'),
  spots: data('boxes to mark, split by |: left,top,width,height, each 0 to 1'),
  at: number(0, 60, 'second when it happens'),
  cast: {
    kind: 'data',
    help: `up to 4 people split by |, each who::pose::mood. who: ${PEOPLE}. pose: ${MOVES}. mood: ${FEEL}. Add ::voice to the one whose mouth moves with the voice`,
  },
  item: choice(['confetti', ...PROPS], 'what falls'),
  stop: choice(['yes', 'no'], 'stop in the middle, or drive through'),
};

const WATCH = {
  kind: 'data',
  help: `one paper person who watches, or empty: who::pose::mood::mood or pose afterwards. who: ${PEOPLE}. pose: ${MOVES}. mood: ${FEEL}`,
};

/** Where an option means something else in one effect. */
const SPECIAL = {
  'brand-tag.name': text('your name, used when there is no logo picture in "images"'),
  'brand-card.name': text('your name, used when there is no logo picture in "images"'),
  'brand-card.title': text('one line over the button, or ""'),
  'brand-card.cta': text('your web address, short'),
  'brand-card.note': { kind: 'text', shown: false, help: 'small print such as a disclosure, or ""' },
  'brand-card.button': color('colour of the button'),
  'open-headline.font': choice(FONTS, 'letter style'),
  'open-headline.text': text('the whole hook, up to 9 words; *stars* mark the key words'),
  'open-headline.cast': {
    kind: 'data',
    help: `up to 3 paper people under the words, or empty, split by |, each who::pose::mood. who: ${PEOPLE}. pose: ${MOVES}. mood: ${FEEL}`,
  },
  'open-headline.item': choice(['', ...PROPS], 'one big paper thing under the words, or empty; not together with cast'),
  'open-number.text': text('the number with its unit, up to 8 letters'),
  'open-number.label': text('words under the number, or ""'),
  'open-number.lead': text('words over the number, or ""'),
  'open-strike.text': text('what everybody believes, up to 7 words'),
  'open-strike.label': text('the answer that slams over it, 1 to 3 words'),
  'open-versus.left': text('claim::small line, for the upper half; 1 to 4 words'),
  'open-versus.right': text('claim::small line, for the lower half; 1 to 4 words'),
  'open-versus.pick': number(1, 2, 'which side wins: 1 upper, 2 lower'),
  'open-chat.items': list('2 to 18 messages split by |, each me::words, them::words or note::words (a time or "Missed call" in the middle)'),
  'open-talk.items': list(`2 to 6 lines split by |, each who::words::pose::mood, and if you like ::mood or ::pose of the one who listens. Two people at most. who: ${PEOPLE}, or your own characters. pose: ${MOVES}. mood: ${FEEL}`),
  'open-talk.cast': data('who stands left and who right, such as man|friend; empty: in the order they speak'),
  'open-talk.times': data('seconds when each line starts, split by |; empty shares the scene out by length'),
  'open-talk.color': color('colour of the bubble'),
  'open-talk.hl': color('colour of the *starred* words'),
  'open-call.name': text('who calls, such as Unknown number; never the name of a real person or company'),
  'open-call.time': text('time on the phone'),
  'open-call.note': text('small line under the time'),
  'open-call.pick': choice(['', 'yes', 'no'], 'the button that gets pressed; empty: it just rings'),
  'open-call.at': data('second when the button is pressed; empty: after 60% of the scene'),
  'open-call.label': text('what stands there after the button was pressed, or ""'),
  'open-chat.times': data('seconds when each message lands, split by |; empty lets them follow each other quickly'),
  'open-strike.at': number(0.2, 20, 'second when it is crossed out'),
  'open-tear.text': text('the hook over the note, up to 6 words; *stars* mark the key words'),
  'open-tear.from': text('the whole amount in figures, such as ₹2,00,000 or 8 lakh'),
  'open-tear.to': text('what is left, in figures; the torn piece has exactly the missing share'),
  'open-tear.part': text('what the piece is for, 1 to 5 words, or ""'),
  'open-tear.at': data('second when it tears; empty: when "to" is said, or after 1.2 seconds'),
  'open-tear.note': color('colour of the note'),
  'open-tear.cast': WATCH,
  'open-grow.text': text('the hook over the piles, up to 7 words; *stars* mark the key words'),
  'open-grow.items': list('2 to 4 piles split by |, each label::amount in figures. With two, what the second has more is coloured and what it has less is a dashed gap'),
  'open-grow.thing': choice(['note', 'coin', 'bar'], 'what the piles are made of'),
  'open-grow.times': data('seconds when each pile grows, split by |; empty: when its amount is said'),
  'open-grow.note': color('colour of the notes or bars'),
  'open-grow.color2': color('colour of what is more or missing'),
  'open-grow.cast': WATCH,
  'open-months.text': text('the hook over the months, up to 6 words; *stars* mark the key words'),
  'open-months.from': text('first length, such as 60 months or 5 years'),
  'open-months.to': text('second length; longer adds pages, shorter lets them fall off'),
  'open-months.at': data('second when the number changes; empty: when "to" is said, or after 1.2 seconds'),
  'open-months.color2': color('colour of the extra months'),
  'open-place.items': list(`2 to 12 spots split by |, each words::person::person or thing. A person is who/pose/mood, such as man/shrug/shock; one or two for each spot. The words: up to 9, *stars* mark the key words. who: ${PEOPLE}, or your own characters. pose: ${MOVES}. mood: ${FEEL}. thing: ${PROPS.join(', ')}`),
  'open-place.place': choice(['street', 'night', 'road', 'home'], 'where it happens'),
  'open-place.times': data('seconds when the camera leaves for each spot, split by |; empty shares the time out. In scenes.json the scenes set it'),
  'open-chat.name': text('name at the top of the chat; use a first name nobody can mistake for a real person'),
  'paper-things.items': list(`things split by |, each thing or thing::label. Things: ${PROPS.join(', ')}`),
  'paper-things.colors': {
    kind: 'colors',
    help: 'a colour for each thing, split by |; empty keeps their own',
  },
  'paper-chart.items': list('bars split by |, each label::number'),
  'bg-blueprint.drawing': choice(['house', 'none'], 'what draws itself on the paper'),
  'paper-drive.item': choice(['car', 'bike'], 'what drives'),
  'paper-title.border': color('sticker edge of the first line'),
  'select-drag.to': number(0.5, 2, 'size after dragging'),
  'growth-graph.from': { ...number(0, 1e9, 'first value of the graph'), shown: true },
  'growth-graph.to': { ...number(0, 1e9, 'last value of the graph'), shown: true },
  'globe-flight.from': text('place::latitude,longitude'),
  'globe-flight.to': text('place::latitude,longitude'),
  'mission-dots.done': { ...number(0, 1000, 'dots filled'), shown: true },
  'mission-dots.total': { ...number(1, 1000, 'dots in all'), shown: true },
  'pauses-removed.done': text('word shown when finished'),
  'calendar-week.pick': text('the entry that is circled; must be one of items'),
  'paper-window.shape': choice(['circle', 'heart'], 'shape of the hole'),
  'alarm-clock.y': number(-5, 5, 'height in the 3D scene; empty is automatic'),
  'pixel-me.size': number(6, 60, 'size of one block in pixels'),
  'look-picker.items': list('look names split by |'),
  'system-panels.at': data('seconds when each panel opens, split by |; empty spreads them evenly'),
};

export function describeOption(effect, key, value) {
  const known = SPECIAL[`${effect}.${key}`] || COMMON[key];
  if (!known) throw Error(`Say what the option "${key}" of ${effect} means in fx/lib/options.mjs`);
  return { ...known, default: String(value ?? '') };
}
