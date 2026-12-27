"""Post hoc wording audit, separate from the locked success rule. No images."""
import csv
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent


def words(text):
    # All words, including articles and prepositions. Keep accents. No synonyms.
    return set(re.findall(r"[^\W\d_]+", text.casefold()))


def audit(draw):
    rows=[]
    for code,case in draw.items():
        choices={k:words(v["texte"]) for k,v in case["choix"].items()}
        scores={}
        for a,b in combinations(choices,2):
            u,v=choices[a],choices[b]
            scores[a+b]=Fraction(len(u & v),len(u | v))
        top=max(scores.values())
        best=[k for k,score in scores.items() if score==top]
        target=case["attendu"]
        correct_pair=''.join(sorted((target,case['piege']))) if target!='X' else ''
        rows.append([code, int(target!='X'), ','.join(best), str(top),
                     f'{float(top):.4f}',correct_pair])
    return rows


if __name__=='__main__':
    d=json.loads((HERE/'tirage.json').read_text(encoding='utf-8'))
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['lot','cible_presente','paires_max','jaccard_exact','jaccard','cible_et_montage'])
    out.writerows(audit(d))
