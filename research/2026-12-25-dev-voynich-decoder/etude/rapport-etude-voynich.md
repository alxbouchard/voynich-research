# Étude critique du dépôt `voynich-research` : solutions candidates, lacunes évidentes et prochaine expérience

- **Dépôt étudié** : `https://github.com/alxbouchard/voynich-research` (lecture seule stricte, révision `718162ac949b85c81b750e18c725ccce730adf2b`, `main`, arbre de travail propre, 0 fichier modifié, 0 PR ouverte).
- **Date** : 25 décembre 2026.
- **Méthodologie** : cinq analyses parallèles indépendantes (audit des hypothèses, statistique/cryptanalyse, morphologie/glyphes, illustrations/étiquettes/codicologie, angles morts jamais testés) suivies d'une sixième passe de synthèse critique adversariale avec contre-vérification indépendante sur les données sources (`ZL3b-n.txt`, `IT2a-n.txt`, `register.json.gz`, scripts et corpus du dépôt).

---

## 1. Verdict exécutif (sans inflation)

**Aucune solution candidate évidente — ni langue identifiée, ni déchiffrement caché, ni clé oubliée, ni générateur déjà présent dans le dépôt — ne survit face aux données.** Les verdicts négatifs de traduction du dépôt (`AGENTS.md`, `README.md`) tiennent entièrement.

En revanche, l'audit forensique et la contre-vérification quantitative révèlent **des bugs silencieux majeurs dans plusieurs benchmarks clés du dépôt** et dégagent un **faisceau de 10 invariants durs vérifiés** qui élimine symétriquement :
1. **tous les chiffrements classiques mot-à-mot et substitutions à espaces EVA fixes** (monoalphabétique, homophonique simple P49, polyalphabétique de mots, Naibbe P47, langues naturelles à espaces EVA) ;
2. **les grilles de Cardan 2D finies couplées (Rugg)** ;
3. **et tous les générateurs sans message actuellement implémentés dans le dépôt (`v4`–`v7`, Timm)**.

**Deux seules classes structurelles survivent simultanément aux 10 invariants** (ce sont des espaces d'hypothèses survivantes, non des solutions) :
- **Classe A — Encodage ou sténographie compositionnel par créneaux + couche calligraphique de copie** : un texte structuré encodé non lettre-par-lettre mais par décomposition en créneaux fixes (table de type Ave Maria / Trithemius, syllabaire factorisé ou sténographie très régulière, en deux variantes/sources A et B), puis recopié par les mains H1–H5 avec des règles calligraphiques sensibles aux obstacles physiques (`<->`, bord droit).
- **Classe B — Générateur combinatoire par créneaux de seconde génération à mémoire de bifeuillet et tables d'atelier A/B** : un procédé sans message structuré par créneaux (qui reproduit spontanément le mur markovien `k* = 2`, `h2 ≈ 1,76` et la sous-dispersion `Fano ≈ 0,5`), doté d'une mémoire de bifeuillet, de sandhi inter-mots, de compression de marge et de tables A/B externes imposées aux copistes.

La plus grande lacune immédiatement actionnable du dépôt est l'absence d'un **test orthogonal pré-enregistré départageant directement Classe A et Classe B** à partir de trois signaux déjà présents localement (gain bigramme Dirichlet pur hors sandhi et hors distance d'édition `≤ 2`, mots rares partagés strictement à travers le pli du bifeuillet `d ≥ 2`, et comportement syntagmatique des mots de clôture `Short_PARA`).

---

## 2. Modèles et réglages réellement utilisés par l'équipe

L'équipe a tourné intégralement sur **Gemini Neon (`gemini-4-neon`)**, avec réglage explicite `reasoning_effort: "xhigh"` passé à chaque agent fils :

| Rôle | Agent | Modèle effectif | Réglages |
|---|---|---|---|
| Orchestrateur racine | `bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73` | `gemini-4-neon` (confirmé par `run-info` : `originalModelName: "gemini-4-neon"`) | Niveau de raisonnement racine piloté par la plateforme (non exposé numériquement par `run-info`) |
| Angle 1/5 — Audit des hypothèses & historique | `bc-f8790e6c-e1ba-5335-b6af-34ce27ba1382` (*Voynich repo hypotheses audit*) | `gemini-4-neon` | `reasoning_effort: "xhigh"` (accepté sans refus) |
| Angle 2/5 — Statistique du texte & cryptanalyse | `bc-5178fb73-cf5e-581a-9e24-78d5712e778e` (*Voynich text statistics*) | `gemini-4-neon` | `reasoning_effort: "xhigh"` (accepté sans refus) |
| Angle 3/5 — Structure des mots & glyphes (EVA) | `bc-c6f93271-e082-567f-8eff-b8d1ea6f90ca` (*Voynich word morphology*) | `gemini-4-neon` | `reasoning_effort: "xhigh"` (accepté sans refus) |
| Angle 4/5 — Illustrations, étiquettes & codicologie | `bc-c380d906-71ef-5255-81d8-21053890e0e8` (*Voynich illustrations and labels*) | `gemini-4-neon` | `reasoning_effort: "xhigh"` (accepté sans refus) |
| Angle 5/5 — Angles morts & ce qui n'a jamais été tenté | `bc-4926dc2b-16ad-5dca-8823-9b4c49ce206a` (*Voynich untested research gaps*) | `gemini-4-neon` | `reasoning_effort: "xhigh"` (accepté sans refus) |
| Phase 6/6 — Synthèse critique adversariale & arbitrages | `bc-1c9f8a85-f21d-5797-8a6e-f4c64ee65cf8` (*Voynich critical synthesis*) | `gemini-4-neon` | `reasoning_effort: "xhigh"` (accepté sans refus) |

---

## 3. Les 10 invariants vérifiés et ce qu'ils éliminent

Après purge des faux positifs (`Excess_I` de Montemurro–Zanette et `RepRatio(k=1)` que le générateur sans message `Timm_clean` bat : `+0,538` vs `+0,317` bits et `3,22×` vs `2,12×` ; Round 7 Contraste E brut ; S83 Witten-Bell), **10 invariants quantitatifs robustes** résistent à la contre-vérification sur `ZL3b-n.txt`, `IT2a-n.txt` et le registre pixel d'Allen (`register.json.gz`) :

| # | Invariant vérifié | Chiffrements classiques / Naibbe / langue EVA | Grille de Cardan 2D couplée (Rugg) | Générateurs actuels (`v4–v7`, Timm) | **Classe A** (Encodage par créneaux + copie) | **Classe B** (Créneaux v2 + mémoire bifeuillet) |
|---|---|---|---|---|---|---|
| **I1** | **Mur markovien `Δ(2→3) ≤ 0,013` bit/car.** (Kneser-Ney ; WB `k*=2` invariant même en glyphes paléographiques `S4` : `h2=2,093`, `h3=2,120`) | **RÉFUTÉ** (`+0,35–0,38`, `k*=4–5` ; latin abrégé `+0,18, k*=3`) | **RÉFUTÉ** (test 3-créneaux couplés : `+0,139`, `k*=5`) | Partiel (`v4` `Δ≈0,005` mais `h2=2,10` trop haut vs `1,78` ; Timm `k*=3`) | **OK** si factorisé par créneaux | **OK** (4-créneaux indép. : `k*=2, h2=1,757, Fano=0,43`) |
| **I2** | **Sous-dispersion des longueurs** (`Fano = 0,61` EVA / `0,50` `S4`) + couplage intra-folio `r(mots/ligne, len) = -0,743` | **RÉFUTÉ** (`Fano = 1,17–1,60`, `r ≈ 0`) | `Fano` OK, `r` non | **RÉFUTÉ** (`v4/v7` : `Fano = 0,87–0,93`, `r ≈ 0`) | OK avec justification aval | OK avec justification ajoutée |
| **I3** | **Couplage inter-espaces** (`MI = +0,206` bit sur `.`, `0,005` aux sauts de ligne ; R7 Contraste I `+39,3 pp` hors `ol` sur 13/13 bifeuillets ; sandhi `qo-/o-` universel sur 5 mains) | **RÉFUTÉ** (espaces = frontières immuables) | **RÉFUTÉ** | Partiel (`v4` sous-calibré, abstient sur 54 % des graines) | **OK** (sandhi / frontières entre créneaux) | **OK** (règle de sandhi explicite) |
| **I4** | **Gain bigramme Dirichlet hors-échantillon** : `ZL_B = +0,0476` bit/mot (`IT_B = +0,0381`) | Tension vs italien (`+0,334`), compatible latin (`+0,072`) | Faible | **RÉFUTÉ** (`v4/v6 = +0,0015–0,0018`, **30× trop bas**) | **OK** (encodage à faible redondance / langue synthétique) | **TENSION FORTE** (exige mémoire séquentielle) |
| **I5** | **Réécriture d'obstacle physique** : `AFTER_DRAW < 300 px` déclenche `d/y/s- = 53 %` et effondre `qo-` (`0,6–3,0 %`), mais **`0/427 k/t-` et `0/427 p/f-`** ; élision `-e-` (`-edy→-dy`, `-ey→-y`) devant `<->` et en marge ; `-m/-g` amplifié en marge | **RÉFUTÉ** (un chiffrement strict ne mutile pas ses morphèmes devant une tige de plante) | Seulement si copie libre | **RÉFUTÉ** (`v4` ignore `<->`, `x1` et `-e-`) | **OK** uniquement avec couche calligraphique de copie aval | **OK** (geste local du copiste) |
| **I6** | **Clôture de paragraphe non-marge (`Short_PARA`)** : `+0,34` à `+0,65` car. > `MID_LINE` intra-main ; évitement quasi total des particules `≤ 2 car.` (`8,5 % → 0,8 %` en H3, `p = 6,3×10⁻⁸`) et de `qo-` (`-13,3 pp`) | Compatible | **RÉFUTÉ** | **RÉFUTÉ** (aucune règle `PARA_END`) | **OK** (fin de proposition refusant les clitiques) | Ad hoc |
| **I7** | **Débordement `pos +1` conditionnel à `w[0]` exact** (`MH Z = -13,72` en ZL B, `o-` `-21,8 pp`) | **RÉFUTÉ** | **RÉFUTÉ** | **RÉFUTÉ** (`v4` : `Z = -2,71`, signe inversé sur `o-` `+5,4 pp`) | Possible | Possible |
| **I8** | **Localité de bifeuillet strictement à travers le pli (`d ≥ 2`)** : `TF-IDF +0,0549` ZL / `+0,0539` IT (`p = 0,0002`), portée par des **mots rares (`2 ≤ df ≤ 4`)** en Herbaire A (`p = 0,0046`) et Cahier T (`p = 0,031` ZL, `0,0086` IT), mais purement stylistique en Cahier M (`p = 0,77`) | Compatible si source par bifeuillet | **RÉFUTÉ** | **RÉFUTÉ** (Timm linéaire `d=1 > d≥2` ; `v4` local à la page) | **OK** (source ou thème structuré par bifeuillet) | **OK** seulement avec buffer persistant par bifeuillet |
| **I9** | **Mur `ed/d` A/B indépendant du scribe** (`H3` : `f58` `4,5 %` vs Cahier T `58,1 %` ; `H4` : `f67–70` `3,3 %` vs `fRos` `30,9 %`) + **proximité inter-mains `fRos (H4) / f85–86 (H2)`** (`4/10` plus proches voisins TF-IDF sur 227 pages, `p = 7,7×10⁻⁵`) | Compatible (deux sources/modèles) | **RÉFUTÉ** | **RÉFUTÉ** (pourquoi un générateur de scribe bascule-t-il `13×` chez H3 et s'aligne-t-il entre H4 et H2 ?) | **FORTEMENT FAVORISÉ** (exemplaire/modèle externe suivi par les copistes) | **TENSION FORTE** (impose des tables d'atelier externes A/B) |
| **I10** | **Régime des étiquettes** : `qo-` absent dans toutes les mains (`0,2–1,7 %`) ; jarres `@Lc` : `0/35` `-r` (`p ≈ 0,0034`) et composés écrits sans espace (`daramdal`, `okoldody`, `darolaly`) | Compatible | **RÉFUTÉ** | **RÉFUTÉ** | **OK** (pas de contexte gauche pour `qo-`, composés sur jarres) | Partiel (`0/35 -r` inexpliqué) |

---

## 4. Quatre arbitrages décisifs (ce qui a réellement été clarifié)

1. **Round 7 Contraste E (`-m/-g` en fin de ligne) et allongement `para_last`** :
   - Sur `2 317/2 361` fins de ligne de Currier B alignées sur les boîtes pixels d'Allen (`98,1 %` ; `99,3 %` sur Main 3 Cahier T), en contrôlant la distance physique au bord droit (`Δx1 ≤ 150 px`), l'espace exogène disponible avant le dernier mot (`Δx0 ≤ 300 px`) et le préfixe relatif (`rel_prefix ≥ 0,80`), **100 % du différentiel brut `+16,3 pp` de Round 7 disparaît** (`24,3 %` `WRAP` vs `23,7–24,3 %` `PARA`, `p = 1,00`), y compris en Main 3 (`29,2 %` vs `23,5 %`, `p = 0,79`). La régression OLS sur `len(last_word)` donne un effet `is_PARA_END` nul (`-0,095` car., `p = 0,449`).
   - **Deux signaux réels émergent cependant une fois la marge retirée** : (i) `-m/-g` reste **10–15× plus fréquent** sur `Short_PARA` en page blanche que dans `MID_LINE` (c'est un allographe de fin de ligne remplaçant `-n`, fortement amplifié par la marge : `m/(m+n)` passe de `3,0 %` `MID` → `23,7 %` `Short_PARA` → `70–82 %` en marge) ; (ii) **~45 % de l'allongement `para_last`** (`+0,34` à `+0,65` car. > `MID_LINE` intra-main) est une véritable contrainte de clôture de paragraphe évitant les particules `≤ 2 car.` (`8,5 % → 0,8 %` en H3) et `qo-` (`-13,3 pp`).
   - L'élision de `-e-` (`-edy → -dy`, `-ey → -y`) est une compression physique d'obstacle (`BEFORE_DRAW` `28,6 % / 12,2 %`) et de bord droit (`Margin_WRAP` `42,0 % / 12,4 %`).
2. **Localité lexicale de bifeuillet (résolution d'un paradoxe de Simpson)** :
   - Le mélange naïf de paires de pages dans un pool global créait un paradoxe de Simpson (petits cahiers Herbaire A à bas cosinus vs grands cahiers M/T à haut cosinus) qui masquait l'effet. En fusionnant chaque feuillet (`fXr + fXv`, zéro contamination recto/verso) sur 11 strates homogènes `(Q, H, L, I)` avec centrage par strate et 5 000 permutations exactes, les feuillets conjugués **strictement à travers le pli (`d ≥ 2`)** surpassent nettement les non-conjugués (et même les adjacents `d = 1` dans les 3 panneaux) : `Δ TF-IDF = +0,0549` (ZL) / `+0,0539` (IT), `p = 0,0002`.
   - **Dichotomie codicologique inédite** : purement stylistique en Cahier M (Bio, `rare_tfidf p = 0,77–0,80`), mais portée par des **mots rares (`2 ≤ df ≤ 4`)** en Herbaire A (`p = 0,0046`) et Cahier T (`p = 0,031` ZL, `0,0086` IT). Le manuscrit a été copié/composé bifeuillet par bifeuillet (feuille dépliée).
3. **Séparation des effets d'obstacle `<->` et de marge gauche** :
   - Après un dessin même étroit (`< 300 px`), le texte redémarre massivement en `d/y/s-` (`52,8 %` A / `53,5 %` B) et supprime `qo-` (`0,6 %` / `3,0 %`), mais présente **`0/427` `k/t-` et `0/427` `p/f-`** (contre `12 %` et `6–13 %` en vrai début de ligne). Les potences initiales sont donc un phénomène de **marge gauche / haut de paragraphe**, distinct du redémarrage segmental `d/y/s-` après obstacle.
   - Sur les lignes supérieures de paragraphe, `pch/fch` médians remplacent `ke` (`53,7 % / 68,0 %` hors-échantillon contre `27,2 % / 44,0 %` pour `kch`), tandis que `p/f` initiaux sont largement omis (mais `t-` initial l'est presque autant : `58,7 %` vs `60,6 %` pour `p-`).
4. **Réconciliation du couplage bigramme inter-mots (S83 vs morphologie)** :
   - L'écart apparent entre S83 (`+0,216` bit) et le contrôle hors-échantillon (`+0,0357` bit) provenait d'un **estimateur Witten-Bell non calibré dans `fusion.py`** (donnant `obs < 0` et `nul < 0`, d'où un `+0,092` bit fantôme sur `v4_B`) **et** d'un chargement erroné de `REGLAGES6_A.json` pour simuler `v6_B`. Sous lissage Dirichlet propre en split de pages paires/impaires, `ZL_B = +0,0476` bit/mot (`IT_B = +0,0381`) : **25–30× au-dessus de `v4_B/v6_B` (`+0,0015–0,0018`)**, proche du latin synthétique (`Apuleius_23k = +0,072`), mais 7× sous l'italien analytique (`+0,334`).

---

## 5. Audit forensique des bugs et biais silencieux vérifiés dans le dépôt

| # | Fichier et lignes exactes | Bug / biais confirmé | Impact quantitatif mesuré |
|---|---|---|---|
| 1 | `research/2026-12-19-fabrication/fabriquer4.py:16-25, 103-107` | **Fuite circulaire d'évaluation** : `reserve`, `F3.CHAINE` et `marques` sont calibrés sur toute la section puis évalués contre `V = set(c)` de la même section. | Un split strict 50/50 fait chuter `mots_existants` de `v4_B` de `0,7933` à `0,7575` (`-3,6 pp`), doublant l'écart au Voynich B (`0,8273`) de `-3,4 pp` à **`-7,0 pp`**. |
| 2 | `research/2027-01-02-signes-interchangeables/fusion.py:25-54, 86` | **Double bug S83** : (a) `gain_predictif` Witten-Bell donne `obs < 0` et `nul < 0` ; (b) ligne 86 charge `REGLAGES6_A.json` (`accord = 0,28`) pour simuler `fabrique_v6_B` (`0,669`). | Génère un gain fantôme `+0,092` sur `v4_B` (vrai gain Dirichlet : `+0,0015`) et fausse `v6_B` sur le ratio `apres/avant`. |
| 3 | **7 scripts Timm** (`executer.py:43`, `mesures.py:98`, `repetition.py:48`, `roues.py:56`, `listes.py:95`, `batterie.py:107`, `fusion.py:84`) | **Ingestion des 35 lignes d'en-tête `#Properties`** de `timm_generated_text.txt` (70 tokens dont 15 `[a-z]+`). | Gonfle `h2` (`+0,062` bit), `debut_de_ligne` (`0,062 → 0,070`) et **S83 Timm de `+26 %`** (`0,1074 → 0,1355`). |
| 4 | `research/2026-12-20-round-7/two_constraints.py:56-57, 81, 93-94, 104, 241, 341` | (a) `v4` sans fin de paragraphe ni marge ; (b) regex détruit `<@H=2>` / `<@H=3>` sur `f115r` (changement à `f115r.13`, `ZL:8297`, `IT:5315`, affectant aussi ~60 scripts) ; (c) exclut `fRos` et `=P0` ; (d) Contraste I abstient par manque de 1–13 observations (`99/87 < 100`). | Masque le biais de marge de Contraste E, perd 45 lignes de `f115r` dans `H?`, et enterre Contraste I (`+39,3 pp`, 13/13 bifeuillets). |
| 5 | `commun.py:47, 54-59`, `batterie.py:71, 79`, `inventory.py:45` | (a) `batterie.py:71` colle les mots séparés par `None`/`<->` ; (b) `batterie.py:79` calcule `h2` sans `$` final (`s = "^" + w`) ; (c) `inventory.py:45` colle 6 paires sur `f34r` via `<~>` (sans impact sur les 43 paires R8B). | `h2` de ZL B gonflé de `+0,180` bit (`1,996 → 2,176`) ; pontage `<->` biaise `sens_ordre` en Currier A (`+18–19 %`). |
| 6 | `voynich_20261028/analyse.py:48-49` | Suppression aveugle des accolades `{` et `}` (`446` ligatures dans `ZL3b-n`) et remplacement des `178` `@NNN;` par `?`. | Crée **`98,1 %` (`208/212`) des `h` isolés en `S4`** et **`100 %` (`76/76`) des `i[ktpf]h`** anormaux. |
| 7 | `voynich_phase51/STATIC_PERFORMANCE_AUDIT.md:49-82` & `voynich_phase51_longbudget/fin_deux_essais/STATUS.json:77, 145` | Deux `Conv1d(700, 700, 3)` (`4,39 G-MAC/pas`) exécutées puis multipliées par `context_weight = 0.0`, suivies d'un crash JSON `int64` sur les essais 51001/51002. | Budget GPU/temps consommé à vide, `voynich_application: false`, 0 test sur le Voynich. |
| 8 | `voynich_20261028/data/IT2a-n.txt` vs `ZL3b-n.txt` & lacunes d'archives (`sources/missing.csv`, P23–P36) | `IT2a-n.txt` omet `fRos` (526 tokens) et `f116v` ; 0 script `.py` archivé dans P23–P36 ; 214 fichiers externes absents localement (dont `atlas_regions.json` et 9/10 folios MSI Lazarus). | Crée un angle mort sur `fRos` (pourtant crucial pour **I9**) et limite la reproductibilité directe de P23–P36. |

---

## 6. Classement complet des pistes par potentiel

### Catégorie A — Solution candidate
- **Aucune.** Aucune hypothèse de langue, de clé, de déchiffrement ou de générateur existant ne satisfait les 10 invariants.

### Catégorie B — Lacunes évidentes à combler (classées par potentiel discriminant)

1. **[Priorité 1 — Levier maximal] Départager Classe A vs Classe B sur le couplage lexical pur et les mots rares conjugués (`Expérience n°1`)**
   - *Preuves* : `ZL_B` Dirichlet `+0,0476` (`30×` `v4_B`), localité à travers le pli `d ≥ 2` sur mots rares en Herbaire A (`p = 0,0046`) et Cahier T (`p = 0,0086–0,031`), clôture `Short_PARA` anti-clitiques (`p = 6,3×10⁻⁸`).
   - *Déjà tenté / pourquoi manqué* : S83 était biaisé par Witten-Bell ; R02 était victime du paradoxe de Simpson ; personne n'a isolé le gain bigramme hors sandhi (`w_i[-1], w_{i+1}[0]`) et hors distance d'édition `≤ 2`.
   - *Vérification / réfutation* : protocole exact §7.
2. **[Priorité 2] Assainir les benchmarks et bâtir le contrôle négatif fort `v8_slots_bifolio`**
   - *Preuves* : les 4 bugs majeurs de benchmark (`fabriquer4.py`, `fusion.py`, Timm `#Properties`, `two_constraints.py` `f115r`) invalident les scores comparatifs actuels.
   - *Pourquoi manqué* : absence de tests unitaires sur les parseurs et sur la séparation train/test.
   - *Vérification* : toute future métrique doit séparer Classe A et `v8_slots_bifolio` hors-échantillon (≥95 % / ≤5 %) avant scoring du Voynich.
3. **[Priorité 3] Disséquer la rupture A/B intra-scribe (`f58` H3, `fRos` H4) et cribler les encodages historiques 1404–1438 par créneaux**
   - *Preuves* : basculement `ed/d` `13×` chez H3 et `9×` chez H4 ; `fRos` H4 s'aligne sur `f85–86` H2 (`p = 7,7×10⁻⁵`) ; monoculture du dépôt (0 essai sur vénitien/lombard, MHG, occitan, vieux tchèque, latin diplomatiquement abrégé, tables Ave Maria, notes tironiennes, vrai solveur syllabique Lasry 2024).
   - *Pourquoi manqué* : les phases P1–P51 ont ciblé des substitutions mot-à-mot ou neuronales sur latin classique / italien XIXe à espaces EVA fixes (qui violent toutes **I1**), et 12+ études ont été stoppées à des portes de calibration avant le Voynich.
   - *Réfutation* : filtre rapide éliminatoire (`Δ(2→3) ≤ 0,03` en `S4`, `Fano ≤ 0,70`, gain Dirichlet dans `[+0,02, +0,10]`).
4. **[Priorité 4] Exploiter les actifs locaux déjà présents sans téléchargement (`{...}`, `fRos`, `@Lc`, `f115r`, registre Allen)**
   - *Preuves* : 446 ligatures `{...}`, 460 interventions manuelles d'Allen, 343 notes `<!...>`, 35 étiquettes `@Lc` avec composés sans espace, `fRos` absent d'`IT2a-n.txt`.
   - *Pourquoi manqué* : `analyse.py:48` détruit `{...}`, et la plupart des scripts excluent `fRos` ou tournent sur `IT2a-n`.
   - *Vérification* : mesurer les micro-espaces dans les boîtes Allen de `@Lc` et tester l'effet exact des `{...}` sur l'inventaire `S4`.
5. **[Priorité 5] Re-tester Round 7 Contraste I (`-n` vs `-l` devant `(qo|o)?[ktl]`, `+39,3 pp`) avec puissance adéquate**
   - *Preuves* : positif sur 13/13 bifeuillets (`+37,36 pp` hors `ol`), écarté uniquement par abstention procédurale (`99/87 < 100`).
   - *Vérification* : test pré-enregistré par bifeuillets avec `f115r` corrigé (`L1–12 H2 / L13–45 H3`) pour isoler le couplage inter-mots hors `qo-/o-`.

### Catégorie C — Pistes faibles / fausses pistes (closes)

1. **Chiffrements classiques mot-à-mot (monoalphabétique, homophonique P49 CTTS, polyalphabétique, Naibbe P47)** : réfutés par P47 NFA (`384/404` ZL, `805/807` IT), P49 (effondrement à 11–15 lettres) et les invariants **I1, I2, I3, I5**.
2. **Grille de Cardan 2D finie couplée (Rugg)** : réfutée par le test direct (`Δ(2→3) = +0,139`, `k*=5`, 10× au-dessus du Voynich) et par **I3, I6, I8, I9**.
3. **Round 7 Contraste E brut (`-m/-g` comme marqueur de fin de paragraphe)** : absorbé à 100 % par la marge droite physique (`p = 1,00` global, `p = 0,79` Main 3). Clos comme marqueur de paragraphe (remplacé par `Short_PARA` anti-clitiques **I6**).
4. **`Excess_I` (Montemurro–Zanette) et `RepRatio(k=1)` comme preuves de sémantique** : battus par le générateur sans message `Timm_clean` (`+0,538` vs `+0,317`, `3,22×` vs `2,12×`). Remplacés par la localité de mots rares à travers le pli `d ≥ 2` (**I8**).
5. **Re-tokenisation simple d'espaces (`R0–R7`)** : aucun schéma de fusion/coupure ne rétablit un profil de langue naturelle.
6. **Pierre de Rosette par substitution alphabétique globale entre mains H1–H5 ou A/B** : échoue hors-échantillon (seules des règles morphologiques locales comme `{-ol,-or} → -edy` généralisent).
7. **Écho vertical immédiat (`d_line = 1`)** : `d_line = 1 ≤ d_line = 2..3` ; artefact du mélange de page entière de `batterie.py:88`.
8. **Phase 51 `xib` `Conv1d` en l'état** : `4,39 G-MAC/pas` multipliés par `0.0` + crash `int64` JSON ; clos sans réécriture amont.
9. **Pigments (`COULEURS.json`), géométrie des 324 étoiles (Cahier T), étiquettes↔prose locale, règle P46 et ordre Layfield–Davis Tab. 14** : tests nuls sur pigments/étoiles/étiquettes ; Tab. 14 tombe au rang `#105/120` (ZL) / `#117/120` (IT) en excès directionnel de bordure.

---

## 7. La prochaine expérience concrète à lancer

### Expérience n°1 (Priorité absolue — 100 % faisable immédiatement sur les données locales du dépôt)

**Objectif** : Départager proprement **Classe A** (encodage compositionnel par créneaux d'un texte structuré) et **Classe B** (procédé combinatoire par créneaux à mémoire de bifeuillet) sans modifier le dépôt (ou dans une branche dédiée si vous souhaitez l'y archiver).

**Données locales déjà disponibles** : `voynich_20261028/data/ZL3b-n.txt`, `IT2a-n.txt`, `research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz`, `voynich_phase28/data/source_texts/{latin,italian}.txt`, `nathist_book16.txt`.

**Protocole pré-enregistré** :
1. **Calibration sur contrôles avant de toucher au Voynich (400 simulations)** :
   - **Contrôle négatif fort (Classe B — `v8_slots_bifolio`, 200 runs)** : générateur 4-créneaux calibré sur `ZL_B` (`k*=2`, `Fano≈0,60`) + mémoire persistante de **bifeuillet** (1–2 retouches d'édition) + règle de sandhi `w_i[-1] → w_{i+1}[0]` + compression de marge `Δx0` (élision `-e-` et `-m/-g`).
   - **Contrôle positif fort (Classe A, 200 runs)** : `Apuleius` (latin, `22,7k` mots) et un corpus botanique/recettes découpés en bifeuillets de mêmes longueurs, encodés par un code factorisé à 3–4 créneaux (type table Ave Maria / syllabaire factorisé) + exactement la même couche aval de sandhi et de compression de marge.
   - **Porte d'abstention** : si les 3 mesures ci-dessous ne séparent pas Classe A (détection `≥ 95 %`) de Classe B (faux positifs `≤ 5 %`), s'abstenir et ne pas scorer le Voynich.
2. **Trois mesures orthogonales en split strict par bifeuillets pairs/impairs (répliquées sur `ZL3b-n` et `IT2a-n`)** :
   - **M1 — Gain bigramme lexical pur (`G_lex`)** : gain Dirichlet hors-échantillon `(w_i, w_{i+1})` en excluant toute paire à distance de Levenshtein `≤ 2` (zéro auto-copie) ET en remplaçant la référence unigramme `P(w_{i+1})` par `P(w_{i+1} | w_i[-1], w_{i+1}[0])` (zéro sandhi / zéro Contraste I).
   - **M2 — Excès de lemmes rares conjugués (`R_conj`)** : en Herbaire A (`Q A–G, H1`) et Cahier T (`Q T, H3`), Δ centré par strate et 5 000 permutations sur les mots rares (`2 ≤ df ≤ 4`, `d ≥ 2`) **après regroupement des variantes à distance d'édition `≤ 1` en lemmes graphiques** et contrôle par régression sur `morph_L1`, plus le même test inter-mains entre **`fRos (H4)` et `f85–86 (H2)`**.
   - **M3 — Rupture syntagmatique des mots `Short_PARA` en milieu de ligne (`S_clause`)** : vérifier si les types enrichis en `Short_PARA` (`Δx1 > 150`, hors `-m/-g` et `len ≤ 2`) prédisent en `MID_LINE` une rupture d'entropie conditionnelle sur `w_{i+1}` au-delà du sandhi de frontière.
3. **Critères d'interprétation sans ambiguïté** :
   - **Favorise Classe B (réfute tout encodage conservant la syntaxe d'une langue)** : `G_lex ≤ +0,005` bit/mot (`≤ p95` de `v8_slots_bifolio`), `R_conj` non significatif (`p > 0,05`) après lemmatisation `≤ 1` + contrôle `morph_L1`, et `S_clause` nul (`p > 0,05`) sur ZL et IT.
   - **Réfute Classe B (établit une structure syntagmatique/lexicale externe de Classe A)** : **`G_lex ≥ +0,015` bit/mot** (`> max` des 200 `v8_slots_bifolio`, `p < 0,005`) **ET** **`R_conj` significatif (`p < 0,01` sur ZL et IT)** après lemmatisation et contrôle `morph_L1` (avec excès partagé entre `fRos` H4 et `f85–86` H2).
   - **Issue intermédiaire** : `G_lex` nul mais `R_conj` persistant → pointerait vers un catalogue/nomenclateur thématique par bifeuillet sans syntaxe inter-mots (ou un générateur à graines thématiques par bifeuillet).

### Suites conditionnelles (Expériences n°2 et n°3)
- **Expérience n°2** : Dissection de la rupture A/B intra-scribe (`f58r/v` vs Cahier T chez H3 ; `f67–70` vs `fRos` chez H4) + criblage des systèmes historiques 1404–1438 par créneaux (latin abrégé, vénitien/lombard, MHG, occitan × Ave Maria, syllabaires factorisés, sténographie) sur le filtre éliminatoire `Δ(2→3) ≤ 0,03` + `Fano ≤ 0,70` + `G_lex`.
- **Expérience n°3** : Audit visuel/statistique local des 446 ligatures `{...}` et des micro-espaces dans les boîtes Allen des 35 étiquettes `@Lc`, couplé à une batterie de référence assainie (corrections de `fabriquer4.py`, `fusion.py`, Timm `#Properties`, `two_constraints.py` `f115r` L13 et ajout de `fRos`).
