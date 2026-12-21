"""Recalculer les tableaux de resultats/ ou vérifier ceux qui sont publiés.

    python3 -B rejouer.py             compare au résultat publié, sans rien écrire
    python3 -B rejouer.py --ecrire    remplace les fichiers de resultats/

Les nombres sont arrondis à l'écriture et comparés avec une tolérance. Une empreinte exacte
dépendrait de la dernière décimale, qui varie d'un ordinateur à l'autre.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import importlib
import json
from pathlib import Path
import sys

ICI = Path(__file__).resolve().parent
TESTS = ("feuilles", "dessins", "scribes", "finales", "ecartes")
TOLERANCE = 2e-4


def arrondir(x):
    if isinstance(x, float):
        return float(f"{x:.4g}") if 0 < abs(x) < .001 else round(x, 4)
    if isinstance(x, dict):
        return {str(k): arrondir(v) for k, v in x.items()}
    return [arrondir(v) for v in x] if isinstance(x, (list, tuple)) else x


def ecarts(a, b, ou=""):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            yield from ecarts(a.get(k), b.get(k), f"{ou} > {k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from ecarts(x, y, f"{ou}[{i}]")
    elif isinstance(a, float) or isinstance(b, float):
        if a is None or b is None or abs(a - b) > TOLERANCE:
            yield f"{ou} : publié {a}, recalculé {b}"
    elif a != b:
        yield f"{ou} : publié {a}, recalculé {b}"


def lancer(nom):
    return arrondir(importlib.import_module(nom).calculer())


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("tests", nargs="*", metavar="test", help="parmi " + ", ".join(TESTS))
    a.add_argument("--ecrire", action="store_true")
    o = a.parse_args()
    choix = o.tests or TESTS
    if set(choix) - set(TESTS):
        a.error("test inconnu : " + ", ".join(sorted(set(choix) - set(TESTS))))
    echec = False
    with ProcessPoolExecutor() as p:
        for nom, r in zip(choix, p.map(lancer, choix)):
            f = ICI / "resultats" / (nom + ".json")
            if o.ecrire:
                f.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                print(nom, ": écrit")
                continue
            d = list(ecarts(json.loads(f.read_text(encoding="utf-8")), r))
            echec |= bool(d)
            print(nom, ": conforme" if not d else f": {len(d)} écart(s)")
            print(*("  " + x for x in d[:20]), sep="\n", end="\n" if d else "")
    sys.exit(echec)
