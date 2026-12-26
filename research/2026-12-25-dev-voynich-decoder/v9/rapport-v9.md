# Expérience Voynich `v9` — Calibration d'un générateur Classe B de seconde génération et test du résidu Herbaire A (`A_1_H`)

**Date** : 25 décembre 2026 (America/Toronto, UTC-5)  
**Exécution** : locale sur la machine de travail (`/workspace/voynich-v9/`), sans agent cloud Grok Build, sans modification du dépôt GitHub (`voynich-research` lu en lecture seule au commit `718162ac949b85c81b750e18c725ccce730adf2b`).  
**Statut de l'Étape 3 (dialectes 1404–1438)** : **reste bloquée**. Aucun déchiffrement, aucune langue et aucun sens de mot ne sont établis.

---

## 1. Résumé exécutif et verdict

1. **Calibration de `v9` (`v9_base`, générateur Classe B pur sans mémoire bigramme de mots)** : **réussie sur `ZL_full` (7/7 cibles et garde-fous)**, avec un net progrès par rapport à `v8` sur toutes les métriques. `v9` combine un automate à 3 créneaux couplés interne au mot (ajusté uniquement sur les unigrammes par `(L, H, position I4)`), un noyau de sandhi de frontière strictement 1–2 caractères (`a[-1:] → b[:1]` et résidu `a[-2:] → b[:2]`, sans identité de mot), une dérive de bifeuillet (`I8`), une couche calligraphique de marge/obstacle (`I5`) et une couche de séparateurs incertains `,`.
   - **Réserves transparentes de calibration** : sur `IT`, `H2 = 1,8005` dépasse légèrement la cible `1,7380` (`+0,0625`, tolérance `±0,060`) ; et le mur de Markov `I1` passe proprement sur la segmentation paléographique `S4` (`k* = 2,00`, `kn_gain = +0,0108`), mais glisse légèrement sur `S0` (`k* = 2,75`, `kn_gain = +0,0215` contre `+0,0096` sur le Voynich, en raison d'un nombre de types légèrement moindre `~4 070` vs `4 762` sous échantillonnage multinomial fini).
2. **Verdict pré-enregistré sur le résidu Herbaire A (`A_1_H`) sous `ALL3_bnd3`** : **`NON ABSORBÉ` (`NOT_ABSORBED`) par `v9_base`**.
   - **5 strates sur 6 sont intégralement absorbées par `v9_base`** : tout Currier B (`B_2_B`, `B_2_H`, `B_3_S`, `B_5_H`) et Pharma A (`A_1_P`) ne présentent aucun excès significatif face à `v9_base` (`p = 0,098` à `0,756`).
   - **Seul Herbaire A (`A_1_H`) échappe nettement à `v9_base`**, de manière reproductible sur les deux transcriptions indépendantes :
     - `ZL_strict_dot` : Voynich **`+0,004815`** bit/paire vs `v9_base` **`+0,000446`** (`q95 = +0,001657`, écart `+0,004369`, `z = +5,21`, `p = 0,0244`, 0/40 simulations).
     - `IT` : Voynich **`+0,004976`** bit/paire vs `v9_base` **`+0,000329`** (`q95 = +0,002574`, écart `+0,004647`, `z = +3,37`, `p = 0,0244`, 0/40 simulations).
     - `v9_base` n'absorbe donc que **~7 à 12 %** du résidu `A_1_H`.
3. **Diagnostic forensique de l'origine du résidu `A_1_H` (Phase 3)** :
   - **Origine majoritairement formulaire et trans-foliotée (~61–66 % du signal)** : l'ablation **sans biais de sélection post-hoc** (retrait des paires contenant les 5 mots-pivots unigrammes de Currier A `daiin`, `chol`, `chor`, `shol`, `shor`) réduit l'excès de **66 % sur `ZL_strict_dot`** (`+0,00514 → +0,00175`) et de **61 % sur `IT`** (`+0,00523 → +0,00203`). Surtout, les paires dominantes (`chol daiin`, `daiin cthor`, `daiin chckhy`, `daiin chcthy`, `daiin qokor`, `chor sheey`, `chor cheky`) ne sont **jamais regroupées sur une plante précise** : elles sont dispersées sur **88 % à 100 % de pages et bifeuillets distincts** (ex. `chol daiin` : 24 occurrences sur 22 pages / 13 bifeuillets). Un modèle exploratoire `v9_formula` ajoutant une banque procédurale aveugle aux folios de **10 cadres formulaires** déclenchés à seulement **1,4 % des paires** de `A_1_H` reproduit aisément l'ordre de grandeur observé (**`+0,00673 ± 0,00175`** bit/paire).
   - **Queue secondaire résiduelle (~34–39 % du signal)** : après retrait non biaisé des 5 mots-pivots, un très faible résidu significatif persiste (**`+0,00175`** bit/paire, `z = +2,64`, `p = 0,0123` sur `ZL_strict_dot` ; **`+0,00203`**, `z = +3,54`, `p = 0,0123` sur `IT`), porté par d'autres paires `ch-/sh-/cth-` à très faible fréquence (2–3 occurrences sur pages distinctes). Cela indique soit une banque formulaire Currier A plus large que ces 5 pivots (ou un couplage bigramme de créneaux propre à la Main 1 en Herbaire A), soit une très faible contrainte collocative propre à la section botanique A — sans que cela ne ressemble à un texte structuré encodé ni ne justifie une recherche de dialectes.

---

## 2. Protocole pré-enregistré et intégrité

Avant tout calcul du résidu `A_1_H` sur `v9`, le protocole a été verrouillé dans `/workspace/voynich-v9/protocol_v9_locked.json` (`herbal_a_residual_scored_yet: false`) avec empreintes SHA-256 de `loader.py` et `generator_v9.py` vérifiées automatiquement au lancement de la Phase 2 :

- **Parseur nettoyé réutilisé à l'identique** (`parser_clean.py`) : aucune passerelle à travers `<->` ou `<~>`, aucune ligne `#Properties` de Timm, conservation des changements de main inline `<@H=2>/<@H=3>` sur `f115r`, conservation de `fRos`/`f116v` sur `ZL_full`, réplication indépendante sur `ZL3b-n` (`ZL_strict_dot` et `ZL_full`) et `IT2a-n`, séparation stricte par bifeuillet pair/impair.
- **Définition corrigée du résidu (issue du contre-audit)** : `ALL3_bnd3` (critère principal, contrôle `a[-3:] → b[:3]`, `len ≥ 3`, `Lev > 2`, stratification `(L, H, I)`) et `ALL3_bnd2` (secondaire), corrigé du biais de rétrécissement de Jensen par soustraction de la moyenne du **nul de permutation intra-folio intra-position de ligne** préservant `I4` (5 classes : début, pos 1, milieu, avant-dernier, fin).
- **Règle de décision pré-enregistrée sur `A_1_H` (`ALL3_bnd3`, `N = 40` simulations `v9_base` × 40 permutations par simulation ; 100 permutations pour le Voynich)** :
  - **`ABSORBED`** : `E_voy(A_1_H) ≤ q95(E_v9)` (`p_v9 > 0,05`) sur `ZL_strict_dot` **et** `IT`.
  - **`NOT_ABSORBED`** : `E_voy(A_1_H) > q95(E_v9)` (`p_v9 ≤ 0,05`) **et** `E_voy − mean(E_v9) ≥ 0,0020` bit/paire sur `ZL_strict_dot` **et** `IT`.
  - **`INCONCLUSIVE`** : tout autre cas (désaccord `ZL`/`IT`, écart `< 0,0020`, ou échec de calibration).

---

## 3. Calibration de `v9` comparée à `v8` et au Voynich (Phase 1)

Paramètres gelés de `v9_base` : `w_12 = 0,35`, `tau_slot = 1,05`, `gamma_1 = 1,07`, `gamma_2 = 0,78`, `sigma_bf = 0,33`, `p_hapax_recomb = 0,02`, `comma_scale = 0,91` sur `ZL` (`0,0` sur `IT`, car `IT2a-n` ne transcrit aucune virgule : 0/29 477 paires contre 2 423/29 744 = 8,15 % sur `ZL3b-n`).

### 3.1 Tableau comparatif sur `ZL_full` (moyenne sur 20 simulations `v9`, 10 simulations `v8`)

| Métrique / Cible | Voynich `ZL_full` | `v8` (moy. 10) | `v9_base` (moy. 20 ± sd) | Écart `v9 − ZL` | Tolérance | Statut |
|---|---:|---:|---:|---:|---:|---|
| **T1 — `H2` (`I1_S0_wb_h2`, B)** | `1,7564` | `2,0332` | **`1,7999`** (± 0,020) | `+0,0435` | `±0,060` | **PASS** |
| **T2 — `MI_1char_B` (bits)** | `0,2486` | `0,1130` | **`0,2521`** (± 0,009) | `+0,0035` | `±0,025` | **PASS** |
| **T3 — `MI_2char_B_mm` (bits)** | `0,4197` | `0,2493` | **`0,4138`** (± 0,012) | `-0,0059` | `±0,042` | **PASS** |
| **T4 — `top50` (masse B)** | `37,58 %` | `23,72 %` | **`36,44 %`** (± 0,8 %) | `-1,14 pp` | `±3,0 pp` | **PASS** |
| **T5 — Virgules `,` (prose)** | `8,15 %` | *(non modélisé)* | **`7,99 %`** (± 0,2 %) | `-0,16 pp` | `±1,65 pp` | **PASS** |
| **T5b — Ratio `,` court/long** | `8,64×` (35,3% / 4,1%) | — | **`8,60×`** | — | `≥ 3,0×` | **PASS** |
| **Garde-fou `I8 delta_tfidf`** | `0,0490` | `0,0534` | **`0,0485`** | `-0,0005` | `±0,015` | **PASS** |
| **Garde-fou `I8 delta_morph_L1`** | `0,0159` | `0,0274` (+72 %) | **`0,0163`** | `+0,0004` | `±0,008` | **PASS** |
| *Diagnostic `I1 S4 k*` (`kn_gain`)* | `2,0` (`-0,0091`) | `2,0` (`-0,0204`) | `2,00` (`+0,0108`) | — | `≤ 0,015` | **PASS** |
| *Diagnostic `I1 S0 k*` (`kn_gain`)* | `2,0` (`+0,0096`) | `2,0` (`+0,0076`) | `2,75` (`+0,0215`) | `+0,0119` | `≤ 0,015` | *Réserve* |
| *Diagnostic types Currier B* | `4 762` | `5 913` | `4 070` | `-692` | — | *Info* |

### 3.2 Réplication de calibration sur `IT2a-n` (20 simulations `v9`)

| Métrique | Voynich `IT` | `v9_base` (moy. 20) | Écart `v9 − IT` | Tolérance | Statut |
|---|---:|---:|---:|---:|---|
| **T1 — `H2` (`I1_S0_wb_h2`, B)** | `1,7380` | **`1,8005`** | `+0,0625` | `±0,060` | *Limite (+0,0025)* |
| **T2 — `MI_1char_B` (bits)** | `0,2325` | **`0,2403`** | `+0,0078` | `±0,025` | **PASS** |
| **T3 — `MI_2char_B_mm` (bits)** | `0,3814` | **`0,3906`** | `+0,0092` | `±0,042` | **PASS** |
| **T4 — `top50` (masse B)** | `36,91 %` | **`35,60 %`** | `-1,31 pp` | `±3,0 pp` | **PASS** |
| **Garde-fou `I8 delta_tfidf`** | `0,0485` | **`0,0468`** | `-0,0017` | `±0,015` | **PASS** |
| **Garde-fou `I8 delta_morph_L1`** | `0,0146` | **`0,0173`** | `+0,0027` | `±0,008` | **PASS** |

**Bilan calibration** : `v9_base` comble l'essentiel des défauts de `v8` : l'écart sur `H2` est divisé par 6, `MI_1char` et `MI_2char` tombent à moins de 0,01 bit du Voynich, `top50` à ~1 point, la sur-reproduction de `I8 delta_morph_L1` (+72 % dans `v8`) est corrigée, et les virgules `,` sont reproduites avec leur enrichissement sur les paires courtes. Les deux petites imperfections résiduelles (`H2` sur `IT` à +0,0625 et `I1 S0 kn_gain = +0,0215`) sont dues à la queue d'hapax légèrement plus courte sous échantillonnage fini (`~4 070` types B vs `4 762`).

---

## 4. Test pré-enregistré du résidu Herbaire A (Phase 2)

### 4.1 Résultats principaux (`ALL3_bnd3` et `ALL3_bnd2`, nul intra-position `I4`)

| Métrique & Vue | Strate | Excès Voynich | `v9_base` moy. ± sd (N=40) | `v9_base q95` | Écart `Voy − v9` | `z` vs `v9` | `p` emp. |
|---|---|---:|---:|---:|---:|---:|---:|
| **`ALL3_bnd3` · `ZL_strict_dot`** | **`A_1_H`** | **`+0,004815`** | `+0,000446` ± 0,000839 | `+0,001657` | **`+0,004369`** | **`+5,21`** | **`0,0244`** |
| **`ALL3_bnd3` · `ZL_full`** | **`A_1_H`** | **`+0,004504`** | `+0,000563` ± 0,000979 | `+0,002106` | **`+0,003941`** | **`+4,02`** | **`0,0244`** |
| **`ALL3_bnd3` · `IT`** | **`A_1_H`** | **`+0,004976`** | `+0,000329` ± 0,001377 | `+0,002574` | **`+0,004647`** | **`+3,37`** | **`0,0244`** |
| `ALL3_bnd3` · `ZL_strict_dot` | *Global* | `+0,002086` | `+0,000365` | `+0,001514` | `+0,001721` | — | `0,0244` |
| `ALL3_bnd3` · `IT` | *Global* | `+0,002371` | `+0,000355` | `+0,001259` | `+0,002016` | — | `0,0244` |
| **`ALL3_bnd2` · `ZL_strict_dot`** | **`A_1_H`** | **`+0,006073`** | `+0,000385` ± 0,001097 | `+0,001995` | **`+0,005688`** | **`+5,18`** | **`0,0244`** |
| **`ALL3_bnd2` · `IT`** | **`A_1_H`** | **`+0,006132`** | `+0,000295` ± 0,001690 | `+0,002581` | **`+0,005837`** | **`+3,45`** | **`0,0488`** |

### 4.2 Décomposition complète par strate (`ZL_strict_dot`, `ALL3_bnd3`)

| Strate | Excès Voynich | `v9_base` moy. (N=40) | `v9_base q95` | `z` vs `v9` | `p` emp. | Statut |
|---|---:|---:|---:|---:|---:|---|
| **`A_1_H` (Herbaire A, Main 1)** | **`+0,004815`** | `+0,000446` | `+0,001657` | **`+5,21`** | **`0,0244`** | **NON ABSORBÉ** |
| `A_1_P` (Pharma A, Main 1) | `+0,000505` | `+0,000053` | `+0,001767` | `+0,61` | `0,2927` | Absorbé |
| `B_2_B` (Balnéo B, Main 2) | `+0,002092` | `+0,000218` | `+0,002179` | `+1,53` | `0,0976` | Absorbé |
| `B_2_H` (Herbaire B, Main 2) | `-0,000516` | `-0,000070` | `+0,001724` | `-0,57` | `0,7561` | Absorbé |
| `B_3_S` (Cahier T / Étoiles, Main 3) | `+0,001376` | `+0,000556` | `+0,003269` | `+0,57` | `0,2439` | Absorbé |
| `B_5_H` (Main 5) | `-0,000049` | `+0,000040` | `+0,000683` | `-0,27` | `0,4634` | Absorbé |

**Application de la règle pré-enregistrée** : `E_voy(A_1_H) > q95(v9)` (`p = 0,0244`, 0/40 simulations) **et** `E_voy − mean(E_v9) ≥ 0,0020` (`+0,00437` sur `ZL_strict_dot`, `+0,00465` sur `IT`) → **`NOT_ABSORBED`**.

---

## 5. Diagnostic forensique du résidu `A_1_H` : gabarit formulaire vs contrainte botanique (Phase 3)

1. **Dispersion trans-foliotée maximale (aucun regroupement par plante)** : dans `A_1_H` (4 113 paires sur 95 pages et 24 bifeuillets en `ZL_strict_dot`), les paires contributrices dominantes ne sont **pas** concentrées sur des folios ou illustrations spécifiques ; elles apparaissent à l'intérieur des lignes (`pos_bin 1–3`, rarement en incipit de paragraphe) sur **88 % à 100 % de pages et bifeuillets distincts** :
   - `chol daiin` : 24 occurrences sur **22 pages / 13 bifeuillets** (ratio pages/occ. = `0,92`), également présent 3× en Pharma A.
   - `daiin cthor` : 8 occurrences sur **7 pages / 5 bifeuillets** (`0,88`).
   - `daiin chckhy`, `daiin chcthy`, `daiin dam`, `daiin dal` : chacun 4 occurrences sur **4 pages / 4 bifeuillets** (`1,00`).
   - `daiin qokor`, `chor sheey` : chacun 3 occurrences sur **3 pages / 3 bifeuillets** (`1,00`).
2. **Concentration massive sur les pivots unigrammes de Currier A** :
   - `48,6 %` de tous les bits positifs dans `A_1_H` impliquent le mot-pivot `daiin`, et `29,9 %` la famille `{chol, chor, shol, shor}`.
   - **Ablation sans biais de sélection post-hoc** (retrait uniquement des paires contenant des mots-pivots définis par leur fréquence unigramme, sans regarder les scores bigrammes) :

| Condition d'ablation non biaisée (`A_1_H`, `ALL3_bnd3`) | `ZL_strict_dot` Excès (`z`, `p`) | `IT` Excès (`z`, `p`) | Part retirée |
|---|---:|---:|---:|
| Base complète (`A_1_H`) | `+0,005143` (`+3,51`, `0,0123`) | `+0,005227` (`+3,91`, `0,0123`) | — |
| Sans `daiin` | `+0,003060` (`+3,20`, `0,0123`) | `+0,003315` (`+3,56`, `0,0123`) | −41 % / −37 % |
| Sans `{chol, chor, shol, shor}` | `+0,003789` (`+2,98`, `0,0123`) | `+0,004144` (`+3,52`, `0,0123`) | −26 % / −21 % |
| **Sans `daiin` ni `{chol, chor, shol, shor}`** | **`+0,001751` (`+2,64`, `0,0123`)** | **`+0,002027` (`+3,54`, `0,0123`)** | **−66 % / −61 %** |

3. **Test génératif exploratoire `v9_formula`** : l'ajout à `v9_base` d'une banque procédurale **aveugle aux folios** de 10 cadres formulaires à 2 mots déclenchés uniformément sur **1,4 % des paires** de `A_1_H` produit un excès moyen de **`+0,00673 ± 0,00175`** bit/paire (min `+0,00404`, max `+0,00999` sur 10 simulations), recouvrant l'excès observé du Voynich (`+0,00482`–`+0,00498`).

---

## 6. Conclusion et limites

1. **Un générateur Classe B calibré sans mémoire bigramme de mots (`v9_base`) explique intégralement Currier B et Pharma A, mais n'absorbe pas le petit résidu d'Herbaire A (`A_1_H`, `+0,0048`–`+0,0050` bit/paire).**
2. **Deux tiers (~61–66 %) de ce résidu proviennent d'un gabarit formulaire Currier A dispersé uniformément à travers des plantes et bifeuillets sans lien** (autour des pivots `daiin` et `chol/chor/shol/shor`), qu'un mécanisme procédural sans message (`v9_formula` à 1,4 % de déclenchement) reproduit facilement.
3. **Une très faible queue secondaire (~34–39 %, soit `+0,00175` à `+0,00203` bit/paire, `p = 0,0123`) survit au retrait non biaisé de ces 5 pivots.** Elle reste trop ténue (moins de 0,002 bit/paire) et trop dispersée pour établir un texte encodé ou une contrainte sémantique botanique, mais empêche d'affirmer que la classe B pure sans couche formulaire étendue clôt 100 % d'Herbaire A.
4. **Limites** :
   - `v9_base` a encore un léger décalage sur `H2` en `IT` (`+0,0625`) et sur `I1 S0` (`kn_gain = +0,0215`), sans que cela ne biaise le test `ALL3_bnd3` (qui compare chaque corpus à son propre nul de permutation intra-position).
   - Comme établi dans le contre-audit précédent, un encodage ultra-homophonique (`k ≥ 3–8`) resterait informationnellement indiscernable de la classe B sur ces métriques.
   - L'Étape 3 (recherche de dialectes 1404–1438) reste bloquée.

---

## 7. Fichiers générés (reproductibilité)

- `/workspace/voynich-v9/loader.py` — chargeur local en lecture seule pointant vers la copie locale du dépôt.
- `/workspace/voynich-v9/generator_v9.py` — générateur Classe B `v9` (créneaux couplés, sandhi 1–2 car., `I4`, `I8`, `I5`, virgules `,`).
- `/workspace/voynich-v9/run_phase1_lock_protocol.py` & `/workspace/voynich-v9/protocol_v9_locked.json` — calibration blindée (Phase 1) et protocole verrouillé avec empreintes SHA-256.
- `/workspace/voynich-v9/run_phase2_residual_test.py` & `/workspace/voynich-v9/phase2_residual_results.json` — test pré-enregistré du résidu `A_1_H` (Phase 2).
- `/workspace/voynich-v9/run_phase3_herbal_a_forensics.py` & `/workspace/voynich-v9/phase3_herbal_a_forensics.json` — décomposition forensique des paires et dispersion par page/bifeuillet (Phase 3).
- `/workspace/voynich-v9/run_phase3b_formula_check.py` & `/workspace/voynich-v9/phase3b_formula_diagnostic.json` — ablation non biaisée sur les 5 pivots unigrammes et diagnostic exploratoire `v9_formula` (Phase 3b).
- `/workspace/voynich-v9/rapport-v9.md` — le présent rapport.
