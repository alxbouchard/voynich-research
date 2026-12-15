"""Partial published-key readings and lexical compatibility, never translation."""
from functools import lru_cache
from collections import defaultdict

MODES=('literal','vowels','insert2')
PREFIXES=('o','qo','d','ex','ol')
VOWELS=frozenset('aeiou')


def readings(word,key,cap=4096):
    rules=key['rules'];final=set(key['word_final_only'])
    @lru_cache(None)
    def walk(i):
        if i==len(word):return frozenset([''])
        out=set()
        for unit,values in rules.items():
            j=i+len(unit)
            if not word.startswith(unit,i) or (unit in final and j!=len(word)):continue
            for tail in walk(j):
                for value in values:
                    out.add(value+tail)
                    if len(out)>cap:raise OverflowError(word)
        return frozenset(out)
    try:return {'status':'parsed' if walk(0) else 'unmapped','outputs':sorted(walk(0))}
    except OverflowError:return {'status':'overflow','outputs':[]}


def subsequence(short,long):
    j=0
    for c in long:
        if j<len(short) and short[j]==c:j+=1
    return j==len(short)


def consonants(s):return ''.join(c for c in s if c not in VOWELS)


class Lexicon:
    def __init__(self,words):
        self.words=frozenset(words)
        self.vowels=defaultdict(set);self.deletions=defaultdict(set)
        for w in self.words:
            self.vowels[consonants(w)].add(w)
            variants={w}
            for i in range(len(w)):
                variants.add(w[:i]+w[i+1:])
                for j in range(i+1,len(w)):
                    variants.add(w[:i]+w[i+1:j]+w[j+1:])
            for v in variants:self.deletions[v].add(w)
        self.cache={}

    def lookup(self,s):
        if s not in self.cache:
            forms={s}|{s[len(p):] for p in PREFIXES if s.startswith(p) and len(s)>len(p)}
            hits={mode:set() for mode in MODES}
            for v in forms:
                if v in self.words:hits['literal'].add(v)
                hits['insert2'].update(self.deletions.get(v,()))
                hits['vowels'].update(w for w in self.vowels.get(consonants(v),()) if subsequence(v,w))
            self.cache[s]=hits
        return self.cache[s]

    def candidates(self,strings):
        result={mode:set() for mode in MODES}
        for s in strings:
            for mode,hits in self.lookup(s).items():result[mode].update(hits)
        return result
