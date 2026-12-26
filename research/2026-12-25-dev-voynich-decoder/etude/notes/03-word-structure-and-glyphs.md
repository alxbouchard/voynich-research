---
cursor:
  subagentId: "bc-c6f93271-e082-567f-8eff-b8d1ea6f90ca"
---

# Angle 3/5 — Structure des mots, segmentation des glyphes, biais EVA et équivalences orthographiques inter-mains

**Dépôt audité :** `/agent/repos/voynich-research` (via `/workspace`)  
**Révision exacte (`git rev-parse HEAD`) :** `718162ac949b85c81b750e18c725ccce330adf2b` (branche `main`, état propre, zéro modification du dépôt).  
**Transcriptions IVTFF locales vérifiées (`sources/ivtff.csv`) :**
- `/agent/repos/voynich-research/voynich_20261028/data/ZL3b-n.txt` (SHA-256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`, 227 pages, 5 385 loci, balisage riche `,`, `{...}`, `@NNN;`, `[a:b]`, `<->`).
- `/agent/repos/voynich-research/voynich_20261028/data/IT2a-n.txt` (SHA-256 `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5`, 225 pages, 5 215 loci, édition aplanie sans `,`, `{...}` ni `[...]`).
- *Limite de couverture locale :* les 6 autres éditions indexées dans `sources/ivtff.csv` (`CD2a-n`, `FG2a-n`, `GC2a-n`, `RF1b-e`, `RF1b-er`, `VT0e-n`) ne sont pas présentes dans ce checkout.

**Corpus de contrôle locaux utilisés :**
- Latin Pline (`/agent/repos/voynich-research/voynich_20261028/controls/input/nathist_book16.txt`) et Latin Apulée (`/agent/repos/voynich-research/voynich_phase28/data/source_texts/latin.txt`) ;
- Italien Manzoni (`/agent/repos/voynich-research/voynich_phase28/data/source_texts/italian.txt`) ;
- Anglais Austen (`/agent/repos/voynich-research/voynich_phase24/sources/austen_1342.txt`) ;
- Générateur synthétique Timm-Schinner (`/agent/repos/voynich-research/voynich_phase6/data/timm_generated_text.txt`).

**Scripts temporaires en lecture seule exécutés (conservés dans `/tmp/`) :**  
`/tmp/exp1_eva_resegmentation.py`, `/tmp/exp2_interhand_rosetta.py`, `/tmp/exp3_spaces_retokenization.py`, `/tmp/exp4_deep_checks.py`, `/tmp/exp4b_within_hand_controls.py`.

---

## Synthèse exécutive et franchise scientifique

**Verdict global franc : aucun biais EVA, aucune « pierre de Rosette orthographique » inter-mains et aucune re-tokenisation simple des espaces ne révèle de langue naturelle cachée ni de déchiffrement.** Même après réunion complète des glyphes composés paléographiques, normalisation des effets de mise en page (`p/f`, `-m/-g`) et détachement de `qo-`, le manuscrit de Voynich reste profondément distinct du latin, de l'italien et de l'anglais sur les invariants indépendants de la transcription : information totale par mot (`10,9–11,2` bits/mot en trigramme contre `13,7–20,6` bits/mot), rigidité positionnelle intra-mot (`OrdC = 0,83–0,88` contre `0,64–0,68` ; `I_pos = 0,8–1,2` bits contre `0,4–0,6` bits), gain bigramme mot-à-mot hors-échantillon **11× inférieur à l'italien apparié** (`+0,036` contre `+0,405` bits/mot) malgré un couplage de frontière caractère-à-caractère **2,3× supérieur** (`+0,187` contre `+0,073–0,080` bits).

En revanche, l'audit met au jour **six lacunes méthodologiques nettes du dépôt** et **trois phénomènes structuraux quantifiés** qui n'avaient jamais été mesurés ou correctement séparés dans les phases P1–P51, études S1–S161 et Rounds R7–R8B :

| # | Constat | Classification | Portée réelle |
|---|---|---|---|
| C1 | **Artéfacts EVA sur `h2` et la symétrie de longueur vs persistance des invariants par mot (`B3/w`) et de la grammaire à slots** | **Lacune évidente à combler** | Répare une confusion récurrente : EVA crée la moitié de l'écart de `h2` et toute la symétrie « binomiale » (`Skw ≈ 0`), mais **floute** plutôt qu'il ne crée la structure compacte en 3–4 slots (`Mono%` double de `28,1 %` à `50,2 %`). |
| C2 | **Corruption silencieuse par le parseur `analyse.py` des ligatures `{...}` (446 occ.) et weirdos `@NNN;` (182 occ.)** | **Lacune évidente à combler** | **98,3 %** (237/241) des `h` isolés et **100,0 %** (76/76) des `i[ktpf]h` anormaux (`{ikh}`, `{ith}`) proviennent du stripping aveugle de `{}`. |
| C3 | **Équivalence paléographique `pch/fch ↔ ke` en médiane de ligne supérieure** (`pe/fe ≈ 0`, `78,1 %` d'attestation hors-échantillon vs `68,6 %` pour `kch` et `59,9 %` pour `ch`) + **dissociation initiale (`DROP p/f`) vs médiane (`p/f → k`, `pch → ke`)** | **Lacune évidente à combler** *(normalisation candidate, non un déchiffrement)* | Résout la contradiction entre S81/S84 (« effacer `p/f` ») et S146 (« `p/f = k/t` ») sur tout le manuscrit et relie biais EVA et mise en page. |
| C4 | **Absence totale de comparaison systématique inter-mains (`$H=1..5`)** ; mise au jour du **mur `ed/d` Currier A/B intra-main (`H3` sur `f58r/v` vs Quire 20, `H4` sur `fRos` vs `f67–70`)**, du glissement intra-Main 1 Herbal→Pharma (`tch→ke`), et du transducteur suffixal `{-ol,-or}→-edy` (`+0,170` cosinus hors-échantillon) | **Lacune évidente à combler** | Démontre que Currier A vs B est un changement de paradigme morphologique/suffixal indépendant du scribe, et que les mains 2–5 ne sont pas reliées par une simple table de substitution lettre-à-lettre. |
| C5 | **Loi universelle d'élision du `e` (`-edy→-dy`, `-ey→-y`) devant les obstacles physiques (`<->` dessins ET `WRAP_END`) + hétérogénéité inter-mains de `-m/-g` en fin de paragraphe** | **Lacune évidente à combler** | Étend R7 et S135 : l'élision de `e` est intra-main devant `<->` et en fin de ligne ; le décrochage `WRAP` vs `PARA` de R7 est spécifique aux Mains 2 et 3 (`30,5 % → 8,5 %`), absent en Mains 1, 4, 5 même sur fins courtes (`≤4` mots). |
| C6 | **Statut de `qo-` (allomorphe de `o-` dépendant du contexte antérieur, absent en étiquettes `0,2–1,7 %`) et continuum des demi-espaces `,` (`41,3 %` de `AB` attestés hors-folio contre `5,7 %` pour `.`)** | **Lacune évidente à combler** *(normalisation pré-analyse)* | Explique le faux « effet Main 4 » sur `qo-` (effet de genre Prose vs Étiquettes dans toutes les mains) et prouve une asymétrie physique réelle des demi-espaces `,` après `o, l, r, s, d`. |
| C7 | **Hypothèse d'une « pierre de Rosette » de substitution alphabétique globale entre Mains 1–5 ou entre Currier A et B** | **Piste faible / fausse piste** | Réfutée hors-échantillon : toute substitution globale de lettre (`o→e`, `k→t`, `ch→sh`, `a→o`, `in→iin`, `ee→e`) dégrade le cosinus lexical entre mains ; les profils contextuels des Mains 2 et 3 s'auto-apparient à `0,95–1,00`. |
| C8 | **Hypothèse que les espaces du Voynich masquent des mots naturels (re-tokenisation simple, fusion des `,`, collage de proclitiques ou fusion par paires de « syllabes/demi-mots »)** | **Piste faible / fausse piste** | Réfutée par le banc `R0–R7` : fusionner les `,` ou coller les proclitiques augmente `V` et `OOV` ; fusionner 2 mots sur 2 fait exploser les hapax à `91,6 %` et l'`OOV` à `81,6 %` en laissant `H2_wb = 2,334`. |
| C9 | **Solution de déchiffrement ou d'identification de langue via re-segmentation ou re-tokenisation** | **Solution candidate : AUCUNE** | Aucun des résultats ci-dessus ne fixe de valeur phonétique, de langue source ni de clé. Les normalisations `C3`/`C5`/`C6` nettoient le signal statistique sans lever l'anomalie fondamentale du manuscrit. |

---

## 1. Dépendance à la transcription EVA, re-segmentation paléographique et morphologie à slots

### 1.1 Ce qui avait déjà été tenté dans le dépôt — et ses angles morts

Le dépôt a testé **deux** alphabets composés, mais jamais une ablation contrôlée ni les invariants par mot :
1. **Phases P4–P7** (`/agent/repos/voynich-research/voynich_phase4/run_homophonic.py`, `/agent/repos/voynich-research/voynich_phase7/research.py`) : regroupement `ckh|cth|cph|cfh|ch|sh|iiiin|iiin|iin|in` (omet `ee/eee`, `qo`, `i*[rlm]`, `ai*`, et ignore les ligatures `{}`).
2. **Études S73, S80, S97** (`/agent/repos/voynich-research/research/2026-12-13-autres-decoupages/RAPPORT.md`, `2026-12-21-formation-des-mots/RAPPORT.md`, `2026-12-14-deux-bits/RAPPORT.md` et `entropy.csv`) : `cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|[a-z]`. S97 a montré que `h2` (avec espace) passe de `2,071` à `2,198` (`benches`) puis `2,272` (`runs`, 36 signes), encore loin du latin (`3,34`) et de l'italien (`3,15`).
3. **Angles morts non testés dans le dépôt :**
   - Aucune ablation séparée de `qo`, des complexes minims+crochet (`i+[nrlm]`), des finales `ai+[nrlm]` ou des décompositions par traits graphiques ;
   - Aucune mesure des **bits totaux par mot** (`B2/w`, `B3/w`, invariants sous recodage bijectif) ni du rapport sans échelle `H2/H1` ;
   - **P27** (`/agent/repos/voynich-research/voynich_phase27/RAPPORT.md`) n'a mesuré son invariant positionnel `T` que sur les caractères EVA bruts de longueur `4–7`, jamais sous unités paléographiques ;
   - **S80** et `fabriquer2.py` (12 slots `CASES`) n'ont pas mesuré la **monotonicité d'ordre sans paramètre libre** après fusion des composés EVA ;
   - Aucun audit de la distorsion causée par le stripping aveugle des ligatures `{...}`, des `@NNN;` et des `[a:b]` dans `/agent/repos/voynich-research/voynich_20261028/analyse.py`.

### 1.2 Audit direct des artéfacts déterministes d'EVA et des ligatures brutes (`ZL3b-n.txt` vs `IT2a-n.txt`)

Sur la prose `P*` (`34 780` tokens propres en `ZL3b-n.txt`, `34 411` en `IT2a-n.txt`), EVA découpe artificiellement plusieurs glyphes uniques en digrammes/trigrammes quasi déterministes (`/tmp/exp1_eva_resegmentation.py`) :

| Caractère EVA | Occ. (`ZL` P*) | `H(suivant \| c)` | Transitions dominantes (`ZL` P*) | Conséquence sur les métriques EVA |
|---|---:|---:|---|---|
| `q` | 5 330 | **0,205 b** | précédé par `^` **99,4 %** ; suivi de `o` **97,7 %** | Crée ~5 210 transitions gratuites `q→o` (~0 bits). |
| `y` | 16 057 | **0,833 b** | suivi de `$` **88,2 %** | Quasi-marqueur de fin de mot. |
| `c` | 12 195 | **0,941 b** | suivi de `h` **82,8 %**, `t` 7,5 %, `k` 7,3 %, `p` 1,6 % | Découpe le « banc » unique (`ch`, `cth`, `ckh`, `cph`, `cfh`). |
| `i` | 11 016 | **1,496 b** | précédé de `a` 56,9 % / `i` 39,9 % ; suivi de `n` **51,6 %** / `i` **39,9 %** / `r` 5,8 % | Éclate les suites de jambages + crochet final en 2–4 caractères. |
| `d` | 11 839 | 1,795 b | suivi de `y` 54,0 %, `a` 31,1 % | Couplage fort avec `-dy` (B) et `da-` (A/B). |
| `e` | 18 038 | 2,567 b | suivi de `d` 26,7 %, `e` 25,7 %, `y` 20,7 %, `o` 15,9 % | Suites de courbes `e/ee/eee` et noyaux `ed/ey`. |

Les chiffres sur `IT2a-n.txt` sont quasi identiques (`H(next|'q') = 0,214 b`, `H(next|'c') = 0,973 b`, `H(next|'i') = 1,486 b`, `H(next|'y') = 0,856 b`).

**Lacune C2 — Corruption silencieuse par le parseur (`voynich_20261028/analyse.py`) :**  
Dans l'ensemble des 5 385 loci de `ZL3b-n.txt`, on recense :
- **446 ligatures `{...}`** (107 types, 433 tokens bruts), concentrées en **Main 1 (`202/446 = 45,3 %`)** contre Main 2 (`95`), Main 3 (`87`), Main 4 (`53`), Main 5 (`9`). Principaux types : `{ikh}` (36), `{ckhh}` (28), `{ch'}` (28), `{cthh}` (27), `{ith}` (25), `{ck}` (24), `{ct}` (18), `{oh}` (13), `{cto}` (10), `{cphh}` (10), `{c@133;h}` (10), `{c@132;h}` (9).
- **182 glyphes rares `@NNN;`** (89 types), concentrés à **57,7 % en Main 1 (`105/182`)**, remplacés par `?` et **intégralement écartés** de `r["clean"]`.
- **106 apostrophes `'` et 817 alternatives `[a:b]`** (réduites silencieusement à `a`).
- **Conséquence vérifiée (`/tmp/exp4_deep_checks.py`) :** lorsque `analyse.py` supprime `{` et `}`, **237 des 241 occurrences de `h` isolé (`98,3 %`)** en segmentation paléographique `S4` et **76 des 76 tokens anormaux contenant `i[ktpf]h` (`100,0 %`)** sont de purs artefacts de ligatures (`{ckhh}`, `{cthh}`, `{ikh}`, `{ith}`) démembrées ! `IT2a-n.txt` gomme ces phénomènes (0 ligature, 0 alternative, 2 weirdos).

### 1.3 Cascade de re-segmentation paléographique et par traits (`ZL3b-n`, `IT2a-n` et contrôles)

Neuf représentations ont été évaluées sur la prose `P*` (`/tmp/exp1_eva_resegmentation.py`) :
- `S0_EVA` : lettres EVA `[a-z]`.
- `S1_BENCHES` : fusion de `cth|ckh|cph|cfh|ch|sh`.
- `S2_RUNS` : + `iii|ii`, `eee|ee` (équivalent `SIGNES` de S73/S80/S97).
- `S3_RUNS_QO` : + `qo`.
- `S4_PALEO_MINIM` : + minims+crochet (`i{1,3}[nrlm]`, proche d'un inventaire paléographique v101/Currier).
- `S5_PALEO_AMINIM` : + complexes `a`-minims (`ai{1,3}[nrlm]`, `a[nrlm]`).
- `S6_PALEO_COMPOUND` : + finales composées en `e*dy`, `e*y`, `dy`.
- `S7a_STRUCT_CLASSES` : 10 classes structurales grossières (`BG`, `B`, `G`, `QO`, `E`, `V`, `M`, `YD`, `C`, `X`).
- `S7b_TRAIT_DECOMP` : décomposition fine par traits graphiques (`sh → BENCH+PLUME`, `k/t/p/f → {G2,G1}×{LOOP,FLAT}`, `c[ktpf]h → BENCH+{G2,G1}×{LOOP,FLAT}`, `e → CURVE`, `i → MINIM`).

**Tableau 1 — Cascade complète sur `ZL3b-n` prose (`N = 34 780`, `V = 6 983`, `H(W) = 10,20` bits) vs contrôles :**

| Représentation / Corpus | `\|U\|` | `Len` | `SD` | `V/M` | `Skw` | `H1` | `H2_in` | `H2_wb` | `H3_wb` | `H2/H1` | `B2/w` | `B3/w` | `PosSD` | `OrdC` | `Mono%` | `4Bnd%` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ZL S0_EVA` | 25 | 4,99 | 1,79 | 0,64 | +0,03 | 3,866 | 2,066 | 2,107 | 1,871 | 0,545 | 12,62 | 11,21 | 0,244 | 0,864 | 28,1 | 45,1 |
| `ZL S1_BENCHES` | 31 | 4,46 | 1,64 | 0,61 | +0,16 | 3,881 | 2,205 | 2,234 | 2,031 | 0,576 | 12,20 | 11,09 | 0,245 | 0,878 | 34,0 | 51,7 |
| `ZL S2_RUNS` | 35 | 4,20 | 1,48 | 0,52 | +0,17 | 4,039 | 2,315 | 2,304 | 2,121 | 0,570 | 11,98 | 11,03 | 0,247 | 0,873 | 38,6 | 55,2 |
| `ZL S3_RUNS_QO` | 36 | 4,05 | 1,39 | 0,48 | +0,21 | 4,088 | 2,379 | 2,345 | 2,182 | 0,574 | 11,85 | 11,02 | 0,245 | 0,868 | 38,4 | 50,0 |
| `ZL S4_PALEO_MINIM` | 47 | 3,87 | 1,35 | 0,47 | **+0,30** | 4,043 | **2,529** | 2,432 | 2,261 | 0,602 | 11,84 | 11,00 | 0,253 | **0,857** | **47,8** | 58,6 |
| `ZL S5_PALEO_AMINIM` | 58 | 3,51 | 1,41 | 0,56 | **+0,30** | 4,119 | **2,819** | 2,613 | 2,424 | 0,634 | 11,79 | 10,93 | 0,259 | **0,852** | **50,2** | **66,0** |
| `ZL S6_PALEO_COMPOUND` | 65 | 3,10 | 1,24 | 0,49 | **+0,56** | 4,457 | **3,291** | 2,827 | 2,650 | 0,634 | 11,60 | 10,87 | 0,258 | **0,833** | **55,2** | 60,4 |
| `ZL S7a_STRUCT_CLASSES` | 10 | 3,87 | 1,35 | 0,47 | +0,30 | 2,903 | 1,798 | 1,936 | 1,722 | 0,667 | 9,42 | 8,38 | 0,276 | 0,813 | 39,5 | 44,2 |
| `ZL S7b_TRAIT_DECOMP` | 27 | 5,16 | 1,97 | 0,75 | +0,05 | 3,903 | 1,997 | 2,016 | 1,833 | 0,517 | 12,41 | 11,29 | 0,240 | 0,868 | 22,5 | 44,7 |
| *`ZL_A` `S4_PALEO_MINIM`* | 46 | 3,66 | 1,35 | 0,50 | +0,44 | 4,006 | 2,575 | 2,483 | 2,304 | 0,620 | 11,58 | 10,74 | 0,257 | 0,841 | 46,2 | 56,3 |
| *`ZL_B` `S5_PALEO_AMINIM`* | 56 | 3,58 | 1,42 | 0,56 | +0,22 | 4,095 | 2,626 | 2,468 | 2,285 | 0,603 | 11,30 | 10,46 | 0,243 | **0,876** | **59,3** | **64,9** |
| *`IT_B` `S5_PALEO_AMINIM`* | 53 | 3,64 | 1,37 | 0,52 | +0,23 | 4,099 | 2,642 | 2,475 | 2,276 | 0,604 | 11,47 | 10,55 | 0,243 | **0,874** | **59,7** | **64,4** |
| **Latin Pline** (brut) | 25 | 5,85 | 2,60 | 1,16 | +0,37 | 4,012 | 3,217 | 3,363 | 2,788 | **0,838** | **23,04** | **19,10** | 0,326 | **0,637** | **12,4** | **17,7** |
| **Latin Apulée** (brut) | 24 | 6,25 | 2,68 | 1,15 | +0,27 | 3,999 | 3,222 | 3,348 | 2,842 | **0,837** | **24,26** | **20,59** | 0,322 | **0,640** | **8,2** | **11,2** |
| **Italien Manzoni** (brut) | 25 | 4,58 | 2,69 | 1,57 | +0,74 | 4,003 | 2,982 | 3,125 | 2,647 | **0,781** | **17,45** | **14,78** | 0,322 | **0,664** | **21,9** | **24,1** |
| **Anglais Austen** (brut) | 26 | 4,35 | 2,41 | 1,34 | +1,06 | 4,187 | 3,178 | 3,301 | 2,565 | **0,788** | **17,65** | **13,72** | 0,337 | **0,684** | **26,2** | **36,9** |
| **Timm-Schinner** `S4` | 42 | 3,75 | 1,29 | 0,44 | +0,89 | 3,916 | 2,453 | 2,405 | 2,168 | 0,614 | 11,44 | 10,31 | 0,287 | 0,821 | 55,3 | 60,1 |

*Légende : `V/M` = variance/moyenne de longueur ; `H2_in` = `H(u_t|u_{t-1})` intra-mot ; `H2_wb`/`H3_wb` = avec frontières `^/$` ; `B2/w = (Len+1)·H2_wb`, `B3/w = (Len+1)·H3_wb` (bits totaux par mot) ; `OrdC` = fraction de co-occurrences de paires `(u,v)` suivant l'ordre dominant ; `Mono%` = % de tokens (`L≥2`) strictement non décroissants lorsque les unités sont triées par position moyenne ; `4Bnd%` = idem sur 4 quartiles de masse positionnelle.*

### 1.4 Quatre résultats décisifs de la re-segmentation (Constat C1)

1. **Ce qu'EVA crée artificiellement :**
   - **Une large fraction de la « faible `h2` » :** en `S4_PALEO_MINIM` (`47` unités), `H2_in` monte déjà de `+0,463 b` (`2,066 → 2,529`) ; en `S5` (`58` unités), de `+0,753 b` (`2,819`) ; en `S6` (`65` unités), `H2_in = 3,291 b` **dépasse le latin (`3,22`) et l'italien (`2,98`)**. Toute affirmation tirée de `h2 ≈ 2,07` sans normaliser par `H1` ou par la longueur est donc contaminée par EVA.
   - **La symétrie « binomiale » des longueurs de mots :** en EVA brut, l'asymétrie vaut `+0,03` (`-0,01` en Currier B), un trait souvent cité comme quasi-symétrique. Dès `S4`/`S5`/`S6`, l'étalement des suffixes composés disparaît et la distribution devient nettement **asymétrique à droite (`Skw = +0,30` à `+0,58`)**, comme dans les langues naturelles — mais sa **sous-dispersion** (`Var/Mean = 0,45–0,56`, contre `1,15–1,57` dans les langues naturelles) reste intacte.
   - **Une partie de l'écart de `T` dans P27 aux longueurs courtes (`/tmp/exp4_deep_checks.py`) :** pour `L = 3, 4`, `T_cond` remonte en `S4`/`S5` à `1,81–2,17` (A) et `1,73–2,30` (B), proche de l'italien (`1,16–1,95`) et de l'anglais (`1,13–1,90`).

2. **Ce qu'EVA ne crée PAS — et ce qu'il masquait partiellement :**
   - **L'information totale par mot (`B3/w`) est quasi invariante et reste basse :** `11,21 b/mot` en `S0_EVA` → `11,00` (`S4`) → `10,93` (`S5`) → `10,87` (`S6`) → `11,29` (`S7b`), contre **`19,10–20,59` (latin), `14,78` (italien) et `13,72` (anglais)**.
   - **Le rapport normalisé `H2/H1` plafonne à `0,602–0,634`** (contre `0,781–0,838` en langues naturelles) et **`I_pos = H_uni(L) - H_pos(L)`** (bits expliqués par le seul rang dans le mot) reste **double des langues naturelles** même en `S4`/`S5` : `0,78–1,11 b` (A) et `1,00–1,24 b` (B) pour `L = 3..6`, contre `0,39–0,42 b` (latin) et `0,47–0,65 b` (italien/anglais).
   - **La grammaire à slots se *renforce* sous re-segmentation paléographique :** loin de s'effondrer lorsqu'on supprime `c→h`, `q→o` et `a→i→n`, la cohérence d'ordre `OrdC` reste à **`0,852–0,857`** (`0,876` en Currier B, contre `0,637–0,684` en langues naturelles) et la **couverture strictement monotone `Mono%` double**, de `28,1 %` (`S0`) à `47,8 %` (`S4`), `50,2 %` (`S5`, **`59,3 %` en B**, **`59,7 %` sur `IT_B`**) et `55,2 %` (`S6`), contre `8,2–26,2 %` en langues naturelles. Une grammaire paléographique minimale à **4 slots** (`PRE? CORE? NUC? CODA{0,2}` sur `S4`) couvre `72,4 %` des tokens (`73,7 %` en B), quasi autant que la grille EVA à 12 slots de `fabriquer2.py` (`75,8 %` en 1 passe).
   - **Dépendance début→fin (vérification de S132) :** `I(first_unit; last_unit | L ≥ 3)` vaut `0,124 → 0,144 → 0,107 b` en A et `0,092 → 0,101 → 0,111 b` en B (`S0 → S4 → S5`) : le couplage reste stable et modéré (inférieur au latin `0,200 b`, à l'italien `0,276 b` et à Timm `0,296 b`).

3. **Découverte latérale : pourquoi `Mono%` global (`28,1 %`) est inférieur à A (`39,4 %`) et à B (`46,5 %`) séparément (`/tmp/exp4_deep_checks.py`) :**  
   Trois lettres majeures **changent de slot moyen entre Currier A et Currier B** :
   - `d` : `pos_A = 0,307` (initiale `daiin/dar`) → `pos_B = 0,613` (`+0,306`, coda `-edy/-dy`) ;
   - `l` : `pos_A = 0,850` (coda `chol/shol`) → `pos_B = 0,614` (`-0,236`, pré-noyau `olchedy/lkaiin`) ;
   - `o` : `pos_A = 0,448` (noyau `chol/chody`) → `pos_B = 0,260` (`-0,188`, préfixe `qo-/ok-/ot-`).  
   Mélanger A et B dans une seule grille de slots brise donc deux paramétrages positionnels distincts d'un même alphabet.

4. **Décomposition par traits (`S7b_TRAIT_DECOMP`) :** éclater `sh` en `BENCH+PLUME` et `k/t/p/f` en `{G1,G2}×{LOOP,FLAT}` abaisse `H2_in` à `1,997` et `Mono%` à `22,5 %` (par répétition des traits de boucle/pied dans plusieurs slots) tout en conservant exactement `B3/w = 11,29 b/mot`. Elle ne révèle aucun niveau phonémique caché.

---

## 2. Recherche systématique de « pierres de Rosette orthographiques » inter-mains

### 2.1 Une lacune avérée du dépôt (Constat C4)

Une recherche systématique sur tous les scripts `.py` du dépôt montre qu'**aucune étude n'a exploité le champ `$H=1..5` (mains de Lisa Fagin Davis)** pour comparer les profils de glyphes, extraire des paires minimales directionnelles ou tester des transducteurs orthographiques inter-mains hors-échantillon.
- **S128** (`/agent/repos/voynich-research/research/2026-12-15-signes-au-choix/RAPPORT.md`) conditionnait explicitement ses proportions *à l'intérieur de chaque page*, ce qui rend sa méthode **structurellement aveugle** à une substitution systématique entre le Scribe X (page A) et le Scribe Y (page B).
- **S144** n'a mesuré que le contraste d'encre sur l'image de `f115r` ; **S146/S147** se sont limités au cahier 20 (Main 3) ; **P41** au folio `f57v` ; **S96/S107** aux copies de blocs longs.

Or les métadonnées de `ZL3b-n.txt` et `IT2a-n.txt` offrent un **plan factoriel naturel (`Main × Section × Currier`)** permettant de démêler effet scribe, effet sujet/section et effet Currier A/B :
- **Même section `I=H` (Herbier), 4 mains différentes :** `H1` (A, 7 938 tok), `H2` (B, 2 343), `H5` (B, 578), `H3` (B, 532) ;
- **Même main `H3`, même section `I=S`, mais Currier A vs B :** `H3_S_A` (`f58r` 376 tok + `f58v` 371 tok = **747 tok**) contre `H3_S_B` (22 folios, **10 692 tok**) ;
- **Même main `H4`, même section `I=C` :** `H4_C_B` (`fRos`, **526 tok**) contre `H4_C_?` (`f67v2–f70r2`, **875 tok**) ;
- **Même main, sections différentes :** `H1` Herbier (`H1_H_A`) vs Pharma (`H1_P_A`, 2 302 tok) ; `H2` Herbier vs Bio (`H2_B_B`, 6 226) vs Texte (`H2_T_B`, 1 782) vs Cosmo (`H2_C_B`, 615) ;
- **Changement de main en milieu de page :** `f115r` (`$H=@`, 459 tok, Main 2 L1–12 → Main 3 L19–45).

### 2.2 Profils orthographiques croisés : le « mur `ed/d` » indépendant du scribe

**Tableau 2 — Ratios orthographiques diagnostiques par cellule `(Main, Section, Currier)` sur `ZL3b-n.txt` (répliqués sur `IT2a-n.txt`) :**

| Cellule | Tok (`ZL`) | `sh/ch` | `t/(k+t)` | `cth/bG` | `ee/e+` | `iin/i+n` | `dy/y$` | **`ed/d` (`ZL` / `IT`)** | `ol/al` | `o/(o+e)` | `qo%` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`H1_H_A`** | 7 938 | 24,6 % | **47,2 %** | **70,9 %** | 29,3 % | 83,7 % | **19,1 %** | **0,5 % / 0,5 %** | 83,1 % | 77,5 % | 8,8 % |
| **`H1_P_A`** | 2 302 | 28,7 % | **19,7 %** | **35,0 %** | 29,4 % | 82,5 % | **27,6 %** | **2,3 % / 2,5 %** | 85,1 % | 62,1 % | 12,2 % |
| **`H3_S_A`** (`f58r/v`) | 747 | 32,0 % | 37,1 % | 25,0 % | 24,2 % | 79,5 % | **19,1 %** | **5,1 % / 5,1 %** | 29,4 % | 68,7 % | 13,3 % |
| `H2_H_B` | 2 343 | 27,0 % | 29,0 % | 31,2 % | 21,9 % | 77,7 % | **58,1 %** | **36,4 % / 35,5 %** | 54,4 % | 53,0 % | 8,9 % |
| `H2_B_B` | 6 226 | **42,6 %** | 30,0 % | 37,9 % | 28,0 % | **45,6 %** | **56,5 %** | **69,2 % / 69,0 %** | 64,7 % | 41,3 % | 24,4 % |
| `H2_T_B` | 1 782 | 38,2 % | 41,1 % | 46,7 % | 26,7 % | 68,0 % | 50,6 % | **42,5 %** | 49,5 % | 55,0 % | 15,5 % |
| `H3_H_B` | 532 | 30,0 % | 38,1 % | 42,1 % | 23,7 % | 67,5 % | 55,3 % | **30,7 %** | 50,9 % | 64,3 % | 13,2 % |
| **`H3_S_B`** | 10 692 | **25,7 %** | 34,6 % | 36,7 % | **39,3 %** | 62,1 % | **48,1 %** | **57,3 % / 57,7 %** | 47,3 % | 48,2 % | 16,8 % |
| `H5_H_B` | 578 | 27,5 % | 39,4 % | 41,9 % | 24,4 % | 73,3 % | **60,6 %** | **39,9 % / 38,1 %** | 37,7 % | 45,5 % | 9,3 % |
| `H5_T_B` | 293 | **46,5 %** | 24,2 % | 64,3 % | 20,9 % | 100,0 % | 55,8 % | **30,8 %** | 67,4 % | 48,4 % | 15,0 % |
| **`H4_C_B`** (`fRos`) | 526 | 24,0 % | 44,5 % | 20,0 % | 29,0 % | 80,0 % | **62,0 %** | **33,5 %** *(abs. IT)* | 39,7 % | 75,2 % | **2,1 %** |
| `H4_Z_?` | 1 286 | 30,2 % | 56,3 % | 52,0 % | 36,3 % | 88,3 % | 30,4 % | 25,5 % / 23,2 % | 33,7 % | 62,1 % | **1,2 %** |
| `H4_A_?` / `H4_C_?` | 872 / 875 | 19–21 % | 39–43 % | 50–61 % | 33–38 % | 77–85 % | 30 % | 9,1–10,7 % | 43–59 % | 60–62 % | **2,7–3,8 %** |

**Décomposition factorielle des distances (JSD sur unités paléographiques `S4` et cosinus lexical) :**
- **Même main, section différente** (8 paires) : `JSD = 0,1419`, `cos = 0,6498`.
- **Même section, même Currier B, main différente (effet scribe pur, 5 paires)** : `JSD = 0,1652`, `cos = 0,5751` — mais notons que `H2_H_B` est **plus proche de `H3_H_B` (`JSD = 0,1139`, `cos = 0,6954`) et de `H5_H_B` (`0,1386`, `0,6719`)** que de `H2_B_B` écrit par la **même Main 2** (`0,1715`, `0,5902`).
- **Même section, Currier différent (A vs B, 4 paires)** : `JSD = 0,1908`, `cos = 0,4656`, y compris au sein de la **seule Main 3** (`H3_S_A` vs `H3_S_B` : `JSD = 0,1855`, `cos = 0,5460`).

**Quatre conséquences majeures :**
1. **Le mur `ed/d` (0,5–5,1 % en A contre 30,7–69,2 % en B) n'est PAS une habitude de scribe :** la Main 3 passe de `5,1 %` (`f58r/v`) à `57,3 %` (Quire 20), et la Main 4 passe de `9,1–10,7 %` (`f67–70`) à `33,5 %` (`fRos`). Réciproquement, quatre mains distinctes (`H2, H3, H4, H5`) adoptent toutes `ed/d > 30 %` et `dy/y$ = 48–62 %` en Currier B.
2. **Une mutation orthographique massive existe *à l'intérieur de la Main 1* entre Herbier A et Pharma A :** dans la même Main 1, `t/(k+t)` chute de `47,2 % → 19,7 %`, `cth/(cth+ckh)` de `70,9 % → 35,0 %`, `ch` de `10,8 % → 6,4 %` et `e` double (`3,7 % → 8,4 %`). De même, dans la Main 2, `iin/(in+iin+iiin)` passe de `45,6 %` en Bio à `77,7 %` en Herbier (`-ain` vs `-aiin` est donc piloté par la section, pas seulement par la main).
3. **Le changement de main en milieu de page sur `f115r` (`H2 → H3`) produit un décalage mesurable dans la direction attendue :** lignes 1–12 (`H2`, `n=128`) : `-edy = 21,1 %`, `-ey = 3,9 %`, `t/kt = 42,0 %` ; lignes 19–45 (`H3`, `n=268`) : `-edy = 12,7 %`, `-ey = 11,6 %` (3× plus élevé), `t/kt = 28,1 %`, `-aiin = 9,3 %` (`JSD(H3) = 0,129` contre `JSD(H2) = 0,171`).
4. **Le « mystère `qo-` de la Main 4 » est un biais de genre (Prose vs Étiquettes) :** le contrôle `/tmp/exp4_deep_checks.py` révèle que `qo-` s'effondre dans les étiquettes/textes circulaires de **toutes les mains** (`H1 : 9,37 % → 0,22 %`, `H2 : 19,14 % → 4,29 %`, `H3 : 16,13 % → 0,00 %`, `H4 : 5,88 % → 1,69 %`) tandis que `o-` nu double à `35,9–48,2 %`. Comme `85 %` des tokens de la Main 4 sont des étiquettes/cercles (`3 076 / 3 620`), l'effet de genre explique l'essentiel de son déficit apparent en `qo-` (avec un résidu modéré en prose `H4 : 5,88 %`).

### 2.3 Fouille non supervisée de règles de substitution et validation hors-échantillon (folios disjoints)

Le script `/tmp/exp2_interhand_rosetta.py` a extrait toutes les paires de mots `(P+u+S, P+v+S)` enrichis dans X vs Y (ratio `≥ 2,0`, `cnt ≥ 3`), mesuré l'asymétrie directionnelle `fwd / (fwd + rev)` et son test binomial exact, puis validé les règles candidates comme **transducteurs déterministes sur folios tenus à part** (folios pairs vs impairs, `/tmp/exp2_interhand_rosetta.py` et `/tmp/exp4_deep_checks.py`).

**Tableau 3 — Synthèse des règles asymétriques découvertes et tests hors-échantillon :**

| Contraste `(X → Y)` | Règles les plus asymétriques (`fwd/rev`, `p`) | Exemples phares (`c_X → c_Y`) | Validation hors-échantillon (`Δcos`, `Δtok_hit` ; inverse) | Verdict |
|---|---|---|---|---|
| **`H1_H_A → H2_H_B`** *(même section Herbier, A→B)* | `ol→edy` (15/0, `6e-5`), `or→edy` (13/0, `2e-4`), `Ø→ed` (11/0, `1e-3`), `o→a` (11/0, `1e-3`), `o→e` (9/0, `4e-3`) *(en `H1_all→H2_all` : `ol→edy` 35/0, `p=5,8e-11`)* | `chol(217)→chedy(47)`, `shol(102)→shedy(29)`, `chor(149)→chedy(47)`, `dor(36)→dar(40)`, `okol(22)→okal(16)` | **`{-ol,-or}→-edy` : `cos 0,460 → 0,630` (`+0,170` !), `hit +4,63 pp`** (`rev: -0,0001`). En revanche, **`o→e` global : `Δcos = -0,110`**, `hit -18,6 pp` ! | **Décalage paradigmatique suffixal réel**, PAS un chiffrement lettre-à-lettre. |
| **`H3_S_A → H3_S_B`** *(même main H3, A→B)* | Faible effectif `H3_S_A` (`n=747`), pas de règle `≥5` paires à `asym≥0,72` | — | **`-ol→-edy` : `Δcos = +0,0421`** (`rev: -0,0037`) ; `o→e` global : `-0,2273`. | Confirme le même mécanisme A→B intra-main. |
| **`H1_H_A → H1_P_A`** *(même main H1, Herbier→Pharma)* | `ch→e` (15/0, `6e-5`), `tch→ke` (14/0, `1e-4`), `ch→ee` (11/0, `1e-3`) | `otchol(25)→okeol(31)`, `qotchy(47)→qokey(11)`, `qokchy(39)→qokeey(21)` | **`tch→ke & kch→ke & cth→ckh` : `Δcos = +0,0205`, `hit 51,5 % → 56,3 %` (`+4,80 pp`)**. | Variation **intra-scribe** (registre/sous-dialecte A1→A2). |
| **`H2_B_B → H3_S_B`** *(inter-main pur en B)* | `Ø→ch` (9/0, `4e-3`), `Ø→ee` (11/1, `6e-3`), `yt→lk` (7/0, `0,016`), `sh→ch` (6/0, `0,031`), `y→o/l` init. (5–6/0) | `ytaiin(19)→lkaiin(39)/otaiin(79)`, `ykaiin(25)→lkaiin(39)`, `oky(34)→okeey(97)`, `qokshedy(9)→qokchedy(30)` | **Toute substitution globale de lettre dégrade le cosinus** (`-0,008` à `-0,297`). Les règles initiales ciblées (`y→o/l` avant `k/t`) n'apportent que `+0,001 à +0,003` (`+0,2–0,3 pp`). | **Pas de pierre de Rosette inter-mains** (`H2` et `H3` partagent déjà `cos = 0,753` et `hit = 82,7 %`). |
| **`H2_H_B vs H3_H_B` & `H5_H_B`** *(même Herbier B)* | Aucune règle asymétrique à `n≥5`, `asym≥0,72` | — | Profils distributionnels quasi identiques (`sh: 0,977`, `e: 0,972`, `o: 0,927`). | Même orthographe de base en Herbier B. |
| **`H3_S_B → H4_all`** *(Prose B → Astro/Zodiac)* | `qo→o` / `q→Ø` (21/0, `p=9,5e-7`), `Ø→o` (15/1), `ed→Ø` (9/0) | `qokey(40)→okey(11)`, `qoky(29)→oky(11)`, `qotey(11)→otey(14)` | **`init qo→o` : `Δcos = +0,0136`, `hit 47,4 % → 56,7 %` (`+9,33 pp`, inverse `-11,52 pp`)**. | **Effet de genre (étiquettes sans `qo-`)**, non spécifique à H4. |

**Contrôle distributionnel par vecteurs de contexte `(gauche, droite)` (`/tmp/exp2_interhand_rosetta.py`) :** entre `H2_B_B` et `H3_S_B`, chaque glyphe majeur est son propre meilleur correspondant inter-mains (`in: 1,000`, `qo: 0,994`, `sh: 0,982`, `r: 0,981`, `ch: 0,974`, `ee: 0,957`, `t: 0,952`, `l: 0,951`). Les seules quasi-équivalences contextuelles (`cos ≥ 0,90`) sont des **familles paradigmatiques déjà internes à chaque main** : `{in, iin, iiin, m, ir, n}` (`0,995–1,000`), `{ch, sh, ckh, cth, cph, cfh}` (`0,86–0,97`), `{k, t}` / `{p, f}` (`0,91–0,95`), `{g, y}` (`0,89–0,95`). **Conclusion sur l'objectif 2 :** la piste d'une « pierre de Rosette » de substitution alphabétique entre mains de Davis est **réfutée (Piste faible / fausse piste, C7)** ; en revanche, la stratification factorielle `(Main × Section × Currier)` et le transducteur paradigmatique `{-ol,-or}→-edy` (`+0,170` cosinus hors-échantillon) constituent une **lacune évidente (C4)** que le dépôt n'avait jamais formalisée.

---

## 3. Ambiguïté des espaces, `qo-`, potences, finales de ligne et banc de re-tokenisation

### 3.1 Anatomie des demi-espaces `,` vs espaces francs `.` (Constat C6)

Dans la prose `P*` de `ZL3b-n.txt`, on compte **27 115 espaces francs `.`** et **2 398 demi-espaces `,` (`8,13 %`)**, taux remarquablement stable entre les mains de prose (`H1: 8,70 %`, `H2: 7,72 %`, `H3: 8,23 %`, `H5: 8,04 %` ; plus bas en `H4: 4,59 %`).

- **Preuve lexicale hors-échantillon (autres folios `!= F`, `/tmp/exp3_spaces_retokenization.py`) :**
  - Pour les demi-espaces `A,B` (`N = 2 398`), la forme soudée `AB` est un mot attesté dans d'autres folios dans **`41,33 %`** des cas (**`28,07 %`** avec `≥ 3` occurrences), contre seulement **`5,69 %`** (`2,69 %` à `≥ 3`) pour les espaces francs `A.B` (`N = 27 115`) — soit un rapport de **7,3× (10,4× à `≥ 3`)**.
  - **À longueur strictement contrôlée (`len(AB) ≤ 7`)**, l'écart reste massif : `60,03 %` (`43,19 % ≥ 3`, `n = 1 461`) pour `,` contre `31,31 %` (`16,76 % ≥ 3`, `n = 3 932`) pour `.`.
- **Signature graphique très localisée (lift sur `.`) :** les demi-espaces se concentrent après les glyphes à terminaison ouverte ou ronde `o, l, r, s, d` : `'o,a'` (**12,62×**), `'o,k'` (**11,41×**), `'o,r'` (**10,36×**), `'d,a'` (**9,62×**), `'o,l'` (**9,22×**), `'l,k'` (**8,63×**), `'o,d'` (**7,00×**), `'s,a'` (**5,95×**), `'l,a'` (**5,74×**), `'r,a'` (**4,43×**, 1er par effectif : 239 occ.).
- **Désaccord ZL vs IT2a-n sur 1 324 loci strictement alignés en caractères :** `IT` coupe `64,9 %` des `,` et en soude `35,1 %`, mais de façon fortement **dépendante du digramme** (`IT` soude **92,9 %** de `o,t`, **90,0 %** de `t,c`, **73,5 %** de `o,l`, **66,7 %** de `o,s`, **58,6 %** de `o,k`) et **de la main** (`IT` soude `41,9 %` en H1 contre `27,7 %` en H2 et `15,0 %` en H5).
- **Continuum physique de coupure :** les mêmes éléments courts oscillent librement entre forme soudée, demi-espace et espace franc : `s.aiin` (27×) / `s,aiin` (28×) / `saiin` (114×) ; `or.aiin` (28×) / `or,aiin` (25×) / `oraiin` (30×) ; `ol.chedy` (16×) / `ol,chedy` (6×) / `olchedy` (35×) ; `ol.shedy` (16×) / `ol,shedy` (8×) / `olshedy` (21×). À l'inverse, `qo` n'est presque jamais coupé de son radical (`14×` en `A,B`, absent du top 12 de `A.B`).

### 3.2 Statut de `qo-` : allomorphe contextuel de `o-` en prose continue (Constat C6)

1. **Position :** `5 111` tokens `qo-` en prose (`15,19 %`) ; seulement **31 `q` non initiaux (`0,60 %`)**, qui sont manifestement des collisions de mots non espacés (`oqokain`, `chedyqokam`, `okeedyqol`, `oksheyqolkeey`, `ysheeyqorar`).
2. **Détachabilité :** ôter `qo-` laisse un radical `X` attesté pour `92,6 %` des tokens (`58,8 %` des types) ; ôter le seul `q-` laisse un mot `oX` attesté pour **`92,4 %` des tokens (`54,1 %` des types)**.
3. **Hiérarchie universelle de sandhi trans-frontière sur 96 radicaux appariés (`qoX` et `oX` tous deux `≥ 5` occ., `/tmp/exp3_spaces_retokenization.py`) :**

| Finale du mot précédent | `P(mot suivant commence par qo)` | **Apparié `qoX / (qoX + oX)` (toutes mains)** | `H1` | `H2` | `H3` | `H4` | `H5` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `-y` | 27,6 % (3 338/12 092) | **66,6 %** (2 606/3 910) | 57,1 % | 71,0 % | 64,5 % | 36,7 % | 61,4 % |
| `-d` | 21,8 % (90/413) | **61,3 %** (65/106) | 53,3 % | 57,9 % | 61,7 % | — | — |
| `-o` | 7,5 % (79/1 052) | **57,5 %** (46/80) | 56,7 % | 61,5 % | 56,2 % | — | — |
| `-l` | 8,2 % (393/4 785) | **40,1 %** (291/725) | 35,4 % | 41,6 % | 41,5 % | — | 38,1 % |
| `-m` | 10,0 % (25/249) | **33,3 %** (15/45) | 33,3 % | 41,7 % | 27,8 % | — | — |
| `-n` | 7,5 % (371/4 917) | **25,6 %** (272/1 061) | 43,5 % | 19,3 % | 23,9 % | — | 7,7 % |
| `-r` | 5,2 % (243/4 679) | **24,3 %** (178/732) | 28,1 % | 24,3 % | 22,3 % | — | 13,3 % |
| `-s` | 3,3 % (30/913) | **18,8 %** (18/96) | 12,0 % | 25,0 % | 20,5 % | — | — |

4. **Synthèse sur `qo-` :** `qo-` est quasi absent des positions **sans contexte antérieur** (étiquettes `0,22–1,69 %`, initiale absolue de paragraphe `TOP_W0 : 3,9 %`), alors qu'il vaut `14,5 %` en début de ligne ordinaire et `16,4 %` en intérieur de ligne, et dépend fortement de la lettre finale du mot précédent dans **les cinq mains** (`{-y,-d,-o}` `58–67 %` ≫ `{-l}` `40 %` ≫ `{-n,-r,-s}` `19–26 %`). Retirer `q-` (`R3b_STRIP_q : qoX → oX`) abaisse à lui seul de **`22,5 %`** toute l'information mutuelle de frontière (`dMI_edge : +0,1870 → +0,1450`) tout en réduisant `V` de `-5,5 %` et l'`OOV` hors-échantillon de `-1,0 pp`. `q-` agit donc comme un **marqueur prothétique / allomorphe de liaison sur `o-` en prose suivie**, plutôt que comme une racine lexicale.

### 3.3 Potences `k/t/p/f` et `c[ktpf]h` : résolution de S81/S84 vs S146 et équivalence `pch/fch ↔ ke` (Constat C3)

L'audit structural par 9 positions (`/tmp/exp3_spaces_retokenization.py`, `/tmp/exp4_deep_checks.py`, `/tmp/exp4b_within_hand_controls.py`) montre deux comportements **radicalement distincts** pour `p/f` sur les lignes supérieures de paragraphe :

1. **En initiale de mot sur ligne supérieure (`TOP_W0` `N=365` et `TOP_W1+` `N=159`), `p/f` se comporte majoritairement comme un préfixe/ornement prothétique devant un mot ordinaire (`ch/o/sh`) :**
   - `81,9 %` des mots initiaux de paragraphe (`TOP_W0_INIT`) débutent par une potence nue (`p 44,4 %`, `t 22,9 %`, `k 10,3 %`, `f 4,3 %`), contre `6,0 %` en intérieur de ligne ordinaire.
   - **Test hors-échantillon (non-top lines d'autres folios) + contrôle sur `k/t` ordinaires :**
     - `TOP_W0` `p` (`N=333`, suivi de `o` 38 %, `ch` 38 %, `sh` 10 %, **`e ≈ 0 %`**) : **`DROP p → Ø` = 69,1 %** (`≥5 : 53,2 %`, `log2 = 3,255`) écrase `p→k` (`26,7 %`, `0,781`) et `p→t` (`36,0 %`, `0,912`) ; idem pour `TOP_W0` `f` (`59,4 %` vs `31,2 %`).
     - `TOP_W1+` `p` (`N=109`, suivi de `ch` 61 %, `o` 20 %) : **`DROP p → Ø` = 87,2 %** (`≥5 : 76,1 %`, `log2 = 5,278`) écrase `p→k/t` (`59,6–63,3 %`, `2,06–2,09`) ; idem `TOP_W1+` `f` (`84,0 %` vs `56–58 %`).
     - **Contrôle crucial :** sur des mots ordinaires commençant par `k` (`N=918`, suivi de `e` 35 %, `a` 26 %, `ch` 20 %), `raw` (`83,1 %`, `≥5 : 69,3 %`) **bat** `DROP k → Ø` (`77,6 %`, `61,7 %`). La victoire massive de `DROP` sur `p/f` initiaux n'est donc pas un pur biais de raccourcissement.

2. **En position MÉDIALE sur ligne supérieure (`TOP_MED`, `N=843` bare `p/f`), `p/f` est une substitution directe de `k` (`pa/fa ↔ ka/ta` et surtout `pch/fch ↔ ke`) :**
   - **Conservation de masse des potences médiales :** en `ORD_MED`, `p(0,2) + f(0,1) + k(8,7) + t(4,2) = 13,2 %` ; en `TOP_MED`, **`p(2,9) + f(0,9) + k(5,6) + t(4,0) = 13,4 %`** (`p+f` gagne `+3,5 pp`, `k` perd `-3,1 pp`).
   - **Absence totale de `pe`/`fe` et transfert `ke → pch/fch` (pour 1 000 mots, `/tmp/exp4b_within_hand_controls.py`) :**
     - `pe` = `0,0 → 0,1`, `fe` = `0,0 → 0,1` (**inexistants !**).
     - `ke` chute de `96,4 → 71,7` (**`-24,6 / 1000`**) et `ka` de `80,1 → 50,2` (**`-29,9 / 1000`**).
     - En face, **`pch` bondit de `2,4 → 56,7` (`+54,3 / 1000`)**, **`fch` de `0,6 → 13,3` (`+12,7 / 1000`)**, `pa` de `0,8 → 14,5` (`+13,7`), `fa` de `0,6 → 4,6` (`+4,0`), tandis que `kch` (`21,0 → 19,8`) et `tch` (`18,2 → 21,8`) restent stables !
   - **Preuve hors-échantillon à longueur strictement égale sur les `N = 484` mots à `[pf]ch` médial** (`qopchedy`, `opchedy`, `opchey`, `opchol`...) :

| Transformation testée (`N = 484`, folios disjoints non-top) | Attesté `≥ 1` | Attesté `≥ 5` | `mean log2(c+1)` |
|---|---:|---:|---:|
| `raw` (garder `pch/fch`) | 42,1 % | 17,4 % | 0,867 |
| `pch/fch → ch` (`DROP p/f`) | 59,9 % | 32,0 % | 1,480 |
| `pch/fch → kch` (substitution gallows simple) | 68,6 % | 48,3 % | 2,338 |
| `pch→kch, fch→tch` | 67,8 % | 48,8 % | 2,309 |
| `pch/fch → te` | 71,1 % | 47,7 % | 2,945 |
| `pch→ke, fch→te` | 76,2 % | 58,9 % | 3,668 |
| **`pch/fch → ke`** *(même longueur que `ch` !)* | **78,1 %** | **62,8 %** | **3,864** |

   - **Interprétation paléographique :** lorsque le panache supérieur de `p` ou `f` s'arque au-dessus d'une courbe `e`, soit EVA transcrit l'ensemble `p+e` comme `pch` (d'où `pe = fe = 0`), soit les scribes appliquent une règle graphique `ke → pch` sur les lignes supérieures disposant d'espace au-dessus. S146 n'avait aperçu qu'un fragment local (`pch` vs `kech` en Quire 20) ; le phénomène est **pan-manuscrit** et domine `kch` de `+14,5 pp` à `≥ 5` et `+1,53` en `log2(c+1)`.

### 3.4 Finales de ligne `-m/-g/-y` et test physique pré-dessin `<->` (Constat C5)

Pour la première fois, le comportement des finales a été comparé **intra-main** (évitant tout paradoxe de Simpson) entre quatre frontières physiques : `INTERIOR` (`N = 30 177`), `PRE_DRAW<->` (`N = 752`, immédiatement avant un dessin intrusif), `WRAP_END` (`N = 3 390`, fin de ligne avec renvoi) et `PARA_END<$>` (`N = 740`, fin de paragraphe) (`/tmp/exp4_deep_checks.py`, `/tmp/exp4b_within_hand_controls.py`).

**Tableau 4 — Glissements de finales intra-main (%) selon la frontière physique (`ZL3b-n` prose) :**

| Main / Frontière | `N` | `-am` | `-om` | `-g` | **`-m+-g`** | `-ar` | `-al` | `-aiin` | `-or` | `-ol` | `-edy` | `-ey` | `-dy` | `-y` nu |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **H1** `INTERIOR` | 8 576 | 0,7 | 0,6 | 0,1 | **1,6 %** | 3,9 | 2,4 | 11,0 | **12,1** | **17,0** | 0,1 | **9,9** | 5,1 | 15,8 |
| **H1** `PRE_DRAW<->` | 522 | 1,5 | 1,0 | 0,4 | **2,9 %** | 3,6 | 5,2 | 9,0 | **2,7** | **6,1** | 0,4 | **3,4** | **13,6** | **23,8** |
| **H1** `WRAP_END` | 1 250 | **6,4** | **3,0** | **3,4** | **13,4 %** | 5,3 | 5,1 | 15,1 | **2,6** | **4,6** | 0,2 | **2,3** | **11,4** | **19,4** |
| **H1** `PARA_END<$>` | 227 | 4,8 | 4,8 | 2,2 | **13,2 %** | 2,6 | 1,8 | 20,3 | 4,8 | 4,8 | 0,4 | 7,0 | 11,5 | 17,6 |
| **H2** `INTERIOR` | 9 449 | 0,4 | 0,0 | 0,0 | **0,5 %** | 8,2 | 5,4 | 8,8 | 4,4 | 9,0 | **21,9** | **11,3** | 6,2 | 9,7 |
| **H2** `PRE_DRAW<->` | 167 | **3,0** | 0,0 | 0,6 | **3,6 %** | **4,2** | 5,4 | **4,8** | 3,6 | 7,2 | **9,0** | **0,6** | **18,0** | **25,1** |
| **H2** `WRAP_END` | 1 067 | **12,3** | 1,6 | 1,5 | **15,9 %** | **4,5** | 5,4 | **6,2** | 3,1 | 6,5 | **9,5** | **3,9** | **9,9** | **21,9** |
| **H2** `PARA_END<$>` | 161 | 5,0 | 1,2 | 0,6 | **6,8 %** | 2,5 | 5,0 | 5,0 | 6,2 | 6,2 | **18,6** | **13,7** | 11,8 | 14,9 |
| **H3** `INTERIOR` | 10 552 | 0,6 | 0,1 | 0,0 | **0,8 %** | **9,0** | 6,8 | **12,4** | 3,6 | 5,9 | **14,0** | **13,3** | 5,2 | 8,1 |
| **H3** `WRAP_END` | 892 | **23,7** | 2,4 | 1,9 | **30,5 %** | **4,6** | 8,3 | **3,0** | 1,5 | 3,0 | **5,0** | **2,5** | **9,1** | **17,6** |
| **H3** `PARA_END<$>` | 294 | 7,5 | 0,3 | 0,0 | **8,5 %** | 3,7 | 4,4 | **14,3** | 3,7 | 2,7 | **14,6** | **7,8** | 6,1 | 18,0 |

**Trois découvertes nouvelles :**
1. **Loi universelle d'élision du `e` devant tout obstacle physique (`PRE_DRAW<->` ET `WRAP_END`) :** dans les trois mains, l'approche d'un dessin `<->` comme de la marge droite fait chuter `-edy` de `55–64 %` (`H2: 21,9→9,0/9,5 %` ; `H3: 14,0→5,0 %`) et `-ey` de `65–95 %` (`H1: 9,9→3,4/2,3 %` ; `H2: 11,3→0,6/3,9 %` ; `H3: 13,3→2,5 %`), compensés par un bond de `-dy` et `-y` nu — puis `-edy` et `-ey` **rebondissent aussitôt en `PARA_END<$>`** (`H2: 18,6 % / 13,7 %`, `H3: 14,6 % / 7,8 %`).
2. **Double nature de `-m/-g` selon la main :** l'effet `WRAP_END` vs `PARA_END` signalé par R7 (`24,6 %` vs `8,4 %` en B) est porté par **H2 (`15,9 % → 6,8 %`) et H3 (`30,5 % → 8,5 %`)**, mais **inexistant en H1 (`13,4 %` vs `13,2 %`), H4 (`21,1 %` vs `20,7 %`) et H5 (`24,4 %` vs `25,0 %`)**. Le test par longueur de ligne finale de paragraphe confirme que seul **H2** obéit strictement à la proximité de la marge droite (`≤4 mots : 4,8 %`, `5–6 mots : 1,8 %`, `≥7 mots : 12,7 %`), alors qu'en **H1 (`11,2 %`) et H3 (`8,7 %`)**, `-m/-g` reste élevé même sur des fins courtes `≤ 4` mots avec une demi-ligne vide !
3. **Contreparties exactes de `-m` :** l'appariement par radical (`am→aiin/ar/al`, `dam→daiin/dar`, `om→ol/or`) et le bilan de masse montrent que `-m` n'abrège pas uniquement `-iin/-in` : en **H3**, `-am` (`+23,1 pp`) compense surtout `-aiin` (`-9,4 pp`) et `-ar` (`-4,4 pp`), tandis qu'en **H1**, `-or/-ol` s'effondrent de **`-21,9 pp`** alors même que `-aiin` augmente (`11,0 % → 15,1 %`).

### 3.5 Banc d'essai de re-tokenisation (`R0..R7`) face aux contrôles calibrés (Constat C8)

Huit re-tokenisations de la prose `ZL3b-n` ont été comparées à des contrôles naturels de **taille appariée (`N = 33 642`)** sur `OOV%` inter-folios (pairs→impairs), `H2_wb`, `B2/w`, `dMI_edge` (excès sur mélange aléatoire) et **gain bigramme mot-à-mot hors-échantillon calibré** (lissage de Dirichlet optimisé sur grille `K`, strictement non négatif, `/tmp/exp3_spaces_retokenization.py`, `/tmp/exp4b_within_hand_controls.py`) :

| Variante / Contrôle | `N` | `V` | `Hpx%` | `OOV%` | `Len` (`S0`/`S4`) | `V/M` (`S0`) | `Skw` (`S0`) | `H2_wb` (`S0`) | `B2/w` (`S0`) | **Gain bigramme hors-éch.** | **`dMI_edge`** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `R0_BASE_split` | 33 642* | 6 841 | 67,9 | 16,8 | 5,00 / 3,87 | 0,64 | +0,03 | 2,103 | 12,62 | **+0,0357 b/mot** | **+0,1870 b** |
| `R1_MERGE_all_,` | 31 244 | 7 807 | 71,7 | **21,2** | 5,39 / 4,17 | 0,63 | +0,48 | 2,119 | 13,53 | — | +0,1564 b |
| `R2_SMART_,` (`AB≥2` hors-folio) | 32 915 | 6 832 | 68,1 | 16,9 | 5,11 / 3,96 | 0,58 | +0,08 | 2,102 | 12,85 | — | +0,1705 b |
| **`R3_DETACH_qo`** | 38 701 | **6 424** | 68,0 | **13,6** | 4,35 / 3,37 | 0,80 | +0,32 | 2,146 | 11,48 | +0,2594 b *(artefact `qo→X`)* | +0,4441 b |
| **`R3b_STRIP_q`** (`qoX→oX`) | 35 059* | **6 711** | — | **15,9** | — | — | — | — | — | +0,0390 b/mot | **+0,1450 b** |
| `R4_GLUE_procl` | 31 620 | 7 390 | 68,6 | **19,5** | 5,32 / 4,12 | 0,49 | +0,32 | 2,124 | 13,42 | — | +0,1677 b |
| **`R5_NORM_layout`** | 33 642 | **6 504** | **67,1** | **15,9** | 5,03 / 3,87 | 0,64 | +0,03 | 2,067 | 12,47 | +0,0350 b/mot | +0,1872 b |
| `R7_PAIR_2words` | 17 832 | 14 863 | **91,6** | **81,6** | 9,44 / 7,31 | 1,03 | -0,19 | **2,334** | 24,35 | — | +0,1910 b |
| **Latin Apulée** (`N=33 642`) | 33 642 | 13 259 | 65,8 | 35,7 | 6,25 | 1,15 | +0,26 | **3,348** | **24,26** | **+0,0686 b/mot** | +0,0728 b |
| **Italien Manzoni** (`N=33 642`) | 33 642 | **6 337** | 51,2 | **16,2** | 4,58 | 1,57 | +0,74 | **3,125** | **17,45** | **+0,4047 b/mot** | +0,0804 b |
| **Anglais Austen** (`N=33 642`) | 33 642 | 3 561 | 47,1 | 7,9 | 4,35 | 1,34 | +1,05 | **3,300** | **17,66** | **+0,6620 b/mot** | +0,0732 b |
| **Timm-Schinner** (`N=10 956`) | 10 956 | 2 282 | 54,1 | 18,0 | 4,72 / 3,75 | 0,53 | +0,26 | 2,078 | 11,88 | +0,0107 b/mot | +0,0469 b |

*\*Dans `exp4b`, le parseur corrigé de `<->` récupère 1 417 tokens contigus aux balises de dessin (`N = 35 059`, `V = 7 101`, `OOV = 16,9 %`, `H_uni = 10,583`).*

**Verdict chiffré sur la re-tokenisation :**
- **Aucune re-tokenisation simple ne rapproche le Voynich d'une langue naturelle.** Fusionner tous les `,` (`R1`) ou coller les proclitiques (`R4`) dégrade `V` et `OOV` ; fusionner deux mots consécutifs (`R7`, test direct d'une segmentation syllabique/demi-mots) provoque une explosion combinatoire (`91,6 %` hapax, `81,6 %` OOV) sans hisser `H2_wb` (`2,334` vs `3,125–3,348`).
- Seules deux opérations ciblées améliorent objectivement la cohérence lexicale : **`R3_DETACH_qo`** (`OOV -3,2 pp`, `V -6,1 %`) / **`R3b_STRIP_q`** (`OOV -1,0 pp`, `dMI_edge -22,5 %`) et **`R5_NORM_layout`** (`OOV -0,9 pp`, `V -4,9 %`).
- **Le paradoxe quantitatif central demeure intact :** à vocabulaire et `OOV` quasi identiques à l'italien de Manzoni (`V ≈ 7 101` vs `6 337`, `OOV = 16,9 %` vs `16,2 %`), le Voynich possède **11,3× moins de prévisibilité syntaxique mot-à-mot hors-échantillon (`+0,0357` vs `+0,4047` b/mot)** mais **2,3× plus de couplage de frontière caractère-à-caractère (`+0,1870` vs `+0,0804` b)**.

---

## 4. Comment vérifier ou réfuter chaque lacune (protocoles pré-enregistrables)

Conformément aux règles d'`AGENTS.md` (critères de falsification, contrôles positifs/négatifs, unités disjointes par bifeuillet) :

1. **Corriger le parseur de référence et re-mesurer sous `S4/S5` (C1 + C2) :**
   - *Protocole :* préserver les ligatures `{...}` comme unités atomiques (et non les éplucher), conserver `@NNN;` dans un canal dédié, et vérifier la stabilité des conclusions entre les deux branches `[a:b]` et entre `ZL3b-n`, `IT2a-n` et les éditions `GC2a-n` / `RF1b-e` (une fois acquises selon `sources/acquisition.json`).
   - *Falsification :* si les métriques clés du dépôt (P27, S97, S132, R7, R8B) changent de verdict sous `S4_PALEO_MINIM` avec ligatures préservées, les seuils EVA devront être requalifiés.

2. **Inspection paléographique directe de `pch/fch ↔ ke` (C3) :**
   - *Protocole :* échantillonner 50 paires `(ligne supérieure : qopchedy/opchedy/opchey ; lignes 2–5 du même folio : qokedy/okedy/okey)` réparties sur les 5 mains, sur images haute résolution (Beinecke / Yale), et mesurer en aveugle si le segment transcrit `ch` après `p/f` est géométriquement une boucle `e` touchée par le panache de `p/f` ou un vrai banc `ch` à deux boucles.
   - *Falsification :* si les images montrent un vrai banc `ch` distinct de `e` dans `> 80 %` des cas, alors `pch ↔ ke` n'est pas un artefact EVA mais une **règle orthographique allographique de ligne supérieure** ; dans le cas contraire, c'est un biais de transcription EVA à documenter formellement.

3. **Test de modélisation générative conjointe sur le mur `ed/d`, l'élision `e` pré-obstacle et les 5 mains (C4 + C5 + C6) :**
   - *Protocole :* évaluer tout futur simulateur (successeur de v4/v6 de R7/R8B) sur un banc **tenu à part par bifeuillet** mesurant simultanément : (a) la conservation de `ed/d` intra-main (`H3` sur `f58r/v` vs Quire 20), (b) le gain `+0,170` de `{-ol,-or}→-edy` entre `H1_H_A` et `H2_H_B`, (c) la chute de `-edy/-ey` devant `<->` et `WRAP_END` avec rebond en `PARA_END`, (d) la hiérarchie de `qoX/(qoX+oX)` après `{-y,-d,-o}` vs `{-l}` vs `{-n,-r,-s}` et son effondrement en étiquettes, et (e) le couple paradoxal `(Gain bigramme mot-à-mot ≈ +0,036 b, dMI_edge ≈ +0,187 b)`.
   - *Falsification :* un modèle linguistique naturel (chiffrement par substitution, abréviation latine/romane, ou simple re-tokenisation) est réfuté s'il ne peut reproduire à la fois le gain bigramme `~11×` trop bas et le couplage `dMI_edge ~2,3×` trop haut ; à l'inverse, un modèle purement mécanique/copie locale (type Timm, `dMI_edge = +0,047 b`) est réfuté s'il échoue à reproduire le sandhi `qo-` et la séparation nette `PRE_DRAW<->` / `WRAP_END` / `PARA_END`.
