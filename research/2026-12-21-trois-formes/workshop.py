"""B-only simulation, from the public methods identified in ORIGINS.md.

No file loading, downloaded modules, code transformation or network.
The draw order is part of the statistical specification. Seeds are reused
on purpose to check against the published output, never for validation.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate
from random import Random
import re

UNITS = re.compile("cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|[a-z]")
CUTS = "aiin ain ar or al ol am dy s y".split()
TAILS = list(zip(["y","in","r","l",""],["am","m","m","m","g"]))
# REGLAGES6_A for both groups in experiment 502. Only B is needed here.
KEEP = 786
ABOVE, LEFT, PAGE = .008, .273, .227
NEXT, NEW, VERBATIM, TWICE = .272, .073, .216, .169
EDGE, OPEN, LEAD, LAST, SPLIT = .28, .78, .759, .168, .094


@dataclass
class Table:
    keys: tuple
    cumulative: list

    @classmethod
    def make(cls, items):
        return cls(tuple(items),list(accumulate(items.values())))

    def pick(self, rng):
        return rng.choices(self.keys,cum_weights=self.cumulative)[0]


class Fit:
    """Learn on B pages outside one of the five shared sheet folds."""

    def __init__(self, training, api):
        self.api = api
        stats = Counter()
        roles = [Counter() for _ in range(3)]  # interior, line, paragraph
        adjacent = defaultdict(Counter)
        for page in training:
            for row in page:
                words = row.words
                for i,word in enumerate(words):
                    if word=="?":
                        continue
                    stats[word] += 1
                    if i<len(words)-1:
                        role = 0 if i else 1+int(row.opening)
                        roles[role][UNITS.match(word)[0]] += 1
                for _,e,p,_ in api.joins(words):
                    adjacent[None][p] += 1
                    adjacent[e][p] += 1
        self.initial = []
        for role in roles[1:]:
            main = roles[0]
            total, normal = sum(role.values()), sum(main.values())
            extra = {s:role[s]/total-main[s]/normal for s in role}
            self.initial.append(Table.make({s:v for s,v in extra.items() if v>.01}))
        pool = dict(stats.most_common(KEEP))
        self.reserve = Table.make(pool)
        heads = defaultdict(dict)
        graph = defaultdict(Counter)
        for word,n in pool.items():
            units = UNITS.findall(word)
            heads[units[0]][word] = n
            context = ("^","^")
            for piece in units+["$"]:
                graph[context][piece] += 1
                context = (context[1],piece)
        self.by_initial = {u:Table.make(v) for u,v in heads.items()}
        self.graph = {u:Table.make(v) for u,v in graph.items()}
        self.thresholds = {}
        a = adjacent[None]
        overall = [(a[v]+1)/(sum(a.values())+3) for v in api.PREFIX]
        for last in "abcdefghijklmnopqrstuvwxyz":
            b = adjacent[last]
            probs = [(b[v]+15*p)/(sum(b.values())+15) for v,p in zip(api.PREFIX,overall)]
            self.thresholds[last] = (probs[0],probs[0]+probs[1])

    def extend(self, prefix, rng):
        history = ["^","^",*prefix]
        while len(history)<12:
            choice = self.graph.get((history[-2],history[-1]))
            if not choice:
                break
            unit = choice.pick(rng)
            if unit=="$":
                break
            history.append(unit)
        return "".join(history[2:])

    def edit(self, word, rng):
        parts = UNITS.findall(word)
        for _ in range(8):
            trial = self.extend(parts[:rng.randrange(len(parts))],rng)
            if trial and trial!=word:
                return trial
        return word


class Workshop:
    def __init__(self, fit, mode, seed):
        self.fit = fit
        self.rng = Random(seed)
        self.pre = Random(seed+50001)
        self.mem = Random(seed+80000)
        self.mode = mode
        self.history = []
        self.nblocks = 0

    def select(self, left, word):
        if self.mode=="orig":
            return word
        m = self.fit.api.RX.fullmatch(word)
        if not m:
            return word
        low, high = self.fit.thresholds[left[-1]]
        u = self.pre.random()
        start = "" if u<low else "o" if u<high else "qo"
        return start+m[2]

    def take(self, line, space):
        if space<4 or not self.history or self.mem.random()>=.010:
            return None
        self.nblocks += 1
        first,*rest = self.mem.choice(self.history)
        for _ in range(10):
            varied = self.fit.edit(first,self.mem)
            if line:
                varied = self.select(line[-1],varied)
            if varied and varied!=first:
                return [varied,*rest]
        return ["o"+first,*rest]

    def source(self, line, previous):
        rng = self.rng
        u = rng.random()
        rng.random()  # v6 still draws the disabled favourite-word coin
        if self.pointer is not None:
            k = self.pointer+1
            if k<len(self.written)-1 and self.usable[k] and rng.random()<NEXT:
                self.pointer = k
                return self.written[k],False
        if previous and u<ABOVE:
            index = len(line)+rng.choice((-1,0,0,1))
            return previous[max(0,min(index,len(previous)-1))],False
        if line and u<ABOVE+LEFT:
            offset = rng.choice((1,1,2,3)) if len(line)>=3 else 1
            return line[-offset],True
        if self.indexes and u<ABOVE+LEFT+PAGE:
            self.pointer = rng.choice(self.indexes)
            return self.written[self.pointer],False
        return self.fit.reserve.pick(rng),False

    def begin(self, word, opening):
        rng = self.rng
        bias = self.fit.initial[int(opening)]
        if not bias.keys or rng.random()>=(OPEN if opening else LEAD):
            return word
        lead = bias.pick(rng)
        if opening:
            return lead+word
        if rng.random()>=.5:
            return word if word.startswith(lead) else lead+word
        pool = [x for x in self.written if x.startswith(lead)]
        if pool and rng.random()<.5:
            return rng.choice(pool)
        return self.fit.by_initial[lead].pick(rng) if lead in self.fit.by_initial else lead+word

    def vary(self, template, nearby, line, space, opening):
        rng = self.rng
        word = template
        if rng.random()<NEW:
            word = self.fit.extend([],rng) or word
        elif nearby or rng.random()>VERBATIM:
            word = self.fit.edit(word,rng)
            if rng.random()<TWICE:
                word = self.fit.edit(word,rng)
        if line and rng.random()<EDGE:
            last = line[-1][-1]
            if last=="y" and word.startswith("o"):
                word = "q"+word
            elif last in "rlns" and word.startswith("qo"):
                word = word[1:]
            elif last in "rl" and len(word)>2 and word[0]=="d":
                word = word[1:]
        if not line and space>1:
            word = self.begin(word,opening)
        if space==1 and line and rng.random()<LAST:
            for end, other in rng.sample(TAILS,len(TAILS)):
                if len(word)>len(end) and word.endswith(end):
                    word = word[:len(word)-len(end)]+other
                    break
        return word

    def record(self, line, word, usable=False):
        if usable:
            self.indexes.append(len(self.written))
        self.usable.append(usable)
        self.written.append(word)
        line.append(word)

    def page(self, original):
        self.indexes = []
        self.usable = []
        self.written = []
        self.pointer = None
        prior = []
        output = []
        for row in original:
            line = []
            while len(line)<len(row.words):
                space = len(row.words)-len(line)
                if self.mode=="group":
                    chunk = self.take(line,space)
                    if chunk:
                        for part in chunk:
                            self.record(line,part)
                        self.pointer = None
                        continue
                src,near = self.source(line,prior)
                word = self.vary(src,near,line,space,row.opening)
                if space>1 and len(word)>=4 and self.rng.random()<SPLIT:
                    for end in self.rng.sample(CUTS,len(CUTS)):
                        if word.endswith(end) and len(word)-len(end)>=2:
                            self.record(line,word[:-len(end)])
                            word = end
                            src = None
                            break
                if line:
                    word = self.select(line[-1],word)
                self.record(line,word,word==src and not near)
            prior = line
            if self.mode=="group":
                self.history.extend(tuple(line[j:j+4]) for j in range(len(line)-3))
            masked = tuple("?" if old=="?" else new for old,new in zip(row.words,line))
            output.append(self.fit.api.Row(row.address,row.opening,masked))
        return output


def fit_folds(source, api):
    ids = sorted({key[1] for key in source})
    Random(501).shuffle(ids)
    folds = {sheet:i%5 for i,sheet in enumerate(ids)}
    b = api.b_only(source)
    cases = []
    for k in range(5):
        train = [page for key,page in b.items() if folds[key[1]]!=k]
        target = {key:p for key,p in b.items() if folds[key[1]]==k}
        if target:
            cases.append((k,Fit(train,api),target))
    return cases


def draw(fits, mode, seed):
    pages = {}
    blocks = 0
    for k,fit,test in fits:
        scribe = Workshop(fit,mode,seed+10000+k*1000)
        for key,original in test.items():
            pages[key] = scribe.page(original)
        blocks += scribe.nblocks
    return pages,blocks
