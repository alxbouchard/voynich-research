"""R18 offline replay. No network, OCR, or interpretation of arbitrary content."""
from hashlib import sha256
from urllib.parse import urlsplit
import re

import colonnes
import end_counts
import inversion
import photos
import relecture
from controle import (ROOT, SIGNS, BOOKS, aligned, check, counts, evaluate,
                      gate, passes, read_csv, render, tables)


def integrity():
    stored = {}
    for line in (ROOT/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        check(re.fullmatch('[0-9a-f]{64}  [a-zA-Z0-9_.-]+',line), 'manifest')
        digest, name = line.split('  ')
        check(name not in stored and name not in ('.','..'), name)
        stored[name] = digest
    actual = {}
    for f in ROOT.iterdir():
        if f.name in ('SHA256SUMS','.DS_Store','__pycache__'):
            continue
        check(f.is_file() and not f.is_symlink(), f.name)
        actual[f.name] = sha256(f.read_bytes()).hexdigest()
        if f.suffix=='.csv':
            data = read_csv(f.name)
            check(data and all(None not in r and None not in r.values() for r in data), f.name)
    check(stored==actual, 'missing, untracked or changed file in study directory')
    for group in ('sources.csv','archives.csv','scans.csv'):
        for r in read_csv(group):
            for k in ('url','viewer'):
                if k in r:
                    x = urlsplit(r[k])
                    check(x.scheme=='https' and x.hostname and not x.username
                          and not x.password and not x.port, k)
            check(re.fullmatch('[0-9a-f]{64}',r['sha256']), group)
            if r.get('item')=='END':
                check(r['sha256']==end_counts.PIN,'END')
    check(len(list(photos.sources()))==105,'source inventory')
    return len(actual)


def sensitivity(t):
    out = []
    for f in ('L','LTF','LFV'):
        for b in BOOKS[1:]:
            gaps = [abs(counts(t,('A',s),f)-counts(t,(b,s),f)) for s in SIGNS]
            out.append(dict(reading='base',feature=f,book=b,total=sum(gaps),
                            worst=max(gaps),passes_counts=int(passes(gaps)),
                            by_sign=' '.join(map(str,gaps))))
    # William Lilly, p. 116, first type of Pisces. A broken 'd' is the base.
    alt = dict(t)
    seq,pits = t['W','Pi']
    check(seq.startswith('T'*6+'L'*6), 'Pisces')
    alt['W','Pi'] = 'L'*6+seq[6:],pits
    gaps = [abs(counts(alt,('A',s),'L')-counts(alt,('W',s),'L')) for s in SIGNS]
    check(not evaluate(alt,'W')[0]['within_L'], 'unresolved reading')
    out.append(dict(reading='if_first_Pi_is_L',feature='L',book='W',total=sum(gaps),
                    worst=max(gaps),passes_counts=int(passes(gaps)),
                    by_sign=' '.join(map(str,gaps))))
    return out


def replay():
    t = tables()
    out = {'controle.csv':gate(t), 'positions.csv':aligned(t),
           'sensibilite.csv':sensitivity(t)}
    out.update(relecture.findings(t))
    out.update(inversion.extra(t))
    out.update(colonnes.analyse())
    out['accord.csv'] = photos.paired()
    return out


def claims(out):
    negatives = [r for r in out['controle.csv'] if r['arrangement']!='F0']
    check(len(negatives)==57 and sum(r['within_P'] for r in negatives)==57,'controls')
    check(sum(int(r['usable']) for r in out['variantes.csv'])==28, 'MS coverage')
    check(photos.boundaries(out['accord.csv'])=={'Sc':(15,30),'Sg':(0,12)}, 'both views')
    matrix = {(r['method'],r['source'],r['channel']):r['at_least']
              for r in out['souplesse.csv'] if r['model'] in ('L','P')}
    for m,b,result in [('review','A',[58,46,48]),('review','envelope',[53,44,48]),
                       ('hull_review','envelope',[35,37,48])]:
        check([matrix[m,b,h] for h in ['rays','any','vessel']]==result, (m,b))
    check(not any(r['compatible'] for r in out['permutations.csv']),'free order')
    h = [r for r in out['ecarts.csv'] if
         (r['method'],r['channel'],r['source'])==('hull_review','rays','envelope')]
    check([r['sign'] for r in h if r['obs_max']<=9]==['Ar','Ta','Ca','Le'],'four')
    check([r['sign'] for r in h if r['want_min']<=12]==['Le','Vi','Sc'],'three')
    check(len(out['robustesse.csv'])==342 and min(r['margin'] for r in
          out['robustesse.csv'])>0, 'single deletions')
    rows = read_csv('faces.csv')
    check([r['sign'] for r in rows]==inversion.TWELVE, 'faces')
    ref = read_csv('dignites.csv')
    check(all(a['grid254r']==b['faces'] for a,b in zip(rows,ref)), 'faces grid')
    marks = [(x,y) for a in rows for x,y in zip(a['grid254r'],a['table254v'])]
    check(len(marks)==36 and sum(x==y for x,y in marks)==33
          and sum(y=='?' for x,y in marks)==3, 'faces verso')
    v = [x['cells'] for x in out['poids.csv']]
    check(len(v)==120 and sorted(v)[-2:]==[67,84],'dignities')
    pair = {(x['series'],x['swap']):x['pair'] for x in out['colonnes.csv']}
    check([(pair[s,'identity'],pair[s,'Sc-Sg']) for s in
           ('grid_list','adjacent','planets')]==[(1,8),(5,2),(14,0)],'pair')


def main():
    n = integrity()
    out = replay()
    for name,data in out.items():
        check((ROOT/name).read_text(encoding='utf-8')==render(data),name)
    claims(out)
    print('R18: %d hashes, %d regenerated tables, %d output rows' %
          (n,len(out),sum(map(len,out.values()))))
    print('Chosen readings: 3 controls, 57 wrong orders. Alternative W fails.')
    print('Minimum counts outside generous intervals: 35, 37, 48.')
    print('f73 shared marks: Sc 15..30, Sg 0..12. No label order fits both caps.')
    print('Sc/Sg only: 1->8, 5->2, 14->0. Planet scores 84/84.')
    print('Human/visual readings not replicated by this check.')


if __name__=='__main__':
    main()
