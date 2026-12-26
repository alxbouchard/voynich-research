---
cursor:
  subagentId: "bc-21965754-b695-54bf-9a72-fd62cad9e032"
---

# Étape 2 — Test pré-enregistré Classe A vs Classe B sur le manuscrit de Voynich (MS 408)

**Date** : 25 décembre 2026  
**Dépôt audité (lecture seule stricte)** : `/agent/repos/voynich-research` — révision `HEAD` vérifiée au début et à la fin : `718162ac949b85c81b750e18c725ccce730adf2b` (`git status --short` vide, aucune branche, aucun commit, aucune PR).  
**Références méthodologiques appliquées** : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/docs/rapport-etude-voynich.md`, `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/06-critical-synthesis.md`, `/agent/repos/voynich-research/AGENTS.md`.  
**Scripts et données générées** : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/`.

> **Verdict formel pré-enregistré : ABSTENTION (Classe A standard et issue intermédiaire « catalogue thématique » toutes deux non établies / réfutées ; profil fortement orienté Classe B enrichie, mais la porte globale 3/3 échoue en Phase B et le modèle négatif `v8_slots_bifolio` à sandhi 1-caractère est dépassé sur M1 par un résidu non syntagmatique).**  
> **Conséquence pour l'Étape 3 (encodages par créneaux et dialectes 1404–1438) : BLOQUÉE en l'état.** Aucun déchiffrement, aucune lecture de langue ni aucune traduction ne sont établis.

---

## 1. Synthèse exécutive

Nous avons exécuté dans l'ordre strict **Phase A → Phase B (verrouillage SHA-256 avant scoring) → Phase C (scoring Voynich)** le test pré-enregistré départageant :
- **Classe A** : texte naturel structuré (latin d'Apulée + Pline livre 16 ; italien de Manzoni, tranches strictement disjointes par bifeuillet sans aucun chevauchement ni bouclage) encodé par un système compositionnel réaliste à 3–4 créneaux voynichiens, puis soumis à la couche calligraphique aval ;
- **Classe B (`v8_slots_bifolio`)** : générateur combinatoire sans message par créneaux à mémoire paramétrique persistante de bifeuillet (reproduisant l'excès TF-IDF inter-pli `I8` du Voynich : `+0,0497` vs `+0,0490`), échos locaux d'édition, sandhi inter-mots, couche d'obstacles `<->`/marge droite et clôture non-marge `Short_PARA` sans syntaxe ;
- **Contrôle diagnostique intermédiaire** : même encodage thématique par bifeuillet que la Classe A, mais mots mélangés à l'intérieur de chaque bifeuillet physique (lemmes rares thématiques conservés à `d ≥ 2`, syntaxe séquentielle détruite).

**Trois résultats majeurs structurent le verdict :**
1. **Échec documenté de la porte 3/3 en Phase B (AVANT de voir le Voynich)** : sur les 450 simulations déterministes (`200` Classe B + `200` Classe A [`100` latin + `100` italien] + `50` Intermédiaire), **seule M1 (`G_lex`, `κ = 1000`, `τ = +0,000760`) passe la porte confirmatoire `≥ 95 % / ≤ 5 %`** (`100/100` hors-échantillon Classe A, `0/100` faux positifs Classe B ; `200/200` et `0/200` sur le jeu complet ; `0/50` sur Intermédiaire ; `AUC = 1,0000`). En revanche, **M2 (`R_conj`) échoue** (`31,0 %` TPR Classe A, `9,5 %` FPR Classe B, `AUC = 0,7179`) parce que `n = 25` paires conjuguées à `d ≥ 2` manquent de puissance face à une dérive paramétrique réaliste de bifeuillet ; **M3 (`S_clause`) échoue juste sous le seuil** (`90,0 %` TPR Classe A, `5,0 %` FPR Classe B, `AUC = 0,9298`) à cause du faible effectif de clôtures `Short_PARA` (`~270` lignes par pli). Conformément à `AGENTS.md`, M2 et M3 ont été verrouillées comme **abstenues / exploratoires** dans `protocol_locked.json` avant tout scoring du manuscrit.
2. **Scoring du Voynich en Phase C (sans aucune retouche de seuil)** :
   - **M1 (`G_lex`, confirmatoire)** : `+0,003319` bit/mot sur `ZL_full` et `ZL_aligned` (IC 95 % jackknife par bifeuillet **`[-0,000204 ; +0,006842]`** traversant zéro ; `p_perm = 0,0033` contre permutation intra-folio de l'ordre des mots), `+0,002658` sur `IT2a-n` (IC 95 % **`[-0,000282 ; +0,005598]`**, `p_perm = 0,0033`), et **`+0,001230`** sur `ZL_full_strict_dot` (sans pontage à travers les espaces incertains `,`, soit une chute de **63 %**, et Currier B = `+0,000874 < τ_B = +0,000998`). Le Voynich dépasse ainsi notre contrôle négatif `v8_slots_bifolio` (`max = -0,00158`), mais tombe **sous le seuil `+0,005` / `+0,015` de `docs/rapport-etude-voynich.md`**, **en dessous de l'intégralité des 200 simulations Classe A sur `IT` (`+0,00266 < min_A = +0,00310`)**, au 1er centile du latin (`+0,00901`) et 18× en dessous de l'italien (`+0,06038`).
   - **M2 (`R_conj`, exploratoire)** : **strictement nul** après fusion des variantes graphiques à `Lev ≤ 1` et contrôle `morph_L1` (`ZL_full` : `+0,00178`, `p = 0,399` ; `ZL_aligned` : `+0,00295`, `p = 0,353` ; `IT` : `+0,01530`, `p = 0,113` ; Herbaire A : `-0,00811` sur ZL / `+0,00440` sur IT ; Cahier M : `-0,03343` / `-0,00120` ; `fRos` H4 vs `f85–86` H2 : `p = 0,115–0,214`, seulement 4 lemmes rares partagés). **L'hypothèse intermédiaire d'un catalogue thématique sans syntaxe est réfutée.**
   - **M3 (`S_clause`, exploratoire)** : **strictement nul / légèrement négatif** sur toutes les transcriptions (`ZL` : `-0,00121`, `p = 0,687` ; `IT` : `-0,00120`, `p = 0,716` ; `S_pi_reset` : `p = 0,507 / 0,547` ; `S_reset_3bin` sur `ZL` : `-0,00150`, strictement sous le minimum `-0,00109` des 200 simulations Classe A).
3. **Forensique exploratoire post-scoring sur M1** : la décomposition du résidu `+0,00332` (`ZL`) / `+0,00266` (`IT`) montre qu'il provient de trois artefacts non syntagmatiques non inclus dans `v8_slots_bifolio` : (i) les espaces incertains `,` et fragments courts `len ≤ 2` (`or aiin`, `s aiin`, `ol sheey`), (ii) le mélange de sous-sections thématiques `(L, H, I)` à l'intérieur d'une même main (Herbaire B vs Balnéologique vs Recettes), et surtout (iii) un **sandhi de frontière sur 2 caractères (`a[-2:] → b[:2]`, notamment `-dy qo-` : `shedy qokedy`, `chedy qokain`, `chedy qokeey`, `chedy qol`)**. Dès que ces trois effets sont contrôlés (`ALL3 = LHI + len≥3 + bnd2`), le Voynich tombe en territoire **négatif** (`-0,00104` sur `ZL`, `-0,00114` sur `ZL_strict_dot`, `-0,00077` sur `IT`), au voisinage de la Classe B (`-0,00217`), tandis que la vraie Classe A demeure franchement positive (`+0,00514` en latin, `+0,03264` en italien).

---

## 2. Données locales, parseur IVTFF corrigé et audit de non-fuite

Toutes les analyses reposent exclusivement sur les fichiers locaux du dépôt `/agent/repos/voynich-research` :
- Transcriptions IVTFF : `/agent/repos/voynich-research/voynich_20261028/data/ZL3b-n.txt` (`227` pages, incluant `fRos` et `f116v`) et `/agent/repos/voynich-research/voynich_20261028/data/IT2a-n.txt` (`225` pages, sans `fRos` ni `f116v`).
- Coordonnées géométriques des mots (Allen) : `/agent/repos/voynich-research/research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz` (`29 236` boîtes de mots).
- Textes sources naturels locaux : `/agent/repos/voynich-research/voynich_phase28/sources/apuleius.xml` (`54 970` mots) + `/agent/repos/voynich-research/voynich_20261028/controls/input/nathist_book16.txt` (`8 936` mots, total latin = `63 906` mots en `2 849` phrases) ; `/agent/repos/voynich-research/voynich_phase28/sources/manzoni.txt` (`214 374` mots en `12 784` phrases).
- Référence synthétique Timm : `/agent/repos/voynich-research/voynich_phase6/data/timm_generated_text.txt` (`10 832` tokens après suppression des 35 lignes d'en-tête `#Properties`).

Le parseur propre (`/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/parser_clean.py`) corrige systématiquement les **5 biais documentés** :
1. **Split strict par bifeuillets pairs/impairs** : alternance `(Q, B)` à l'intérieur de chaque langue `L`, vérifiée à **0 bifeuillet partagé** entre les plis `0` et `1` (équilibre vérifié : `A/H1` `5 600 / 4 847` tokens, `B/H2` `5 767 / 5 140`, `B/H3` `4 882 / 6 342`).
2. **Gain bigramme Dirichlet hors-échantillon correctement normalisé** : élimine le bug Witten-Bell OOV.
3. **Changements de main en ligne `<@H=2>` / `<@H=3>` sur `f115r`** : exactement `12` lignes attribuées à H2 et `33` lignes à H3 sur `ZL3b-n` et `IT2a-n` (0 ligne perdue).
4. **Aucun pontage de bigrammes** : coupure stricte sur `<->`, `<~>` (vérifié sur `f34r.4`), tokens illisibles (`?` / `!` / `*`), fins de ligne et continuations `=P0`/`=Pt` ; variante `strict_dot=True` coupant également sur les espaces incertains `,`.
5. **Alignement inter-transcriptions et stripping Timm** : évaluation systématique sur `ZL_full` (`227` pages), `ZL_aligned` (`225` pages alignées sur `IT`), `IT` (`225` pages), `ZL_full_strict_dot` (`227` pages) et référence Timm nettoyée (`10 832` tokens, `G_lex = -0,002212` vs unigramme brut `+0,004245`).

---

## 3. Phase A — Validation des contrôles réalistes (invariants I1, I2, I3, I5, I6, I8)

Avant toute exécution de M1/M2/M3, les générateurs (`/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/generators.py`) ont été vérifiés par `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/run_phase_a_verify_controls.py` (`30` Classe B + `30` Classe A latin + `30` Classe A italien + `20` Intermédiaire ; résultats complets dans `phase_a_invariants.json`).

**Points de construction cruciaux :**
- **Architecture partagée à 3–4 créneaux** `(S1_préfixe, S2_noyau, [S2_ext], S3_rime)` calibrée uniquement sur les marginales unigrammes par `(L, H)` du Voynich, et **même couche calligraphique aval** (`apply_calligraphic_layer`) appliquée à l'identique aux trois bras (sandhi `qo-/o-`, Contraste I `-(n|l) → (qo|o)?[ktl]`, redémarrage `d/y/s-` sans `k/t/p/f-` après `<->`, élision `-e-` et amplification `-m/-g` en marge droite `Margin_WRAP`).
- **Classe B (`v8_slots_bifolio`)** : dérive paramétrique log-normale persistante par bifeuillet (`σ = 0,41`) calibrée exclusivement sur `I8` (`Δ TF-IDF ≈ +0,050`), échos locaux d'édition (`p = 0,055`), règle non-marge `Short_PARA` sans syntaxe.
- **Classe A (latin & italien)** : tranches de phrases **100 % disjointes et sans bouclage** (assertion vérifiée sur chaque simulation) coulant d'un seul tenant à travers le bifeuillet déplié, clôtures de paragraphes alignées sur de vraies fins de phrases, encodage compositionnel `(radical → S1+S2[+S2_ext], classe morphologique → S3)` respectant la loi d'abréviation de Zipf.

| Invariant | `ZL_full` | `IT2a-n` | Classe B (`v8_slots_bifolio`, n=30) | Classe A Latin (n=30) | Classe A Italien (n=30) | Intermédiaire (n=20) |
|---|---:|---:|---:|---:|---:|---:|
| **I1** `S0 wb_h2` (bits/car.) | `1,7564` | `1,7380` | `2,0245` | `2,1784` | `2,0116` | `2,1006` |
| **I1** `S0 wb_delta(2→3)` (`k*=2` si `>0`) | `+0,0134` | `+0,0108` | **`+0,0143`** | `-0,0366` | `-0,0511` | `-0,0399` |
| **I1** `S0 kn_gain(2→3)` | `+0,0096` | `+0,0082` | **`+0,0055`** | `+0,0460` | `+0,0613` | `+0,0502` |
| **I1** `S4 wb_delta(2→3)` | `+0,0465` | `+0,0393` | **`+0,0594`** | `-0,0054` | `-0,0432` | `-0,0194` |
| **I2** Longueur moyenne B (`S0`) | `5,088` | `5,159` | **`4,957`** | `5,721` | `4,949` | `5,329` |
| **I2** Fano B (`S0` / `S4`) | `0,621 / 0,452` | `0,549 / 0,400` | **`0,597 / 0,356`** | `0,664 / 0,399` | `0,591 / 0,393` | `0,617 / 0,389` |
| **I2** `r_within_folio(mots/ligne, len)` | `-0,718` | `-0,686` | `-0,535` | `-0,094` | `-0,053` | `-0,074` |
| **I3** Sandhi `Δ qo-` (pp) | `+25,06` | `+25,03` | `+20,68` | `+16,56` | `+18,45` | `+17,21` |
| **I3** Contraste I R7 `-(n/l)→[ktl]` (pp) | `+39,64` | `+39,10` | **`+42,14`** | `+47,78` | `+39,45` | `+44,13` |
| **I5** `AFTER_DRAW d/y/s-` (`kt/pf`) | `0,455 (0,005/0)` | `0,452 (0,005/0)` | `0,525 (0/0)` | `0,521 (0/0)` | `0,500 (0/0)` | `0,514 (0/0)` |
| **I5** `BEFORE_DRAW` ratio `-edy` | `0,281` | `0,270` | `0,310` | `0,289` | `0,230` | `0,217` |
| **I5** `Margin_WRAP -m/-g` (`-edy` ratio) | `0,245 (0,417)` | `0,247 (0,419)` | **`0,235 (0,376)`** | `0,216 (0,304)` | `0,245 (0,322)` | `0,223 (0,308)` |
| **I6** `Short_PARA len≤2` (vs `MID_LINE`) | `0,0135 (0,095)` | `0,0161 (0,073)` | **`0,0126 (0,090)`** | `0,0023 (0,081)` | `0,0077 (0,108)` | `0,0054 (0,092)` |
| **I6** `Short_PARA qo-` / `-m/-g` | `0,070 / 0,065` | `0,062 / 0,067` | **`0,063 / 0,073`** | `0,051 / 0,064` | `0,048 / 0,072` | `0,043 / 0,053` |
| **I8** `Δ TF-IDF` global `d ≥ 2` | **`+0,0490`** | **`+0,0485`** | **`+0,0497`** | `+0,0225` | `+0,0307` | `+0,0416` |
| **I8** `Δ morph_L1` global `d ≥ 2` | `+0,0159` | `+0,0146` | `+0,0270` | `+0,0035` | `+0,0011` | `+0,0037` |
| **I8** Herbaire A / Cahier M / Cahier T | `+0,052 / +0,073 / +0,054` | `+0,052 / +0,059 / +0,059` | `+0,030 / +0,084 / +0,084` | `+0,018 / +0,028 / +0,031` | `+0,033 / +0,028 / +0,023` | `+0,038 / +0,044 / +0,051` |

**Conclusion de la Phase A** : `v8_slots_bifolio` n'est **pas un homme de paille** — il reproduit simultanément le mur d'ordre 2 (`+0,0143` vs `+0,0134`), la sous-dispersion (`Fano = 0,597`), le sandhi (`+42,1 pp`), les obstacles `<->`, la marge droite (`-m/-g = 0,235`), la clôture non-marge `Short_PARA` (`len ≤ 2 = 0,0126`) et l'excès TF-IDF inter-pli (`+0,0497` vs `+0,0490`). De son côté, la Classe A respecte une morphologie voynichienne crédible à 3–4 créneaux (`Fano = 0,59–0,66`, `kn_gain(2→3) = 0,046–0,061`, loin des chiffres alphabétiques simples).

---

## 4. Phase B — Calibration, porte d'abstention pré-enregistrée et verrouillage

La Phase B (`/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/run_phase_b_calibrate_and_gate.py`) a exécuté **450 simulations déterministes** :
- Calibration (`100 + 100`) : `100` Classe B (`10000..10099`) + `50` Classe A latin (`20000..20049`) + `50` Classe A italien (`20100..20149`) ;
- Validation strictement hors-échantillon (`100 + 100`) : `100` Classe B (`10100..10199`) + `50` Classe A latin (`20050..20099`) + `50` Classe A italien (`20150..20199`) ;
- Contrôle diagnostique intermédiaire (`50`) : `25` latin (`30000..30024`) + `25` italien (`30025..30049`).

Les seuils `τ` ont été figés par règle déterministe uniquement sur la moitié calibration (`max_margin_midpoint` si séparation totale, sinon `p96` de Classe B calibration) et verrouillés dans `protocol_locked.json` (`locked_utc = 2026-12-25T16:26:59Z`, `voynich_scored_yet = false`) avec hachages SHA-256 vérifiés avant la Phase C (`parser_clean.py: 470ef9df811e7ff8...`, `invariants.py: 7b24e49420ff71c8...`, `generators.py: 70ced550a7010992...`, `metrics.py: f776669e89563773...`).

### Audit complet de la porte d'abstention (exigence : `TPR_A ≥ 95 %` et `FPR_B ≤ 5 %`)

| Mesure | Seuil verrouillé `τ` | Validation OOS (`100+100`) : A (Lat / Ita) · B FP | Jeu complet (`200+200`) : A · B FP | Interm. (`50`) | ROC-AUC (A vs B / Int vs B) | Statut verrouillé AVANT Voynich |
|---|---:|---|---|---:|---|---|
| **M1 `G_lex`** (`κ=1000`, `(L,H)`, `Lev>2`, `bnd1`) | **`+0,000760`** | **`100/100`** (`50/50`, `50/50`) · **`0/100`** | **`200/200` (100 %)** · **`0/200` (0 %)** | **`0/50` (0 %)** | **`1,0000` / `0,0000`** | **CONFIRMATOIRE (PASS)** |
| M1 `G_lex_B` (Currier B stratifié par main) | `+0,000998` | `100/100` (`50/50`, `50/50`) · `0/100` | `200/200` (100 %) · `0/200` (0 %) | `0/50` (0 %) | `1,0000` / `0,0005` | CONFIRMATOIRE (PASS) |
| **M2 `R_conj`** (`2≤df≤4`, `Lev≤1`, OLS `morph_L1`) | `+0,020079` | `30/100` (`6/50`, `24/50`) · `15/100` | `62/200` (31,0 %) · `19/200` (9,5 %) | `29/50` (58 %) | `0,7179` / `0,8501` | **ÉCHEC PORTE → ABSTENTION / EXPLORATOIRE** |
| **M3 `S_clause`** (FE-OLS saut de surprise `s_SP`) | `+0,000840` | `88/100` (`41/50`, `47/50`) · `6/100` | `180/200` (90,0 %) · `10/200` (5,0 %) | `3/50` (6 %) | `0,9298` / `0,5037` | **ÉCHEC PORTE → ABSTENTION / EXPLORATOIRE** |
| M3 diag `S_pi_reset` (reset `PARA_INIT` hors potences) | `+0,014622` | `63/100` (`19/50`, `44/50`) · `4/100` | `127/200` (63,5 %) · `8/200` (4,0 %) | `2/50` (4 %) | `0,8806` / `0,4436` | ÉCHEC PORTE → EXPLORATOIRE |
| M3 diag `S_reset_3bin` (JM top-60) | `-0,001256` | `100/100` · `2/100` | `200/200` · `6/200` | **`16/50` (32 %)** | `1,0000` / `0,6618` | **ÉCARTÉ (biais détecté par Intermédiaire)** |

**Distributions simulées verrouillées (`phase_b_simulations.json`) :**
- **M1 `G_lex`** : Classe B (`n=200`) `moy = -0,00351` (`SD = 0,00062`, `[-0,00483 ; -0,00158]`) · Intermédiaire (`n=50`) `moy = -0,00784` (`[-0,01173 ; -0,00557]`) · Classe A Latin (`n=100`) `moy = +0,00901` (`SD = 0,00228`, `[+0,00310 ; +0,01706]`, `p05 = +0,00523`) · Classe A Italien (`n=100`) `moy = +0,06038` (`SD = 0,00480`, `[+0,04909 ; +0,07271]`).
- **M2 `R_conj`** : Classe B `moy = +0,00560` (`SD = 0,01032`, `[-0,01629 ; +0,04132]`, `p95 = +0,02425`) · Classe A Latin `moy = +0,00985` (`[-0,00836 ; +0,02820]`) · Classe A Italien `moy = +0,01947` (`[-0,00950 ; +0,05156]`) · Intermédiaire `moy = +0,02841` (`[-0,00165 ; +0,06175]`, `p05 = +0,00223`).
- **M3 `S_clause`** : Classe B `moy = +0,00002` (`SD = 0,00051`, `[-0,00155 ; +0,00126]`, `p95 = +0,00084`) · Intermédiaire `moy = -0,00000` (`[-0,00127 ; +0,00119]`) · Classe A Latin `moy = +0,00312` (`[-0,02113 ; +0,01041]`) · Classe A Italien `moy = +0,00555` (`[-0,00401 ; +0,01331]`).

**Pourquoi les contrôles diagnostiques ont été essentiels :**
- La **porte globale 3/3 échoue avant même de regarder le Voynich** : M2 souffre d'un manque intrinsèque de puissance (`n = 25` paires `d ≥ 2`, dont 14 feuillets courts d'Herbaire A, face à une dérive 4-créneaux réaliste qui crée un bruit `SD = 0,0103` et une moyenne `+0,0056`) ; M3 n'atteint que `90 %` à cause de la taille réduite de l'échantillon `Short_PARA` (`~270` lignes par pli).
- Le bras **Intermédiaire (50 runs)** a révélé que `S_reset_3bin` présentait un artefact de biais négatif dépendant de la concentration unigramme (`16/50` positifs sans aucune syntaxe !), justifiant son exclusion immédiate du statut confirmatoire au profit de `S_clause` (strictement centré sur `0,00000` pour Classe B et Intermédiaire).

---

## 5. Phase C — Résultats du Voynich sous protocole verrouillé

Après vérification automatique des empreintes SHA-256 (`code_sha256_verified = true`), `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/run_phase_c_score_voynich.py` a scoré les quatre vues du Voynich (`phase_c_voynich_results.json`).

### 5.1 Tableau synthétique inter-transcriptions (`ZL_full`, `ZL_aligned`, `IT`, `ZL_full_strict_dot`)

| Mesure (statut Phase B) | `ZL_full` (227 p.) | `ZL_aligned` (225 p.) | `IT2a-n` (225 p.) | `ZL_full_strict_dot` (sans `,`) | Seuil `τ` verrouillé | Position vs simulations (`ZL` / `IT`) |
|---|---:|---:|---:|---:|---:|---|
| **M1 `G_lex`** *(CONFIRMATOIRE)* | **`+0,003319`** | **`+0,003319`** | **`+0,002658`** | **`+0,001230`** | `+0,000760` | **>`τ`** ; `+11,0σ / +10,0σ` vs B (`100e` pct) ; **`1er` pct Lat sur ZL / `0e` pct (< min des 200 Classe A !) sur IT** |
| M1 IC 95 % jackknife bifeuillets (`n=48`) | `[-0,00020 ; +0,00684]` | `[-0,00020 ; +0,00684]` | `[-0,00028 ; +0,00560]` | `[-0,00177 ; +0,00423]` | — | Traverse `0` sur toutes les vues (`SE = 0,00150–0,00180`) |
| M1 `p_perm` (ordre intra-folio, nul) | `0,0033` (`-0,00521`) | `0,0033` (`-0,00521`) | `0,0033` (`-0,00542`) | `0,0050` (`-0,00490`) | — | Au-dessus du nul d'ordre intra-folio (`0/300`) |
| M1 `G_lex_B` (Currier B stratifié) | `+0,003466` | `+0,003466` | `+0,003133` | **`+0,000874`** (`< τ_B`) | `+0,000998` | B_H2 `+0,00534` (`ZL`) / `+0,00461` (`IT`) ; B_H3 `+0,00199` / `+0,00195` (`+0,00003` en `strict_dot` !) |
| M1 `G_lex_ext` (neutralise `qo-/o-` + Contraste I) | `+0,003643` | `+0,003643` | `+0,002776` | `+0,001223` | — | Non expliqué par le seul Contraste I |
| **M2 `R_conj` global 11 strates** *(EXPLORATOIRE)* | **`+0,001778`** (`p=0,399`) | **`+0,002952`** (`p=0,353`) | **`+0,015302`** (`p=0,113`) | `+0,001778` (`p=0,399`) | `+0,020079` | **<`τ` et NUL (`p>0,11`)** ; `ZL` au `40,5e` pct de B (`z=-0,37`), `< p05` d'Intermédiaire (`6e` pct) |
| M2 `R_conj` prose seule (`n_conj=25`) | `+0,006221` (`p=0,269`) | `+0,006203` (`p=0,270`) | `+0,010429` (`p=0,195`) | `+0,006221` (`p=0,269`) | — | Nul sur ZL et IT |
| **M3 `S_clause`** *(EXPLORATOIRE)* | **`-0,001212`** (`p=0,687`) | **`-0,001212`** (`p=0,771`) | **`-0,001197`** (`p=0,716`) | `-0,000652` | `+0,000840` | **<`τ` et NÉGATIF / NUL** ; `0,5e` pct de B, `2e–5e` pct de Classe A |
| M3 diag `S_pi_reset` (`PARA_INIT`) | `-0,001771` (`p=0,507`) | `-0,001412` (`p=0,443`) | `+0,000705` (`p=0,547`) | `-0,001981` | `+0,014622` | Strictement nul (`p > 0,44`) |
| M3 diag `S_reset_3bin` | `-0,001495` | `-0,001495` | `-0,001163` | `-0,001777` | — | Dans Classe B (`-0,00177`) ; sous le min de Classe A (`-0,00109`) sur ZL |

### 5.2 Détail par strate et sous-panneaux M2 (5 000 permutations exactes intra-strates)

- **Décomposition M2 (`2 ≤ df ≤ 4`, `Lev ≤ 1`, contrôle `morph_L1`, `d ≥ 2`)** :
  - **Herbaire A (`Q A–G, H1`, `14` paires conjuguées / `69` non conjuguées)** : `ZL_full` `R_conj = -0,00811` (`p = 0,736`) ; `ZL_aligned` `-0,00821` (`p = 0,751`) ; `IT` `+0,00440` (`p = 0,333`). **Aucun signal.**
  - **Cahier M (`3 / 26` paires)** : `ZL_full` `-0,03343` (`p = 0,718`) ; `ZL_aligned` `-0,04065` (`p = 0,772`) ; `IT` `-0,00120` (`p = 0,440`). **Négatif sur les deux transcriptions.**
  - **Cahier T (`5 / 50` paires)** : `ZL_full` `+0,01994` (`p = 0,148`) ; `ZL_aligned` `+0,02807` (`p = 0,081`) ; `IT` `+0,04304` (`p = 0,043` non corrigé pour tests multiples, non répliqué sur `ZL`).
  - **Cas transversal `fRos` (H4) vs verso `f85–86` (H2) dans `ZL_full` (`6` pages verso vs `218` autres / `76` Currier B)** :
    - `2 ≤ df ≤ 4`, toutes pages : `R = +0,01619`, **`p = 0,1146`** (seulement **4** lemmes rares partagés : `chykar`, `cpor`, `ocfhhy`, `qotchedar`).
    - `2 ≤ df ≤ 4`, Currier B : `R = +0,01373`, **`p = 0,2142`**.
    - `2 ≤ df ≤ 6`, toutes pages / Currier B : `R = +0,02235` (`p = 0,0610`) / `+0,02203` (`p = 0,1188`, `8` lemmes partagés).
    - **Verdict sur `fRos / f85–86`** : une fois les variantes graphiques `Lev ≤ 1` regroupées et le profil morphologique `morph_L1` contrôlé, le lien transversal entre `fRos` et `f85–86` n'atteint pas la significativité statistique.
- **Cohérence inter-transcriptions `ZL` vs `IT`** : excellente sur M1 (`+0,00332` vs `+0,00266`, les deux `> τ`, IC 95 % superposés, `p_perm = 0,0033`), excellente sur M3 (`-0,00121` vs `-0,00120`, les deux nuls), et cohérente dans la nullité globale sur M2 (`p = 0,35–0,40` vs `p = 0,113`, tous deux `< τ`).
- **Référence Timm nettoyée (`#Properties` supprimé, `10 832` tokens)** : `G_lex(bnd1, Lev>2) = -0,002212` (plein cœur de la distribution Classe B `[-0,00483 ; -0,00158]`), alors que l'unigramme brut sans filtre `Lev ≤ 2` donnait `+0,004245` (preuve directe que le filtre `Lev > 2` + ligne de base de frontière élimine l'auto-copie de Timm).

---

## 6. Forensique exploratoire post-scoring : d'où vient le `+0,0033` de M1 ?

*(Section strictement étiquetée **exploratoire post-scoring** — aucun seuil de la Phase B n'a été modifié. Script : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/exploratory_m1_forensics.py`, résultats : `exploratory_m1_forensics.json`.)*

La seule tension apparente de la Phase C était le décalage entre **M1 positif (`+0,00332` ZL, `+0,00266` IT, `> τ = +0,000760`, `+10–11 σ` au-dessus de `v8_slots_bifolio`)** et la **nullité totale de M2 et M3** (plus le fait que `IT` tombe sous le minimum de toutes les 200 simulations Classe A et que l'IC 95 % jackknife traverse zéro). La décomposition directe des paires contribuant à M1 lève entièrement cette ambiguïté :

| Jeu de données (`κ=1000`, `Lev>2`) | Base `(L,H)`, `bnd1` (M1 verrouillé) | Stratification `(L,H,I)` par section | Hors mots courts `len ≥ 3` | Frontière 2 car. `a[-2:]→b[:2]` (`bnd2`) | **Les 3 réunis (`LHI + len≥3 + bnd2`)** |
|---|---:|---:|---:|---:|---:|
| **`ZL_full`** | `+0,003319` | `+0,001806` | `+0,000777` | **`-0,000629`** | **`-0,001037`** |
| **`ZL_full_strict_dot`** (sans `,`) | `+0,001230` | `+0,000474` | `+0,000110` | **`-0,001231`** | **`-0,001144`** |
| **`IT2a-n`** | `+0,002658` | `+0,001069` | `+0,001583` | **`-0,000171`** | **`-0,000770`** |
| `Sim_Class_B` (moy. 5 runs) | `-0,003184` | `-0,002541` | `-0,002488` | `-0,004103` | `-0,002165` |
| **`Sim_Class_A_Latin`** (moy. 5 runs) | `+0,008998` | `+0,004724` | `+0,010175` | **`+0,006917`** | **`+0,005143`** |
| **`Sim_Class_A_Italian`** (moy. 5 runs) | `+0,061510` | `+0,040677` | `+0,059695` | **`+0,050523`** | **`+0,032635`** |

**Les trois mécanismes non syntagmatiques responsables du `+0,00332` dans `ZL_full` :**
1. **Coupures incertaines `,` et particules `len ≤ 2`** : les rangs n°1 et n°3 des paires contributrices de `ZL_full` sont **`or aiin`** (`53` occurrences en test, `+11,76` bits) et **`s aiin`** (`53` occurrences, `+5,51` bits), c'est-à-dire les mots composés fragmentés `or,aiin` / `s,aiin` ! Rompre sur `,` (`strict_dot`) fait tomber `M1` de **63 %** (`+0,00332 → +0,00123`, et `B_H3` tombe à `+0,00003` = zéro) ; retirer en plus les fragments `len ≤ 2` ramène `ZL_strict_dot` à `+0,00011` (chute de **91 %**), alors que la Classe A latine *augmente* (`+0,00900 → +0,01018`).
2. **Sandhi de frontière à 2 caractères (`-dy → qo-`)** : parmi les 15 meilleures paires de `ZL_full`, six sont de purs couplages **`-dy qo-`** (`shedy qokedy`, `chedy qokain`, `chedy qol`, `chedy qokeey`, `shedy qokeedy`, `shedy qokaiin`) que la ligne de base 1-caractère `(a[-1]='y', b[0]='q')` ne neutralise pas (car `-y` mélange `-dy`, `-ey`, `-hy`, `-y`). Dès que la ligne de base passe à 2 caractères (`a[-2:] → b[:2]`), `G_lex` devient **négatif** sur toutes les transcriptions (`-0,00063` ZL, `-0,00123` ZL strict, `-0,00017` IT), tandis que la vraie Classe A reste fortement positive (`+0,00692` latin, `+0,05052` italien).
3. **Mélange de sous-sections thématiques `(L, H, I)` intra-main** : stratifier par section illustrée `I` (séparant Herbaire B, Balnéologique et Recettes à l'intérieur de H2 et H3) ampute à lui seul `46 %` du signal sur `ZL` et `60 %` sur `IT`.

Il ne subsiste, une fois les trois contrôles réunis (`ALL3 = -0,00104` ZL / `-0,00077` IT vs Classe B `-0,00217`), qu'un micro-résidu d'environ `~0,001` bit/mot lié à quelques formules stéréotypées (`daiin cthor`, `daiin cthol`, `chol daiin`) — soit 5× à 30× en dessous de la syntaxe d'une langue naturelle encodée par créneaux.

---

## 7. Application stricte des critères de décision et verdict pour l'Étape 3

En appliquant **strictement** les critères de `docs/rapport-etude-voynich.md` (lignes 146–154), `internal/06-critical-synthesis.md` et `AGENTS.md` :

| Hypothèse candidate | Statut | Justification exacte |
|---|---|---|
| **Classe A** *(texte structuré encodé par créneaux)* | **NON ÉTABLIE / REJETÉE** | Exigeait `G_lex ≥ +0,015` bit/mot ET `R_conj` significatif (`p < 0,01` sur ZL et IT) + `fRos/f85-86`. Or `G_lex = +0,0033 / +0,0027` (sous le min des 200 Classe A sur IT ; IC 95 % traverse `0`), `M2` est nul (`p = 0,40 / 0,11`, `fRos p = 0,11–0,21`), `M3` est nul/négatif (`p = 0,69 / 0,72`), et le signal M1 s'annule (`-0,0010 / -0,0008`) dès le contrôle 2-caractères + `LHI` + `len≥3`. |
| **Issue intermédiaire** *(catalogue / nomenclature thématique par bifeuillet sans syntaxe)* | **RÉFUTÉE** | Exigeait un `R_conj` persistant (`p < 0,01` sur ZL et IT) après lemmatisation `Lev ≤ 1` et contrôle `morph_L1`. Or `R_conj` s'effondre à `+0,00178` (`p = 0,40`, `< p05` des 50 simulations Intermédiaire) sur `ZL`, `+0,01530` (`p = 0,11`) sur `IT`, est négatif en Herbaire A (`-0,0081`) et Cahier M (`-0,0334`), et non significatif sur `fRos/f85-86`. |
| **Classe B stricte** *(`v8_slots_bifolio` tel que spécifié en Phase A)* | **NON VALIDÉE FORMELLEMENT EN L'ÉTAT** | Bien que M2, M3 et la forensique `ALL3` convergent fortement vers la Classe B (et que `G_lex ≤ +0,005` satisfasse le seuil heuristique de `rapport-etude-voynich.md`), `v8_slots_bifolio` (sandhi 1-caractère, sans `,` ni sous-registres `I`) est statistiquement dépassé sur la mesure confirmatoire verrouillée M1 (`+0,0033 / +0,0027 > max_B = -0,00158`). Refuser de retoucher la règle après coup interdit de proclamer `v8_slots_bifolio` validé sans nouveau contrôle. |
| **ABSTENTION** *(verdict officiel pré-enregistré)* | **RETENUE** | **(1)** La porte globale 3/3 échoue en Phase B (M2 et M3 recalées avant scoring). **(2)** Sur l'unique métrique confirmatoire M1, le Voynich tombe dans la zone intermédiaire entre `v8_slots_bifolio` (`≤ -0,0016`) et Classe A (`≥ +0,0031`), avec IC 95 % jackknife traversant zéro, et la forensique montre qu'un sandhi 2-caractères + micro-espacement `,` + sous-sections `(L,H,I)` l'absorbe entièrement. |

### L'Étape 3 (encodages par créneaux et dialectes 1404–1438) est-elle justifiée ?

**NON — L'ÉTAPE 3 EST SCIENTIFIQUEMENT BLOQUÉE.**

Chercher dès maintenant une correspondance entre créneaux voynichiens et dialectes latins/italiens/occitans/germaniques de 1404–1438 supposerait qu'une structure syntagmatique ou un lexique thématique rare encodé a été établi au-delà d'un procédé par créneaux sans message. Or l'Étape 2 montre précisément l'inverse :
- **Zéro excès de lemmes rares partagés à travers le pli** (`M2` nul sur `ZL`, `IT` et `fRos/f85–86`) ;
- **Zéro rupture syntagmatique de proposition** après les clôtures `Short_PARA` (`M3` nul/négatif sur `ZL` et `IT`) ;
- **Zéro gain bigramme lexical résiduel positif** dès qu'on contrôle le sandhi à 2 caractères (`-dy qo-`), les espaces incertains `,` et la stratification par section (`-0,0010` ZL / `-0,0008` IT vs `+0,0051` latin / `+0,0326` italien).

**Condition falsifiable minimale pour rouvrir (ou clore définitivement en faveur de la Classe B) avant toute Étape 3 :** un test court « Étape 2B » pré-enregistré comparant un contrôle négatif enrichi **`v9_slots_bifolio_2char`** (intégrant le sandhi 2-caractères `-dy qo-`, le fractionnement `,` et les sous-registres par section `I`) à la Classe A sur **`M1_v2 = G_lex(LHI, len≥3, bnd2, strict_dot)`** (avec porte `≥ 95 % / ≤ 5 %` sur nouvelles graines) ; si le Voynich reste négatif/dans `v9_slots_bifolio_2char`, la Classe B enrichie sera confirmée et la piste « langue naturelle encodée par créneaux conservant la syntaxe ou un lexique thématique par bifeuillet » pourra être close.

---

## 8. Inventaire des artefacts produits (tous hors dépôt Git)

- `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/parser_clean.py` — Parseur IVTFF propre corrigeant les 5 biais + split bifeuillets + chargeur Allen & Timm.
- `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/invariants.py` — Calcul des invariants structurels I1, I2, I3, I5, I6, I8 (Phase A).
- `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/generators.py` — Générateurs réalistes 3–4 créneaux Classe B (`v8_slots_bifolio`), Classe A (latin/italien strictement disjoints), Intermédiaire + couche calligraphique partagée.
- `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/metrics.py` — Implémentation pré-enregistrée de M1 (`G_lex`), M2 (`R_conj` + `fRos`) et M3 (`S_clause`).
- `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/run_phase_a_verify_controls.py` & `phase_a_invariants.json` — Vérification Phase A des invariants I1–I8.
- `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/run_phase_b_calibrate_and_gate.py`, `protocol_locked.json` & `phase_b_simulations.json` — 450 simulations déterministes, calibration, porte d'abstention et verrouillage SHA-256 avant Voynich.
- `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/run_phase_c_score_voynich.py` & `phase_c_voynich_results.json` — Scoring verrouillé du Voynich (`ZL_full`, `ZL_aligned`, `IT`, `ZL_full_strict_dot`), IC 95 % jackknife, permutations exactes et référence Timm.
- `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/exploratory_m1_forensics.py` & `exploratory_m1_forensics.json` — Forensique exploratoire post-scoring du signal M1 (`LHI`, `len≥3`, `bnd2`, top bigrams, influence par bifeuillet).
- `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/08-class-ab-test-results.md` — Présent rapport complet.
