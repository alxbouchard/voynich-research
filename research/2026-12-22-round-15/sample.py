"""R15 sampling only. No relation classifier or manuscript under investigation."""
import hashlib
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import log
from pathlib import Path
from inputs import HERE, read, manifest, save, table

HIDE = re.compile(r'^(?:item|auch|oder|od[er]?|od[ae]r|aber|and[er]{1,2}\w*|einand\w*|'
                  r'and[ae]r\w*|ander\w*|sonst\w*|vorher\w*|vorig\w*|obgem\w*|'
                  r'obgesch\w*|obgen\w*|ebenso\w*|dito|dergleichen|desgleichen|'
                  r'wievor\w*|alsvor\w*|vorbem\w*|[ds]el[bp]\w*|d[ai]s[es]elb\w*|'
                  r'also|agayn|another|nother|other|oþer|anoþer|same|syme|likewise|'
                  r'foresai\w*|aboue|afores\w*|aforesayd|abov\w*|afore\w*|'
                  r'formerly|former|afors\w*|afores\w*|ditto|aliter|idem|eodem|'
                  r'etc|folio|recto|verso|rubric|page)$')
# A conjunction such as "and" is not a title or an explicit answer.
ACTION = re.compile(r'^(?:tak\w*|lay\w*|ley\w*|mak\w*|do|doo|cast\w*|tempe\w*|'
                    r'st[ae]mp\w*|staump\w*|mix\w*|mell\w*|medl\w*|medel\w*|'
                    r'put\w*|set\w*|boyl\w*|boil\w*|se[þt]\w*|s[ei]eth\w*|'
                    r'anoy\w*|anoin\w*|noy[nt]\w*|ap[lp]\w*|gr[iy]nd\w*|'
                    r'ge[dt]\w*|add\w*|gi[uv]\w*|gi[f]\w*|yeue\w*|ȝe\w*|'
                    r'was[sh]\w*|dr[iy]n\w*|eate?|fry\w*|stre[yi]\w*|stra[yi]\w*|'
                    r'ke[ep]\w*|be[ae]t\w*|rub\w*|dry\w*|wry\w*|wrin\w*|'
                    r'bre[ak]\w*|brui\w*|pou[wr]\w*|sque\w*|cut\w*|bind\w*|bynd\w*|'
                    r'let\w*|bake\w*|fill\w*|s[ce]ald\w*|strain\w*|stee\w*|'
                    r'blen\w*|sprink\w*|st[iy]r\w*|drink\w*|distil\w*|w[ao]r\w*)$')
DEV = {'wo8', 'b2'}


def group(key):
    return 'C' if key.startswith('MS-') else 'F' if key.startswith('F') else 'G'


def words(text):
    return re.findall(r'[^\W\d_]+', unicodedata.normalize('NFC', text).casefold())


def filtered(raw):
    return [w for w in words(raw) if not HIDE.fullmatch(w)]


def title(raw):
    return ' '.join(words(raw))


def text(e):
    return ' '.join(''.join(e.itertext()).split()) if e is not None else ''


def short(e):
    return e.tag.split('}')[-1]


def content(e):
    parts = [e.text or '']
    for sub in e:
        if short(sub) not in ('ref', 'title', 'note', 'opener', 'closer',
                              'del', 'gap', 'unclear', 'ab', 'fw'):
            parts.append(content(sub))
        parts.append(sub.tail or '')
    return ''.join(parts)


def digest(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


@dataclass
class Entry:
    src: str
    loc: str
    seq: int
    key: str
    caption: str
    raw: str
    tokens: list
    steps: list
    # raw zero-based character offsets indexed by stepped group positions
    offsets: dict


@dataclass
class Pair:
    a: Entry
    b: Entry
    role: str
    cut: int
    ident: str

    @property
    def texts(self):
        return self.a.tokens + self.b.tokens

    @property
    def true(self):
        return len(self.a.tokens)

    @property
    def src(self):
        return self.a.src

    @property
    def ids(self):
        return {self.a.loc, self.b.loc}


def candidate(a, b, role):
    c, d = len(a.tokens), len(b.tokens)
    if c < 12 or d < 6:
        return None, 'short'
    possible = [t for t in a.steps if 12 <= t <= c-6]
    possible.extend(c+t for t in b.steps if 6 <= t <= d-6)
    if not possible:
        return None, 'no_step'
    loc = a.src+'_'+a.loc+'_'+b.loc
    cut = min(possible, key=lambda t: (abs(t-c), digest(f'{loc}|{t}')))
    return Pair(a, b, role, cut, loc), 'viable'


def adjacent(a, b):
    if not a.key or not b.key:
        return None
    if a.key == b.key:
        return 'A'
    common = set(a.key.split()).intersection(b.key.split())
    if not any(len(i) >= 4 for i in common):
        return 'N'
    return None


def graz(src, doc):
    body = doc.find('.//{*}body')
    entries, events = [], []
    counts = Counter()
    counts['all_recipe_tags'] = len(body.findall('.//{*}ab[@type="recipe"]'))
    counts['all_instruction_tags'] = len(body.findall('.//{*}instruction'))
    counts['variant_tags'] = len(body.findall('.//{*}alternative[@reason="instruction"]'))
    def visit(parent):
        previous = None
        for el in parent:
            if short(el) == 'ab' and el.get('type') == 'recipe':
                t = el.find('{*}title')
                key = title(t.get('key', '')) if t is not None else ''
                label = text(t)
                raw, tokens, steps, offsets = '', [], [], {}
                for step in el.findall('{*}instruction'):
                    s = ' '.join(content(step).split())
                    part = filtered(s)
                    if part:
                        if raw:
                            raw += ' '
                        steps.append(len(tokens))
                        offsets[len(tokens)] = len(raw)
                        raw += s
                        tokens.extend(part)
                code = el.get('{http://www.w3.org/XML/1998/namespace}id')
                if not code:
                    code = src+'-'+str(len(entries)+1)
                this = Entry(src, code, len(entries), key, label, raw, tokens, steps, offsets)
                entries.append(this)
                counts['keyed'] += int(bool(key))
                counts['has_steps'] += int(bool(tokens))
                if previous is not None:
                    role = adjacent(previous, this)
                    events.append((previous, this, role))
                previous = this
            elif short(el) in ('div', 'body'):
                previous = None
                visit(el)
            elif short(el) not in ('pb', 'cb', 'lb', 'milestone', 'note'):
                previous = None
    visit(body)
    assert len({e.loc for e in entries}) == len(entries)
    return entries, events, counts


def matchcost(x, y, m):
    # Absolute log size ratios and absolute normalized separation in source order.
    return (abs(log(len(x.a.tokens)/len(y.a.tokens)))
            + abs(log(len(x.b.tokens)/len(y.b.tokens)))
            + abs(x.a.seq-y.a.seq)/max(1, m-1))


def select(entries, events):
    candidates, ledger = [], []
    for a, b, role in events:
        pair, result = candidate(a, b, role) if role else (None, 'uncertain_key')
        if pair:
            candidates.append(pair)
        ledger.append(dict(source=a.src, left=a.loc, right=b.loc, proposal=role or 'U',
                           length_l=len(a.tokens), length_r=len(b.tokens), screening=result))
    free = [p for p in candidates if p.role == 'N']
    selected, used = [], set()
    # Reserve eligible A pairs first, then take nearest disjoint N; do not
    # reuse an unpaired A as N. Later medical sources also reserve background.
    chosen = []
    for x in candidates:
        if x.role == 'A' and not (x.ids & used):
            if group(x.src) != 'G' and (len([e for e in entries if len(e.tokens) >= 12])
                                        - 4*(len(chosen)+1) < 5):
                break
            chosen.append(x)
            used.update(x.ids)
    for x in chosen:
        pool = [p for p in free if not (p.ids & used)]
        if not pool:
            break
        y = min(pool, key=lambda p: (matchcost(x, p, len(entries)), p.ident))
        selected.extend([x, y])
        used.update(y.ids)
    selected_keys = {(p.a.loc, p.b.loc) for p in selected}
    for row in ledger:
        if (row['left'], row['right']) in selected_keys:
            row['screening'] = 'selected'
    return selected, ledger


def shingles(tokens):
    return {tuple(tokens[j:j+12]) for j in range(len(tokens)-11)}


def background(entries, selected):
    excluded = {k for p in selected for k in p.ids}
    common = set()
    for p in selected:
        common.update(shingles(p.texts))
    return [e for e in entries if len(e.tokens) >= 12 and e.loc not in excluded
            and not (shingles(e.tokens) & common)]


def identity(p, kind):
    return digest('Aster-v1|'+p.ident+'|'+kind)[:10]


def card(p, kind):
    # Original text-only context. No way to access English title keys, source IDs,
    # model outputs or proposal labels from the cards.
    if kind == 'real':
        left, right = p.a.raw, p.b.raw
        if group(p.src) == 'G':
            if p.a.caption:
                left = p.a.caption+' '+left
            if p.b.caption:
                right = p.b.caption+' '+right
        else:
            left = p.a.caption+' '+left
            right = p.b.caption+' '+right
    else:
        e, j = ((p.a, p.cut) if p.cut < p.true else (p.b, p.cut-p.true))
        i = e.offsets[j]
        left, right = e.caption+' '+e.raw[:i], e.raw[i:]
    # No plaintext in public evidence tables. Limit reading load without
    # removing the initial statement of subject.
    if len(left.split()) > 85:
        left = ' '.join(left.split()[:30])+' […] '+' '.join(left.split()[-48:])
    if len(right.split()) > 85:
        right = ' '.join(right.split()[:65])+' […] '+' '.join(right.split()[-12:])
    return ' '.join(left.split())+' ◊ '+' '.join(right.split())


def make_blind(pairs, directory):
    directory.mkdir(parents=True, exist_ok=True)
    cards = {identity(p, k): card(p, k) for p in pairs if p.src not in DEV
             for k in ('real', 'step')}
    for reader in ('R1','R2'):
        order = sorted(cards, key=lambda k: digest(reader+' '+k))
        (directory/(reader+'.tsv')).write_text(''.join(k+'\t'+cards[k]+'\n'
                                                      for k in order), encoding='utf-8')
    return len(cards)
