"""Contrôle du programme sur des textes fabriqués dont les règles sont connues. Ne lit pas le manuscrit.

    python3 -B essai_synthetique.py
"""
import random
import regles as R

def fabriquer(regle, graine, pages=60, lignes_par_page=24):
    r = random.Random(graine); out = []
    F, G = "ynrlo", "qodsk"     # fins et débuts possibles
    for p in range(pages):
        main = str(1 + (p // 8) % 3); L = "A" if main == "1" else "B"
        out.append(f"<f{p}r>  <! $Q={chr(65 + p // 8)} $B={1 + (p % 8) // 2} $L={L} $H={main}>")
        fin_prec = None; deb_prec = None
        for k in range(lignes_par_page):
            para, clot = k % 6 == 0, k % 6 == 5
            n = r.randint(6, 10); mots = []; seps = []
            for j in range(n):
                g = r.choice(G)
                if regle and j and seps[-1] == "." and r.random() < .5: g = G[F.index(mots[-1][-1])] if mots[-1][-1] in F else g      # accord dans la ligne
                if regle and j == 0 and not para:
                    if r.random() < .5: g = r.choice("dys")
                    if g == deb_prec and r.random() < .6: g = r.choice([x for x in "dysqok" if x != g])
                if regle and j == 0 and para and r.random() < .8: g = r.choice("ptkf")
                milieu = r.choice(["ch", "e", "ee", "a", "o", "ai"])
                if regle and para and j and r.random() < .2: milieu = r.choice(["p", "f"]) + milieu
                f = r.choice(F)
                if regle and j == n - 1 and not clot and r.random() < .3: f = "m"
                w = g + milieu + f
                if regle and j == 0 and not para and r.random() < .4: w = r.choice("dys") + w        # signe ajouté
                if regle and j == n - 1 and not clot and r.random() < .4: w = g + f                    # dernier mot raccourci
                if regle and j and r.random() < .05 and len(seps) and seps[-1] == ".": w = mots[-1]     # répétition
                mots.append(w)
                if j < n - 1: seps.append(r.choices([".", ",", "<->"], [.88, .07, .05])[0])
            deb_prec = mots[0][0]
            t = mots[0] + "".join(s + w for s, w in zip(seps, mots[1:]))
            out.append(f"<f{p}r.{k + 1},{'@' if k == 0 else '+'}P0>  {'<%>' if para else ''}{t}{'<$>' if clot else ''}")
    return R.lire_texte("\n".join(out))

if __name__ == "__main__":
    avec, sans = fabriquer(True, 1), fabriquer(False, 2)
    T = R.tableau({"avec règles": avec, "sans règle": sans, "avec, mélangé": R.melanger(avec, 3)}, ("1", "2", "3", "A", "B"))
    cles = [k for k, v in T["avec règles"]["2"].items() if isinstance(v, dict)]
    for k in cles:
        print(k.ljust(28), *[(str(T[n]["2"][k].get("effet", T[n]["2"][k].get("exces"))) + " " + str(T[n]["2"][k].get("ic95", T[n]["2"][k].get("p")))).ljust(34) if T[n]["2"][k] else "-".ljust(34) for n in T])
    print({n: {g: (T[n][g]["lignes"], T[n][g]["mots"], T[n][g]["feuilles"]) for g in T[n]} for n in T})
