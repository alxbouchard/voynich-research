---
cursor:
  subagentId: "bc-1c9f8a85-f21d-5797-8a6e-f4c64ee65cf8"
---

# Synthèse critique adversariale et contre-vérification indépendante (Phase 6/6)

- **Dépôt audité (lecture seule stricte)** : `/agent/repos/voynich-research` (lien `/workspace`), révision exacte `718162ac949b85c81b750e18c725ccce730adf2b` (`main`, arbre propre).
- **Rapports confrontés** :
  1. `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/01-hypotheses-and-audit.md` (R01)
  2. `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/02-text-statistics-and-ciphers.md` (R02)
  3. `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/03-word-structure-and-glyphs.md` (R03)
  4. `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/04-illustrations-labels-codicology.md` (R04)
  5. `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/05-untested-gaps-and-frontiers.md` (R05)
- **Scripts indépendants exécutés (`/tmp/`)** : `/tmp/verify_bugs_and_s83.py`, `/tmp/verify_arbitrage1_r7_margin.py`, `/tmp/verify_arbitrage2_bifolio.py`, `/tmp/verify_arb1_arb2_deep.py`, `/tmp/verify_convergent_bundle.py`, `/tmp/verify_loose_ends.py`.

---

## Verdict exécutif (sans inflation)

**Aucune solution candidate — ni langue identifiée, ni déchiffrement, ni clé, ni générateur existant — ne tient face aux données.** Toute prétention contraire serait fausse.

En revanche, l'arbitrage contradictoire des 5 rapports et la contre-vérification directe sur les fichiers sources dégagent trois acquis fermes :

1. **Résolution de toutes les contradictions majeures entre R01–R05** :
   - **R7 `-m/-g` et `para_last`** : à distance égale de la marge droite physique (`Δx1` et variable exogène `Δx0`), l'excès brut `-m/-g` de R7 Contraste E (`+16,3 pp`) disparaît **à 100 %** (`23,7 %` vs `24,3 %`, `p = 1,00`), et le résidu Main 3 s'annule (`23,5 %` vs `29,2 %`, `p = 0,79`) ; mais **deux vrais effets non-marge survivent** : `-m/-g` reste 10–15× plus fréquent sur `Short_PARA` en page blanche que dans `MID_LINE`, et `Short_PARA` est **+0,34 à +0,65 car. plus long que `MID_LINE` de la même main** par évitement quasi total des particules `≤ 2 car.` (`0,8 %` en H3 vs `8,5 %` `MID_LINE`, `p = 6,3×10⁻⁸`) et de `qo-` (`-13,3 pp`).
   - **Localité de bifeuillet (R04 vs R02)** : le `t = +1,19` de R02 résultait d'un **paradoxe de Simpson par taille de cahier**, et le `p = 0,0005` de R04 mélangeait même feuillet (`r/v`) et feuillets conjugués. En analyse propre **au niveau feuillet fusionné (`fXr+fXv`) avec Δ centré par strate `(Q, H, L, I)` et 5 000 permutations exactes**, la sur-similarité **strictement à travers le pli (`d ≥ 2`)** est **100 % réelle et répliquée sur ZL et IT** (`TF-IDF` : `Δ = +0,0549, p = 0,0002` ZL ; `+0,0539, p = 0,0002` IT) — portée par le **style seul** en Cahier M (Bio, `rare_tfidf p = 0,77`), mais par des **mots rares (`2 ≤ df ≤ 4`)** en Herbaire A (`p = 0,0046`) et Cahier T (`p = 0,031` ZL, `0,0086` IT).
   - **S83 (`0,216` bit) vs R03 (`+0,0357` bit)** : découverte d'un **double bug majeur dans `fusion.py`** — (i) un estimateur Witten-Bell non calibré produisant `obs < 0` et `nul < 0` (`+0,092` bit fantôme sur `v4_B` alors que son vrai gain Dirichlet est `+0,0015` !), et (ii) un bug inédit raté par les 5 rapports : `fusion.py:86` charge **`REGLAGES6_A.json`** (section A) pour simuler `fabrique_v6_B`.
2. **Nettoyage des faux invariants** : `Excess_I` (Montemurro–Zanette) et `RepRatio(k=1)` adjacent ne prouvent **pas** la présence de sémantique — le générateur sans message `Timm_clean` fait **mieux** que le Voynich B (`Excess_I = +0,538` vs `+0,317` bits ; `RepRatio rare = 3,22×` vs `2,12×`). La distinction `k*=2 vs k*=3` contre `v4` s'effondre sous Kneser-Ney (`Δ(2→3) = +0,013` ZL B vs `+0,005` `v4_B`), mais le **mur `Δ(2→3) ≤ 0,013` bit/car. (invariant en unités paléographiques `S4`)** reste 25–30× inférieur à toutes les langues naturelles (`+0,35–0,38`) **et 10× inférieur à une grille de Cardan 2D couplée (`+0,139`, `k*=5`)**.
3. **Deux seules classes survivantes** : tous les chiffrements classiques/Naibbe/langue à espaces EVA, les grilles de Cardan finies, **et** tous les générateurs actuels du dépôt (`v4`–`v7`, Timm) sont **réfutés**. Seules deux familles restent compatibles avec l'ensemble des invariants vérifiés : **(Classe A)** un **encodage/sténographie compositionnel par créneaux** d'un texte structuré (avec couche de mise en page sensible aux obstacles), et **(Classe B)** un **procédé combinatoire par créneaux de seconde génération** muni d'une mémoire de bifeuillet, de sandhi inter-mots, de compression de marge et de tables A/B imposées hors scribe.

---

## 1. Arbitrage #1 — Round 7 `-m/-g`, marge droite `x1`/`x0`, allongement `para_last`, élision `-e-` et résidu Main 3

### 1.1. La contradiction entre les rapports
- **R01** note que le Contraste E de R7 (`-m/-g` : `+16,26 pp` brut entre `WRAP_END` et `PARA_END`) chute à `+4,30 pp` (ZL) / `+4,24 pp` (IT) après appariement par panneau et tranche de 10 caractères, et suggère un effet de marge.
- **R02** affirme au contraire que l'allongement de `para_last` (`5,53` vs `4,46` car., `+1,07` car.) reste invariant même sur les lignes longues `≥ 50 car.` (`5,51` car.), concluant à un marqueur structurel indépendant de la marge.
- **R03** observe une élision universelle de `-e-` (`-edy → -dy`, `-ey → -y`) avant `<->` et à `WRAP_END`, avec rebond à `PARA_END`.
- **R04**, en croisant `ZL3b-n` avec les boîtes pixels d'Allen (`register.json.gz`), dissout `-m/-g` à marge droite `Δx ≤ 150 px` (`24,1 %` vs `19,0 %`, `p = 0,581`), montre que la longueur de `PARA_END` tombe à `4,83` à la marge, mais laisse ouvert un écart descriptif en Main 3 (`29,9 %` vs `13,6 %`, `N = 22`, `p = 0,151`).
- **R05** (Expérience 1) réutilise R7 Contraste E (`+16,3 pp`) comme invariant établi sans le contrôle de marge de R01/R04.

### 1.2. Test conjoint indépendant (`ZL3b-n`, `IT2a-n`, `register.json.gz`, `S146/lines.csv`)
Notre script `/tmp/verify_arbitrage1_r7_margin.py` et `/tmp/verify_arb1_arb2_deep.py` aligne **`2 317 / 2 361` fins de ligne de Currier B (`98,1 %`)** avec les coordonnées d'Allen (`99,3 %` pour les `PARA_END` de Main 3 Cahier T : `268/270`, éliminant toute crainte de biais de couverture, confirmé par `186` lignes recoupées dans `S146/lines.csv`), en corrigeant le changement inline `<@H=2>` → `<@H=3>` sur `f115r.13` (`ZL3b-n.txt:8297`, `IT2a-n.txt:5315`).

Point méthodologique décisif : la coordonnée droite `x1` du dernier mot est **mécaniquement couplée** à la longueur `len(w)` de ce mot (un mot long pousse `x1` vers la marge). Nous contrôlons donc simultanément :
1. **`Δx1 = p90(x1_wrap_page) - x1_last`** (bord droit effectif),
2. **`Δx0 = p90(x1_wrap_page) - x0_last`** (**strictement exogène** : espace physique en pixels disponible *avant* le début du dernier mot),
3. **`rel_prefix_chars = prefix_chars / median_wrap_chars_page`** (exogène et calculable sur **100 %** de `ZL3b-n` et `IT2a-n`, sans dépendre d'Allen),
4. **la Main de Davis (`H1`–`H5`)** et le type de fin (`WRAP_END`, `PARA_END`, `BEFORE_DRAW`, `MID_LINE`).

| Strate Currier B (`ZL3b-n`, `n_words ≥ 2`) | `N` | `-m/-g` | `m/(m+n)` | `m+g+n` | `len(w)` | `edy/dy` | `ey/y` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `MID_LINE` (référence globale B) | 17 532 | 0,6 % | 3,0 % | 17,8 % | 5,08 | 75,3 % | 58,5 % |
| `BEFORE_DRAW` (devant `<->`) | 207 | 1,9 % | 19,0 % | 10,1 % | 4,30 | 28,6 % | 12,2 % |
| **Marge physique `Δx1 ≤ 150 px`** : `WRAP_END` | 1 405 | **24,3 %** | 69,9 % | 34,1 % | **4,48** | 42,0 % | 12,4 % |
| **Marge physique `Δx1 ≤ 150 px`** : `PARA_END` | 38 | **23,7 %** | 81,8 % | 28,9 % | **4,53** | 57,1 % | 18,8 % |
| *(contraste `Δx1 ≤ 150`)* | — | *p = 1,00* | — | — | *t=+0,20, p=0,84* | *p=0,46* | *p=0,44* |
| **Exogène serré `Δx0 ≤ 300 px`** : `WRAP_END` | 1 341 | **24,3 %** | 71,1 % | 33,6 % | **4,37** | 41,3 % | 13,3 % |
| **Exogène serré `Δx0 ≤ 300 px`** : `PARA_END` | 37 | **24,3 %** | 90,0 % | 27,0 % | **4,59** | 50,0 % | 20,0 % |
| *(contraste exogène `Δx0 ≤ 300`)* | — | *p = 1,00* | — | — | *t=+0,88, p=0,38* | — | — |
| **Page ouverte `Δx1 > 350 px`** : `WRAP_END` | 238 | 13,0 % | 58,8 % | 21,8 % | 4,92 | 48,1 % | 19,4 % |
| **Page ouverte `Δx1 > 350 px`** : `PARA_END` | 373 | **6,2 %** | 23,7 % | 26,0 % | **5,58** | **67,7 %** | **43,8 %** |
| **Toutes lignes B (`rel_prefix ≥ 0,80`)** : `WRAP` / `PARA` | 1543 / 47 | **23,2 % / 23,4 %** | 68,9 / 78,6 | 33,0 / 29,8 | **4,44 / 4,53** | 42,1 / 63,6 | 15,2 / 9,1 |
| **Réplication `IT2a-n` (`rel_prefix ≥ 0,80`)** : `WRAP` / `PARA` | 1655 / 62 | **24,0 % / 19,4 %** | 69,8 / 66,7 | 33,8 / 29,0 | **4,41 / 4,73** | **43,1 / 43,8** | 13,7 / 23,5 |

**Régressions multivariées conjointes (Currier B aligné Allen, `N = 2 317`, contrôlant `rel_x0` exogène + `prefix_chars/50` + `H3/H4/H5`)** :
- `OLS len(last_word)` : **`is_PARA_END` = `-0,095` car. (`z = -0,76, p = 0,449`, NUL)** ; `rel_x0` = `-1,916` (`z = -7,27, p = 3,5×10⁻¹³`) ; `prefix_chars/50` = `-0,762` (`p = 4,6×10⁻⁵`) ; `H3` = `+0,609` (`p = 1,5×10⁻¹³`).
- `Logit P(-m/-g)` : `is_PARA_END` = `-0,761` (`z = -3,35, p = 0,0008`) — **attention** : ce résidu vient **exclusivement** des lignes `Short_WRAP` (`Δx1 > 150`) qui butent sur un **obstacle local / une marge rétrécie** (vérification directe : en H2, `258/407` sont en Bio Cahier M face aux figures/tubes de droite ; en H3, `18/41` sont dans la partie supérieure plus étroite de `f112r`, lignes `.2–.12`, qui donnent `-m/-g = 36,8 %` loin du `p90(x1)` global de la page !).
- `Logit P(edy|dy)` (`N = 439`) : `is_PARA_END` = `+0,832` (`p = 0,0061`) ; `Logit P(ey|non-dy y)` (`N = 556`) : `is_PARA_END` = `+0,749` (`p = 0,019`) ET `rel_x0` = `-1,869` (`p = 0,012`). Même explication : `Short_WRAP` reste comprimé contre des obstacles locaux (`edy/dy = 48,1 %`, `ey/y = 19,4 %`), alors qu'en bord droit réel (`IT2a-n rel_prefix ≥ 0,80`), `PARA_END` tombe à `43,8 %` (vs `43,1 %` `WRAP_END`).

### 1.3. Verdict tranché des 4 sous-questions d'Arbitrage #1

1. **Qu'est-ce qui est 100 % artefact géométrique/marge ?**
   - **L'intégralité du différentiel brut `+16,3 pp` de R7 Contraste E (`-m/-g` `WRAP` vs `PARA`)** disparaît à marge droite identique (`24,3 %` vs `23,7 %` à `Δx1 ≤ 150`, `24,3 %` vs `24,3 %` à `Δx0 ≤ 300`, `p = 1,00`). **Le résidu Main 3 disparaît également** à la marge (`29,2 %` vs `23,5 %`, `p = 0,79` ; sur toutes les lignes H3 `rel_prefix ≥ 0,80` : `30,1 %` vs `22,7 %`, `p = 0,64`).
   - **La prétendue invariance `≥ 50 car.` de R02 pour `para_last`** était un double artefact : (a) **endogénéité** de `line_chars` incluant la longueur du dernier mot (`≥ 50` tombe de `5,42` à `5,16` dès qu'on passe au préfixe exogène `≥ 45`), et (b) **hétérogénéité de largeur de page** (`50 car.` est une ligne courte sur un folio large du Cahier T ; en `rel_prefix ≥ 0,80`, `PARA_END` chute à `4,53` vs `4,44` sur B, et `4,49` vs `4,41` sur A+B).
   - **L'élision `-e-` (`-edy→-dy`, `-ey→-y`)** est un **mécanisme de compression d'obstacle / de bord de ligne** (identique devant `<->` `28,6 % / 12,2 %` et à `Margin_WRAP` `42,0 % / 12,4 %`).

2. **Que reste-t-il de RÉEL (non réductible à la marge droite) ?**
   Trois phénomènes authentiques, souvent confondus :
   - **Vrai signal #1 — `-m/-g` est un allographe de fin de ligne remplaçant `-n`, amplifié par la marge** : même sur `Short_PARA` en pleine page blanche (`Δx1 > 150`), `-m/-g` reste **10 à 15× au-dessus de `MID_LINE`** (`H1` : `14,4 %` vs `1,7 %` ; `H2` : `5,2 %` vs `0,5 %` ; `H3` : `8,0 %` vs `0,6 %` ; `H5` : `23,1 %` vs `1,0 %`), alors que `BEFORE_DRAW` (vrai obstacle physique !) reste à `1,9 %` (B) / `3,0 %` (A). En Currier B, la somme `m+g+n` reste remarquablement stable autour de `26–34 %` en fin de ligne (contre `17,8 %` en `MID_LINE`), tandis que `m/(m+n)` passe de `3,0 %` (`MID`) → `23,7 %` (`Short_PARA`) → `70–82 %` (marge droite).
   - **Vrai signal #2 — Environ 45 % de l'allongement `para_last` (`+0,34` à `+0,65` car. AU-DESSUS de `MID_LINE` intra-main) est une contrainte réelle de clôture de paragraphe** :
     - **H1 (A)** : `Short_PARA = 5,37` vs `MID_LINE = 4,72` (`+0,65`, `p = 7,7×10⁻⁸` ; encore `+0,45`, `p = 5,5×10⁻⁵` hors mots `≤ 2 car.`).
     - **H2 (B)** : `Short_PARA = 5,27` vs `MID_LINE = 4,93` (`+0,34`, `p = 0,021` ; retombe à `+0,08, p = 0,53` hors mots `≤ 2 car.` → quasi exclusivement évitement des mots courts `10,6 % → 3,0 %`).
     - **H3 (B)** : `Short_PARA = 5,74` vs `MID_LINE = 5,21` (`+0,54`, `p = 6,3×10⁻⁸` ; les mots **`≤ 2 car.` disparaissent quasi totalement : `8,5 % → 0,8 %` (`2/264`)** ; encore `+0,24, p = 0,015` hors `≤ 2 car.`).
     - Anatomie de `Short_PARA` (B, H2+H3 vs `MID_LINE`) : chute massive de **`qo-` (`19,8 % → 6,5 %`, `-13,3 pp`)**, des potences `[ktpf]` (`-10,0 pp`), de `-ar` (`-5,4 pp`) et `-ol` (`-2,9 pp`) ; hausse des bancs `[cs]h` (`38,8 % → 48,5 %`, `+9,7 pp`) et de `-am/-m` (`+6,3 pp`). En clair : un paragraphe **refuse de se terminer sur un clitique/particule courte (`ol/ar/al/y`) ou un mot en `qo-`**, sauf lorsqu'il heurte la marge droite (qui l'écrase alors à `4,5–4,9 car.`).
   - **Vrai signal #3 — Résidu partiel de `-ey/-y` en H3** : sur `Short_PARA` en H3, `edy/dy` revient presque à `MID_LINE` (`70,9 %` vs `74,3 %`), mais `ey/y` reste partiellement abaissé (`29,4 %` vs `65,4 %`, contre `58,3 %` vs `52,7 %` en H2).

---

## 2. Arbitrage #2 — Localité lexicale de bifeuillet (R04 vs R02)

### 2.1. Cause exacte de la contradiction R04 (`p = 0,0005`) vs R02 (`t = +1,19`)
Nos vérifications (`/tmp/verify_arbitrage2_bifolio.py` et `/tmp/verify_arb1_arb2_deep.py`) démontrent que **les deux rapports souffraient chacun d'un biais opposé** :
1. **Paradoxe de Simpson dans le pooling global (R02)** : dans le manuscrit, les petits cahiers d'Herbaire A (4–8 feuillets, cosinus de base bas `~0,10`) fournissent une forte proportion de paires « même bifeuillet », tandis que les grands cahiers homogènes M (Bio, `~0,45`) et T (Étoiles, `~0,29`) génèrent quadratiquement plus de paires « bifeuillets différents » (`N(N-2)`). En poolant les paires de pages sans centrage par strate, **l'effet s'inverse même en TF-IDF** (`same_bif = 0,1902` vs `diff_bif = 0,2186`, `Δ = -0,0284`, `p = 0,0026` !), ce qui a dilué le `raw_TF` de R02 à un `t = +1,19` non significatif.
2. **Confusion `même feuillet (r/v)` vs `conjugués à travers le pli` dans R04** : R04 a regroupé les paires recto/verso (`fXr/fXv`) avec les feuillets conjugués (`fX/fY`), gonflant artificiellement l'effet surtout dans le Cahier T (`same_leaf r/v = 0,3850` vs `conj_across = 0,3346`).

### 2.2. Test propre par feuillet fusionné (`fXr+fXv`) et permutation exacte intra-strate `(Q, H, L, I)`
En fusionnant chaque feuillet (`fX = fXr + fXv`, **zéro contamination recto/verso**, éliminant aussi la non-indépendance des 4 paires de pages par bifeuillet), sur les **11 strates homogènes `(Q, H, L, I)`** contenant à la fois des paires conjuguées et non conjuguées (`33` paires conjuguées dont **`25` strictement non adjacentes à travers le pli `d ≥ 2`**), avec **Δ centré par strate** (zéro paradoxe de Simpson) et **5 000 permutations exactes** des étiquettes de bifeuillet au sein de chaque strate :

| Ensemble & métrique (feuillets fusionnés `fXr+fXv`, **non-adjacents `d ≥ 2` uniquement**) | `n_conj` | `ZL3b-n` Δ centré (`perm p`) | `IT2a-n` Δ centré (`perm p`) |
|---|---:|---:|---:|
| **Toutes les 11 strates `(Q,H,L,I)` — `TF-IDF`** | 25 | **`+0,0549` (`p = 0,0002`)** | **`+0,0539` (`p = 0,0002`)** |
| Toutes 11 strates — `top50_tf` (mots fréquents) | 25 | `+0,0773` (`p = 0,0014`) | `+0,0647` (`p = 0,0070`) |
| Toutes 11 strates — `mid_tfidf` (hors top-50, `df ≥ 5`) | 25 | `+0,0511` (`p = 0,0008`) | `+0,0557` (`p = 0,0004`) |
| **Toutes 11 strates — `rare_tfidf` (`2 ≤ df ≤ 4` feuillets)** | 25 | **`+0,0262` (`p = 0,0048`)** | **`+0,0193` (`p = 0,0442`)** |
| Toutes 11 strates — `morph_L1` (8 ratios de style) | 25 | `+0,0108` (`p = 0,0012`) | `+0,0088` (`p = 0,0114`) |
| **Herbaire A (`Q A–G, H1`) — `TF-IDF` / `rare_tfidf` / `morph_L1`** | 14 | **`+0,0551` (`0,0004`)** / **`+0,0389` (`0,0046`)** / **`+0,0145` (`0,0008`)** | **`+0,0523` (`0,0006`)** / **`+0,0327` (`0,0220`)** / **`+0,0117` (`0,0174`)** |
| **Cahier M (`Bio, H2`) — `TF-IDF` / `rare_tfidf` / `morph_L1`** | 3 *(4 incl. pli)* | **`+0,0740` (`0,044`)** *(`0,019`)* / **`-0,0199` (`0,77`, NUL)** / `+0,0108` (`0,078`) | `+0,0602` (`0,074`) *(`0,039`)* / **`-0,0276` (`0,80`, NUL)** / `+0,0104` (`0,061`) |
| **Cahier T (`Étoiles, H3`) — `TF-IDF` / `rare_tfidf` / `morph_L1`** | 5 | **`+0,0794` (`0,048`)** / **`+0,0343` (`0,031`)** / `+0,0080` (`0,14`, n.s.) | **`+0,0859` (`0,042`)** / **`+0,0396` (`0,0086`)** / `+0,0074` (`0,17`, n.s.) |

**Contrôle page-à-page des adjacents non conjugués (`d = 1`)** : dans les **3** ensembles, les feuillets conjugués **à travers le pli (`d ≥ 2`)** surpassent nettement les feuillets **adjacents non conjugués (`d = 1`)** (`ZL3b-n` TF-IDF : Herbaire A `0,1203` vs `0,1077` ; Cahier M `0,4996` vs `0,4426` ; Cahier T `0,3346` vs `0,2870` ; identique sur `IT2a-n` et en prose seule).

**Verdict d'Arbitrage #2** : **R04 a raison sur le fond, R02 avait tort par paradoxe de Simpson — mais la décomposition dévoile une dichotomie codicologique capitale** :
- Le manuscrit a été **écrit/copié bifeuillet par bifeuillet (feuille dépliée)**, et non linéairement dans l'ordre du codex relié (réfutant toute fenêtre glissante linéaire à la Timm).
- **Cahier M (Bio, H2)** ne montre **aucun excès de mots rares (`p = 0,77–0,80`)** : sa localité de bifeuillet est purement **stylistique/morphologique** (dérive des fréquences `chedy/shedy/qo-/edy` d'une séance d'écriture à l'autre).
- **Herbaire A (H1) et Cahier T (Étoiles, H3)** partagent au contraire des **mots rares (`2 ≤ df ≤ 4` feuillets, `p = 0,0046` et `p = 0,0086–0,031`)** à travers le pli, à 2–10 feuillets d'écart dans le livre relié — preuve soit d'un **contenu/thème/lexique lié au bifeuillet** (Classe A), soit d'un **buffer lexical réinitialisé à chaque bifeuillet** (Classe B).

---

## 3. Contre-audit ligne par ligne des bugs/biais de code (et correction des rapports R01–R05)

### 3.1. Bugs et biais confirmés dans `/agent/repos/voynich-research`

| # | Fichier et lignes exactes | Verdict | Impact réel mesuré par nos scripts |
|---|---|---|---|
| 1 | `research/2026-12-19-fabrication/fabriquer4.py:16-25, 103-107` | **CONFIRMÉ (grave)** | `section()` calibre `reserve`, `F3.CHAINE`, `marques` sur toute la section et évalue `mots_existants`/`formes_existantes` contre `V = set(c)` de la *même* section. Sur `v4` B (graine 301), un split strict 50/50 (`train pairs → test V_impairs`) fait chuter `mots_existants` de **`0,7933` à `0,7575` (`-3,6 pp`)**, doublant l'écart au Voynich B (`0,8273`) de `-3,4 pp` à **`-7,0 pp`**. |
| 2 | `research/2026-12-20-round-7/two_constraints.py:56-57, 81, 93-94, 104, 241, 341` | **CONFIRMÉ (multiple)** | (a) L241 : `v4` applique `ending(w)` à toute fin de ligne sans notion de fin de paragraphe ni marge (`m/g` identique en `WRAP` et `PARA`). (b) L93-94 & L104 : `f115r` a `$H=@`, converti en `H?`, puis `<@H=2>` (`f115r.1`) et `<@H=3>` (`f115r.13`, `ZL:8297`, `IT:5315`) sont détruits par regex → 45 lignes perdues dans `H?`. (c) L56-57 : `f\d+[rv]\d*` exclut `fRos`. (d) L81 : `loc[0] not in '+@*'` exclut `=P0`. (e) L341 / `sensitivity.csv:4,68` : Contraste I abstient car moitié `even` a `99/87` (<100) ZL, `100/78` IT, et seuls `46/100` graines `v4` atteignent `adequate=True`. |
| 3 | **7 scripts Timm `#Properties`** : `executer.py:43`, `mesures.py:98`, `repetition.py:48`, `roues.py:56`, `listes.py:95`, `batterie.py:107`, `fusion.py:84` | **CONFIRMÉ (systémique)** | `timm_generated_text.txt` a **35 lignes d'en-tête `#`** (`70` tokens, dont `15` `[a-z]+` : `shal`, `token`, `of`×3…). Impact mesuré : `mots` `10 832 → 10 902`, `h2` `2,138 → 2,200` (`+0,062` bit), `debut_de_ligne` `0,0623 → 0,0700`, et **S83 Timm gonflé de `+26 %` (`0,1074 → 0,1355`)** ! |
| 4 | **Pontage `<->`/`None` & `h2` sans `$`** : `commun.py:47, 54-59`, `batterie.py:71, 79`, `fabriquer4.py:18-19`, `fusion.py:45` ; `<~>` dans `inventory.py:45` | **CONFIRMÉ (impact variable)** | `batterie.py:71` filtre `if w` et colle les mots séparés par `None`/`<->` ; L79 calcule `s = "^" + w` **sans `$`**, gonflant `h2` de ZL B de `1,996` à `2,176` (`+0,180` bit). `inventory.py:45` remplace `<~>` par `""` (collant **6 paires** sur `f34r.4–9`, Currier B, `ZL:1416–1422`), mais **impact = 0** sur les 43 paires R8B. |
| 5 | `research/2027-01-02-signes-interchangeables/fusion.py:25-54, 86` & `RESULTATS.json` (S83) | **CONFIRMÉ + 2 BUGS INÉDITS MAJEURS** | **Bug A (L25-54)** : le `gain_predictif` Witten-Bell non calibré rend `obs` **ET** `nul` **négatifs** (`ZL_B` : `-0,384` vs `-0,596` → `+0,212` ; `v4_B` : `-0,608` vs `-0,700` → **`+0,092` fantôme** alors que son vrai gain Dirichlet hors-échantillon est **`+0,0015` bit/mot** !). **Bug B (inédit, L86)** : `fusion.py:86` charge **`REGLAGES6_A.json`** (`accord=0,28` au lieu de `0,669`) pour simuler `fabrique_v6_B` ! Sous lissage Dirichlet propre (split pages paires/impaires), `ZL_B = +0,0476` (`IT_B = +0,0381`), soit **25–30× au-dessus de `v4_B/v6_B` (`+0,0015–0,0018`)**, ~1,5–2× sous le latin (`Apuleius_23k = +0,072`, `Pline16 9k = +0,031`), et 7× sous l'italien (`Manzoni_23k = +0,334`). |
| 6 | `voynich_20261028/analyse.py:48-49` | **CONFIRMÉ** | Supprime `{` et `}` (`446` ligatures dans `ZL3b-n` : H1 `202`, H2 `95`, H3 `87`, H4 `53`, H5 `9`) et remplace `@\d{3};` (`178` cas) par `?`. Vérifié : **`208/212 (98,1 %)`** des `h` isolés en `S4` et **`76/76 (100 %)`** des `i[ktpf]h` viennent de `{...}`. |
| 7 | `voynich_phase51/STATIC_PERFORMANCE_AUDIT.md:49-82` & `voynich_phase51_longbudget/fin_deux_essais/STATUS.json:77, 145` | **CONFIRMÉ** | Deux `Conv1d(700, 700, 3)` (`4,392 G-MAC/step`) exécutées dans `FinalNon` avec `context_weight=0.0` (note : `upstream/xib/` n'est pas dans le dépôt Git, l'audit cite le commit amont `50dd1d41`). Les deux essais 51001/51002 crashent sur `TypeError: Object of type int64 is not JSON serializable` (`voynich_application: false`). |
| 8 | `voynich_20261028/data/IT2a-n.txt` vs `ZL3b-n.txt` | **CONFIRMÉ** | `IT2a-n.txt` a `225` pages contre `227` dans `ZL3b-n.txt` : **`fRos` (`160` loci, `526` tokens propres)** et **`f116v`** sont totalement absents d'`IT2a-n.txt`. |

### 3.2. Erreurs, sur-interprétations et imprécisions corrigées dans R01–R05

- **Dans R02** :
  1. *Citation erronée de `batterie.py:95`* : la fonction `meme_colonne` n'existe pas dans `batterie.py` (ligne 95 est `}`). La métrique est `alignement_vertical_rapport` (`batterie.py:46, 88`), mesurant l'**égalité exacte** `p[i][j] == p[i+1][j]` (`j < 5`) contre un mélange de **page entière** (et non Levenshtein contre mélange intra-ligne).
  2. *« Illusion de 16/16 » (S79)* : inexact — `fabriquer4.py` a **13 mesures**, et `research/2026-12-19-fabrication/RAPPORT.md:5` déclare explicitement `7 à 11 écarts sur 13` (confirmé dans les 6 `EVALUATION*.json` : `8` à `11` écarts sur `13`).
  3. *Sur-interprétation de `Excess_I` (Montemurro–Zanette) et `RepRatio(k=1)`* : notre vérification directe (`/tmp/verify_loose_ends.py`) montre que **`Timm_clean` atteint `Excess_I = +0,5377` bits et `RepRatio rare = 3,22×`**, surpassant **`ZL_B` (`+0,3165` bits, `2,12×`)**, **`Apuleius` (`+0,1139`, `2,20×`)** et **`Manzoni` (`+0,1583`, `2,67×`)** ! Même `v4_B` atteint `+0,1700` bits. **Ces deux métriques ne distinguent PAS sémantique et auto-copie locale.**
  4. *Sur-vente de `k*=2` vs `k*=3` contre `v4`* : sous Kneser-Ney interpolé (`D=0,75`), `ZL_B` a `Δ(2→3) = +0,013` bit/car. et `v4_B` a `+0,005` bit/car. (tous deux `k_min=3` à un centième de bit près !). Le vrai mur sépare Voynich/créneaux (`Δ(2→3) ≤ 0,013`) des **langues naturelles (`+0,35–0,38`)** et **grilles de Cardan couplées (`+0,139`)**, et non Voynich de `v4` (qui échoue sur `h2` absolu : `2,10` vs `1,78`).
  5. *`pos +1` overflow* : réel et 5× plus fort que `v4` (`MH Z = -13,72` en ZL B vs `-2,71` en `v4_B`, avec signe inversé sur `o-` : `-21,8 pp` en ZL B vs `+5,4 pp` en `v4_B`), **mais** le simple préfixage d'un signe en début de ligne dans `v4` génère déjà mécaniquement une chute sur `y-` (`38,5 %` vs `77,6 %`) et `l-` (`7,7 %` vs `41,0 %`).
- **Dans R03** :
  1. *Omission initiale `p/f` vs `t`* : en pondération par types (`len ≥ 3`, ZL B), `p-` (`60,6 %` de chute) est presque égalé par **`t-` (`58,7 %`)** (`k- = 48,4 %`, `f- = 71,7 %`). En position médiane, `pch/fch → ke` (`53,7 % / 68,0 %`) domine bien `→ kch` (`27,2 % / 44,0 %`, `+24–27 pp`), mais pour `cph/cfh` la suppression pure (`56,2 % / 66,7 %`) dépasse `→ ke` (`46,9 % / 50,0 %`).
  2. *Comparaison bigramme « 11× sous l'italien »* : vrai face à l'italien analytique (`+0,334` Dirichlet), **trompeur sans le latin synthétique** (`Apuleius_23k = +0,072`, seulement `1,5–2×` au-dessus de `ZL_B = +0,048` en split de pages, et `Pline16 9k = +0,157` vs `ZL_B 9k = +0,091` en blocs).
- **Dans R04** :
  1. *`AFTER_DRAW` ≠ clone de `LINE_INIT`* : stratifié par Currier A et B, `AFTER_DRAW (< 300 px)` affiche **`d/y/s- = 52,8 % (A) / 53,5 % (B)`**, **`qo- = 0,6 % (A) / 3,0 % (B)`**, mais **`k/t- = 0,0 % (0/427)`** et **`p/f- = 0,0 % (0/427)`** (contre `k/t- = 12 %` et `p/f- = 6–13 %` en `LINE_INIT` !). Cela **sépare nettement** deux phénomènes : potences de marge gauche (`k/t/p/f`) vs redémarrage `d/y/s-` + suppression du sandhi `qo-` après toute coupure `<->`.
  2. *`fRos` et `f85–86`* : sur le TF-IDF complet des 227 pages `ZL3b-n`, **`4` des `10` plus proches pages** (`#1 f85r2`, `#5 f85r1`, `#9 f86v5`, `#10 f86v6`, et non « 5 sur 6 ») sont au verso `f85–86` (les autres étant en Cahier T H3). L'enrichissement reste massif (**hypergéométrique `p = 7,7×10⁻⁵`**) et d'autant plus frappant que `fRos` est de Main 4 (`ed/d = 30,9 %`, contre `3,3 %` sur `f67–70` de la même Main 4 !).
  3. *`@Lc` jarres (`N = 35`)* : l'inspection des 35 formes révèle plusieurs **composés probablement écrits sans espace** sur les jarres (`daramdal`, `okolaly`, `okoldody`, `darolaly`, `okaradag`, `loeekadag`, `porshols`), expliquant en grande partie `len = 7,00` et `91,4 %` d'absence de la prose ; `0/35` en `-r` reste toutefois statistiquement anormal (`p ≈ 0,0034`).
  4. *`f115r`* : le changement `<@H=3>` a lieu à **`f115r.13`** (ZL:8297, IT:5315), non L19.
- **Dans R05** : l'Expérience 1 prend R7 Contraste E brut comme invariant acquis hors marge — elle doit être redirigée vers les invariants non-marge vérifiés ci-dessous.

---

## 4. Arbitrage sur le « faisceau convergent » : quelle classe de mécanismes survit ?

Une fois purgés les faux positifs (`Excess_I`, `RepRatio(k=1)`, R7-E brut, S83 Witten-Bell), il reste **10 invariants durs, vérifiés indépendamment sur les données sources** :

| # | Invariant vérifié (nettoyé) | Chiffrements classiques / Naibbe / langue EVA | Grille de Cardan 2D finie (Rugg) | Générateurs sans message actuels (`v4–v7`, Timm) | **Classe A** (Encodage compositionnel par créneaux + copie) | **Classe B** (Procédé par créneaux v2 + mémoire bifeuillet) |
|---|---|---|---|---|---|---|
| **I1** | **Mur markovien `Δ(2→3) ≤ 0,013` bit/car.** (WB `k*=2` **même en unités paléographiques `S4`** : `h2=2,093, h3=2,120` !) | **RÉFUTÉ** (`+0,35–0,38`, `k*=4–5` ; latin abrégé `+0,18, k*=3` ; sur-segmenté `h2=3,38`) | **RÉFUTÉ** (notre test 3-créneaux : **`Δ(2→3)=+0,139`, `k*=5`**) | Partiel (`v4` `Δ≈0` mais `h2=2,10` trop haut ; Timm `k*=3`) | **OK** *seulement* si encodage factorisé par créneaux (non mot-à-mot) | **OK** (notre test 4-créneaux indep. : `k*=2, h2=1,757, Fano=0,43`) |
| **I2** | **Sous-dispersion longueur (`Fano=0,61` EVA / `0,50` `S4`) + `r(mots/ligne, len) = -0,743`** | **RÉFUTÉ** (`Fano=1,17–1,60`, `r ≈ 0`) | `Fano=0,42` OK, `r` non | **RÉFUTÉ** (`v4/v7` : `Fano=0,87–0,93`, `r ≈ 0`) | OK si justification de ligne en aval | OK si justification ajoutée |
| **I3** | **Couplage inter-espaces (`MI = +0,206`, `0,005` en saut de ligne ; R7 Contraste I `+39,3 pp` hors `ol` ; sandhi `qo-/o-`)** | **RÉFUTÉ** (espaces = frontières de mots fixes) | **RÉFUTÉ** (sauf règle ajoutée) | Partiel (`v4` force `accord` mais rate Contraste I sur `54 %` des graines / sous-calibré) | **OK** (sandhi/re-coupage ou dépendance entre créneaux) | **OK** (règle de sandhi explicite) |
| **I4** | **Gain bigramme Dirichlet propre : `ZL_B = +0,0476` bit/mot** (`IT_B = +0,0381`) | **Tension** vs italien (`+0,334`), **compatible** avec latin (`+0,072`) | Faible/artificiel | **RÉFUTÉ** (`v4/v6 = +0,0015–0,0018`, **30× trop bas**) | **OK** (si encodage à faible redondance de bigrammes / langue synthétique) | **TENSION FORTE** (exige mémoire de séquences non-triviale) |
| **I5** | **Réécriture d'obstacle et bord droit** : `AFTER_DRAW < 300 px` (`53 % d/y/s-`, `0/427 k/t-`, `qo-` effondré) + élision `-e-` devant `<->` et en marge + `-m/-g` amplifié en marge | **RÉFUTÉ** (un chiffrement strict d'un texte clair ne réécrit pas ses morphèmes selon une tige de plante!) | Possible seulement si copie libre | **RÉFUTÉ** (`v4` ignore `<->`, `x1` et `-e-`) | **OK** *uniquement* si couche de copie/calligraphie (ou abréviation de marge) opérant sur la sortie | **OK** (geste de copiste local) |
| **I6** | **`Short_PARA` non-marge** : évitement des `≤ 2 car.` (`8,5 % → 0,8 %` en H3) et de `qo-` (`-13,3 pp`), `+0,34–0,65` car. > `MID_LINE` | Compatible (clôture syntaxique) | **RÉFUTÉ** | **RÉFUTÉ** (`v4` n'a aucune règle `PARA_END`) | **OK** (fin de proposition/rubrique refusant les clitiques) | Possible seulement par règle ad hoc |
| **I7** | **`pos +1` overflow conditionnel (`MH Z = -13,72`, `o-` chute `-21,8 pp`)** | **RÉFUTÉ** | **RÉFUTÉ** | **RÉFUTÉ** (`v4` : `Z = -2,71`, signe faux sur `o-` `+5,4 pp`) | Possible (marque de début de ligne complexe) | Possible (préfixe multi-règles) |
| **I8** | **Localité de bifeuillet à travers le pli (`d ≥ 2`) sur mots RARES (`2 ≤ df ≤ 4`) en Herbaire A (`p=0,0046`) et Cahier T (`p=0,0086–0,031`)** | Compatible (si source par bifeuillet) | **RÉFUTÉ** | **RÉFUTÉ** (Timm est linéaire `d=1 > d≥2` ; `v4` est limité à la page) | **OK** (source ou thème organisé par bifeuillet physique) | **OK** *seulement* avec mémoire persistante de bifeuillet |
| **I9** | **Mur `ed/d` A/B indépendant du scribe** (`H3` : `f58` `4,5 %` vs Cahier T `58,1 %` ; `H4` : `f67–70` `3,3 %` vs `fRos` `30,9 %`) + **proximité inter-mains `fRos (H4) / f85–86 (H2)`** (`p = 7,7×10⁻⁵`) | Compatible (deux dialectes / langues / sources) | **RÉFUTÉ** (pourquoi `H4` suit-il `H2` sur `fRos` ?) | **RÉFUTÉ** (pourquoi un générateur de scribe bascule-t-il `13×` chez H3 et s'aligne-t-il entre H4 et H2 ?) | **FORTEMENT FAVORISÉ** (le texte vient d'un **modèle/exemplaire externe** que les copistes suivent !) | **TENSION FORTE** (impose un **atelier/table externe** fourni aux scribes, pas une improvisation individuelle) |
| **I10** | **Anomalie des étiquettes (`qo-` absent `0,2–1,7 %` ; `@Lc` `0/35 -r`, composés sans espace)** | Compatible | **RÉFUTÉ** | **RÉFUTÉ** (non modélisé) | **OK** (étiquettes isolées = sans contexte gauche pour `qo-`, composés sur jarres) | Partiel (`qo-` absent sans contexte gauche ; `0/35 -r` inexpliqué) |

### Synthèse mécanistique : ce que le faisceau dit *ensemble*
1. **L'élimination est symétrique et impitoyable** :
   - **Aucun texte naturel chiffré mot-à-mot** (substitution, homophonie, polyalphabétique, nomenclateur, Naibbe) **ni aucune grille de Cardan couplée** ne survit à **I1 + I2 + I3 + I5** : le texte n'est **pas** un lexique naturel transcrit lettre-à-lettre avec des espaces immuables, et ses formes subissent des **transformations locales sensibles à l'obstacle physique** (`<->`, bord droit) en cours d'écriture.
   - **Aucun générateur sans message existant (`v4–v7`, Timm)** ne survit à **I2 + I4 + I6 + I7 + I8 + I9** : la structure est bien plus serrée en longueur (`Fano`, `r = -0,743`), bien plus structurée entre mots (`Dirichlet +0,048` = 30× `v4`), et surtout **I8 + I9 prouvent que les copistes ne « brodent » pas librement en avançant** — ils suivent soit un **exemplaire/modèle externe** organisé par bifeuillet (expliquant à la fois le basculement `13×` intra-H3, le `9×` intra-H4, et l'accord `H4/H2` recto-verso sur `fRos/f85–86`), soit une **méthode tabulaire d'atelier à tables distinctes A/B**.
2. **Ce qui survit exactement** :
   - **Classe A (Encodage/sténographie compositionnel par créneaux + couche calligraphique de copie)** : un message clair (probablement en deux dialectes/registres ou deux variantes de table A/B) encodé non pas lettre-par-lettre mais **par décomposition en créneaux fixes** (type table Ave Maria / Trithemius, syllabaire factorisé, ou système d'abréviations/sténographie très régulier), puis recopié par les mains H1–H5 avec des **règles calligraphiques/orthographiques de mise en page** (élision de `-e-` et variante `-m/-g` devant obstacle/marge, `d/y/s-` après `<->`, potences en marge gauche).
   - **Classe B (Générateur combinatoire par créneaux de seconde génération à mémoire de bifeuillet + exemplaire/table d'atelier A/B)** : un procédé sans message mais **structuré par créneaux** (seul mécanisme synthétique qui reproduit spontanément `k*=2`, `h2 ≈ 1,76` et `Fano ≈ 0,5`), muni d'une mémoire de bifeuillet, de sandhi, de justification de marge, et d'au moins deux tables A/B imposées par l'atelier (ou recopiées d'un premier brouillon généré par un seul auteur).

---

## 5. Classement final impitoyable & prochaine expérience concrète n°1

### 5.1. Classement en trois catégories strictes

#### Catégorie 1 — Solution candidate
- **AUCUNE.** Ni une langue, ni un chiffrement, ni une traduction, ni aucun générateur implémenté dans le dépôt ne constitue aujourd'hui une solution candidate valide. Les **Classes A et B** ci-dessus sont des **espaces d'hypothèses survivantes**, non des solutions.

#### Catégorie 2 — Lacunes évidentes à combler (par ordre de levier discriminant)

1. **Test décisif Classe A vs Classe B sur le résidu bigramme & les mots rares à travers le pli** *(→ Expérience #1 ci-dessous)*
   - *Preuves vérifiées* : `ZL_B` dépasse `v4` d'un facteur 30× en gain bigramme Dirichlet (`+0,0476` vs `+0,0015`) et partage des mots rares (`2 ≤ df ≤ 4`) à travers le pli (`d ≥ 2`) en Herbaire A (`p = 0,0046`) et Cahier T (`p = 0,0086–0,031`), mais **personne n'a testé si ce signal survit après masquage du sandhi de bordure et des variantes à distance d'édition ≤ 2**.
   - *Ce qui a échappé* : S83 utilisait un Witten-Bell biaisé (`obs < 0`) ; R02 avait noyé la localité de bifeuillet dans un paradoxe de Simpson ; R03 n'a pas comparé au latin synthétique ni décomposé le gain `+0,048` en sandhi vs syntaxe/lexique.
   - *Réfutation* : voir protocole exact §5.2.
2. **Correction des benchmarks du dépôt + générateur de référence « Classe B forte » (`v8_slots_bifolio`)**
   - *Preuves vérifiées* : 4 bugs avérés faussent les comparaisons (`fabriquer4.py` fuite `-3,6 pp`, `fusion.py` Witten-Bell + `REGLAGES6_A.json` sur B, Timm `#Properties` `+26 %` sur S83, `two_constraints.py` `f115r`).
   - *Pourquoi cela a échappé* : absence de tests unitaires sur les parseurs et sur le split train/test de `V`.
   - *Réfutation* : toute nouvelle métrique doit d'abord séparer un contrôle positif Classe A de `v8_slots_bifolio` (Classe B) hors-échantillon avant de toucher au manuscrit.
3. **Criblage rapide des encodages historiques 1404–1438 par créneaux / sténographie (Classe A)**
   - *Preuves vérifiées* : le dépôt n'a testé ni tables de type Ave Maria / Trithemius, ni nomenclateurs mixtes italiens 1400–1450, ni abréviations tironiennes, ni dialectes vénitiens/lombards/MHG/latin très abrégé sous encodage par créneaux.
   - *Pourquoi cela a échappé* : les phases P1–P51 ont concentré leur budget sur des substitutions mono/homophoniques ou des décodeurs neuronaux mot-à-mot, qui violent tous **I1** (`Δ(2→3) ≤ 0,013`).
   - *Réfutation* : filtre éliminatoire immédiat en < 10 s : un candidat Classe A doit produire simultanément `Δ(2→3) ≤ 0,03` en `S4`, `Fano ≤ 0,70`, et un gain bigramme Dirichlet dans `[+0,02, +0,10]` à `N = 22,7k`.
4. **Exploitation des actifs paléographiques/images déjà présents localement (0 téléchargement)**
   - *Preuves vérifiées* : `446` ligatures `{...}` (`98,1 %` des `h` isolés en `S4`, `100 %` des `i[ktpf]h`), `460` corrections manuelles d'Allen, `343` notes inline, `fRos` absent d'`IT2a-n.txt`, rupture `ed/d` intra-H3 (`f58` vs Cahier T) et intra-H4 (`f67–70` vs `fRos`), et les 35 étiquettes `@Lc` (espaces manquants sur jarres).
   - *Pourquoi cela a échappé* : `analyse.py:48` détruit `{...}` et la majorité des pipelines excluent `fRos` ou s'appuient sur `IT2a-n`.
   - *Réfutation* : vérifier visuellement sur IIIF/Allen si les composés `@Lc` et les `{...}` correspondent à des traits collés ou à des signes autonomes, et analyser la distribution exacte des traits A/B sur `f58r/v` et `fRos`.
5. **Résolution de R7 Contraste I (`y → q` hors `ol`, `+39,3 pp`) avec puissance suffisante**
   - *Preuves vérifiées* : R7 a abstenu par pur défaut d'effectif (`99/87` < 100 dans la moitié `even`, `54/100` graines `v4` < 100), et `f115r` était mal stratifié.
   - *Réfutation* : test pré-enregistré sur strates regroupées par bifeuillet (avec `f115r` proprement divisé en L1–12 H2 / L13–45 H3) pour mesurer la part exacte du couplage inter-mots hors `qo-/o-`.

#### Catégorie 3 — Pistes faibles / fausses pistes à clore

| Piste écartée | Preuves vérifiées | Déjà tenté / pourquoi elle a survécu | Statut de réfutation |
|---|---|---|---|
| **Chiffrements classiques mot-à-mot** (monoalphabétique, homophonique simple P49 CTTS, polyalphabétique de mots, **Naibbe P47**) | P47 NFA rejette `384/404` (ZL) et `805/807` (IT) ; P49 effondre l'alphabet à `11–15` lettres ; tous violent **I1** (`Δ(2→3) = +0,35–0,38`), **I2**, **I3**, **I5**. | Tentés sur P1–P50 ; survivaient par manque d'un filtre unifié `k*=2` + `S4`. | **CLOS** |
| **Grille de Cardan 2D finie couplée (Rugg)** | Notre test synthétique donne `k*=5`, `Δ(2→3) = +0,139` (10× trop élevé) ; incapable d'expliquer **I3, I6, I8, I9**. | Jamais implémentée dans le dépôt mais souvent invoquée par défaut. | **CLOS** (sous sa forme classique à table couplée) |
| **R7 Contraste E brut (`-m/-g` marqueur de fin de paragraphe)** | À marge physique égale (`Δx1 ≤ 150`, `Δx0 ≤ 300`, `rel_prefix ≥ 0,80`), `PARA_END = 23,7–24,3 %` vs `WRAP_END = 24,3 %` (`p = 1,00`), idem en Main 3 (`p = 0,79`). | R7 n'avait pas la coordonnée `x1` ; R05 l'a repris sans contrôle. | **CLOS** comme marqueur de fin de paragraphe (remplacé par `Short_PARA` anti-clitiques **I6**) |
| **`Excess_I` (Montemurro–Zanette) et `RepRatio(k=1)` adjacent comme preuves de sémantique** | `Timm_clean` (sans message) atteint `Excess_I = +0,538` et `RepRatio rare = 3,22×`, devant `ZL_B` (`+0,317`, `2,12×`) et le latin/italien. | Cité dans la littérature et dans R02 sans contrôle négatif Timm/`v4` sur les mêmes métriques. | **CLOS** comme test sémantique (remplacé par `rare_tfidf` conjugué à `d ≥ 2` **I8**) |
| **Re-tokenisation simple d'espaces (`R0–R7`)** | R03 teste 8 schémas de fusion/coupe : aucun ne ramène le Voynich au profil d'une langue naturelle. | Évalué en R03. | **CLOS** |
| **Substitution globale inter-mains (« Pierre de Rosette »)** | R03 : seul un transducteur suffixal local (`{-ol,-or}→-edy`, `+0,170` cosinus) généralise ; les substitutions globales de lettres échouent. | Évalué en R03. | **CLOS** |
| **Écho vertical immédiat (`d_line = 1`)** | R02 montre `d_line = 1 ≤ d_line = 2..3` ; l'impression d'écho venait du mélange de page entière de `batterie.py:88`. | Codé dans `batterie.py` / `v4`. | **CLOS** |
| **Phase 51 `xib` `Conv1d` en l'état** | `STATIC_PERFORMANCE_AUDIT.md:49-82` (`context_weight=0.0`, 4,39 G-MAC gâchés) + crash `int64` JSON sur 51001/51002. | Bloqué en P51 sans toucher au Voynich. | **CLOS** tant que l'architecture amont n'est pas réécrite |
| **Couleurs de peinture (`COULEURS.json`), géométrie des 324 étoiles (Cahier T) & ordre Layfield–Davis Tab. 14** | R04 : tests nuls sur pigments et étoiles ; Tab. 14 chute au rang `#105/120` (ZL) / `#117/120` (IT) en excès directionnel. | Évalué en R04. | **CLOS** |

---

### 5.2. LA prochaine expérience concrète n°1 (et les 2 suites ordonnées)

#### Expérience n°1 (Priorité absolue — faisable immédiatement sur les fichiers locaux, 0 téléchargement)
**Titre** : *Décomposition orthogonale du couplage lexical (bigrammes hors-sandhi/hors-édition & mots rares conjugués à travers le pli) pour départager Classe A et Classe B*

- **Pourquoi c'est l'expérience la plus discriminante maintenant** : les deux seules classes encore en vie (**Classe A** : encodage compositionnel par créneaux d'un texte structuré ; **Classe B** : générateur par créneaux à mémoire de bifeuillet) font des **prédictions opposées** exactement là où les données locales ont déjà un signal statistique fort (`p < 10⁻³`) — le gain bigramme Dirichlet (`+0,0476` vs `+0,0015` pour `v4`), le partage de mots rares à travers le pli (`d ≥ 2`), et l'exclusion des clitiques en `Short_PARA`.
- **Données locales (déjà dans `/agent/repos/voynich-research`)** : `ZL3b-n.txt`, `IT2a-n.txt`, `register.json.gz`, `voynich_phase28/data/source_texts/{latin,italian}.txt`, `nathist_book16.txt`.
- **Protocole pré-enregistré (conforme aux règles d'arrêt d'`AGENTS.md`)** :
  1. **Calibrer d'abord les 2 contrôles (avant de scorer le Voynich)** :
     - **Contrôle négatif fort (Classe B)** : implémenter `v8_slots_bifolio` (générateur 4-créneaux calibré sur `ZL_B` avec `k*=2`, `Fano≈0,60`, mémoire de **bifeuillet** avec 1–2 retouches d'édition, règle de sandhi `w1[-1] → w2[0]`, compression de marge `Δx0` : élision `-e-` et `-m/-g`). Vérifier qu'il reproduit `I1, I2, I3, I5` et la localité `TF-IDF` de bifeuillet (200 simulations).
     - **Contrôle positif fort (Classe A)** : encoder `Apuleius` (latin, `22,7k` mots, structuré en cahiers/bifeuillets de mêmes longueurs) et un corpus botanique/recettes latin/italien via un **code factorisé à 3–4 créneaux** (type table Ave Maria / bigrammes-syllabes indépendants) + exactement la même couche aval de sandhi et de compression de marge (200 simulations).
     - **Porte d'abstention** : si le détecteur ci-dessous ne sépare pas Classe A (≥ 95 % de détection) de Classe B (≤ 5 % de faux positifs) sur les 400 simulations, **s'abstenir et ne pas scorer le Voynich**.
  2. **Les 3 mesures orthogonales pré-fixées (évaluées en split strict par bifeuillets pairs/impairs sur `ZL3b-n` ET `IT2a-n`)** :
     - **M1 — Gain bigramme lexical pur (`G_lex`)** : calculer le gain Dirichlet hors-échantillon `(w_i, w_{i+1})` **en excluant** (i) toutes les paires à distance de Levenshtein `≤ 2` (suppression des échos/auto-copies) ET (ii) en remplaçant le modèle unigramme de référence `P(w_{i+1})` par le modèle conditionnel de frontière exacte **`P(w_{i+1} | w_i[-1], w_{i+1}[0])`** (suppression intégrale du sandhi et de Contraste I !).
     - **M2 — Excès de mots rares conjugués non-édités (`R_conj`)** : dans Herbaire A (`Q A–G, H1`) et Cahier T (`Q T, H3`), recalculer le Δ centré par strate et la permutation intra-strate (`5 000` tirages) sur les mots rares (`2 ≤ df ≤ 4` feuillets, `d ≥ 2`) **après avoir regroupé les variantes à distance d'édition ≤ 1 en une seule classe d'équivalence (lemme graphique)** et **contrôlé par régression sur la distance de style `morph_L1`**, et mesurer le même score entre **`fRos (H4)` et `f85–86 (H2)`** (inter-mains!).
     - **M3 — Signature distributionnelle de `Short_PARA` en milieu de ligne (`S_clause`)** : tester si les types lexicaux enrichis à `Short_PARA` (`dx1 > 150`, hors `-m/-g` et `len ≤ 2`) prédisent en **milieu de ligne (`MID_LINE`)** une rupture d'entropie conditionnelle ou un redémarrage syntaxique sur le mot suivant `w_{i+1}` (au-delà du sandhi `w_i[-1] → w_{i+1}[0]`).
- **Critères de réfutation sans ambiguïté** :
  - **Issue → Favorise Classe B (et réfute tout encodage conservant la syntaxe mot-à-mot/créneaux d'une langue)** : sur `ZL` et `IT`, `G_lex ≤ +0,005` bit/mot (dans la distribution `≤ p95` de `v8_slots_bifolio`), `R_conj` disparaît après lemmatisation d'édition ≤ 1 et contrôle `morph_L1` (`p > 0,05`), et `S_clause` est nul (`p > 0,05`).
  - **Issue → Réfute Classe B (et établit une structure syntagmatique/lexicale externe de Classe A)** : sur `ZL` et `IT`, **`G_lex ≥ +0,015` bit/mot** (`> max` des 200 `v8_slots_bifolio`, `p < 0,005`) **ET** **`R_conj` reste significatif (`p < 0,01` sur ZL & IT)** après lemmatisation d'édition ≤ 1 et contrôle `morph_L1` (avec excès de lemmes rares partagés entre `fRos` H4 et `f85–86` H2).
  - **Issue intermédiaire / abstention** : `G_lex` nul mais `R_conj` persistant → pointerait vers une **table/liste thématique par bifeuillet sans syntaxe inter-mots** (nomenclateur/catalogue de termes ou générateur à graines thématiques par bifeuillet).

#### Deux expériences suivantes ordonnées (conditionnelles au résultat de l'Expérience n°1)

- **Expérience n°2 (si Classe A survit à Exp. #1, ou en parallèle sur la rupture A/B)** : *Dissection de la frontière A/B intra-scribe (`H3` : `f58r/v` vs Cahier T ; `H4` : `f67–70` vs `fRos`) et criblage du filtre `I1–I4` sur les systèmes historiques 1404–1438*.
  - Comparer les profils `S4`, `ed/d`, bigrammes `G_lex` et vocabulaire de `f58r/v` (H3, `$L=A`, `ed/d = 4,5 %`) vs Cahier T (H3, `58,1 %`) et `fRos` (H4, `30,9 %`) vs `f67–70` (H4, `3,3 %`) : déterminer si la différence A/B chez un *même scribe* est une **substitution de table de créneaux** (même distribution de radicaux, terminaisons permutées) ou un **changement de corpus/langue source**, tout en passant des corpus historiques 1404–1438 (latin abrégé, vénitien/lombard, MHG, occitan) à travers des encodages par créneaux (Ave Maria, syllabaires factorisés, sténographie tironienne) sur le filtre éliminatoire `Δ(2→3) ≤ 0,03` + `Fano ≤ 0,70` + `G_lex`.
- **Expérience n°3 (audit paléographique & codicologique ciblé sur les données locales)** : *Vérification visuelle et statistique des 446 ligatures `{...}`, des 35 étiquettes `@Lc` (espaces sur jarres) et intégration de `fRos` + `f115r` corrigé dans une batterie unifiée sans bugs*.
  - Isoler l'effet exact des `446` `{...}` sur l'inventaire paléographique `S4`, vérifier sur les boîtes Allen (`register.json.gz`) si les composés `@Lc` présentent des micro-espaces internes expliquant leur longueur `7,00`, et livrer une suite de référence corrigée (Timm sans `#`, `fabriquer4.py` split strict, `fusion.py` Dirichlet + `REGLAGES` B, `two_constraints.py` `f115r` L13) comme socle propre pour toute expérience ultérieure.
