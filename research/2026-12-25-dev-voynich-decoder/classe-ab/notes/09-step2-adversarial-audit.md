---
cursor:
  subagentId: "bc-1b3705d5-e406-59b0-9591-888ffe26ec2b"
---

# Contre-audit contradictoire indépendant — Étape 2 (Test discriminant Classe A vs Classe B)

**Révision auditée** : `/agent/repos/voynich-research` à `HEAD = 718162ac949b85c81b750e18c725ccce730adf2b` (`git status --short` vide, lecture seule stricte vérifiée avant et après audit).  
**Cible auditée (intacte, 5/5 SHA-256 inchangés)** : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/` et `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/08-class-ab-test-results.md`.  
**Scripts et données du contre-audit** : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit/` (consolidés dans `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit/audit_results.json`).  
**Rappel épistémique** : aucun déchiffrement, aucune langue source, aucune clé ni aucun sens de mot n'est établi ici.

---

## Synthèse exécutive et arbitrage immédiat

| Verdict d'audit | Décision |
|---|---|
| **Verdict global défendable** | **ABSTENTION (fermement orientée Classe B)** — la conclusion de l'Étape 2 tient sur le fond, mais **5 défauts méthodologiques réels** du rapport `08-class-ab-test-results.md` doivent être corrigés et nuancés. |
| **Classe A quasi-bijective / déterministe** (1 mot → 1 forme, même avec morphologie alignée sur `a[-2:]` et `b[:2]`) | **RÉFUTÉE** sur les quatre fronts simultanément (`I1`, `M1` Currier B, `M2` réparé, `M3` corrigé). |
| **Issue intermédiaire (« catalogue / nomenclature thématique » en Herbaire A / Cahier T)** | **RÉFUTÉE** une fois le bug destructeur de `Lev ≤ 1` corrigé dans M2 (`slot_ortho_norm` : `AUC = 0,997–1,000` sur Intermédiaire, Voynich en dessous de la moyenne Classe B). |
| **Classe B pure (`v8_slots_bifolio`)** | **NON PROUVÉE INTÉGRALEMENT** : `v8_slots_bifolio` sous-reproduit la structure locale du Voynich (`MI_1char` à 44 %, `MI_2char` à 58 %, concentration Zipf `top50` à 22,9 % vs 37,6 %), et **Herbaire A (`A_1_H`)** conserve un faible excès lexical/formulaire reproductible (`+0,0046` à `+0,0063` bits/paire, `z = +3,4` à `+4,0`) même sous `ZL_strict_dot + ALL3_bnd3 + permutation intra-position`. |
| **Classe A fortement homophonique / à pertes (`k ≥ 3` variantes par radical)** | **INDISCERNABLE DE CLASSE B** sur M1, M2 et M3 (et peine encore à satisfaire `I1` en `S0`) — démontrant une dégénérescence informationnelle qui rend toute identification dialectale infalsifiable. |
| **Étape 3 (encodages par créneaux & dialectes 1404–1438)** | **BLOQUER (NON-GO SANS AMBIGUÏTÉ)**. |

### Ce que l'audit corrige dans le rapport de l'Étape 2 (`08-class-ab-test-results.md`)

1. **M2 (`metrics.py:99-138` et `438/489`)** : le regroupement en étoile `Lev ≤ 1` **n'est pas** un chaînage `single-linkage` (qui percolerait 83,5 % du lexique), mais il fait avaler **58,1 % (`885/1 523`)** des mots rares par des hubs (`df ≥ 5`), ce qui explique à lui seul l'effondrement de puissance Phase B (`31 % TPR`). En outre, `p_perm_unadj` (`metrics.py:438 vs 489`) compare une statistique centrée par strate à une pente FE-OLS pondérée (bug de cohérence interne, sans impact sur `p_perm` principal). **Surprise critique** : réparer M2 par normalisation orthographique conservatrice (`slot_ortho_norm`, qui remonte le `TPR` Phase B à **82,5 %** en Classe A et **97,5 %** en Intermédiaire) **ne sauve pas** le Voynich — au contraire, le Voynich tombe **sous la moyenne de Classe B** (`+0,0052 ZL` / `+0,0023 IT` vs `+0,00816` Classe B).
2. **M1 (`exploratory_m1_forensics.py`)** : l'Étape 2 a comparé le score brut Voynich sous `ALL3` (`-0,00104 ZL` / `-0,00077 IT`) à Classe B (`-0,00226`) **sans calculer le nul de permutation intra-folio propre au Voynich** (`-0,00429`). À cause du biais de rétrécissement de Jensen (plus fort sur Voynich car `top50 = 37,6 %` vs `22,9 %` sur Classe B), le Voynich conserve en réalité un **excès positif réel** sous `ALL3_bnd2` (`+0,0030` à `+0,0034`, `z = +3,4` à `+4,6`). La décomposition par strate sous `ZL_strict_dot + ALL3_bnd3 + permutation intra-position (I4)` révèle toutefois que **tout Currier B est nul (`p = 0,12–0,80`)** et que **seul Herbaire A (`A_1_H`)** porte un résidu reproductible (`+0,0046` à `+0,0063` bits/paire, `p = 0,012–0,025`).
3. **M3 (`parser_clean.py:366` et `metrics.py:745-816`)** : `register.json.gz` (Allen) tronque **76/558 lignes `Short_PARA` (13,6 % ; 49/118 = 41,5 % en `B_H2` !)** 1 à 3 mots avant la fin réelle de la ligne, créant de faux `dx1 > 350 px` ; de plus, `metrics.py` a poolé `s_SP` entre mains au sein de Currier B alors que `B_H3` compte `31,5` `Short_PARA`/1k paires vs `17,4` pour `B_H2` (ratio 1,81×). **Verdict** : corriger ces deux défauts rend `S_clause` **encore plus négatif** (`-0,00227 ZL`, `-0,00191 IT`, et `-0,00780` en `B_H2`, `t = -2,95`), et les 4 tests directs sur `w_{i+1}` sont nuls sous contrôle `a[-3:]`.
4. **Réalisme des contrôles Phase A (`phase_a_invariants.json`)** : défaut **bidirectionnel**. Le simulateur Classe A **viole le mur de Markov d'ordre 2 (`I1`)** (`S0 wb_k* = 3,0–3,17`, `kn_gain(2→3) = +0,046/+0,061` soit 4,8–6,4× le Voynich, `S4 kn_gain = +0,037/+0,071` vs `-0,009`, au-delà du filtre `≤ 0,03` de `06-critical-synthesis.md`) ; inversement, `v8_slots_bifolio` sous-reproduit `MI_1char` (44 %), `MI_2char` (58 %) et `top50` (61 %), et sur-reproduit `H2` (`+0,27` bit/car) et `morph_L1` (`+70 %`).
5. **Coquille mineure de traçabilité** : `08-class-ab-test-results.md:93` cite `locked_utc = 2026-12-25T16:26:59Z`, alors que `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/protocol_locked.json` horodate `2026-12-25T16:26:31.976322+00:00` (l'ordre chronologique Phase A → Lock → Phase C reste strictement intègre).

---

## 1. Contre-audit prioritaire de M2 (`R_conj`) et résolution de la contradiction avec l'Étude 1

Script indépendant : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit/audit_m2_ablation.py` + `audit_supplement.py`.

### 1.1 Mécanique exacte du clustering `Lev ≤ 1` dans `metrics.py` et mesure de l'engloutissement

Contrairement à l'hypothèse de chaînage pur, `build_graphical_lemma_map` (`metrics.py:99-138`) implémente un **clustering en étoile trié par fréquence décroissante** (diamètre ≤ 2, sans transitivité). En revanche, dans un lexique combinatoire dense à créneaux comme le Voynich, même ce clustering sans chaînage provoque un **engloutissement massif des mots rares (`2 ≤ df ≤ 4`) par des hubs fréquents (`df ≥ 5`)** :

| Méthode de regroupement (`ZL3b-n`, `8 001` types ; `IT2a-n`, `8 026` types) | Clusters (`ZL`) | Taille max (`ZL` / `IT`) | Clusters ≥ 20 (`ZL`) | Mots rares (`2 ≤ df ≤ 4`) avalés par un hub `df ≥ 5` (`ZL` / `IT`) |
|---|---:|---:|---:|---:|
| `raw_no_lev` (Étude 1) | 8 001 | 1 / 1 | 0 | **0,0 %** (0/1 523) / 0,0 % |
| `step2_star_lev1` (Étape 2) | 3 293 | **47 / 50** | **36** | **58,1 %** (885/1 523) / **58,3 %** (897/1 538) |
| `single_linkage_lev1` (composantes connexes vraies) | 1 252 | **6 678 / 6 715** | 1 (83,5 % du lexique !) | **97,4 %** (1 484/1 523) / **97,3 %** |
| `diam1_clique_lev1` (cliques diamètre ≤ 1 strict) | 4 410 | 13 / 14 | 0 | **28,7 %** (437/1 523) / 29,2 % |
| `rare_only_diam1_lev1` (cliques limitées aux rares `df ≤ 4`) | 5 270 | 9 / 10 | 0 | **0,0 %** / 0,0 % |
| `len5_star_lev1` (étoile restreinte à `len ≥ 5`) | 4 084 | 44 / 47 | 19 | **45,8 %** / 45,2 % |
| `slot_ortho_norm` (normalisation EVA conservatrice : `eee→ee`, `iiin→iin`, `ckh→k`, `cth→t`, `cph→p`, `cfh→f`) | 7 071 | 7 / 6 | 0 | **6,0 %** (92/1 523) / 6,0 % |

Exemples d'amalgames destructeurs dans `step2_star_lev1` (`ZL_full`) : `chedy` absorbe **47 types** (`2 320` tokens = 6,0 % du manuscrit, fusionnant `chedy`, `shedy`, `chey`, `chdy`, `lchedy`, `chody`...), `chol` en absorbe **45** (`chol`, `chor`, `shol`, `cthol`, `chal`...), `dar` en absorbe **41** (`dar`, `dal`, `dam`, `sar`, `kar`, `tar`...), `daiin` en absorbe **40**.  
**Bug de code détecté dans `metrics.py:438 vs 489`** : `obs_unadj` est calculé par `_stratum_centered_diff` (pondération uniforme des paires), mais la boucle de permutation (`u_p = s_cy / s_cc`) évalue la pente FE-OLS pondérée par la variance de strate ; `p_perm_unadj` mélange donc deux estimateurs distincts. (`p_perm` principal sur `obs_r` est cohérent.)

### 1.2 Ablation 2×2 complète (`Lev ≤ 1` × `morph_L1`) et reproduction de l'Étude 1

Première vérification — **reproduction exacte de `06-critical-synthesis.md`** : l'Étude 1 calculait `2 ≤ df ≤ 4` **au sein de la section** (`section_df`) :
- Herbaire A (`section_df`, 5 000 perm.) : `ZL` **`+0,0383` (`p = 0,0032`)** (vs `0,0046` dans `06-critical-synthesis.md`), `IT` `+0,0256` (`p = 0,0302`).
- Cahier T (`section_df`, 5 000 perm.) : `ZL` **`+0,0451` (`p = 0,0226`)** (vs `0,031`), `IT` **`+0,0569` (`p = 0,0054`)** (vs `0,0086`).

Le simple passage au **`df` global (`2 ≤ df ≤ 4` sur tout le manuscrit)** élimine déjà les mots de fréquence moyenne qui n'apparaissaient que 2–4 fois localement (faisant chuter Herbaire A sur `IT` à `p = 0,219`). Voici l'ablation 2×2 complète en `df` global (5 000 permutations exactes cohérentes, `d ≥ 2`) :

| Vue & Méthode (`n_rare`) | Global 11 strates **brut** (`p`) | Global 11 strates **`+morph_L1`** (`p`) | Herbaire A **brut** (`p`) | Herbaire A **`+morph_L1`** (`p`) | Cahier M **`+morph_L1`** (`p`) | Cahier T **`+morph_L1`** (`p`) |
|---|---:|---:|---:|---:|---:|---:|
| **`ZL_full` · `raw_no_lev`** (1 523) | `+0,0174` (`0,0122`) | **`+0,0182` (`0,0086`)** | `+0,0236` (`0,0092`) | **`+0,0197` (`0,0176`)** | `-0,0025` (`0,546`) | `+0,0233` (`0,0794`) |
| **`ZL_full` · `step2_star_lev1`** (713) | `+0,0020` (`0,390`) | `+0,0018` (`0,399`) | `-0,0012` (`0,480`) | `-0,0081` (`0,736`) | `-0,0334` (`0,718`) | `+0,0199` (`0,148`) |
| **`ZL_full` · `diam1_clique_lev1`** (1 410) | `+0,0016` (`0,366`) | `-0,0002` (`0,496`) | `+0,0008` (`0,422`) | `-0,0020` (`0,587`) | `-0,0071` (`0,647`) | `+0,0085` (`0,236`) |
| **`ZL_full` · `rare_only_diam1`** (1 533) | `+0,0018` (`0,358`) | `-0,0007` (`0,534`) | `+0,0055` (`0,189`) | `+0,0031` (`0,289`) | `-0,0198` (`0,811`) | `+0,0024` (`0,406`) |
| **`ZL_full` · `slot_ortho_norm`** (1 383) | `+0,0046` (`0,244`) | **`+0,0052` (`0,217`)** | `+0,0152` (`0,047`) | `+0,0107` (`0,103`) | `-0,0256` (`0,819`) | **`-0,0002` (`0,488`)** |
| **`ZL_aligned` · `raw_no_lev`** (1 506) | `+0,0168` (`0,0146`) | `+0,0174` (`0,0124`) | `+0,0232` (`0,0094`) | `+0,0194` (`0,0176`) | `-0,0045` (`0,564`) | `+0,0224` (`0,0866`) |
| **`ZL_aligned` · `slot_ortho_norm`** (1 363) | `+0,0045` (`0,246`) | `+0,0053` (`0,216`) | `+0,0150` (`0,048`) | `+0,0106` (`0,104`) | `-0,0258` (`0,819`) | `+0,0003` (`0,475`) |
| **`IT` · `raw_no_lev`** (1 538) | `+0,0073` (`0,146`) | `+0,0084` (`0,114`) | `+0,0059` (`0,212`) | `+0,0043` (`0,276`) | `-0,0227` (`0,775`) | **`+0,0387` (`0,0152`)** |
| **`IT` · `step2_star_lev1`** (689) | `+0,0095` (`0,204`) | `+0,0153` (`0,113`) | `-0,0017` (`0,483`) | `+0,0044` (`0,333`) | `-0,0012` (`0,440`) | `+0,0430` (`0,0434`) |
| **`IT` · `rare_only_diam1`** (1 545) | `+0,0021` (`0,349`) | `+0,0039` (`0,255`) | `+0,0071` (`0,156`) | `+0,0051` (`0,227`) | `+0,0021` (`0,477`) | `+0,0004` (`0,458`) |
| **`IT` · `slot_ortho_norm`** (1 396) | `-0,0003` (`0,501`) | **`+0,0023` (`0,357`)** | `+0,0002` (`0,477`) | **`-0,0022` (`0,622`)** | `-0,0194` (`0,743`) | `+0,0288` (`0,0342`) |
| **`ZL_prose` · `slot_ortho_norm`** (1 245) | `+0,0016` (`0,395`) | `+0,0037` (`0,298`) | `+0,0104` (`0,130`) | `+0,0100` (`0,141`) | `-0,0317` (`0,876`) | `+0,0021` (`0,430`) |
| **`IT_prose` · `slot_ortho_norm`** (1 260) | `+0,0019` (`0,390`) | `+0,0046` (`0,259`) | `+0,0031` (`0,339`) | `+0,0009` (`0,449`) | `-0,0183` (`0,719`) | `+0,0328` (`0,0286`) |

**Sous-test `fRos` (H4) vs `f85–86` (H2)** (disponible sur `ZL` uniquement, `f85v2` n'étant pas transcrit dans `IT2a-n`) :
- En contrôle interne Currier B (`morph_L1` contrôlé) : `raw_no_lev` donne `+0,0162` (`p = 0,081`, 5 mots partagés : `oedy`, `otedaiin`, `otedam`, `otodar`, `ytedar`) ; `step2_star_lev1` donne `+0,0137` (`p = 0,203`) ; **`slot_ortho_norm` donne `+0,0040` (`p = 0,342`, seulement 2 mots partagés : `otodar`, `sedy`)**. L'effet inter-mains sur `fRos` n'est pas significatif à l'intérieur de Currier B.

### 1.3 Diagnostic exact de la perte de puissance Phase B (`31 % TPR`) et verdict sur M2 réparé

Notre banc de puissance indépendant (`40` simulations par bras + bras synthétique « Catalogue thématique à 5 termes rares/bifeuillet » + latin/italien bruts non encodés) démontre **exactement** pourquoi M2 a échoué en Phase B :

| Définition de M2 (toutes avec `morph_L1` contrôlé) | Moy. Classe B (`τ_p95`) | Classe A Latin : Moy. / **TPR** / **AUC** | Classe A Italien : Moy. / **TPR** / **AUC** | Intermédiaire : Moy. / **TPR** / **AUC** | Catalogue thématique (5 termes/bf) : **TPR / AUC** | **Score Voynich (`ZL` / `IT`)** |
|---|---:|---:|---:|---:|---:|---:|
| `step2_star_df2_4` (Étape 2) | `+0,00347` (`+0,0169`) | `+0,0079` / **17,5 %** / `0,636` | `+0,0209` / **62,5 %** / `0,880` | `+0,0313` / **67,5 %** / `0,904` | **100 %** / `1,000` | `+0,0018` / `+0,0153` |
| `rare_only_diam1_df2_4` | `+0,00660` (`+0,0178`) | `+0,0073` / **0,0 %** / `0,531` | `+0,0161` / **37,5 %** / `0,813` | `+0,0223` / **52,5 %** / `0,858` | **100 %** / `1,000` | `-0,0007` / `+0,0039` |
| **`raw_df2_4`** (sans `Lev ≤ 1`) | `+0,00901` (`+0,0199`) | `+0,0232` / **60,0 %** / **`0,926`** | `+0,0403` / **100 %** / **`1,000`** | `+0,0553` / **100 %** / **`0,999`** | **100 %** / `1,000` | `+0,0182` / `+0,0084` |
| **`slot_ortho_df2_4`** (**M2 réparé**) | **`+0,00816`** (`+0,0174`) | `+0,0214` / **65,0 %** / **`0,915`** | `+0,0392` / **100 %** / **`1,000`** | `+0,0524` / **97,5 %** / **`0,997`** | **100 %** / `1,000` | **`+0,0052` / `+0,0023`** |
| `raw_df2_6` | `+0,01131` (`+0,0229`) | `+0,0263` / **65,0 %** / `0,924` | `+0,0468` / **100 %** / `0,999` | `+0,0620` / **100 %** / `0,998` | **100 %** / `1,000` | — |

**Conclusion à double tranchant sur M2** :
1. **L'échec de M2 en Phase B (`31 % TPR`) était bel et bien un artefact de construction de l'Étape 2** : dans un langage à créneaux, toute fusion générique `Lev ≤ 1` (`step2_star` ou même `rare_only_diam1`) engloutit les rares dans les hubs fréquents et fusionne au hasard des mots rares de bifeuillets différents. La remplacer par une normalisation orthographique conservatrice (`slot_ortho_norm`) **restaure la puissance à 82,5 % TPR combiné Classe A (`65 %` Latin / `100 %` Italien) et `97,5 %` Intermédiaire (`AUC = 0,915–1,000`) à `5 %` FPR Classe B** (l'écart restant entre Latin 65 % et Italien 100 % vient simplement du fait que la prose latine continue a moins de récurrence thématique par bifeuillet que les nouvelles du *Décaméron*).
2. **Mais une fois M2 réparé et pleinement puissant, le Voynich s'effondre SOUS la moyenne de Classe B** (`+0,0052 ZL` et `+0,0023 IT` vs `+0,00816` Classe B, et 4× à 15× en dessous de Classe A / Intermédiaire / Catalogue thématique) !
3. **Preuve forensique mot par mot** :
   - En **Herbaire A (`ZL`)**, l'excès `raw_no_lev` (`p = 0,0176`) ne repose que sur **11 mots rares partagés** sur 22 paires conjuguées, dont **9/11 (81,8 %)** sont à `Lev = 1` d'un mot fréquent (`df ≥ 5`). Quatre sont des variantes calligraphiques de fin de ligne en `-m` (`cthom←cthol`, `okom←okol`, `otcham←otchar` sur le seul bifeuillet `f3–f6`, plus `okchom←okchor` sur `f17–f24`) qui **disparaissent dans `IT`** (`p = 0,276`), et deux sont des variantes en triple `eee` (`qokeees`, `qoteees`).
   - En **Cahier T**, **32/34 (94,1 % `ZL`)** et **41/45 (91,1 % `IT`)** des mots rares partagés sont à `Lev = 1` de mots ultra-fréquents de Currier B (ex. sur `f104–f115` : `qokcheedy←qokchedy`, `qotcheedy←qotchedy`, `lkechedy←lkchedy`, `dcheedy←cheedy`, `chdedy←chedy`, `qotaiiin←qotaiin` — des tics graphiques `-eedy/-edy` et `aiiin/aiin` locaux au bifeuillet).
   - En **Cahier M**, **7/7 (100 %)** sur `ZL` et `IT` sont des variantes `Lev = 1` de mots fréquents (`keed←keedy`, `olshed←olshedy`, `qokydy←qokedy`, `rsheedy←sheedy`).
   - **L'issue intermédiaire « catalogue / nomenclature thématique par bifeuillet » est donc réfutée.**

---

## 2. Contre-audit de M1 (`G_lex`) et test de stress sur `bnd2` (`-dy qo-`)

Scripts indépendants : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit/audit_m1_stress.py` et `audit_m1_deep_dive.py`.

### 2.1 Reproduction exacte, taux de virgules `,` et découverte du biais de Jensen non corrigé dans l'Étape 2

Notre implémentation indépendante reproduit exactement les valeurs brutes de l'Étape 2 (`bnd1` : `+0,003319 ZL`, `+0,002658 IT`, `+0,001230 ZL_strict_dot` ; `bnd2` : `-0,000629 ZL`, `-0,000171 IT` ; `ALL3` : `-0,001037 ZL`, `-0,000770 IT`).

L'inspection directe des séparateurs `.` vs `,` dans `ZL3b-n` (taux de base en prose : **8,15 %** de virgules, `2 423 / 29 744`) confirme que les paires courtes dominantes en `bnd1` sont massivement des coupures incertaines `,` :
- `or aiin` : **48,1 % `,`** (26/54) · `s aiin` : **49,1 % `,`** (27/55) · `ol sheey` : **36,4 % `,`** · `ol shedy` : **33,3 % `,** · `chey kain` : **50,0 % `,**.
- En revanche, les paires `-dy qo-` (`chedy qokain`, `chedy qokeey`, `shedy qokeedy`, `shedy qokaiin`) ont **0,0 % de virgules** (4,8 % pour `shedy qokedy`) : ce sont d'authentiques sandhis de frontière 2–3 caractères ; et `daiin cthor`, `daiin cthol`, `daiin chckhy` ont aussi **0,0 % de virgules**.

**Angle mort critique découvert dans `exploratory_m1_forensics.py`** : l'Étape 2 a comparé le score brut `ALL3` du Voynich (`-0,00104`) à Classe B (`-0,00226`) sans calculer le **nul de permutation propre au Voynich** sous `bnd2` et `ALL3`. Or, la log-vraisemblance Dirichlet souffre d'un **biais de rétrécissement de Jensen négatif proportionnel à la concentration Zipf** (`top50 = 37,6 %` sur Voynich vs `22,9 %` sur `v8_slots_bifolio`). En calculant les nuls de permutation exacts **intra-folio libre** (200 perm.) ET **intra-folio intra-position de ligne (préservant `I4`)** (80 perm.), y compris sous contrôle 3 caractères **`ALL3_bnd3` (`a[-3:] → b[:3]`)**, un tableau beaucoup plus précis émerge :

| Vue & Configuration | Obs. brut | Nul perm. libre | **Excès vs libre (`z`, `p`)** | Nul perm. **intra-position (`I4`)** | **Excès vs intra-pos (`z`, `p`)** |
|---|---:|---:|---:|---:|---:|
| `ZL_full` · `base_LH_bnd1` | `+0,003319` | `-0,005242` | `+0,008561` (`+9,74`, `0,005`) | — | — |
| `ZL_full` · `bnd2_LH` | `-0,000629` | `-0,006299` | `+0,005670` (`+6,85`, `0,005`) | — | — |
| `ZL_full` · **`ALL3_bnd2`** | `-0,001037` | `-0,004290` | **`+0,003253`** (`+3,95`, `0,005`) | `-0,004008` | **`+0,002971` (`+4,59`, `0,012`)** |
| `ZL_strict_dot` · **`ALL3_bnd2`** | `-0,001144` | `-0,004149` | **`+0,003005`** (`+4,51`, `0,005`) | `-0,003866` | **`+0,002722` (`+3,43`, `0,012`)** |
| `IT` · **`ALL3_bnd2`** | `-0,000770` | `-0,004308` | **`+0,003538`** (`+4,61`, `0,005`) | `-0,004135` | **`+0,003365` (`+4,50`, `0,012`)** |
| `ZL_full` · **`ALL3_bnd3`** (`a[-3:]→b[:3]`) | `-0,003191` | `-0,005604` | `+0,002413` (`+3,68`, `0,012`) | `-0,005354` | **`+0,002163` (`+3,36`, `0,025`)** |
| `ZL_strict_dot` · **`ALL3_bnd3`** | `-0,003034` | `-0,005261` | `+0,002227` (`+3,49`, `0,012`) | `-0,005070` | **`+0,002036` (`+3,39`, `0,012`)** |
| `IT` · **`ALL3_bnd3`** | `-0,003075` | `-0,005854` | `+0,002779` (`+3,96`, `0,012`) | `-0,005525` | **`+0,002450` (`+3,47`, `0,012`)** |
| `Class_B_Step2` · `ALL3_bnd2` | `-0,00226` | `-0,00247` | `+0,00021` (nul) | — | — |

**Décomposition décisive par strate (`ALL3_bnd3`, nul intra-position préservant `I4`)** :

| Strate | `ZL_strict_dot` Excès (`z`, `p`) | `ZL_full` Excès (`z`, `p`) | `IT` Excès (`z`, `p`) | Verdict |
|---|---:|---:|---:|---|
| **`A_1_H` (Herbaire A, Main 1)** | **`+0,00496` (`+3,76`, `0,012`)** | **`+0,00458` (`+3,55`, `0,012`)** | **`+0,00484` (`+3,44`, `0,025`)** | **Résidu réel, faible (~0,005 bit/paire) et cohérent** |
| `A_1_P` (Pharma A) | `+0,00046` (`+0,59`, `0,247`) | `+0,00056` (`+0,80`, `0,247`) | `+0,00011` (`+0,15`, `0,457`) | **Nul** |
| `B_2_B` (Balnéo B, Main 2) | `+0,00199` (`+1,30`, `0,123`) | `+0,00237` (`+1,65`, `0,037`) | `+0,00221` (`+1,69`, `0,049`) | **Nul dès suppression `,` (`strict_dot`)** |
| `B_2_H` (Herbaire B, Main 2) | `-0,00065` (`-0,95`, `0,790`) | `-0,00047` (`-0,62`, `0,630`) | `-0,00008` (`-0,12`, `0,531`) | **Nul** |
| `B_3_S` (Cahier T / Étoiles, Main 3) | `+0,00125` (`+1,00`, `0,173`) | `+0,00155` (`+1,26`, `0,062`) | `+0,00223` (`+1,68`, `0,074`) | **Nul** |
| `B_5_H` (Main 5) | `-0,00009` (`-0,52`, `0,716`) | `-0,00011` (`-0,54`, `0,741`) | `-0,00016` (`-0,60`, `0,914`) | **Nul** |

**Résultat majeur** : dans **tout Currier B**, dès que l'on retire les virgules `,` (`strict_dot`), les mots courts (`len ≥ 3`), le mélange de sections `(L,H,I)` et le sandhi 3 caractères (`a[-3:] → b[:3]`), **aucune strate ne dépasse significativement le nul intra-position (`p = 0,12–0,79`)**. En revanche, **Herbaire A (`A_1_H`)** conserve un petit signal reproductible (`+0,0046` à `+0,0063` bits/paire sous `bnd2`/`bnd3`), porté par quelques collocations formulaires récurrentes (`chol daiin`, `daiin cthor`, `daiin chckhy`, `chor cheky`, `daiin qokor`). L'Étape 2 a eu tort d'affirmer que le signal `ALL3` disparaissait partout à zéro.

### 2.2 Test de stress anti-faux-négatif Classe A (encodeurs morphologiques exigeants et homophoniques)

L'audit de `generators.py` (`CompositionalSlotEncoder`) montre que l'encodeur de l'Étape 2 plaçait déjà `55,3 %` (Latin) / `44,7 %` (Italien) de l'entropie de classe morphologique dans `a[-2:]`, mais seulement `18,5 %` / `34,7 %` des mots-outils sur `qo-/ch-/sh-`. Nous avons donc construit des encodeurs **beaucoup plus exigeants** :
- **`ClassA_MorphDet`** (1-à-1) : projette **déterministiquement** les désinences latines/italiennes sur les terminaisons Voynich exactes `a[-2:]` (`-dy/-ey/-in/-ol/-ar/-or/-am`) et les mots-outils/prépositions/conjonctions sur `b[:2]` (`qo-/ch-/sh-/ok-/ot-/da-/ol-`).
- **`ClassA_MorphI1_k3` / `k5`** : même alignement grammatical strict sur `a[-2:]` et `b[:2]`, **plus** 3 ou 5 radicaux homophoniques tirés des tables de créneaux empiriques.
- **`ClassA_StrictI1_SlotDist`** : encodage stochastique par distribution de créneaux (`2 × 2 × 2` variantes par radical/classe) visant à satisfaire le mur d'ordre 2 `I1`.

| Bras / Encodeur | `I1` `S0` `k*` (`kn_gain`) | `I1` `S4` `k*` (`kn_gain`) | M1 `bnd1` | M1 `bnd2` | M1 `ALL3` (**excès** `s0`) | **M2 réparé** (`slot_ortho`) | **M3** (`S_clause`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Voynich `ZL_full` (`IT`)** | **`2,0` (`+0,0096`)** | **`2,0` (`-0,0091`)** | `+0,0033` (`+0,0027`) | `-0,0006` (`-0,0002`) | `-0,0010` (`+0,0033`) | **`+0,0052` (`+0,0023`)** | **`-0,0012` (`-0,0012`)** |
| **Classe B (`v8_slots_bifolio`)** | **`2,0` (`+0,0082`)** | **`2,0` (`-0,0201`)** | `-0,0033` | `-0,0042` | `-0,0023` (`+0,0002`) | `+0,0100` | `+0,00027` |
| `ClassA_Step2_Latin` (1-à-1) | `3,0` (`+0,0450`) ❌ | `3,0` (`+0,0335`) ❌ | `+0,0091` | `+0,0069` | `+0,0057` (`+0,0094`) | `+0,0214` | `+0,00433` |
| `ClassA_Step2_Italian` (1-à-1) | `3,2` (`+0,0603`) ❌ | `3,2` (`+0,0723`) ❌ | `+0,0604` | `+0,0498` | `+0,0320` (`+0,0380`) | `+0,0392` | `+0,00533` |
| **`ClassA_MorphDet_Latin`** (1-à-1) | `3,0` (`+0,0641`) ❌ | `3,0` (`+0,0430`) ❌ | **`+0,0060`** | **`+0,0046`** | **`+0,0029`** (`+0,0068`) | **`+0,0217`** | **`+0,00180`** |
| **`ClassA_MorphDet_Italian`** (1-à-1) | `3,0` (`+0,1032`) ❌ | `3,0` (`+0,0665`) ❌ | **`+0,0565`** | **`+0,0491`** | **`+0,0325`** (`+0,0345`) | `+0,039+` | `+0,005+` |
| **`ClassA_MorphI1_k3_Latin`** (3-homoph.) | `3,0` (`+0,0510`) ❌ | `3,0` (`+0,0312`) ❌ | **`-0,0002`** | **`-0,0011`** | **`-0,0010`** (`+0,0014`) | **`+0,0097`** | **`+0,00042`** |
| **`ClassA_MorphI1_k3_Italian`** (3-homoph.) | `3,2` (`+0,0757`) ❌ | `3,0` (`+0,0495`) ❌ | `+0,0119` | `+0,0097` | `+0,0064` (`+0,0088`) | `+0,0072` | `+0,00229` |
| **`ClassA_MorphI1_k5_Latin`** (5-homoph.) | `3,0` (`+0,0524`) ❌ | `3,0` (`+0,0347`) ❌ | `-0,0012` | `-0,0019` | `-0,0016` (`+0,0014`) | — | — |
| **`ClassA_StrictI1_SlotDist_Latin`** | `3,0` (`+0,0369`) ❌ | **`2,2` (`+0,0135`)** ~✅ | **`-0,0021`** | — | **`-0,0023`** | **`+0,0076`** | **`+0,00029`** |
| **`ClassA_StrictI1_SlotDist_Italian`** | `3,0` (`+0,0507`) ❌ | `3,0` (`+0,0332`) ❌ | `+0,0004` | — | **`-0,0012`** | **`-0,0022`** | **`+0,00001`** |

**Double enseignement fondamental du test de stress** :
1. **Pas de faux négatif contre Classe A déterministe (`ClassA_MorphDet`)** : même en plaçant *toute* la flexion dans `a[-2:]` et *tous* les mots-outils dans `b[:2]`, la cooccurrence des radicaux maintient `bnd2` (`+0,0046` Latin / `+0,0491` Italien) et `ALL3` (`+0,0029` / `+0,0325`) nettement positifs, tout comme `M2` (`+0,0217`) et `M3` (`+0,00180`).
2. **Dégénérescence informationnelle sous forte homophonie (`k ≥ 3` ou `SlotDist`)** : dès qu'un encodage tente de s'approcher du mur `I1` (`k* = 2`) par homophonie multi-variantes, **il détruit simultanément son propre signal M1 (`-0,0010` à `-0,0023`), M2 (`-0,0022` à `+0,0097`) et M3 (`+0,00001` à `+0,00042`)**, devenant indiscernable de Classe B — et peine malgré tout à descendre au `S0 k* = 2,0` (`kn_gain = +0,0096`) du Voynich !

---

## 3. Contre-audit de M3 (`S_clause`) et alignement Allen (`register.json.gz`)

Scripts indépendants : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit/audit_m3_clause.py` et `audit_supplement.py`.

### 3.1 Deux défauts réels détectés dans l'implémentation M3 de l'Étape 2

1. **Troncature d'alignement dans `register.json.gz` (Allen)** : bien que `99,35 %` des lignes `P0` et `98,47 %` des `PARA_END` apparient leur `locus_id` (`563` `Short_PARA` à `dx1 > 350 px`, `610` à `dx1 > 150 px`), la comparaison directe entre le dernier mot d'Allen (`wboxes[-1][1]`) et `loc.last_word()` révèle que :
   - Sur `ZL_full` (`558` comparés) : `435` exacts (`77,4 %`), `46` coupures d'espace `,` (`8,2 %`), **mais `76` lignes (`13,6 %`) où le dernier mot d'Allen apparaît 1 à 3 mots AVANT la fin réelle de la ligne ZL** (`f34v.11`, `f17v.23`, `f31r.9`...), gonflant artificiellement `dx1 > 350 px` !
   - Ce défaut affecte **49/118 (`41,5 %`) des `Short_PARA` de `B_H2`**, `20/184` (`10,9 %`) de `A_H1`, et `7/246` (`2,8 %`) de `B_H3` (`IT` : même 76 troncatures + 17 écarts `Lev = 1`).
2. **Mélange inter-mains dans `metrics.py:745-816`** : `s_SP` est estimé de manière poolée par langue `L`, alors que le taux de `Short_PARA` pour 1 000 paires `MID_LINE` varie du simple au presque double entre `B_H2` (`17,42`) et `B_H3` (`31,53`), confondant partiellement le vocabulaire de Main 3 avec le statut `Short_PARA`.
3. **Vérification du signe (`y_jump = -log2(p_bi / p_base)`)** : **aucun bug de signe**. Sur nos contrôles simulés, `S_clause` est clairement positif pour les vraies fins de phrase (`Class A Latin = +0,00433`, `Class A Italian = +0,00533`) et nul sur Classe B (`+0,000045`).

### 3.2 Stabilité du résultat nul de M3 sous toutes les corrections + 4 tests directs sur `w_{i+1}`

Corriger simultanément les deux défauts ci-dessus (estimation **strictement intra-main `(L,H)`**, exclusion des 76 lignes tronquées d'Allen `exact_allen_last`, test de `dx1 > 150 px`, et définition **purement exogène** `rel_prefix < 0,70` sans aucune dépendance à Allen) **renforce** le résultat nul de l'Étape 2 :

| Vue & Variante M3 (toutes hors échantillon par bifeuillets pairs/impairs) | `S_clause` (`t`, `p_type_perm`) | `surprisal_bi(k=50)` (`t`, FE `a[-1]`) | `qo-` sur `w_{i+1}` FE `a[-2:]` (`t`) | `qo-` sur `w_{i+1}` **FE `a[-3:]`** (`t`) | Potence init. `[ktpf]-` **FE `a[-3:]`** (`t`) | `len(w_{i+1})` **FE `a[-3:]`** (`t`) |
|---|---:|---:|---:|---:|---:|---:|
| `ZL` · Step2 poolé `dx>350` | `-0,00121` (`-1,28`, `0,787`) | `+0,028` (`+1,17`) | `+0,0084` (`+2,96`) | — | `+0,0021` (`+1,20`) | `+0,021` (`+1,55`) |
| `ZL` · Intra-main `dx>350` | `-0,00127` (`-1,13`, `0,758`) | `+0,051` (`+1,78`) | `+0,0087` (`+2,44`) | **`+0,0054` (`+1,44`)** | `+0,0017` (`+0,72`) | `+0,031` (`+1,78`) |
| **`ZL` · Intra-main `exact_allen` (`n=392`)** | **`-0,00227` (`-1,95`)** | — | `+0,0070` (`+1,87`) | **`+0,0053` (`+1,35`)** | **`+0,0021` (`+0,85`)** | **`+0,018` (`+1,00`)** |
| `ZL` · Intra-main `dx>150` | `-0,00105` (`-0,96`, `0,721`) | `+0,047` (`+1,68`) | `+0,0081` (`+2,35`) | — | `+0,0011` (`+0,52`) | `+0,041` (`+2,56`) |
| `ZL` · Exogène `rel_prefix<0,70` | `-0,00261` (`-2,19`, `0,874`) | `+0,045` (`+1,48`) | `+0,0094` (`+2,51`) | — | `+0,0009` (`+0,38`) | `+0,024` (`+1,35`) |
| `IT` · Intra-main `dx>350` | `-0,00146` (`-1,30`, `0,864`) | `+0,023` (`+0,83`) | `+0,0085` (`+2,43`) | **`+0,0045` (`+1,24`)** | `+0,0031` (`+1,35`) | `+0,014` (`+0,84`) |
| **`IT` · Intra-main `exact_allen` (`n=377`)** | **`-0,00191` (`-1,64`)** | — | `+0,0063` (`+1,68`) | **`+0,0043` (`+1,10`)** | **`+0,0039` (`+1,57`)** | **`+0,006` (`+0,35`)** |
| `IT` · Exogène `rel_prefix<0,70` | `-0,00221` (`-1,86`, `0,897`) | `+0,029` (`+1,00`) | `+0,0079` (`+2,13`) | — | `+0,0014` (`+0,60`) | `+0,022` (`+1,33`) |

En détail par strate sous `exact_allen` : **`B_H2` chute à `S_clause = -0,00780` (`t = -2,95`) sur `ZL` et `-0,00727` (`t = -2,67`) sur `IT`**, `A_H1 = -0,00228 / -0,00187`, `B_H3 = -0,00083 / -0,00011`. Le léger signal résiduel sur `qo-` sous FE `a[-2:]` (`+0,0087`, `t = +2,44`) disparaît complètement dès le contrôle **`a[-3:]`** (`+0,0053`, `t = +1,35` sur `ZL` ; `+0,0043`, `t = +1,10` sur `IT`) : il s'agissait uniquement du contraste de sandhi à 3 caractères entre `-edy` (`chedy/lchedy/cheedy`, suivi de ~45–60 % de `qo-`) et `-khy`/`-thy`/`-ody`. **Verdict M3 : nul robuste et confirmé sur toute la ligne.**

---

## 4. Audit d'intégrité, de non-fuite et de réalisme des contrôles (`I1–I8`)

Script indépendant : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-audit/audit_integrity.py`.

### 4.1 Verrouillage et non-fuite : intègres

- **Empreintes SHA-256** : les 5 scripts dans `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step2-class-ab-test/` (`parser_clean.py`, `invariants.py`, `generators.py`, `metrics.py`, `run_phase_b_calibrate_and_gate.py`) concordent octet par octet avec `protocol_locked.json`.
- **Chronologie** : Phase A (`16:19:17Z`) < Lock & Phase B (`16:26:31Z`, `voynich_scored_yet = false`) < Phase C (`16:43:47Z`). *(Correction mineure : `08-class-ab-test-results.md` indique par erreur `16:26:59Z`.)*
- **Recalcul intégral Phase B** : à partir des `450` lignes brutes de `phase_b_simulations.json`, tous les seuils `τ` et tous les taux `TPR/FPR` (calibrage et OOS) des 7 portes sont reproduits avec **0 divergence**.
- **Split par bifeuillets pairs/impairs** : **0** recouvrement de `(Q, B)`, de feuillets ou de pages entre split 0 (`26` bifeuillets) et split 1 (`26` bifeuillets) sur `ZL_full`, `ZL_aligned` et `IT` ; **0** page à `(Q, B)` inconnu.

### 4.2 Audit du réalisme des contrôles (`I1–I8`) : faiblesses symétriques documentées

| Invariant / Observable | Voynich `ZL` (`IT`) | Classe B (`v8_slots_bifolio`) | Classe A Latin (Étape 2) | Classe A Italien (Étape 2) | Latin / Italien bruts | Diagnostic d'audit |
|---|---:|---:|---:|---:|---:|---|
| **`I1` `S0 wb_k*`** | **`2,0`** (`2,0`) | **`2,0`** ✅ | **`3,0`** ❌ | **`3,17`** ❌ | `4,0` / `4,0` | **Classe A viole `I1`** (bijection 1-à-1 mémorisée) |
| **`I1` `S0 wb_delta(2→3)`** | **`+0,0134`** (`+0,0108`) | `+0,0143` ✅ | **`-0,0366`** ❌ | **`-0,0511`** ❌ | `-0,390` / `-0,313` | Mauvais signe sur Classe A |
| **`I1` `S0 kn_gain(2→3)`** | **`+0,0096`** (`+0,0082`) | `+0,0055` ✅ | **`+0,0460`** ❌ | **`+0,0613`** ❌ | `+0,408` / `+0,333` | 4,8× à 6,4× trop élevé sur Classe A |
| **`I1` `S4 kn_gain(2→3)`** | **`-0,0091`** (`-0,0103`) | `-0,0209` ✅ | **`+0,0366`** ❌ | **`+0,0711`** ❌ | — | **Échoue le filtre `≤ 0,03` de `06-critical-synthesis.md`** |
| **`I1` `S0 wb_h2` (bits/car)** | **`1,7564`** (`1,7380`) | **`2,0245`** ⚠️ | `2,1784` ⚠️ | `2,0116` ⚠️ | `2,865` / `2,683` | `v8` est `+0,27` bit/car trop bruyant |
| `I2` `B_S0_fano` | `0,6205` (`0,5486`) | `0,5965` ✅ | `0,6636` ✅ | `0,5908` ✅ | `1,162` / `1,503` | OK (les deux sous-dispersés) |
| **`I2` `B_r_within_folio`** | **`-0,7177`** (`-0,6857`) | `-0,5354` ~✅ | **`-0,0941`** ❌ | **`-0,0525`** ❌ | — | Classe A échoue l'anticorrélation intra-folio |
| **`I3` `MI_1char_B` (bits)** | **`0,2486`** (`0,2325`) | **`0,1101`** ⚠️ | `0,1018` ⚠️ | `0,1045` ⚠️ | — | **`v8` ne capte que 44 % du sandhi 1-car !** |
| **`I3` `MI_2char_B_mm` (bits)** | **`0,4197`** (`0,3814`) | **`0,2453`** ⚠️ | `0,2071` ⚠️ | `0,2239` ⚠️ | — | **`v8` ne capte que 58 % du sandhi 2-car !** |
| **Concentration Zipf `B_top50`** | **`37,58 %`** (`36,91 %`) | **`22,94 %`** ⚠️ | `17,38 %` ❌ | `36,45 %` ✅ | — | Explique l'écart de biais de Jensen sur M1 |
| **Richesse lexicale `B_types`** | **`4 762`** (`4 813`) | `5 955` ⚠️ | **`11 141`** ❌ | `5 746` ⚠️ | — | Classe A Latin = 2,34× trop de types ! |
| **`I8` `global_delta_morph_L1`** | **`+0,0159`** (`+0,0146`) | **`+0,0270`** ⚠️ | `+0,0035` ❌ | `+0,0011` ❌ | — | `v8` sur-calibre la dérive stylistique (+70 %) |

Ce tableau explique **d'un seul coup** la faux-positivité de M1 `bnd1` en Phase C : parce que `v8_slots_bifolio` ne reproduit que **44 % de `MI_1char`** et **58 % de `MI_2char`** (et aucun séparateur incertain `,`), son seuil `τ_M1 = +0,00001` était artificiellement bas face au sandhi réel du Voynich.

---

## 5. Arbitrage final net et décision sur l'Étape 3

### 5.1 Ce qui tient et ce qui doit être corrigé dans l'Étape 2

- **Ce qui tient solidement** :
  1. Le verrouillage pré-enregistré et le split par bifeuillets sans fuite sont intègres.
  2. **M3 (`S_clause`) est irréfutablement nul (et même légèrement négatif)** : aucune discontinuité syntactico-clausale après les mots enrichis en `Short_PARA`, confirmé après correction des 76 troncatures Allen, estimation intra-main, seuil `dx1 > 150`, critère exogène `rel_prefix < 0,70`, et 4 tests directs sur `w_{i+1}` (`surprisal`, `qo-` sous `a[-3:]`, potences, longueur).
  3. **Tout encodage naturel quasi-bijectif (1-à-1) par créneaux** (même en plaçant 100 % de la flexion en `a[-2:]` et 100 % des mots-outils en `b[:2]`) est **réfuté** conjointement par `I1` (`k* = 3`), M2 réparé (`slot_ortho_norm`), M3 (`S_clause`), et M1 Currier B (`ALL3_bnd3`).
  4. **L'issue intermédiaire « catalogue / nomenclature thématique par bifeuillet » est réfutée** : l'ablation 2×2 + normalisation orthographique conservatrice (`slot_ortho_norm`, `AUC = 0,997–1,000`) montre que le Voynich (`+0,0052 ZL` / `+0,0023 IT`) est sous la moyenne de Classe B (`+0,00816`), et que 82 % (Herbaire A) à 94 % (Cahier T) des mots rares partagés de l'Étude 1 sont des variantes graphiques/de fin de ligne (`-m`, `-eedy`, `eee`) de mots fréquents `df ≥ 5`.
- **Ce qui doit être corrigé / nuancé dans `08-class-ab-test-results.md`** :
  1. Ne pas attribuer l'échec de M2 Phase B à un simple manque de signal de la bande `2 ≤ df ≤ 4` : c'est bien `step2_star_lev1` (58 % de rares engloutis) qui détruisait sa puissance (`31 % → 82,5 %` dès correction par `slot_ortho_norm`). Corriger aussi le bug de `p_perm_unadj` (`metrics.py:438/489`).
  2. Ne pas affirmer que M1 sous `ALL3` tombe « au niveau nul de Classe B partout » : après correction du biais de Jensen par nul intra-position (`I4`), **Currier B est bien nul sous `ZL_strict_dot + ALL3_bnd3` (`p = 0,12–0,79`)**, mais **Herbaire A (`A_1_H`)** conserve un faible excès reproductible (`+0,0046` à `+0,0063` bits/paire, `z = +3,44` à `+3,98`, `p = 0,012–0,025` sur `ZL`, `ZL_strict_dot` et `IT`).
  3. Documenter les 76 troncatures d'Allen sur `Short_PARA` (41,5 % de `B_H2`), le pooling inter-mains de `s_SP`, et les écarts de réalisme bidirectionnels en Phase A (violation de `I1` par Classe A ; sous-reproduction de `MI_1char/MI_2char/top50` et `H2` par `v8_slots_bifolio`).

### 5.2 Verdict final retenu

> **Verdict final : ABSTENTION (fermement orientée Classe B).**  
> — **Ni Classe A** (toute variante quasi-bijective est réfutée sur 4 fronts indépendants),  
> — **Ni Issue intermédiaire** (réfutée sur M2 réparé à `AUC = 0,997`),  
> — **Pas encore « Classe B pure prouvée »** pour deux raisons quantifiées et honnêtes : (a) aucun générateur Classe B actuel ne reproduit encore simultanément `H2 = 1,76`, `MI_1char = 0,25`, `MI_2char = 0,42`, `top50 = 37,6 %` et le petit résidu formulaire de `Herbaire A` (`+0,005` bit/paire), et (b) une classe théorique d'encodages **fortement homophoniques / à pertes (`k ≥ 3–8`)** se confond avec Classe B sur M1, M2 et M3.

### 5.3 Décision sur l'Étape 3 (encodages par créneaux & dialectes 1404–1438)

**BLOQUER L'ÉTAPE 3 (NON-GO).**  
Lancer une recherche de correspondances dialectales (latin, italien du Nord, occitan, alémanique 1404–1438) à ce stade violerait directement les règles d'arrêt de `AGENTS.md` et `docs/PISTES.md` :
- Si le manuscrit relevait d'un encodage naturel quasi-bijectif, ce régime est **déjà réfuté** par `I1`, M2 réparé, M3 et M1 Currier B.
- S'il relevait d'un encodage ultra-homophonique ou à pertes (seule échappatoire théorique résiduelle de Classe A), notre test de stress démontre que la surface textuelle a **perdu l'information lexicale, thématique et clausale** nécessaire pour distinguer un dialecte 1404–1438 d'un générateur procédural sur 38 000 mots : toute « correspondance » trouvée serait mathématiquement indiscernable du surapprentissage / de la paréidolie.

**Seules pistes légitimes (strictement préalables à toute réouverture, hors Étape 3)** :
1. Construire une **Classe B calibrée v9** (reproduisant simultanément `H2 ≈ 1,76`, `MI_1char ≈ 0,25`, `MI_2char ≈ 0,42`, `top50 ≈ 37,6 %` et les séparateurs `,`) et tester si le petit résidu d'**Herbaire A (`+0,005` bit/paire** : `chol daiin`, `daiin cthor`, `daiin chckhy`) s'explique par des formules-cadres / gabarits d'en-tête en Currier A ou signale une contrainte non procédurale propre à la section botanique A.
2. En l'absence de percée sur ce résidu (ou de preuve externe codicologique/historique non textuelle), maintenir le dossier en **arrêt contrôlé orienté Classe B**.
