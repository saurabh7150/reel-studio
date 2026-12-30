"""Finds numbers in English, Hinglish and Hindi, and tells whether two texts say the same ones.

  find("10 lakh tak, 8.5% se shuru")  ->  [10 lakh = 1000000, 8.5%]
  find("दस लाख")                       ->  [दस लाख = 1000000]
  find("8 se 14 lakh")                ->  [8 (lakh) = 800000, 14 lakh = 1400000]

Speech recognition is often wrong about numbers ("10 lakh" once came back as "10,00,00,000"),
so the studio never puts a number on screen that the script does not contain.
"""

import re
from dataclasses import dataclass, field

_EN = (
    'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen '
    'seventeen eighteen nineteen'
).split()
_TENS = 'twenty thirty forty fifty sixty seventy eighty ninety'.split()
# Hinglish spellings, 0 to 100; several spellings are split by "/"
_HI = (
    'shunya/zero ek do teen char/chaar paanch/panch/paach che/chhe/chhah/cheh saat aath/aat nau das/dus '
    'gyarah/gyara barah/bara terah/tera chaudah/chauda pandrah/pandra solah/sola satrah/satra atharah/athara '
    'unnis/unnees bees/bis ikkis/ikees/ikkees bais/baees/baais teis/tees_3 chaubis/chaubees/chobis '
    'pachis/pachees/pachchis/pachchees chhabbis/chabbis/chhabbees/chabbees sattais/sattaees '
    'atthais/athais/atthaees untis/unatis tees/tis ikattis/iktis battis/battees taintis/tentis chauntis paintis/pentis '
    'chhattis/chattis/chhattees saintis adtis untalis chalis/chaalis/chalees/chaalees iktalis bayalis taintalis/tentalis chavalis/chawalis '
    'paintalis/pentalis chhiyalis/chiyalis saintalis adtalis unchas pachas/pachaas ikyavan/ikyawan bavan/bawan '
    'tirpan/tirepan chauvan/chauwan pachpan chhappan/chappan sattavan/sattawan atthavan/athawan unsath '
    'saath_60/saanth iksath basath tirsath/tiresath chausath painsath/pensath chhiyasath/chiyasath sadsath '
    'adsath unhattar sattar ikhattar bahattar tihattar chauhattar pachhattar/pachattar chhihattar/chihattar '
    'satattar/sathattar athhattar/athattar unasi/unnasi assi ikyasi bayasi tirasi chaurasi pachasi '
    'chhiyasi/chiyasi satasi athasi navasi nabbe/navve ikyanve/ikyanbe bayanve/baanve tiranve chauranve '
    'pachanve/pachaanve chhiyanve/chiyanve sattanve athanve/atthanve ninyanve/ninyanbe'
).split()
_DEVA = (
    'शून्य एक दो तीन चार पांच/पाँच छह/छः/छे सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह/पन्द्रह सोलह सत्रह अठारह उन्नीस '
    'बीस इक्कीस बाईस/बाइस तेईस/तेइस चौबीस पच्चीस छब्बीस सत्ताईस/सत्ताइस अट्ठाईस/अठाईस उनतीस/उन्तीस तीस इकतीस/इकत्तीस '
    'बत्तीस तैंतीस/तेंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस/उनतालिस चालीस/चालिस इकतालीस/इकतालिस बयालीस/बयालिस '
    'तैंतालीस/तैंतालिस चवालीस/चौवालीस पैंतालीस/पैंतालिस छियालीस/छियालिस सैंतालीस/सैंतालिस अड़तालीस/अड़तालिस उनचास/उनंचास '
    'पचास इक्यावन बावन तिरपन/तिरेपन चौवन पचपन छप्पन सत्तावन अट्ठावन/अठावन उनसठ साठ इकसठ बासठ तिरसठ/तिरेसठ चौंसठ/चौसठ '
    'पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर/उनसत्तर सत्तर इकहत्तर/इकत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर '
    'अठहत्तर उन्यासी/उनासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी/सतासी अट्ठासी/अठासी नवासी नब्बे '
    'इक्यानवे/इक्यानबे बानवे/बानबे तिरानवे/तिरानबे चौरानवे/चौरानबे पचानवे/पंचानवे छियानवे/छियानबे सत्तानवे/सत्तानबे '
    'अट्ठानवे/अठानवे निन्यानवे/निन्यानबे'
).split()

ONES = {}
for _i, _w in enumerate(_EN):
    ONES[_w] = _i
for _i, _w in enumerate(_TENS):
    ONES[_w] = 20 + 10 * _i
for _table in (_HI, _DEVA):
    for _i, _entry in enumerate(_table):
        for _w in _entry.split('/'):
            ONES.setdefault(re.sub(r'_\d+$', '', _w) if '_' not in _w else _w, _i)
ONES['tees'] = 30  # "teis" is 23
ONES['saanth'] = ONES['saath'] = 60  # also "with", so it needs a unit after it
ONES['atthasi'] = ONES['athasi']
# everyday words that only count as numbers next to a unit or another number
SHY = {
    'one',
    'ek',
    'do',
    'एक',
    'दो',
    'das',
    'dus',
    'saath',
    'सात',
    'sat',
    'tera',
    'bara',
    'sola',
    'che',
    'char',
    'nau',
    'aat',
}

COUNTED = set(
    'minute minutes min second seconds sec ghanta ghante hour hours din day days hafte hafta week weeks mahina mahine '
    'month months saal year years rupaya rupaye rupees rs kist kisht emi step steps tarike baje log people '
    'मिनट सेकंड घंटा घंटे दिन हफ्ते हफ़्ते महीना महीने साल रुपये रुपए रुपया बजे लोग'.split()
)

SCALE = {}
for _value, _names in {
    100: 'hundred sau सौ',
    1000: 'thousand hazaar hazar hajar हज़ार हजार k',
    # लाग and लाक: how speech recognition often writes lakh
    100000: 'lakh lakhs lac lacs laakh लाख लाग लाक l',
    1000000: 'million mn',
    10000000: 'crore crores karod करोड़ करोड cr',
    1000000000: 'billion bn',
}.items():
    for _w in _names.split():
        SCALE[_w] = _value
HALF = {
    'dedh': 1.5,
    'डेढ़': 1.5,
    'डेढ': 1.5,
    'dhai': 2.5,
    'dhaai': 2.5,
    'adhai': 2.5,
    'ढाई': 2.5,
}
PLUS = {
    'saadhe': 0.5,
    'sadhe': 0.5,
    'साढ़े': 0.5,
    'साढे': 0.5,
    'sava': 0.25,
    'sawa': 0.25,
    'सवा': 0.25,
    'paune': -0.25,
    'पौने': -0.25,
}
PERCENT = {
    '%',
    'percent',
    'per cent',
    'pratishat',
    'प्रतिशत',
    'फीसदी',
    'फ़ीसदी',
    'feesdi',
    'parsent',
    'परसेंट',
}
JOIN = {'se', 'to', 'tak', '-', '–', 'ya', 'or', 'से', 'या', 'and', 'aur', 'और'}
_ONE = re.compile(r'(?<!\w)(ek|one|एक)(?!\w)', re.I)
_DIGITS = str.maketrans('०१२३४५६७८९', '0123456789')
_TOKEN = re.compile(r'\d[\d,]*(?:\.\d+)?|%|[A-Za-z]+|[\u0900-\u097F]+|[-–.,;!?।|:/]')


@dataclass
class Number:
    text: str  # as written
    value: float  # full value: "10 lakh" is 1000000
    percent: bool = False
    start: int = 0  # place in the text
    end: int = 0
    words: list = field(default_factory=list)

    @property
    def key(self):
        return (round(self.value, 4), self.percent)

    def __str__(self):
        return self.text


def find(text):
    """Every number in the text, in order."""
    text = str(text).translate(_DIGITS)
    tokens = [(m.group(), m.start(), m.end()) for m in _TOKEN.finditer(text)]
    low = [t[0].lower() for t in tokens]
    out = []
    i = 0
    while i < len(tokens):
        got = _read(low, i)
        if not got:
            i += 1
            continue
        value, j, sure, scaled = got
        if j < len(low) and low[j] in COUNTED and value != 1:
            sure = True  # "das minute" is a fact, "das" alone may not be
        percent = j < len(low) and (low[j] in PERCENT or (low[j] == 'per' and low[j + 1 : j + 2] == ['cent']))
        if percent:
            j += 2 if low[j] == 'per' else 1
        if sure or percent:
            a, b = tokens[i][1], tokens[j - 1][2]
            out.append(Number(text[a:b], value, percent, a, b, [i, j, scaled]))
        i = j
    # "8 se 14 lakh": the first number shares the unit of the second
    for a, b in zip(out, out[1:]):
        gap = low[a.words[1] : b.words[0]]
        if len(gap) == 1 and gap[0] in JOIN - {'and', 'aur', 'और'} and a.value < b.value:
            if b.percent and not a.percent and not a.words[2]:
                a.percent = True
            elif b.words[2] and not a.words[2] and a.value < 1000:
                a.value *= b.words[2]
    return out


def _unit(low, j):
    return j < len(low) and (low[j] in PERCENT or low[j] in COUNTED or low[j : j + 2] == ['per', 'cent'])


def _read(low, i):
    """One number starting at token i: (value, next token, certain, scale used) or None."""
    total = 0.0
    part = None
    plus = 0.0
    sure = False
    scaled = 0
    j = i
    while j < len(low):
        w = low[j]
        if re.match(r'\d', w):
            if (
                part is not None
                or (total and low[j + 1 : j + 2] and low[j + 1] not in SCALE)
                or (total and j + 1 == len(low))
            ):
                break  # "10 lakh 5 saal" is two numbers, "1 lakh 20 hazaar" is one
            part = float(w.replace(',', ''))
            sure = True
        elif w in PLUS and part is None and not plus:
            plus = PLUS[w]
            sure = True
        elif w in HALF and part is None:
            part = HALF[w]
            sure = True
        elif w in ONES:
            n = ONES[w]
            if total and w in SHY and low[j + 1 : j + 2] and low[j + 1] in COUNTED:
                break  # "10 lakh do saal"
            if part is None:
                part = n
            elif part >= 20 and part % 10 == 0 and 0 < n < 10 and (low[j - 1] in _TENS or low[j - 1] == '-'):
                part += n  # twenty five
            elif part >= 100 and part % 100 == 0 and n < 100:
                part += n  # do sau pachas
            else:
                break
            if w not in SHY:
                sure = True
        elif w in SCALE and (part is not None or plus):
            if w in ('l', 'k', 'cr', 'mn', 'bn') and not re.match(r'\d', low[j - 1]):
                break
            scale = SCALE[w]
            base = (1 if part is None else part) + plus  # "sava lakh" is 1.25 lakh
            plus = 0.0
            if scale == 100:
                part = base * 100
            else:
                total += base * scale
                part = None
            sure = True
            scaled = scale
        elif w in SCALE and j == i and len(w) > 2 and _unit(low, j + 1):
            total, scaled, sure = float(SCALE[w]), SCALE[w], True  # "sau percent", "hazaar rupaye"
        elif w == '-' and low[j - 1] in _TENS and low[j + 1 : j + 2] and 0 < ONES.get(low[j + 1], 0) < 10:
            pass  # twenty-five
        elif w == 'and' and scaled and j > i and low[j + 1 : j + 2] and low[j + 1] in ONES:
            pass  # one hundred and five
        else:
            break
        j += 1
    if j == i or (part is None and not total):
        return None
    return total + (part or 0) + plus, j, sure, scaled


def compare(shown, script):
    """Numbers in `shown` that the script does not contain. Each comes with the closest script number."""
    allowed = {n.key: n for n in find(script)}
    plain = {n.value for n in find(script)}
    wrong = []
    for n in find(shown):
        if n.key in allowed:
            continue
        # "10" on one line and "lakh" on the next: accept the digits when the script says "10 lakh"
        if not n.percent and any(_front(m) == n.value for m in find(script)):
            continue
        if not n.percent and n.value in plain and not any(k[1] for k in allowed if k[0] == n.value):
            continue
        if n.key == (1, False) and _ONE.search(str(script)):
            continue  # "ek minute" is not read as a number, but "1 MINUTE" on screen says the same
        near = min(allowed.values(), key=lambda m: _distance(m, n), default=None)
        wrong.append((n, near))
    return wrong


def _front(n):
    """The digits a person sees first: 10 for "10 lakh"."""
    m = re.match(r'\D*([\d,]+(?:\.\d+)?)', n.text)
    return float(m.group(1).replace(',', '')) if m else None


def _distance(a, b):
    same = _front(a) is not None and _front(a) == _front(b)
    big, small = max(a.value, b.value, 1e-9), max(min(a.value, b.value), 1e-9)
    return (0 if same else 1) + (0 if a.percent == b.percent else 1) + min(9, big / small) / 10
