"""Découpages des mots et chaîne générique (flux, témoin apparié, décodage)."""
import collections, math, os, random, re, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "../2026-12-08-message-ou-generateur"))
from commun import LETTRES, decouper
import essai as E

SIGNES = re.compile(r"cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|[a-z]")


def seg_mot(compte):
    return {w: [("U", w)] for w in compte}


def seg_signes(compte):
    return {w: [("G", u) for u in SIGNES.findall(w)] for w in compte}


def seg_deux(compte):
    a = decouper(compte, bits_par_signe=E.BITS_PAR_SIGNE)
    return {w: [("U", w)] if v[1] is None else [("P", v[0]), ("S", v[1])] for w, v in a.items()}


def seg_trois(compte, passes=10, graine=1, bps=E.BITS_PAR_SIGNE):
    """Un, deux ou trois morceaux par longueur de description minimale, à partir du découpage en deux."""
    rnd = random.Random(graine)
    ana = {w: tuple(v) for w, v in seg_deux(compte).items()}
    C = collections.defaultdict(collections.Counter); N = collections.Counter(); arite = collections.Counter()
    def ajouter(w, a, s):
        n = compte[w] * s; arite[len(a)] += n
        for c, m in a:
            C[c][m] += n; N[c] += n
            if C[c][m] == 0: del C[c][m]
    for w, a in ana.items(): ajouter(w, a, 1)
    tot = sum(compte.values())
    def cout(a, n):
        v = -n * math.log2((arite[len(a)] + n + 1) / (tot + 3))
        for c, m in a:
            k = C[c].get(m, 0)
            v += ((len(m) + 1) * bps if k == 0 else 0.0) - n * math.log2((k + n) / (N[c] + n))
        return v
    mots = sorted(compte)
    for _ in range(passes):
        rnd.shuffle(mots); chg = 0
        for w in mots:
            n = compte[w]; a = ana[w]; ajouter(w, a, -1)
            cands = [(("U", w),)] + [(("P", w[:i]), ("S", w[i:])) for i in range(1, len(w))] + \
                    [(("P", w[:i]), ("M", w[i:j]), ("S", w[j:])) for i in range(1, len(w) - 1) for j in range(i + 1, len(w))]
            b = min(cands, key=lambda x: cout(x, n))
            if b != a: chg += 1
            ana[w] = b; ajouter(w, b, 1)
        if chg == 0: break
    return {w: list(a) for w, a in ana.items()}


SEG = dict(mot=seg_mot, trois=seg_trois, signes=seg_signes, deux=seg_deux)


def flux(segments, ana, ids, figer=False):
    out = []
    for seg in segments:
        for w in seg:
            if w is None: out.append(-1); continue
            for s in ana[w]:
                if s not in ids:
                    if figer: out.append(-2); continue
                    ids[s] = len(ids)
                out.append(ids[s])
        out.append(-1)
    return out


def essai(solveur, lm, tr_seg, te_seg, segfn, seuil=20):
    compte = collections.Counter(w for s in tr_seg + te_seg for w in s if w)
    ana = segfn(compte); ids = {}
    tr = flux(tr_seg, ana, ids); te = flux(te_seg, ana, ids, figer=True)
    occ = collections.Counter(x for x in tr if x >= 0); gardes = {i for i, n in occ.items() if n >= seuil}
    tr = [x if x in gardes else -1 for x in tr]; te = [x if x in gardes or x < 0 else -1 for x in te]
    res = E.resoudre(solveur, lm, tr, te)
    return dict(ana=ana, ids=ids, res=res, n_symboles=len(ids), gardes=gardes)


def decoder(seg, ana, ids, cle, gardes):
    return [["?" if w is None else "".join(LETTRES[cle[ids[x]]] if x in ids and ids[x] in gardes else "?" for x in ana[w]) for w in s] for s in seg]


def fabriquer(blocs, clair, uni, segfn, graine):
    """Témoin apparié : mêmes symboles et fréquences que la section, lettres d'un texte connu."""
    r = random.Random(graine)
    compte = collections.Counter(w for b in blocs for w in b if w)
    ana = segfn(compte)
    freq = collections.defaultdict(collections.Counter)
    for w, n in compte.items():
        for c, m in ana[w]: freq[c][m] += n
    homo = {}
    for c in freq:
        tot = sum(freq[c].values()); reste = {l: uni[i] * tot for i, l in enumerate(LETTRES)}
        h = collections.defaultdict(list)
        for s, n in freq[c].most_common():
            l = max(reste, key=reste.get); reste[l] -= n; h[l].append((s, n))
        homo[c] = h
    def tirer(c, l):
        o = homo[c][l]
        return r.choices([s for s, _ in o], [n for _, n in o])[0] if o else freq[c].most_common()[-1][0]
    it = iter(clair); out, vrai = [], []
    signes = segfn is seg_signes
    for b in blocs:
        ob, vb = [], []
        for w in b:
            if w is None: ob.append(None); vb.append("?"); continue
            lettres = [next(it) for _ in ana[w]]
            for _ in range(200):
                morceaux = [tirer(c, l) for (c, _), l in zip(ana[w], lettres)]
                if not signes or SIGNES.findall("".join(morceaux)) == morceaux: break
            ob.append("".join(morceaux)); vb.append("".join(lettres))
        out.append(ob); vrai.append(vb)
    return out, vrai
