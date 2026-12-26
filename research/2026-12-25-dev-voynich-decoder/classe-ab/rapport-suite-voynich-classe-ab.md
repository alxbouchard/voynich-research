# Suite de l'étude critique Voynich MS 408 — Nettoyage métrologique, test pré-enregistré Classe A contre Classe B et arbitrage sur l'Étape 3

**Date** : 25 décembre 2026  
**Dépôt audité (lecture seule stricte)** : `https://github.com/alxbouchard/voynich-research` — révision `HEAD = 718162ac949b85c81b750e18c725ccce730adf2b` (`main`, `git status --short` vide avant et après chaque exécution ; aucune modification de code sur le dépôt, aucune branche, aucun commit, aucune PR).  
**Méthode choisie pour les corrections** : scripts d'analyse autonomes et reproductibles conservés dans la Bibliothèque du projet (conformément à la préférence exprimée de privilégier des scripts séparés sans pousser sur `main`).  
**Règle épistémique (`AGENTS.md`)** : aucun déchiffrement, aucune langue source, aucune clé ni aucun sens de mot n'est établi ici.

---

## 1. Verdict exécutif

| Décision | Verdict vérifié |
|---|---|
| **Verdict formel du test pré-enregistré** | **ABSTENTION (fermement orientée Classe B)** |
| **Classe A quasi-bijective / déterministe** *(texte structuré encodé 1-à-1 par créneaux puis recopié)* | **RÉFUTÉE** sur 4 fronts indépendants (`I1`, `M1` Currier B, `M2` réparé, `M3` corrigé), y compris contre un encodeur morphologique exigeant alignant désinences sur `a[-2:]` et mots-outils sur `b[:2]`. |
| **Issue intermédiaire** *(catalogue / nomenclature thématique par bifeuillet sans syntaxe)* | **RÉFUTÉE** : une fois `M2` réparé par normalisation orthographique conservatrice (`slot_ortho_norm`, `TPR = 97,5 %`, `AUC = 0,997` sur l'intermédiaire), le Voynich tombe **sous la moyenne de Classe B** (`+0,0052 ZL`, `p = 0,217` ; `+0,0023 IT`, `p = 0,357` vs `+0,00816` Classe B). |
| **Classe B pure (`v8_slots_bifolio`)** | **NON VALIDÉE INTÉGRALEMENT EN L'ÉTAT** : `v8_slots_bifolio` sous-reproduit encore le sandhi réel (`MI_1char` à 44 %, `MI_2char` à 58 %), la concentration Zipf (`top50 = 22,9 %` vs `37,6 %`) et `H2` (`+0,27` bit/car), et **Herbaire A (`A_1_H`)** conserve un petit résidu formulaire reproductible (`+0,0046` à `+0,0063` bit/paire, `p = 0,012–0,025`) ; par ailleurs une Classe A fortement homophonique (`k ≥ 3–5`) devient indiscernable de Classe B sur `M1/M2/M3`. |
| **Étape 3 (encodages par créneaux et dialectes 1404–1438)** | **NON LANCÉE — BLOQUÉE (NON-GO SANS AMBIGUÏTÉ)**. |

---

## 2. Étape 1 — Nettoyage et quantification avant / après des 5 biais du dépôt

Toutes les corrections ont été implémentées dans un module autonome stdlib (`voynich_clean_io.py`, auto-testé) et un banc d'audit déterministe (`run_clean_audit.py`), sans modifier le dépôt.

| # | Biais vérifié (fichier : lignes) | Métrique affectée | Avant (biaisé) | Après (corrigé) | Delta exact | Effet sur l'interprétation |
|---|---|---|---|---|---|---|
| **1** | **Fuite circulaire** dans `research/2026-12-19-fabrication/fabriquer4.py:16-25, 103-107` (50 graines `301..350`) | `mots_existants` de `v4_B` (`REGLAGES4`) et `v4_A` (`REGLAGES4_A`) | `v4_B = 0,8033` (écart `-2,40 pp`) ; `v4_A = 0,7862` (`+2,64 pp` au-dessus de A) | `v4_B = 0,7464` (pages 50/50, **`-7,42 pp`**) / `0,7406` (bifolios, **`-7,37 pp`**) ; `v4_A = 0,6817` (bifolios, **`-5,87 pp`**) | **`-5,70` à `-6,27 pp`** en B ; **`-9,01` à `-10,45 pp`** en A | L'écart réel de `v4_B` face à Voynich B **triple** (`-2,4 → -7,4 pp`). En A, le signe **s'inverse** complètement (`+2,64 pp → -5,87 pp`). |
| **2a** | **Witten-Bell non calibré** dans `research/2027-01-02-signes-interchangeables/fusion.py:25-54` (S83) | Gain bigramme OOS (bits/paire) : `ZL_B`, `v4_B`, `Apulée 23k` | `WB_bug` (`obs < 0`, `nul < 0`) : `ZL_B = +0,2153`, `v4_B = +0,0865`, `Pline 9k = +0,1630` | `Dir_wb1` (bifolios, `nul ≈ 0`) : `ZL_B = +0,04473` (`→ +0,07454` post-S83), `v4_B = +0,00238`, `Apulée 23k = +0,07938`, `Manzoni 23k = +0,38445` | `v4_B` chute **×30–55** ; `ZL_B < Latin` à 23k mots | La « dépendance » de `v4_B` venait à >95 % d'un sous-lissage (`miss_rate = 64–77 %`). À taille égale (23k mots), `ZL_B` est à **56 %** du latin d'Apulée (inversant l'affirmation S83 « `ZL_B` > latin ») et **9–18×** au-dessus de `v4/v6`. |
| **2b** | **`REGLAGES6_A.json` appliqué à `v6_B`** dans `fusion.py:86` *(nuance vérifiée : `REGLAGES6_B.json` n'existe pas dans le dépôt)* | `Dir_wb1` sur `v6_B` (10 graines `2001..2010`, bifolios) avant → après S83 | `v6_B_R6A` (`accord=0,28`) : `0,00308 → 0,00989` ($\Delta = +0,00681$) | `v6_B_R4` (`accord=0,669`) : `0,00506 → 0,01840` ($\Delta = +0,01334$) ; `v6_B_accordB` : `0,00584 → 0,01852` | **+64 % à +90 %** avant ; **+86 % à +87 %** après | Rétablir les réglages B double presque le gain de `v6_B`, qui reste néanmoins **4× sous `ZL_B`** (`0,07454`, $\Delta = +0,02981$). |
| **3** | **En-tête `#Properties` de Timm** ingéré dans **7 scripts** (`executer.py:43`, `mesures.py:98`, `repetition.py:48`, `roues.py:56`, `listes.py:95`, `batterie.py:107`, `fusion.py:84`) | 35 lignes, 70 tokens (max 47 car.) : `fano_len`, `skewness`, `h2`, `Dir_wb1`, `chaines_debuts` | `fano = 0,8468`, `skew = 6,249`, `h2 = 2,0822`, `Dir_wb1 = 0,02401`, `chaines = 1,37` | `fano = 0,5173`, `skew = 0,174`, `h2 = 2,0226`, `Dir_wb1 = 0,01884`, `chaines = 1,22` | `fano` **`-38,9 %`**, `Dir_wb1` **`-21,5 %`**, `h2` `-0,060` bit | Timm propre est **plus sous-poissonien que Voynich B** (`0,517` vs `0,621`). L'en-tête gonflait sa dépendance OOS de `+22` à `+32 %` (`Dir_wb1`/`Dir_lap1`) et ses chaînes de débuts de ligne de `+12 %`. |
| **4** | **Trois biais IVTFF** : `f115r` (`<@H=2>/<@H=3>` ignoré dans 59/75 scripts), pontage `<->`/`None`/`<~>` (`commun.py:47`, `batterie.py:71`), `$` omis dans `h2` (`batterie.py:79`) | Comptes H2/H3, `sens_ordre` (`ZL_A`), `h2` (`ZL_B` vs `Timm` vs `Latin`) | `H@ = 45` lignes (`43` en R7) ; `ZL_A sens_ordre = 0,1738` (ponté) ; `h2_sans_$`: `ZL_B = 2,1763`, `Timm = 2,1376`, `v4_B = 2,1936` | `H2 +12` (`+128` tok.) / `H3 +33` (`+331` tok.) ; `ZL_A sens_ordre = 0,1958` ; `h2_avec_$`: `ZL_B = 1,9961`, `Timm = 2,0226`, `v4_B = 2,0681` | Pontage **dilue** `sens_ordre` de **`-11,22 %`** (`+591` fausses paires en A) ; `$` omis gonfle `ZL_B` de **`+0,180` bit** vs `+0,011` en latin | `f115r` est l'unique folio `$H=@` (sa récupération laisse `B_all` R7 invariant et réplique Contrastes E/I sur bifolios impairs/pairs). L'omission de `$` crée un biais **16×** plus fort sur le Voynich que sur le latin, **inverse** `Timm_clean` vs `ZL_B` et masque 75 % de l'erreur `h2` de `v4_B`. |
| **5** | **Absence de `fRos` et `f116v` dans `IT2a-n.txt`** (227 vs 225 folios ; 3 séries `ZL_full` / `ZL_aligned_IT` / `IT_full`) | Profil Main 4 (`ed/d`, tokens), `Dir_wb1` split pages vs bifolios | `ZL_full` : `H4 all ed/d = 0,1937` (`3 559` tok.) ; `B prose pages[0::2] = 0,05370` | `ZL_aligned_IT` : `H4 all ed/d = 0,1541` (`3 033` tok.) ; `B prose pages[0::2] = 0,04866` (bifolios : `0,04473 → 0,04467`) | `H4 ed/d` **`+25,7 %`** (`+58,3 %` prose) ; artefact parité pages **`-0,00504` bit (`-9,4 %`)** | `fRos` est l'unique folio `$H=4 $L=B` (10/10 voisins TF-IDF en Langue B). Son retrait décale la parité d'un split naïf `pages[0::2]` (`-9,4 %`), artefact totalement éliminé par le **split strict par bifolios** (`0,00006` bit d'écart). |

---

## 3. Étape 2 — Protocole pré-enregistré Classe A contre Classe B et contre-audit indépendant

Pour garantir la rigueur scientifique, l'Étape 2 a été exécutée en trois phases strictement ordonnées (`Phase A → Phase B + verrouillage SHA-256 → Phase C`), suivie d'un **contre-audit contradictoire indépendant** qui a inspecté chaque script, chaque SHA-256 et stress-testé tous les points vulnérables (`M1`, `M2`, `M3` et réalisme Phase A).

### 3.1 Phase A — Contrôles réalistes (450 simulations déterministes)

- **Contrôle négatif Classe B (`v8_slots_bifolio`, 200 simulations)** : générateur combinatoire sans message à 4 créneaux, mémoire paramétrique persistante par bifeuillet (`σ = 0,41`, reproduisant `I8 Δ TF-IDF = +0,0497` vs Voynich `+0,0490`), sandhi (`Contraste I = +42,1 pp` vs `+39,6 pp`), couche calligraphique d'obstacles `<->`/marge droite (`Margin_WRAP -m/-g = 0,235` vs `0,245`, `0` potence après `<->`), clôture non-marge `Short_PARA` (`len ≤ 2 = 0,0126` vs `0,0135`), mur d'ordre 2 (`I1 S0 wb_delta = +0,0143` vs `+0,0134`) et Fano `0,597` vs `0,621`.
- **Contrôle positif Classe A (200 simulations : 100 latin Apulée+Pline livre 16, 100 italien Manzoni *I Promessi Sposi*)** : tranches 100 % disjointes sans bouclage, encodage compositionnel à 3–4 créneaux + même couche calligraphique aval.
- **Contrôle diagnostique intermédiaire (50 simulations)** : même encodage thématique par bifeuillet, mots mélangés à l'intérieur de chaque bifeuillet (lemmes rares conservés à `d ≥ 2`, syntaxe détruite).
- **Limites de réalisme documentées par le contre-audit** : défaut bidirectionnel honnêtement consigné — le simulateur Classe A de l'Étape 2 viole `I1` (`S0 k* = 3,0–3,17`, `kn_gain(2→3) = +0,046/+0,061`, soit 4,8–6,4× le Voynich) et surestime `B_types` en latin (`2,34×`), tandis que `v8_slots_bifolio` sous-reproduit `MI_1char` (44 %), `MI_2char` (58 %), `top50` (22,9 % vs 37,6 %) et sur-reproduit `H2` (`+0,27` bit/car) et `morph_L1` (`+70 %`).

### 3.2 Phase B — Porte d'abstention pré-enregistrée (`≥ 95 %` TPR Classe A / `≤ 5 %` FPR Classe B)

Verrouillée avant tout scoring du Voynich (`protocol_locked.json`, `2026-12-25T16:26:31Z`, 5/5 SHA-256 vérifiés intacts par le contre-audit ; zéro fuite dans le split par bifeuillets pairs/impairs : 26 vs 26 bifeuillets disjoints).

| Mesure | Seuil verrouillé `τ` | Validation OOS (`100+100`) : A · B FP | Jeu complet (`200+200`) : A · B FP | Intermédiaire (`50`) | ROC-AUC (A vs B / Int vs B) | Statut verrouillé AVANT Voynich |
|---|---:|---|---|---:|---|---|
| **M1 `G_lex`** (`κ=1000`, `(L,H)`, `Lev>2`, `bnd1`) | `+0,000760` | **`100/100`** (`50/50` Lat, `50/50` Ita) · **`0/100`** | **`200/200` (100 %)** · **`0/200` (0 %)** | `0/50` (0 %) | `1,0000` / `0,0000` | **CONFIRMATOIRE (PASS)** |
| **M2 `R_conj`** (`2≤df≤4`, étoile `Lev≤1`, `morph_L1`) | `+0,020079` | `30/100` (`6/50`, `24/50`) · `15/100` | `62/200` (`31,0 %`) · `19/200` (`9,5 %`) | `29/50` (`58 %`) | `0,7179` / `0,8501` | **ÉCHEC PORTE → ABSTENTION / EXPLORATOIRE** |
| **M3 `S_clause`** (FE-OLS saut de surprise `s_SP`) | `+0,000840` | `88/100` (`41/50`, `47/50`) · `6/100` | `180/200` (`90,0 %`) · `10/200` (`5,0 %`) | `3/50` (`6 %`) | `0,9298` / `0,5037` | **ÉCHEC PORTE → ABSTENTION / EXPLORATOIRE** |

*Diagnostic du contre-audit sur l'échec Phase B de M2* : `metrics.py:99-138` utilisait un clustering en étoile `Lev ≤ 1` qui avalait **58,1 % (`885/1 523`)** des mots rares dans des hubs `df ≥ 5` (`chedy` = 47 types, `chol` = 45, `dar` = 41). Le remplacer par une normalisation orthographique EVA conservatrice (**`slot_ortho_norm`** : `eee→ee`, `iiin→iin`, `ckh/cth/cph/cfh → k/t/p/f`, seulement 6,0 % d'absorption) **restaure la puissance à `82,5 %` TPR Classe A (`65 %` Latin, `100 %` Italien ; `AUC = 0,915 / 1,000`) et `97,5 %` TPR Intermédiaire (`AUC = 0,997`) à `5 %` FPR Classe B** (100 % / `AUC = 1,000` sur un catalogue thématique à 5 termes rares/bifeuillet).

### 3.3 Phase C — Scoring du Voynich (split bifeuillets pairs/impairs, `ZL3b-n` et `IT2a-n`) et corrections du contre-audit

| Mesure | `ZL_full` (227 p.) | `ZL_aligned` (225 p.) | `IT2a-n` (225 p.) | `ZL_strict_dot` (sans `,`) | Position vs contrôles et audit |
|---|---:|---:|---:|---:|---|
| **M1 `G_lex` verrouillé (`bnd1`)** *(confirmatoire)* | **`+0,003319`** (`IC 95 % [-0,00020 ; +0,00684]`, `p_perm = 0,0033`) | **`+0,003319`** | **`+0,002658`** (`IC [-0,00028 ; +0,00560]`, **`< min` des 200 Classe A `+0,00310`**) | **`+0,001230`** (chute `-63 %` ; `B_H3 = +0,00003`) | `> τ = +0,000760` (car `v8` sous-reproduit le sandhi 2-car et ignore `,`), mais **sous le seuil `+0,005/+0,015`** du protocole et `IC 95 %` traversant zéro. `Timm_clean = -0,002212`. |
| **M1 audit `ALL3_bnd3` (`LHI + len≥3 + a[-3:]→b[:3]`) — excès vs nul intra-position `I4`** *(exploratoire corrigé du biais de Jensen)* | Global `+0,00216` (`p=0,025`) ; **Currier B : NUL** ; **Herbaire A `A_1_H` : `+0,00458` (`z=+3,55`, `p=0,012`)** | idem | Global `+0,00245` (`p=0,012`) ; **Herbaire A `A_1_H` : `+0,00484` (`z=+3,44`, `p=0,025`)** | **Currier B toutes strates NUL (`p = 0,12–0,79`)** ; **Herbaire A `A_1_H` : `+0,00496` (`z=+3,76`, `p=0,012`)** | Tout Currier B disparaît (`B_2_B p=0,123`, `B_2_H p=0,790`, `B_3_S p=0,173`, `B_5_H p=0,716`). Seul **Herbaire A (`A_1_H`)** garde un faible résidu formulaire (`chol daiin`, `daiin cthor`, `daiin chckhy`). |
| **M2 `R_conj` verrouillé (`step2_star_lev1`)** *(exploratoire)* | `+0,00178` (`p=0,399`) | `+0,00295` (`p=0,353`) | `+0,01530` (`p=0,113`) | `+0,00178` (`p=0,399`) | Nul sur ZL et IT (`< τ = +0,02008`). |
| **M2 réparé (`slot_ortho_norm`, `AUC = 0,997` sur Interm.)** *(contre-audit)* | **`+0,0052`** (`p=0,217`) · Herbaire A `+0,0107` (`p=0,103`) · Cahier M `-0,0256` (`p=0,819`) · Cahier T `-0,0002` (`p=0,488`) | **`+0,0053`** (`p=0,216`) | **`+0,0023`** (`p=0,357`) · Herbaire A `-0,0022` (`p=0,622`) · Cahier M `-0,0194` (`p=0,743`) · Cahier T `+0,0288` (`p=0,034`) | — | **Sous la moyenne de Classe B (`+0,00816`)** et 4–15× sous Classe A (`+0,0214 / +0,0392`) et Intermédiaire (`+0,0524`). `fRos` H4 vs `f85–86` H2 dans B : `+0,0040`, **`p = 0,342`** (2 mots). **82–94 %** des rares bruts de l'Étude 1 étaient des variantes `Lev=1` (`-m`, `-eedy`, `eee`) de mots fréquents `df ≥ 5`. |
| **M3 `S_clause` verrouillé** *(exploratoire)* | `-0,00121` (`p=0,687`) | `-0,00121` (`p=0,771`) | `-0,00120` (`p=0,716`) | `-0,00065` | Nul / légèrement négatif (`S_pi_reset p = 0,51 / 0,55`). |
| **M3 corrigé (intra-main + exclusion des 76 troncatures Allen `exact_allen`)** *(contre-audit)* | **`-0,00227`** (`t=-1,95`) · **`B_H2 = -0,00780` (`t=-2,95`)** · Exogène `rel_prefix<0,70` : `-0,00261` (`p=0,874`) | — | **`-0,00191`** (`t=-1,64`) · **`B_H2 = -0,00727` (`t=-2,67`)** · Exogène : `-0,00221` (`p=0,897`) | — | Encore plus négatif après correction. Les 4 tests directs sur `w_{i+1}` (`surprisal`, `qo-`, potences, longueur) sont **tous nuls sous FE `a[-3:]`** (`t = +0,35` à `+1,57`). |

### 3.4 Test de stress anti-faux-négatif Classe A (encodeur morphologique exigeant et homophonie)

Pour écarter le risque que le contrôle `bnd2`/`ALL3` efface artificiellement une vraie Classe A dont les créneaux porteraient la grammaire, le contre-audit a construit des encodeurs plus exigeants :
- **`ClassA_MorphDet` (1-à-1 déterministe)** : projette *déterministiquement* les désinences latines/italiennes sur `a[-2:]` (`-dy/-ey/-in/-ol/-ar/-or/-am`) et les mots-outils/prépositions sur `b[:2]` (`qo-/ch-/sh-/ok-/ot-/da-/ol-`). Résultat : **le signal lexical des racines survit clairement** sous `bnd2` (`+0,0046` Latin / `+0,0491` Italien) et `ALL3` (`+0,0029` / `+0,0325`), avec `M2 réparé = +0,0217` (Latin) et `M3 = +0,00180` — tout en violant encore `I1` (`S0 k* = 3,0`, `kn_gain = +0,064/+0,103`). **Aucun faux négatif contre une Classe A déterministe.**
- **Forte homophonie (`ClassA_MorphI1_k3`, `k5`, `SlotDist`)** : dès `k = 3` à `5` variantes par radical, **M1 (`-0,0010` à `-0,0023`), M2 (`-0,0022` à `+0,0097`) et M3 (`+0,00001` à `+0,00042`) s'effondrent tous ensemble dans la bande de Classe B**, tout en échouant encore `I1` en `S0` (`k* = 3,0`, `kn_gain = +0,037` à `+0,076`).

---

## 4. Conclusion et arbitrage sur l'Étape 3 (dialectes 1404–1438)

### 4.1 Pourquoi la conclusion est **ABSTENTION (fermement orientée Classe B)**

1. **Ni Classe A déterministe, ni issue intermédiaire ne tiennent** : la première est réfutée sur 4 fronts (`I1`, `M1` Currier B, `M2` réparé, `M3` corrigé), la seconde est réfutée par `M2` réparé (`AUC = 0,997`, Voynich sous la moyenne de Classe B, 82–94 % des rares bruts de l'Étude 1 ramenés à des variantes `Lev = 1` de mots fréquents).
2. **Pourquoi « Abstention orientée Classe B » plutôt que « Classe B définitivement prouvée »** : (i) la porte pré-enregistrée 3/3 a échoué en Phase B sur M2 et M3 avant scoring ; (ii) `v8_slots_bifolio` sous-reproduit encore `MI_1char`, `MI_2char`, `top50` et `H2` et n'explique pas le petit résidu formulaire de **Herbaire A (`A_1_H` : `+0,005` bit/paire)** ; (iii) une Classe A ultra-homophonique (`k ≥ 3–8`) présente une dégénérescence informationnelle avec Classe B sur M1/M2/M3.

### 4.2 Conséquence directe : **l'Étape 3 n'est PAS lancée**

Conformément à la consigne explicite et aux règles d'arrêt (`AGENTS.md`, `docs/PISTES.md`), **la recherche d'encodages par créneaux et de dialectes 1404–1438 est bloquée**. Ce résultat implique deux choses concrètes :
- **Sur un encodage quasi-bijectif**, la piste est déjà réfutée par les données.
- **Sur un encodage ultra-homophonique / à pertes** (seule échappatoire théorique résiduelle de Classe A), la surface de 38 000 mots ne conserve ni l'excès bigramme lexical (Currier B nul), ni les lemmes rares thématiques par bifeuillet, ni la coupure clausale nécessaires pour séparer un dialecte européen de 1404–1438 d'un générateur combinatoire ; tester des listes de dialectes produirait immanquablement du surapprentissage et des faux positifs.

**Seule étape légitime envisageable si l'on souhaite clore totalement le résidu (hors recherche de langue)** : calibrer un générateur Classe B de seconde génération **`v9`** reproduisant conjointement `H2 ≈ 1,76`, `MI_1char ≈ 0,25`, `MI_2char ≈ 0,42`, `top50 ≈ 37,6 %` et les séparateurs `,`, afin de déterminer si le petit résidu d'**Herbaire A (`A_1_H`, `+0,005` bit/paire** : `chol daiin`, `daiin cthor`, `daiin chckhy`) provient d'un gabarit formulaire en Currier A ou d'une contrainte non procédurale propre à la section botanique A.

---

## 5. Modèles, réglages et traçabilité d'exécution

| Rôle | Agent | Modèle demandé / utilisé | Réglages (`model_options`) | Périmètre vérifié |
|---|---|---|---|---|
| **Orchestrateur racine** | `bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73` | `gemini-4-neon` *(vérifié via `run-info`)* | Non exposé par `run-info` sur le nœud racine | Coordination, arbitrage, synthèse finale et canvas |
| **Étape 1 — Nettoyage métrologique** | `Mesures biaisées Voynich` (`bc-f8a028f1-4978-514c-a338-1a57c0ae70e7`) | `gemini-4-neon` | `reasoning_effort: "xhigh"` *(repris 1 fois après erreur fournisseur transitoire avec mêmes modèle et réglage)* | 5 biais avant/après, `voynich_clean_io.py`, `run_clean_audit.py`, `results.json` |
| **Étape 2 — Test pré-enregistré A vs B** | `Protocole Classe A contre B` (`bc-21965754-b695-54bf-9a72-fd62cad9e032`) | `gemini-4-neon` | `reasoning_effort: "xhigh"` | Phase A, 450 simulations Phase B, verrouillage SHA-256, Phase C `ZL`/`IT`, forensique M1 |
| **Contre-audit indépendant Étape 2** | `Audit contradictoire test A/B` (`bc-1b3705d5-e406-59b0-9591-888ffe26ec2b`) | `gemini-4-neon` | `reasoning_effort: "xhigh"` | Vérif. 5/5 SHA-256, ablation 2×2 M2 + `slot_ortho_norm`, stress-test M1 (`ClassA_MorphDet`, `k=3–5`, nul `I4`), correction 76 troncatures Allen M3 |
| **Étape 3 — Dialectes 1404–1438** | *Non lancée* | — | — | Bloquée par le verdict vérifié de l'Étape 2 |

**État du dépôt vérifié** : `/workspace` inchangé à `718162ac949b85c81b750e18c725ccce730adf2b` (`main`, zéro modification, zéro branche créée).
