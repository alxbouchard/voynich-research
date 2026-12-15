"""Frozen graphical recurrence experiment. No plaintext or botanical names."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
from math import comb
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]

def dump(name, value):
    (ROOT/'results').mkdir(exist_ok=True)
    (ROOT/'results'/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')

def choose(n, k):
    return comb(n, k) if n >= k >= 0 else 0

def parse(source, mode, protocol):
    meta, pages, labels = {}, {}, {}
    for line in (ROOT/'sources'/(source+'.txt')).read_text().splitlines():
        header = re.match(r'^<(f[^.>]+)>\s+<!\s*(.*?)>', line)
        if header:
            meta[header[1]] = dict(re.findall(r'\$(\w)=(\S+)', header[2]))
            continue
        match = re.match(r'^<(f[^.>]+)\.(\d+),([^>]+)>\s*(.*)$', line)
        if not match:
            continue
        page, number, kind, raw = match.groups()
        locus = page+'.'+number
        clean = re.sub(r'<[^>]*>', '', raw.replace('<->', '.')).strip()
        if kind[0] != '!' and kind[1:2] == 'L':
            labels[locus] = clean
        if (kind[0] == '!' or kind[1:2] != 'P' or
                not all(meta[page].get(k) == v for k,v in protocol['metadata_filter'].items())):
            continue
        entry = pages.setdefault(page, {'metadata': meta[page], 'tokens': [], 'excluded': []})
        clean = clean.replace(',', '.' if mode == 'split' else '')
        for index, word in enumerate(clean.split('.')):
            record = {'locus': locus, 'index': index, 'word': word}
            entry['tokens' if re.fullmatch('[a-z]+', word) else 'excluded'].append(record)
    assert set(pages) == set(protocol['expected_pages'])
    return {p:pages[p] for p in protocol['expected_pages']}, labels

def levenshtein(a, b):
    prev = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1]+1, prev[j]+1, prev[j-1]+(x != y)))
        prev = row
    return prev[-1]

def expected_minimum(distances, k):
    counts = Counter(distances)
    n = len(distances)
    denom = choose(n, k)
    remain = n
    value = Fraction(0)
    for d, count in sorted(counts.items()):
        value += d*Fraction(choose(remain, k)-choose(remain-count, k), denom)
        remain -= count
    return value

def main():
    protocol = json.loads((ROOT/'PROTOCOL.json').read_text())
    pairs = json.loads((ROOT/'PAIRS.json').read_text())['pairs']
    all_scores, all_assignments, all_parsed, summaries = [], {}, {}, []
    for source in protocol['sources']:
        for mode in ['split','join']:
            config = source+'/'+mode
            pages, labels = parse(source, mode, protocol)
            all_parsed[config] = pages
            k = min(len(p['tokens']) for p in pages.values())
            assert k > 0
            lookup = {}
            for pair in pairs:
                label = pair['label']
                assert labels[pair['locus']] == label
                for page, data in pages.items():
                    tokens = data['tokens'];n = len(tokens)
                    distances = [Fraction(levenshtein(label,r['word']), max(len(label),len(r['word']))) for r in tokens]
                    hits = [r for r in tokens if r['word'] == label]
                    presence = 1-Fraction(choose(n-len(hits),k), choose(n,k))
                    expected = expected_minimum(distances,k)
                    minimum = min(distances)
                    score = {'configuration':config,'label':label,'page':page,'target':pair['target'],
                             'N':n,'K':k,'excluded_tokens':len(data['excluded']),
                             'exact_count':len(hits),'exact_hits':hits,
                             'rarefied_presence':str(presence),'expected_minimum':str(expected),
                             'expected_minimum_decimal':float(expected),
                             'minimum_distance':str(minimum),
                             'nearest':[r for r,d in zip(tokens,distances) if d==minimum]}
                    lookup[(label,page)] = score
                    all_scores.append(score)
            assignments = []
            for perm in permutations(range(4)):
                mapped = []
                for pair in pairs:
                    block, member, side = pair['target_slot']
                    page = 'f'+str(protocol['bifolios'][perm[block]][member])+side
                    mapped.append(lookup[(pair['label'],page)])
                assignments.append({'permutation':list(perm),'pages':[s['page'] for s in mapped],
                                    'primary':str(sum(Fraction(s['rarefied_presence']) for s in mapped)/len(pairs)),
                                    'secondary':str(sum(Fraction(s['expected_minimum']) for s in mapped)/len(pairs))})
            all_assignments[config] = assignments
            observed = assignments[0]
            assert observed['permutation']==[0,1,2,3]
            assert observed['pages']==[p['target'] for p in pairs]
            targets = [lookup[(p['label'],p['target'])] for p in pairs]
            summaries.append({'configuration':config,'K':k,'pages':len(pages),
                              'retained_tokens':sum(len(p['tokens']) for p in pages.values()),
                              'discarded_tokens':sum(len(p['excluded']) for p in pages.values()),
                              'target_exact_counts':[s['exact_count'] for s in targets],
                              'target_minimum_distances':[s['minimum_distance'] for s in targets],
                              'target_nearest_words':[sorted({r['word'] for r in s['nearest']}) for s in targets],
                              'observed':observed,'reference_assignments':len(assignments),
                              'primary_reference_at_least':sum(Fraction(a['primary'])>=Fraction(observed['primary']) for a in assignments),
                              'secondary_reference_at_most':sum(Fraction(a['secondary'])<=Fraction(observed['secondary']) for a in assignments),
                              'reference_is_calibrated_p_value':False})
    dump('PARSED.json', all_parsed)
    dump('SCORES.json', all_scores)
    dump('ASSIGNMENTS.json', all_assignments)
    summary = {'phase':45,'boundary':'NOT_TRANSLATION','configurations':summaries,
               'new_plaintext_verified':False,'decipherment_goal_achieved':False}
    dump('SUMMARY.json',summary)
    print(json.dumps({'score_rows':len(all_scores),'configurations':[
        {k:s[k] for k in ['configuration','K','target_exact_counts','target_minimum_distances',
                         'primary_reference_at_least','secondary_reference_at_most']} for s in summaries]}))

if __name__ == '__main__':main()
