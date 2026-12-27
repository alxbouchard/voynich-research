"""Recount the saved reads. No model calls, no fetching, no rescoring by prose."""
import argparse
import csv
from fractions import Fraction
import io
import json
from pathlib import Path
from tirer import tirer

HERE = Path(__file__).resolve().parent
READERS = ('azur', 'ocre')
CHOICES = ('A', 'B', 'C', 'D')


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def distance_scores(view, descriptions):
    """Relative L1 distance in fully observed dimensions, fractional ties."""
    require(len(view) == 2 and tuple(descriptions) == CHOICES, "dimensions")
    vectors = [view] + list(descriptions.values())
    for v in vectors:
        require(len(v) == 2 and all(x is None or type(x) is int and x >= 0 for x in v),
                "counts must be nonnegative integers or null")
    use = [i for i in range(2) if all(r[i] is not None for r in vectors)]
    scores = {}
    for letter, v in descriptions.items():
        scores[letter] = sum((Fraction(abs(view[i]-v[i]), max(1,view[i],v[i]))
                              for i in use), Fraction(0))
    best = [k for k, v in scores.items() if v == min(scores.values())]
    credits = {k: Fraction(int(k in best), len(best)) for k in scores}
    return use, best, credits


def verdict(hits, rejections, inversions, baseline, known):
    return (hits >= 4 and hits > baseline and rejections == 5 and inversions == 0
            and known == 0)


def evaluate(draw, readings, forms):
    require(list(draw) == [f'L{i:02d}' for i in range(1,11)], 'lots')
    require(set(draw) == set(readings), 'one response per card and reader required')
    require(sorted(m['site'] for m in draw.values()) == list(range(1,11)), 'distinct sites')
    require(len({s['nom'] for s in forms[:10]}) == 10, 'distinct names')
    require(sum(m['attendu']=='X' for m in draw.values()) == 5, 'missing targets')
    output, baseline = [], Fraction(0)
    stats = {k: dict(correct_presents=0, abstentions_presents=0,
                     abstentions_absents=0, montages=0, autres_erreurs=0,
                     images_reconnues=0)
             for k in READERS}
    agreements = both_correct = both_wrong = 0
    for label, m in draw.items():
        corr, fake = m['attendu'], m['piege']
        present = corr != 'X'
        c = m['choix']
        require(set(readings[label]) == set(READERS), label+' readers')
        require(len({v['source'] for v in c.values()}) == 4, 'duplicate option')
        require([k for k in c if c[k]['source']==0] == [fake], 'inversion')
        require([k for k in c if c[k]['source']==m['site']] == ([corr] if present else []),
                'truth label')
        used, best, scores = distance_scores(m['n'], {k:v['n'] for k,v in c.items()})
        credit = scores[corr] if present else None
        if present:
            baseline += credit
        row = dict(lot=label, site=forms[m['site']-1]['nom'], attendu=corr, montage=fake,
                   bassins_comparables=int(0 in used), ex_aequo=''.join(best) if present else '',
                   points_comptage=str(credit) if present else '')
        for who in READERS:
            r = readings[label][who]
            require(type(r['reconnu']) is bool, 'prior recognition')
            require(all(isinstance(r.get(k),str) and r[k].strip() for k in ('vu','incertain','motif')),
                    label+' incomplete reading '+who)
            ans = r.get('choix')
            require(ans in (*CHOICES,'X'), label+' no explicit answer '+who)
            row[who]=ans
            stat=stats[who]
            stat['correct_presents'] += int(present and ans==corr)
            stat['abstentions_presents'] += int(present and ans=='X')
            stat['abstentions_absents'] += int(not present and ans=='X')
            stat['montages'] += int(ans==fake)
            stat['autres_erreurs'] += int(ans not in ('X',corr,fake))
            stat['images_reconnues'] += int(r['reconnu'])
        agreements += row['azur']==row['ocre']
        both_correct += present and row['azur']==row['ocre']==corr
        both_wrong += row['azur']==row['ocre']==fake
        output.append(row)
    for who, s in stats.items():
        hits=s['correct_presents']
        s['gain_strict']=hits>baseline
        s['passe']=verdict(hits,s['abstentions_absents'],s['montages'],baseline,
                           s['images_reconnues'])
        require(sum(s[k] for k in ('correct_presents','abstentions_presents',
                                    'abstentions_absents','montages','autres_erreurs'))==10,
                who+' incomplete accounting')
    report = dict(sites=10, presents=5, absents=5, lectures=20,
                  reference_fraction=str(baseline), reference_points=float(baseline),
                  lecteurs=stats, accords=agreements, cibles_retrouvees_par_les_deux=both_correct,
                  montages_choisis_par_les_deux=both_wrong,
                  validation_sur_plans=all(s['passe'] for s in stats.values()),
                  controle_figuratif_comparable=False, application_au_voynich=False)
    return output, report


def jsonfile(name):
    return json.loads((HERE/name).read_text(encoding='utf-8'))


def compute():
    draw=jsonfile('tirage.json')
    require(draw==tirer(), 'draw mismatch')
    rows,report=evaluate(draw,jsonfile('lectures.json'),jsonfile('fiches.json'))
    stream=io.StringIO()
    csvout=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
    csvout.writeheader()
    csvout.writerows(rows)
    return {'decisions.csv':stream.getvalue(),
            'resultats.json':json.dumps(report,ensure_ascii=False,indent=2)+'\n'}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export',type=Path,help='write to a new directory instead of checking')
    args=parser.parse_args()
    data=compute()
    if args.export:
        args.export.mkdir(exist_ok=False,parents=True)
    for name,expected in data.items():
        if args.export:
            (args.export/name).write_bytes(expected.encode('utf-8'))
        else:
            require((HERE/name).read_bytes()==expected.encode('utf-8'), name+' differs')
    print(data['resultats.json'],end='')
