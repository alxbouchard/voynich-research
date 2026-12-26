---
cursor:
  subagentId: "bc-c380d906-71ef-5255-81d8-21053890e0e8"
---

# Angle 4/5 — Illustrations, étiquettes, mise en page, marginalia et codicologie

**Portée et traçabilité.** Étude strictement en lecture seule sur `/agent/repos/voynich-research` (accessible aussi via `/workspace`), révision exacte `718162ac949b85c81b750e18c725ccce730adf2b`, copie de travail propre (`git status --short` vide, `python3 -B tools/check_handoff.py` -> `PASS`). Tous les calculs originaux ont été exécutés depuis `/tmp/` (`/tmp/q_layout_and_wrap.py`, `/tmp/q_layout_deepdive.py`, `/tmp/q_labels_colors_codicology.py`, `/tmp/q_verify_findings.py`, `/tmp/q_final_pvals.py`) sur les fichiers locaux du dépôt. **Aucun mot, aucune étiquette, aucune note marginale et aucun passage n'est traduit ni déchiffré ici.** Les formes en notation EVA (`otoldy`, `daiin`, `p/f`, `-m/-g`, etc.) désignent uniquement des suites de signes transcrits.

---

## Synthèse exécutive et verdict honnête

**Rien de révolutionnaire ne pointe vers un déchiffrement prêt à l'emploi** dans les données visuelles, les étiquettes ou les marginalia du dépôt. **Aucune « Solution candidate » de lecture linguistique ou de clé n'est soutenue** par les vérifications indépendantes menées sur disque : tous les ancrages texte–image testables (correspondance étiquettes <-> prose locale, plantes répétées, zodiaque, couleurs bleu/rouge et désormais vert/surface peinte, étoiles rouges vs claires du cahier 20, marginalia `f1r`/`f17r`/`f49v`/`f57v`/`f66r`/`f116v`) échouent aux contrôles de permutation ou restent indécidables.

En revanche, le croisement systématique des deux transcriptions IVTFF locales (`ZL3b-n.txt` et `IT2a-n.txt`) avec le registre géométrique de Ryan Allen **déjà présent sur disque** (`29 236` boîtes de mots en pixels Yale sur `204` images, `/agent/repos/voynich-research/research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz`) met en évidence **six lacunes évidentes, chiffrées et immédiatement exploitables** sur la fabrication physique du manuscrit et les angles morts méthodologiques du dépôt :

| # | Constat | Classement | Preuve reproductible clé |
|---|---|---|---|
| **C1** | **Dissymétrie d'habillage autour des dessins (`<->`)** : après un obstacle, le scribe redémarre comme un début de ligne (`d/y/s-` +22 pts, `q-` et `k/t-` effondrés) chez les 4 mains ; avant l'obstacle, le mot raccourcit mais `-m/-g` reste quasi nul (`2–3%`) | **Lacune évidente à combler** | `AFTER_DRAW` vs `INTERIOR` : `d/y/s-` `+22,3 pts` (B, `p=0,0005`, `11+/2-` bf) et `+22,3 pts` (A, `p=0,0005`, `24+/2-` bf) ; `BEFORE_DRAW` vs `CONT_END` : `-m/-g` `−17,5 pts` ZL / `−19,8 pts` IT (`p=0,0005`, `0+/12-` bf) |
| **C2** | **Décomposition géométrique de Round 7 (`-m/-g`) par la distance réelle à la marge droite `x1`** : en Currier B (et 100 % chez Main 2), l'écart `CONT_END` vs `PARA_END` est absorbé par l'arrivée physique à la marge droite ; en Currier A, l'effet Round 7 disparaît | **Lacune évidente à combler** | À `<=150 px` de la marge droite (B) : `CONT_END` `24,1%` (`291/1207`) vs `PARA_END` `19,0%` (`8/42`, Fisher `p=0,581`) ; `PARA_END` marge `19,0%` vs court `7,6%` (`p=0,0371`) ; Main 2 : `17,1%` vs `23,5%` (`p=0,513`) ; Currier A : `+0,96 pt`, `p=0,729` |
| **C3** | **Spécificité Main 3 de l'effet « blanc au-dessus » (S146)** : confirmé dans les 3 cahiers de Main 3 (`T`, `Q`, `H`, plus bas de `f115r`), **totalement absent chez Main 2 (cahier M bains)** et **nul sur les lignes continues `+P0`** y compris sous un vide `<->` | **Lacune évidente à combler** | Hors cahier T : `S146_pf = −0,71` (`p=0,610`), `S146_h = −1,7` (`p=0,523`) ; cahier M (Main 2) : `17,5%` vs `18,5%`, `S146_pf = −2,92` (`p=0,978`, `1/4` bf) ; `+P0` sous vide `<->` : `0/36` (`0,0%` `p/f`) |
| **C4** | **Angle mort `fRos` (dépliant des Rosettes)** : absent d'`IT2a-n.txt`, quasiment inexploré, mais **5 des 6 pages lexicalement les plus proches dans tout le MS** sont le revers du même parchemin (`f85–f86`) malgré deux mains de Davis distinctes (`H4` vs `H2`) | **Lacune évidente à combler** | Cosinus `fRos` <-> Quire N (`f85–f86`) = `0,4574` vs `0,2365` autres pages H4 et `0,3084` autres H2 (`p=0,00010` sur tout le MS et sur B seul) ; 8 mots rares partagés |
| **C5** | **Double anomalie des jarres pharmaceutiques (`@Lc`) résistant au contrôle de longueur et d'initiale** : `0/35` `-r` **et** `91,4%` d'hapax en prose (`+22,4 pts` au-dessus de `@Lf` à longueur égale) | **Lacune évidente à combler** | ZL strict (`N=35`) : `-r = 0` (`P_len = 0,0041`, `P_init = 0,0020`), hapax `32/35` (`91,4%`) vs attendu `24,15` (`P = 0,00031`) ; IT strict (`N=33`) : `-r = 0`, hapax `28/33` (`84,8%`, `P = 0,00394`) |
| **C6** | **Localité lexicale universelle par bifeuillet et réévaluation non circulaire de Layfield & Davis (cahier M)** : le bifeuillet domine la similarité lexicale chez H1, H2, H3 ; les Tab. 14/15 de Davis brillent en TF-IDF pleine page (leur objectif d'origine) mais échouent en excès directionnel de bordure | **Lacune évidente à combler** | Même bifeuillet vs même cahier : Herbier A `p=0,0005`, Cahier T `p=0,0005`, Cahier M `p=0,0165`. Cahier M Tab. 14 : rang `2/120` pleine page ZL mais **`105/120` ZL / `117/120` IT** en excès directionnel de bordure ; reliure actuelle **`2/120` ZL / `20/120` IT** |
| **C7** | **Correspondance étiquettes <-> prose locale, plantes répétées (`P45/P46` & règle face opposée), zodiaque/étoiles (y c. 323 étoiles cahier 20), couleurs (`vert`/surface peinte testés ici) et marginalia** | **Piste faible / fausse piste** | Étiquettes <-> prose : `p=0,24–0,67` (P, B, A) ; P46 face opposée : `p=0,092` intra-cahier et `0/10` hors échantillon ; vert/surface peinte : `p=0,47–0,60` ; étoiles rouges vs claires cahier 20 : `p=0,34–1,00` ; marginalia : aucune clé validée |

---

## 1. Cartographie réelle des données visuelles, étiquettes et structure physique

### 1.1 Actifs visuels et multispectraux : ce qui est dans Git vs hors dépôt

Une confusion fréquente consiste à croire que le dépôt renferme les photographies haute résolution ou les bandes multispectrales complètes. En réalité, l'inventaire vérifié sur disque est strictement partitionné :

1. **Images et planches sur disque (`597` fichiers)** : `433` `.jpg`, `130` `.png` (`125` dans `/agent/repos/voynich-research/research/`, `5` dans `voynich_phase18–22`), `21` `.pdf`, `13` `.svg`. Il s'agit quasi exclusivement de **recadrages de preuve, graphiques et témoins comparatifs** (Passau 1485, Macer 1478, Bodl. 130, Celse, etc.), non des scans complets pleine résolution.
2. **Actifs binaires omis des phases 1–17** : `/agent/repos/voynich-research/artifacts/omitted_binary_assets.json` recense `148` fichiers écartés de Git (`69` `.png`, `42` `.jpg`, `15` `.log`, `9` `.gif`, `7` `.pdf`, `5` `.bin`, `1` `.npz`), dont `133` restituables via Google Drive (`tools/recover.py --omitted`).
3. **Catalogues externes indexés dans `/agent/repos/voynich-research/sources/`** :
   - `/agent/repos/voynich-research/sources/yale.csv` (et `/agent/repos/voynich-research/voynich_resources/yale/image_index.json`, `yale_manifest.json`) : **`213` vues Yale** (reliure, tranches et dépliants inclus) avec `oid`, dimensions natives, SHA-256 et URL IIIF.
   - `/agent/repos/voynich-research/sources/lazarus.csv` (et `/agent/repos/voynich-research/voynich_resources/msi/public_catalogue.json`) : **`479` objets MSI** (`478` contenus distincts : `428` TIFF bruts, `13` TIFF traités, `6` TIFF Lab, `25` JPEG traités, `6` JPEG RVB, `1` README) couvrant **seulement `10` folios** : `f1r`, `f8r`, `f17r`, `f26r`, `f47r`, `f70v1`, `f71r`, `f93r`, `f102v1`, `f116v`.
   - `/agent/repos/voynich-research/sources/regions.csv` : **`50` recadrages documentés** (P8, P14, P16, P31) avec coordonnées `x0,y0,x1,y1` et empreintes ; les 3 premiers recadrages P31 (`f70v1_16`, `f71r_13`, `f71r_17`) sont officiellement signalés mal localisés et doublés par `*_inner`.
   - **Lacune d'archive critique** : `/agent/repos/voynich-research/sources/missing.csv` et `/agent/repos/voynich-research/sources/recovery.csv` recensent `214` chemins sans copie vérifiée, dont **`voynich_phase26/data/atlas_regions.json`** (`342` grandes régions visuelles sur `213` vues ; les `684` fichiers de l'atlas visuel P26 sont absents de Git, et les cartes du kit de revue aveugle P25 manquent aussi).
4. **Jeux de données visuels et géométriques structurés effectivement présents sur disque (et largement réutilisables hors ligne)** :
   - `/agent/repos/voynich-research/research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz` (`548 Ko`) et `traced.json.gz` (`1,95 Mo`) : **carte de Ryan Allen (snapshot 22 nov. 2026, CC BY 4.0)** donnant **`29 236` boîtes de mots en pixels Yale natifs (`[x0, y0, x1, y1]`)** couvrant **`204` images Yale et `4 318` loci ZL**, plus `460` mots à boîtes de glyphes révisés et `333` mots tracés au pixel. *Actif sous-exploité* : il n'a servi qu'à S91/93, S138, S144 et S146 (sur 21 pages du cahier T), jamais sur la mise en page globale ni sur Round 7.
   - `/agent/repos/voynich-research/research/2026-12-09-mots-et-couleurs/COULEURS.json` : proportions exactes de pixels **`bleu`, `vert`, `rouge` sur `201` vues Yale** (alors que S69 n'a testé que `bleu` et `rouge` sur `119` pages d'herbier).
   - `/agent/repos/voynich-research/research/2026-12-15-feuilles-et-ombelles/resultats/yale_lectures.csv` : cotations botaniques (`leaf`: `98` S / `2` D / `20` incertains ; `tip`: `11` U / `65` N / `44` incertains) + nombre de boîtes de mots (`boxes`) sur `120` pages d'herbier.
   - `/agent/repos/voynich-research/research/2026-12-14-rouge-et-lune/resultats/03-centres/centres.csv` : coordonnées `(x, y)`, RVB médians et couleurs visuelles/automatiques des **`324` étoiles** (`323` principales + `1` compagne à `f106r`) du cahier 20 (`f103r–f116r`).
   - `/agent/repos/voynich-research/research/2026-12-11-zodiaque-anneaux/ANNOTATIONS.json` : `84` figures zodiacales cotées vêtues/nues sur `5` diagrammes (`83/84` accords entre lecteurs IA).
   - `/agent/repos/voynich-research/voynich_phase3/results/image_annotations.json`, `/agent/repos/voynich-research/voynich_phase25/FEATURES.json` (`PLANT12`, `FIGURE12`, `VESSEL12`), `/agent/repos/voynich-research/voynich_phase14/results/labels.json`, `/agent/repos/voynich-research/research/2026-12-15-les-deux-moities/resultats/contacts.csv` (`100` paires de marges du cahier 13) et `/agent/repos/voynich-research/research/2026-12-15-reclames/resultats/gatherings.csv` (`20` cahiers, `17` signatures).

### 1.2 Transcriptions IVTFF locales, étiquettes et biais d'omission

Sur les `8` transcriptions indexées dans `/agent/repos/voynich-research/sources/ivtff.csv`, **seules deux sont présentes en local** :

| Fichier | Pages | Loci totaux | Loci étiquettes (`L*`) | Interruptions `<->` (loci) | Queues `=Pt` | Pages absentes vs l'autre |
|---|---:|---:|---:|---:|---:|---|
| `/agent/repos/voynich-research/voynich_20261028/data/ZL3b-n.txt` | `227` | `5 385` | `1 029` | `758` (`627` loci) | `10` (`21` mots) | aucune |
| `/agent/repos/voynich-research/voynich_20261028/data/IT2a-n.txt` | `225` | `5 215` | `883` (incl. `1` `!Lf` à `f89v2.26`) | `875` (`662` loci) | `10` (`22` mots) | **`fRos` (`160` loci), `f116v`** |

**Point critique d'inventaire.** L'absence exacte de `['f116v', 'fRos']` dans `IT2a-n.txt` a pour conséquence mécanique que **toutes les études exigeant l'accord ZL + IT éliminent silencieusement le grand dépliant des Rosettes (`fRos`, `160` loci, `492` tokens propres) et la note finale `f116v`**. De plus, seuls `60` des `~1 030` loci d'étiquettes ont fait l'objet d'un contrôle individuel de rattachement image–mot en P25–P26 (`970` restent sans inspection visuelle individuelle).

### 1.3 Structure codicologique vérifiée (cahiers, bifeuillets, lacunes et mains)

Reconstruite directement depuis les en-têtes IVTFF (`$Q`, `$B`, `$H`, `$L`, `$I`, `$X`) de `ZL3b-n.txt` et croisée avec `research/2026-12-15-reclames/resultats/gatherings.csv` :

- **Cahiers conservés (`18` sur `20` numérotés)** : `A` (q1, f1–8, 4 bf, H1/A), `B` (q2, f9–16 sans f12, 4 bf, H1/A), `C` (q3, f17–24, 4 bf, H1/A), `D` (q4, f25–32, 4 bf, H1/A=12p & H2/B=4p), `E` (q5, f33–40, 4 bf, H1/A=8p & H2/B=8p), `F` (q6, f41–48, 4 bf, H1/A=8p, H2/B=4p, H5/B=4p), `G` (q7, f49–56, 4 bf, H1/A=12p & H2/B=4p), `H` (q8, f57–66 sans f59–64, 2 bf résiduels, H5/H1/H3), `I` (q9, f67–68 dépliants, H4, A/C), `J` (q10, f69–70, H4, C/Z), `K` (q11, f71–72, H4, Z), `L` (q12, f73 ; f74 manquant, H4, Z), `M` (q13, f75–84, 5 bf, H2/B, B/T), `N` (q14, dépliant `f85–f86` + `fRos`, H2/B & H4/B sur `fRos`), `O` (q15, f87–90, H1/A, H/P), **`P` (q16, f91–92) perdu**, `Q` (q17, f93–96, H1/A=4p & H3/B=6p, H), **`R` (q18, f97–98) perdu**, `S` (q19, f99–102, H1/A, P), `T` (q20, f103–116 sans f109–110, 6 bf conservés, H3/B + `f115r` `$H=@>` + `f116v`).
- **14 folios numérotés manquants (`1–116`)** : `f12`, `f59–f64` (`6`), `f74`, `f91–f92` (`2`), `f97–f98` (`2`), `f109–f110` (`2`).
- **Signatures de cahiers et réclames (`S148`, `S149`)** : `17` marques ordinales de cahiers repérées (cahiers 1–11, 13–15, 17, 19–20 ; absentes des cahiers perdus 12 fin, 16, 18 ; placées au premier recto pour q9 `f67r1` et q20 `f103r`). **Zéro réclame établie** : `lchedy.loty` visible sous `f101v`/`f102r` est en fait `f103r.53` vu à travers une découpe.
- **Alignement strict mains <-> bifeuillets** (vérifié dans `q_labels_colors_codicology.py`, section `Q6A`) : dans les cahiers mixtes `D`, `E`, `F`, `G` et `Q`, **chaque changement de main de Davis (`$H`) et de variété de Currier (`$L`) coïncide à 100 % avec une frontière de bifeuillet**. Seuls **trois supports physiques** mêlent deux mains de Davis différentes :
  1. **`H1` (`f57`–`f66`)** : Main 5 (`f57r`, `f66r`, `f66v`) et Main 1 (`f57v`, diagramme circulaire).
  2. **`N1` (`f85`–`f86` / `fRos`)** : Main 2 (`f85r1–f86v6`) et Main 4 (`fRos`, revers du même dépliant).
  3. **`T2` (`f104`–`f115`)** : Main 3 partout sauf les 12 premières lignes attribuées à Main 2 par Davis sur `f115r` (`$H=@>` ; zone tampon `13–18` non tranchée en `S144`).

---

## 2. Évaluation quantitative des ancrages texte–image et des cribs

### 2.1 Correspondance globale étiquettes <-> prose locale (`Q1`) — **Piste faible / fausse piste**, sauf l'outlier `@Lc` (**Lacune évidente à combler**)

Nos vérifications sur l'ensemble des sous-types d'étiquettes (`ZL3b-n` et `IT2a-n`, premier mot propre de longueur `>=2`) confirment et étendent `P14`, `P15`, `P23`, `P25–26`, `S70`, `S153` et `S156` :

| Sous-type IVTFF | N (ZL / IT) | Long. moy. (ZL) | Reprise même page (ZL / IT) | Reprise même feuillet (ZL) | Reprise même bifeuillet (ZL) | Reprise prose MS entier (ZL / IT) | Hapax hors prose MS (ZL / IT) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `@Lc` (jarres pharma) | `35` / `34` | **`7,00`** | **`0,0%` / `0,0%`** | `0,0%` | `0,0%` | **`8,6%` / `14,7%`** | **`91,4%` / `85,3%`** |
| `@Lf` (fragments plantes) | `177` / `190` | `5,77` | `9,0%` / `6,8%` | `14,7%` | `18,6%` | `54,8%` / `52,6%` | `45,2%` / `47,4%` |
| `@Ln` (figures bains) | `60` / `63` | `5,05` | `21,7%` / `27,0%` | `30,0%` | `40,0%` | `81,7%` / `74,6%` | `18,3%` / `25,4%` |
| `@Lt` (tubes/bassins) | `44` / `47` | `5,82` | `22,7%` / `19,1%` | `25,0%` | `31,8%` | `61,4%` / `55,3%` | `38,6%` / `44,7%` |
| `@Ls` (étoiles) | `70` / `74` | `6,19` | `1,4%` / `1,4%` | `2,9%` | `4,3%` | `51,4%` / `47,3%` | `48,6%` / `52,7%` |
| `@Lz`/`&Lz` (zodiaque) | `275` / `296` | `5,91` | `0,0%` / `0,0%` | `0,7%` | `0,7%` | `56,0%` / `56,4%` | `44,0%` / `43,6%` |
| `@L0` (autres, incl. `fRos` en ZL) | `184` / `79` | `5,52` | `1,1%` / `3,8%` | `2,7%` | `20,7%` | `54,9%` / `46,8%` | `45,1%` / `53,2%` |

- **Tests de permutation intra-section (même page vs autre page de la même section, étiquettes `len >= 3`, `2 000` permutations)** :
  - **Pharmaceutique (`P`, `15` pages)** : ZL `15/211` (`7,1%`) vs attendu `13,99` (`p = 0,442`) ; IT `13/224` (`5,8%`) vs `12,81` (`p = 0,544`).
  - **Balnéologie (`B`, `11` pages)** : ZL `22/103` (`21,4%`) vs attendu `20,50` (`p = 0,335`) ; IT `24/108` (`22,2%`) vs `21,87` (`p = 0,242`).
  - **Astronomie (`A`, `3` pages)** : ZL `1/85` (`1,2%`) vs `0,70` (`p = 0,514`) ; IT `1/91` (`1,1%`) vs `1,01` (`p = 0,672`).
  - *Conclusion* : **Piste faible / fausse piste** pour la correspondance littérale exacte étiquette <-> prose de la même page. Les forts taux bruts en balnéologie (`21–27%`) ne traduisent pas un ancrage local, mais la haute fréquence globale du vocabulaire court des bains (`otedy`, `okal`, etc.).

- **Double anomalie confirmée sur les jarres pharmaceutiques `@Lc` — Lacune évidente à combler.**
  - *Déjà essayé* : `S72` (`research/2026-12-12-recipients-fin-r/RAPPORT.md`) a relevé `0/36` (ZL) et `0/33` (IT) finales `-r` sur les jarres contre `9–28%` sur tous les autres types d'étiquettes, mais a échoué à transférer sur les tubes/bassins (`p=0,55` ZL / `0,17` IT) et a laissé ouverte l'explication banale par la **longueur** ou la **famille d'initiales** des mots de jarres.
  - *Ce que notre contrôle exact établit (`q_labels_colors_codicology.py` Q7 & `q_final_pvals.py`)* : en filtrant strictement les loci sans `?` (`N=35` ZL, `N=33` IT ; la seule forme `-r` d'IT sans filtre strict est `f102v1.1: ker.ron??`), la longueur moyenne de `@Lc` atteint **`7,00` caractères** (vs `5,74` pour `@Lf` sur les mêmes 12 pages), mais **ni la longueur ni l'initiale n'expliquent l'absence de `-r`** :
    - Probabilité de `0` finale `-r` contre `@Lf` : non conditionnelle `0,00076` (attendu `6,49`), **appariée sur la longueur `0,00411` (attendu `4,85`)**, **appariée sur l'initiale `0,00203` (attendu `5,48`)** en ZL (`0,0107` / `0,00211` en IT).
    - **Second caractère inédit** : même en appariant exactement la longueur mot à mot contre `@Lf`, `@Lc` compte **`32/35` (`91,4%`) d'hapax absents de toute la prose du manuscrit** contre **`24,15` (`69,0%`) attendus** — loi de Poisson-binomiale exacte **`P(>=32) = 0,00031` en ZL** et **`28/33` (`84,8%`) vs `21,87` (`P = 0,00394`) en IT** (`S156` avait vu l'isolement des légendes en général mais pas cette singularité extrême de `@Lc` par rapport à `@Lf` sur les mêmes pages).
  - *Pourquoi cela a été manqué* : `S72` s'est focalisé uniquement sur la finale `-r` sans contrôler ni la longueur ni l'isolement lexical de `@Lc`.
  - *Test de validation/réfutation* : audit paléographique et géométrique (via `register.json.gz` et les 17 inscriptions peintes *sur* les pots de `f99` et `f102`, sans ambiguïté spatiale contrairement à `f88–89`) vérifiant si les `@Lc` sont des **mots composés sans espace** (ex. deux unités collées faute de largeur sur le corps du récipient : `otorchety`, `daramdal`, `korainy`), ce qui expliquerait simultanément la longueur (`7,00` car.), le taux d'hapax (`91,4%`) et un profil de finales différent (ici `-y = 18/35`, `-g = 3/35`, `-d = 3/35`).

### 2.2 Le dépliant des Rosettes (`fRos`) — **Lacune évidente à combler**

- *Preuves exactes (`q_labels_colors_codicology.py` Q1 & `q_verify_findings.py` Audit E)* : `fRos` compte **`160` loci** (`@L0`: 116, `+L0`: 19, `@Cc`: 10, `@Pb/+Pb`: 10, etc.), **`492` tokens propres** et **`324` types distincts** (`213` présents ailleurs dans le MS, `111` uniques à `fRos`), attribués dans ZL à **Main 4 (`$H=4`, `$Q=N`, `$I=C`, `$L=B`)**.
- *Résultat inattendu* : malgré l'attribution `H4` (qui devrait le rapprocher des cahiers `I–L`, cosmologie/zodiaque), **5 des 6 pages les plus proches de `fRos` dans l'ensemble des 227 pages du manuscrit** (cosinus lexical) sont les panneaux du **revers du même parchemin dépliant (`Quire N`, Main 2)** :
  1. `f85r2` (`cos = 0,5050`, H2) ; 2. `f86v4` (`0,5019`, H2) ; 3. `f85r1` (`0,4911`, H2) ; 5. `f86v5` (`0,4732`, H2) ; 6. `f86v6` (`0,4692`, H2) ; seul `f86v3` (`0,3041`) s'écarte.
  - Cosinus moyen de `fRos` : **`0,4574` avec le revers Quire N (`n=6`)**, contre `0,2365` avec les autres pages **Main 4** (`I/J/K/L`, `n=26`), `0,3084` avec les autres pages **Main 2** (`n=40`) et `0,2160` avec tout le reste. **Permutation exacte : `p = 0,00010` contre tout le MS et `p = 0,00010` contre les seules pages Currier B.**
  - Profil morphologique partagé : `fRos` a `o- = 60,8%` et `q- = 2,2%` (effet étiquettes/Main 4), **mais `-r = 25,6%` (identique à `f85–86`: `22,3%`, très loin de Main 4 `14,8%` et de Quire M `9,8%`) et `-edy = 9,1%` (identique à `f85–86`: `10,2%`, double de Main 4 `4,1%` et loin de Quire M `25,6%`)**, avec **8 mots rares (`freq <= 5` hors `fRos`) partagés avec `f85–86`** (`octhey`, `oedy`, `opor`, `oro`, `otedaiin`, `otedam`, `otodar`, `ytedar`).
- *Ce qui a été essayé et pourquoi cela a été manqué* : seul `S33` (`research/2026-11-18-otoldy-dessin/`) a inspecté un locus (`fRos.45`) en notant que l'inventaire antérieur omettait `fRos` faute de chiffre après `f` ; surtout, **`IT2a-n.txt` omet complètement `fRos`**, ce qui a exclu ce panneau de la quasi-totalité des tests bilingues ZL+IT du dépôt.
- *Test de validation/réfutation* : récupérer une seconde transcription indépendante de `fRos` (`RF1b-e` ou `VT0e-n` dans `sources/ivtff.csv`), cartographier spatialement les `9` rosettes + `10` anneaux `@Cc` + `4` coins vs les `6` panneaux du verso (`f85r1/r2`, `f86v3–6`) pour tester si des sous-ensembles lexicaux de `fRos` correspondent à des panneaux précis du verso, et réévaluer l'attribution `H4` vs `H2` sur `fRos` (un même vocabulaire thématique écrit par deux mains ou une attribution de main biaisée par le style « étiquettes » de `fRos`).

### 2.3 Plantes répétées et appariées (`Q2`) — **Piste faible / fausse piste**

- *Déjà essayé* : `P45` (`3` liens forts du cahier 19 -> cahier 3 : `0/3` exacts, rang approximatif `2/24` non répliqué), `P46` (`9` liens supplémentaires : `0/9` exacts, rangs `0,336–0,434 < 0,5`), `S137` (`research/2026-12-15-concept-et-rangee/RAPPORT.md` : seuls `2/19` étiquettes productibles en un tirage de la table Showerhead, `0` accord), et `research/2026-11-17-verso-premiere-ligne/RAPPORT.md` (contrôle prospectif sur `8 + 2` couples).
- *Notre audit de l'indice « face opposée / même bifeuillet » signalé en P46 (`q_labels_colors_codicology.py` Q2 & `q_verify_findings.py`)* : sur les `12` couples `P45 + P46`, on compte `0/12` reprise sur la page cible, `2/12` sur l'autre face du feuillet (`otoldy` cible `f44r` -> présent sur `f44v`, `5` pages herbier au total ; `opchor` cible `f13v` -> présent sur `f13r`, `2` pages herbier au total), `3/12` sur le même bifeuillet (`+ otal` cible `f34v` -> `f39r/v`, `22` pages herbier), `4/12` dans le même cahier (`+ sarol` cible `f36r` -> `f39v`, unique page herbier). Si une permutation naïve sur les `128` pages d'herbier semble séduisante (`opp_face p = 0,0119`, `other_bifol p = 0,0025`), **la permutation intra-cahier ramène l'effet sous le seuil (`p = 0,0916` et `0,0758`)**, et surtout le contrôle hors échantillon de `2026-11-17-verso-premiere-ligne` a donné **`0/10` reprise** (et `0` sur toutes les premières lignes des 128 pages).
- *Test de réfutation déjà tranché* : piste close tant qu'un appariement iconographique blindé par des botanistes/historiens indépendants (sans accès au texte) ne fournit pas un nouveau lot d'étiquettes non vues.

### 2.4 Zodiaque, mois, étoiles et 324 étoiles du cahier 20 (`Q3E`, `P31–35`, `P40`, `S71`, `S110–112`, `S157–160`) — **Piste faible / fausse piste**

- **Mois zodiacaux (`P31–35`)** : `10/12` diagrammes n'ont pas de légende Voynich autonome dans le médaillon central ; les noms de mois latins/romans (`$X=M`, `f70v2–f73v`) sont des ajouts étrangers tardifs non reliables à une clé univoque.
- **Anneaux et figures zodiacales (`S71`, `S110`, `S157`, `S159–160`)** : aucune marque lexicale propre à l'anneau intérieur (`p=0,50`) ; seule la longueur est plus courte (`6,1` vs `6,9` car., `p=0,003`), explicable par le rayon plus étroit. L'examen `vêtue/nue` est sous-puissant (`2` pages mixtes, `27` étiquettes, `p=0,13`). `S110` réfute l'attribution simple d'une étiquette répétée (`okeey.ary`) aux maîtres des décans. `S157` ne trouve aucun appariement couronne interne/externe (`1/76`, `p=0,79`). `S159` retrouve le sens horaire de `32–38/41` anneaux par les transitions inter-mots mais montre `>10^4` à `14,3 × 10^6` ordres équivalents par anneau (et échoue en `S160` sur la préférence de copie locale).
- **Lectures astronomiques de Caspari & Faccini (`P40`)** : sur `8` variantes de transcription des `5` ancrages, **une seule** (exigeant la variante `doary` au lieu de `doaro` de ZL/IT à `f68r3.11`) admet une table partielle de `9` lettres, dont la projection sur les `64` étiquettes `@Ls` reste non validée.
- **Test original sur les `324` étoiles du cahier 20 (`Q3E`, `centres.csv` + `ZL3b-n.txt`)** : `S111` avait montré que le motif lunaire de `f103r` (`7/19`) est mathématiquement identique à un espacement maximal et échoue sur les `22` autres pages (`17` pages alternent simplement rouge/clair), et `S112` avait échoué à prédire la couleur d'après les 4 mots voisins (`64/113` vs `76/113` classe majoritaire). Nous avons testé ce qui manquait — **les propriétés globales des `268` paragraphes appariés (`136` étoiles rouges vs `132` claires)** par permutation intra-page (`2 000` essais) :
  - `n_lines`: `3,71` vs `3,86` (`p=0,431`) ; `n_words`: `35,9` vs `38,2` (`p=0,344`) ; initiale `p/f`: `58,8%` vs `56,8%` (`p=0,803`) ; initiale `k/t`: `30,9%` vs `26,5%` (`p=0,591`) ; finale `-m/-g`: `6,6%` vs `9,8%` (`p=0,372`) ; présence de `daiin` (`p=0,581`), `chedy` (`p=1,000`), `qokeedy` (`p=0,660`). **Null complet** : les étoiles rouges/claires du cahier 20 se comportent comme une rubrication décorative/alternante indépendante du texte.

### 2.5 Couleurs (`vert`, surface peinte totale) et traits botaniques (`Q3A–D`) — **Piste faible / fausse piste** (lexique) ; **signal matériel de mise en page**

- *Déjà essayé* : `S69` (`research/2026-12-09-mots-et-couleurs/RAPPORT.md`) a rejeté tout lien mot ou affixe 1–3 car. <-> `bleu` ou `rouge` sur `119` pages d'herbier (`p = 0,40–0,97`, contrôle positif Currier `p = 0,002`), mais **`docs/PISTES.md` (ligne 154) notait explicitement que `vert` et la taille du dessin restaient non testés** alors même que la colonne `vert` existait déjà dans `COULEURS.json` ! Par ailleurs `S138` (`yale_lectures.csv`) n'a pu tester la corrélation feuilles subdivisées <-> ombelles faute de feuilles `D` lisibles (`2/120`, et `mean boxes` quasi identique entre ombelles `U = 72,7` et non-ombelles `N = 69,2`).
- *Nos tests inédits sur `COULEURS.json` (`119` pages d'herbier, `q_labels_colors_codicology.py` Q3)* :
  - **Association mot par mot avec `vert` et surface peinte totale (`tot = bleu+vert+rouge`)**, permutation stratifiée par `(cahier, Currier)` :
    - `vert` : ZL (`313` mots `n>=5`) meilleur = `cthol` (`z = 3,25`, `p_max = 0,599`) ; IT (`328` mots) meilleur = `orain` (`z = 3,40`, `p_max = 0,471`).
    - `tot` : ZL meilleur = `cthol` (`z = 3,30`, `p_max = 0,523`) ; IT meilleur = `orain` (`z = 3,32`, `p_max = 0,535`).
    - **Résultat : null propre.** La lacune signalée par `PISTES.md` est désormais fermée négativement pour le lexique entier.
  - **Signal codicologique et spatial réel** : les pages d'herbier Currier B (`N=27`) portent davantage de vert (`4,64%` vs `3,53%` en A) et davantage de mots (`105,1` vs `81,1`), mais **à l'intérieur d'un même bifeuillet**, surface verte/totale et volume de texte **corrèlent négativement (`r_bifol(vert, n_words) = −0,233` ; `r_bifol(tot, n_words) = −0,228`)**, signe direct d'une compétition physique pour l'espace disponible sur le parchemin. Le volume de texte se regroupe massivement par bifeuillet (`R²_bifol = 0,5855`, permutation intra-cahier `p = 0,0005`), la surface peinte totale faiblement (`R² = 0,3705`, `p = 0,033`), tandis que `bleu` (`p = 0,474`) et `rouge` (`p = 0,970`) ne se regroupent pas par bifeuillet.

---

## 3. Indices physiques, mise en page, frontières codicologiques et marginalia

C'est ici que nos scripts en lecture seule révèlent **les lacunes les plus substantielles du dépôt**.

### 3.1 Dissymétrie frappante autour des dessins (`<->`) — **Lacune évidente à combler** (`Q4`, `Audit B`)

- *Ce qui avait été essayé* : `S92` (`research/2026-12-14-autour-des-tiges/`) a montré que `<->` ne coupe pas systématiquement des mots (`15/255` vs `224/3937`, `p=0,909`) ; `S91` n'a pas su départager suite horizontale vs verticale après une tige ; `S93` a mesuré un resserrement fragile des blancs avant obstacle ; `S84` (`2026-12-12-initiales-masquees`) a vu que la transition `y -> qo` s'efface aux `<->` comme aux sauts de ligne ; `2026-12-26-debuts-de-ligne` a quantifié les initiales `d/y/s-` en début de ligne (`LINE_START`) et `p/t-` en début de paragraphe (`PARA_START`) — **mais aucune étude n'a profilé systématiquement les mots juste AVANT (`BEFORE_DRAW`) et juste APRÈS (`AFTER_DRAW`) un obstacle graphique `<->` !**

- *Preuves reproductibles (`q_layout_and_wrap.py`, `q_layout_deepdive.py`, `q_verify_findings.py`)* — 7 positions disjointes de prose `P0` (`32 887` mots propres ZL, `33 381` IT) :

| Position (ZL, virgules séparées) | N (B / A) | Long. (B / A) | `-m/-g` (B / A) | `-y` (B / A) | `-r` (B / A) | `d/y/s-` (B / A) | `y-` (B / A) | `q-` (B / A) | `k/t-` (B / A) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `PARA_START` | `437` / `207` | `6,54` / `6,13` | `0,7%` / `1,5%` | `35,5%` / `23,7%` | `25,2%` / `25,6%` | `4,4%` / `4,8%` | — | `3,4%` / `4,4%` | `29,3%` / `43,5%` |
| `LINE_START` | `1814` / `1226` | `5,30` / `5,12` | `0,1%` / `0,8%` | `37,2%` / `23,4%` | `15,9%` / `25,0%` | **`56,2%` / `50,2%`** | — | `15,3%` / `15,1%` | `7,3%` / `7,7%` |
| **`AFTER_DRAW`** | `192` / `350` | `5,19` / `4,65` | `0,5%` / `0,9%` | `45,8%` / `24,9%` | `16,2%` / `18,6%` | **`45,8%` / `52,3%`** | **`19,3%` / `11,4%`** | **`8,3%` / `1,7%`** | **`0,5%` / `0,0%`** |
| `INTERIOR` | `16992` / `7036` | `5,07` / `4,72` | `0,6%` / `2,0%` | `46,1%` / `32,5%` | `14,3%` / `17,3%` | `19,0%` / `29,5%` | `2,7%` / `4,4%` | `19,9%` / `10,7%` | `5,3%` / `6,9%` |
| **`BEFORE_DRAW`** | `190` / `422` | **`4,31` / `4,27`** | **`2,1%` / `3,3%`** | **`55,3%` / `43,8%`** | **`6,8%` / `6,4%`** | `22,6%` / `43,8%` | `4,2%` / `3,6%` | `15,3%` / `9,2%` | `4,7%` / `7,4%` |
| `CONT_END` | `1761` / `1189` | `4,55` / `4,63` | **`22,0%` / `14,1%`** | `40,7%` / `33,3%` | `8,1%` / `9,0%` | `18,9%` / `44,2%` | `2,9%` / `5,6%` | `12,3%` / `5,4%` | `4,3%` / `5,5%` |
| `PARA_END` | `452` / `245` | `5,50` / `5,21` | `8,9%` / `13,5%` | `49,3%` / `38,4%` | `9,1%` / `8,2%` | `19,5%` / `39,2%` | — | `7,1%` / `2,5%` | `2,9%` / `5,3%` |

- **Contrastes appariés intra-page (identiques en `ZL/split`, `ZL/join`, `IT/split`, `IT/join`)** :
  1. **`AFTER_DRAW` est un véritable redémarrage de ligne chez les 4 mains** :
     - `d/y/s-` (`AFTER_DRAW` vs `INTERIOR`) : **`+22,3 pts` en B (`p=0,0005`, `11+/2-` bifeuillets ; IT `+23,8 pts`)** et **`+22,3 pts` en A (`p=0,0005`, `24+/2-` bifeuillets ; IT `+20,5 pts`)**. Indiscernable de `LINE_START` (`p=0,37` ZL B, `p=1,00` IT B ; `p=0,33` ZL A).
     - Présent chez **toutes les mains** : **H1** `52,3%` (`y- = 11,4%`, `q- = 1,7%` soit `0+/26-` bifeuillets vs `INTERIOR`, `p=0,0005`), **H2** `46,1%` (`y- = 15,6%`), **H3** `47,6%` (`y- = 33,3%`, `q- = 0,0%`), **H5** `51,4%` (`y- = 31,4%`).
     - **Même après une tige étroite `< 300 px`** (largeur exacte d'obstacle mesurée dans `register.json.gz`) : `d/y/s- = 55,4%`, `q- = 3,3%` en B (`N=92`) ; `d/y/s- = 54,0%`, `q- = 0,45%` en A (`N=224`).
     - **Signature d'ajout de premier signe (`2026-12-26-debuts-de-ligne`)** : en validation croisée hors moitié en B, les mots `d/y/s-` de `AFTER_DRAW` voient leur radical `strip1` exister dans le vocabulaire intérieur dans **`68,6%` (ZL) / `70,5%` (IT)** des cas (ex. `ykeedy`, `ytedy`, `ydain`), contre **`39,1%` / `39,8%`** pour les mots `d/y/s-` ordinaires de `INTERIOR` (et `80,9%` / `79,8%` en `LINE_START`) !
     - Suppression quasi totale des potences initiales `k/t-` après dessin (`0/350 = 0,0%` en A, `1/192 = 0,5%` en B).
  2. **`BEFORE_DRAW` raccourcit le mot SANS déclencher `-m/-g`** :
     - Longueur : `BEFORE_DRAW` est **plus court** que `INTERIOR` (`−0,40` car. ZL B `p=0,0020`, `−0,53` IT B `p=0,0005` ; `−0,36` ZL A `p=0,0010`, `−0,53` IT A `p=0,0005`) — et même plus court que `CONT_END` ! En A, cela passe par les mêmes mots courts en `d/s-` (`dy`, `s`, `daiin`, `dain`, `sy`) qu'en fin de ligne, expliquant le `43,8%` de `d/y/s-` en `BEFORE_DRAW` A.
     - **Pourtant `-m/-g` reste marginal avant `<->`** : `2,1%` ZL B (`3,1%` IT B ; `0/22` H3 ; `0/30` H5 ; `0/131` sur les obstacles alignés d'Allen en B) vs `22,0%` en `CONT_END` (**`−17,5 pts` ZL / `−19,8 pts` IT, `p=0,0005`, `0+/12-` bifeuillets**) ; en A `3,3%` vs `14,1%` (`−12,1 pts`, `p=0,0005`, `3+/20-` bf). En B comme en A, avant un dessin c'est `-y` qui augmente (`55,3%` B, `43,8%` A) tandis que `-r` chute de moitié (`6,8%` B, `6,4%` A).
- *Conséquence et test de validation/réfutation* : toute hypothèse (linguistique, sténographique ou générateur de type v4) qui traite la ligne comme un flux continu simplement interrompu par une plante est **contredite** : le scribe réinitialise sa règle d'initiale (`y/d/s/o-`, quasi-interdiction de `q/k/t-`) dès qu'il franchit une tige, comme s'il ouvrait une nouvelle sous-ligne, tout en n'appliquant **pas** la marque de marge droite `-m/-g` devant l'obstacle. **Test décisif proposé** : ré-entraîner le modèle comparatif de `2026-12-26-debuts-de-ligne` (« mot choisi » vs « signe ajouté ») sur `AFTER_DRAW` en pré-enregistrant la comparaison selon la hauteur verticale de l'obstacle (tige haute coupant plusieurs lignes vs motif isolé) et vérifier si `S84` (rupture de `y -> qo` à `<->`) s'explique entièrement par ce redémarrage `y/d/s-` + effondrement de `q-`.

### 3.2 Décomposition géométrique de l'effet Round 7 (`-m/-g`) par la marge droite `x1` — **Lacune évidente à combler** (`Audit A`)

- *Ce qui avait été essayé* : `Round 7` (`research/2026-12-20-round-7/`) a fait de l'écart `-m/-g` entre lignes continues `CONT_END` (`24,64%`) et fins de paragraphes `PARA_END` (`8,37%`, `+16,26 pts` ZL / `+16,58 pts` IT en Currier B) son résultat phare réfutant le générateur v4 (`max +6,19 pts`). **Mais Round 7 n'a jamais contrôlé la coordonnée horizontale physique `x1` du dernier mot**, pourtant disponible dans `register.json.gz`, ni comparé avec Currier A !
- *Preuves reproductibles (`q_verify_findings.py` Audit A & `q_final_pvals.py` — `2 772` fins de ligne alignées sur `189` pages, distance `Δx = médiane_page(x1_CONT_END) − x1_mot`)* :

| Groupe (`ZL` + Allen `x1`) | À la marge droite (`Δx <= 150 px`) | Intermédiaire (`150 < Δx <= 350 px`) | Ligne courte (`Δx > 350 px`) |
|---|---|---|---|
| **Currier B — `CONT_END`** | **`24,1%`** (`291/1207` ; `m=22,8%`, `g=1,3%` ; `-n=10,3%`, `len=4,63`) | `14,9%` (`7/47`) | `12,1%` (`4/33`) |
| **Currier B — `PARA_END`** | **`19,0%`** (`8/42` ; `m=19,0%`, `g=0%` ; **`-n=9,5%`**, `len=4,83`) | `14,6%` (`6/41` ; `-n=24,4%`) | **`7,6%`** (`20/264` ; `-n=21,6%`, `len=5,65`) |
| *Dont **Main 2** (`CONT` / `PARA`)* | **`17,1%`** (`85/496`) / **`23,5%`** (`4/17`, Fisher `p=0,513`) | — | `6,9%` (`2/29`) / **`4,3%`** (`2/47`, marge vs court `p=0,0384`) |
| *Dont **Main 3** (`CONT` / `PARA`)* | **`29,9%`** (`188/628`) / `13,6%` (`3/22`, Fisher `p=0,151`) | — | `50,0%` (`2/4`) / **`8,1%`** (`16/197`) |
| **Currier A — `CONT_END`** | **`13,6%`** (`107/784` ; `m=11,1%`, `g=2,6%`) | `5,3%` (`3/57`) | `8,9%` (`5/56`) |
| **Currier A — `PARA_END`** | `16,7%` (`5/30`) | `17,4%` (`4/23`) | **`11,8%`** (`14/119`, vs `CONT_SHORT p=0,795`) |

- **Ce que cette décomposition change profondément** :
  1. En Currier B globalement, **lorsque `PARA_END` atteint physiquement la marge droite (`<=150 px`), `-m/-g` monte à `19,0%` (et `-n` chute de `21,6%` à `9,5%`, identique aux `10,3%` de `CONT_END`)**, rendant l'écart `CONT_END` vs `PARA_END` à marge égale **statistiquement non significatif (Fisher `p = 0,5813`)**, alors que `PARA_END` à la marge (`19,0%`) dépasse significativement `PARA_END` court (`7,6%`, **`p = 0,0371`**) !
  2. **Chez Main 2**, le contraste de Round 7 est **intégralement** un effet d'arrivée à la marge droite (`PARA_END` à la marge = `23,5%` > `CONT_END` à la marge = `17,1%` !). Seule **Main 3 (cahier T)** conserve un écart descriptif à la marge (`29,9%` vs `13,6%`, `p = 0,151`, faible effectif `N=22`), ce qui explique exactement pourquoi le retrait du cahier T dans Round 7 amputait le contraste de `16,3` à `9,5` points !
  3. En **Currier A (Main 1)**, l'effet Round 7 s'annule (`+0,96 pt, p = 0,729`) parce que Main 1 emploie `-m/-g` **à la fois** à la marge droite (`13,6%` vs `7,1%` court/intermédiaire, `p = 0,0509`) **et** en fin de paragraphe courte (`11,8%`).
  4. Et pourtant, devant un dessin `<->` en milieu de ligne (`BEFORE_DRAW`), `-m/-g` n'apparaît presque jamais (`2,1%` B, `3,3%` A).
- *Test de validation/réfutation* : compléter manuellement l'alignement `x1` sur les `~500` lignes B manquantes dans `register.json.gz` (notamment les `PARA_END` longs du cahier T) et répliquer le protocole Round 7 **conditionnellement à `Δx <= 150 px`** pour trancher définitivement si Main 3 possède un résidu « continuation de paragraphe » indépendant de la marge droite, et équiper les simulations v4 d'une contrainte de bord droit physique avant de déclarer un échec du modèle.

### 3.3 Limitation de portée de S146 (« blanc au-dessus » `p/f`) — **Lacune évidente à combler** (`Q5`, `Audit C`)

- *Ce qui avait été essayé* : `S146` (`research/2026-12-15-blanc-au-dessus/RAPPORT.md`) a établi un effet net (`p = 0,00020` sur `p/f`, `p = 0,00005` sur la hauteur, `6/6` bifeuillets) mais **exclusivement sur `21` pages du cahier T (Main 3)**, excluant `f115r` et ne testant aucun autre cahier ni aucune ligne continue `+P0`.
- *Notre extension à l'ensemble des `204` pages d'Allen (`q_layout_and_wrap.py` Q5 & `q_layout_deepdive.py` §5)* :
  - **Réplication exacte sur le cahier T (`N=959`)** : `under` `13,7%` (`84 px`) vs `clear` `33,5%` (`93 px`) -> `S146_pf = +15,71` (**`p = 0,0015`, `6/6` bf**), `S146_h = +990,6` (**`p = 0,0005`, `6/6` bf**).
  - **Confirmation sur les autres pages de Main 3** : cahier `Q` (`$H=3`, Herbier B) : `7,7%` (`1/13`) vs `42,9%` (`3/7`, `3` lignes appariées `dPF = +44,4 pts`, `dH = +8,4 px`) ; cahier `H` (`$H=3>`) : `33,3%` vs `100%` (`dPF = +62,5 pts`) ; et **`f115r` lignes 19–45 (partie Main 3)** : `under = 2/18` (`11,1%`) vs `clear = 10/17` (`58,8%`, `dPF = +46,3 pts`, `dH = +7,8 px`) ! (Dans la zone disputée `f115r.13–18`, ligne 13 donne `under 1/5` vs `clear 1/1`, tandis que `f115r.1–12` attribué à Main 2 donne `0/5` vs `0/1`.) Main 5 (`Q=H`) va aussi dans le sens positif (`+10` à `+67 pts`, faible effectif).
  - **ÉCHEC COMPLET HORS CAHIER T ET CHEZ MAIN 2 (`N=373` hors T)** :
    - Global hors cahier T : `S146_pf = −0,71` (`p = 0,610`, `5/8` bf), `S146_h = −1,7` (`p = 0,523`, `6/13` bf).
    - **Cahier M (Balnéologie, Main 2, `N=134`, `25` lignes appariées)** : `under = 17,5%` (`14/80`, `89 px`) vs `clear = 18,5%` (`10/54`, `93 px`), `dPF = −5,3 pts`, score intra-page **`S146_pf = −2,92` (`p = 0,978`, `1/4` bf)**, `S146_h = −4,3` (`p = 0,533`, `2/4` bf). Cahier `N` (Main 2, `4` lignes appariées) : `dPF = −20,8 pts`.
    - **Main 1 / Currier A** : trop peu de pages multi-paragraphes pour le test intra-page, résultats mitigés en lignes appariées (`Q=C` `+58,3 pts` sur 4 lignes, `Q=A/B` `−25,0 pts` sur 7 lignes, `Q=O/S` négatif).
  - **EFFET STRICTEMENT NUL SUR LES LIGNES CONTINUES `+P0`** :
    - Au-delà de la fin de la ligne `+P0` supérieure (`N=142` dégagés vs `6 583` sous texte) : `p/f = 0,7%` vs `2,1%` (`S146_pf = −1,50, p = 0,713`).
    - **Directement sous un vide créé par un dessin `<->`** (`20` pages, `36` potences sous vide vs `309` sous encre) : **`0/36` (`0,0%`) de `p/f`** vs `1,3%` sous encre, **hauteur médiane strictement identique (`77 px` vs `77 px`)** !
- *Interprétation et test de validation* : l'adaptation au blanc supérieur n'est **ni** une loi universelle du manuscrit, **ni** un réflexe mécanique déclenché par n'importe quel vide vertical (un vide d'illustration au-dessus d'une ligne `+P0` ne produit jamais de `p/f`). C'est une **convention calligraphique propre à Main 3 (et peut-être Main 5) réservée aux têtes de paragraphes `@P0`**, ce qui offre au passage un **critère comportemental indépendant de distinction Main 2 vs Main 3** là où le classifieur visuel de `S144` avait échoué ! **Test proposé** : mesurer directement la hauteur de traverse (`crossbar.py` de S146) sur les `20` pages du cahier M (Main 2) et les pages Main 3 hors T (`Q=Q, H`) pour confirmer si même la hauteur des traverses de `k`/`t` sépare Main 3 de Main 2.

### 3.4 Queues justifiées à droite (`=Pt`) — **Piste faible / fausse piste**

Seules **`10` lignes `=Pt`** existent dans le manuscrit (`21` mots propres en ZL, `22` en IT), concentrées sur trois cahiers (`A`: 7 sur `f1r` et `f8r`, `D`: 1 sur `f25r`, `F`: 2), d'une longueur moyenne de `2,1` mots (`-m/-g = 2/10` en ZL, `1/10` en IT). Effectif trop faible pour soutenir un test statistique propre au-delà de l'observation codicologique banale de fins de paragraphes renvoyées à droite par économie de ligne.

### 3.5 Frontières de bifeuillets, cahiers et ordre originel de Layfield & Davis (`Q6`, `Audit D`) — **Lacune évidente à combler**

1. **Le bifeuillet est l'unité lexicale universelle du manuscrit** (`q_final_pvals.py`, TF-IDF intra-strate, `2 000` permutations intra-cahier) :
   - **Herbier Currier A (Main 1, cahiers A–G, `85` pages)** : même feuillet (`r/v`) = **`0,0567`** (`p = 0,0005`), **même bifeuillet (feuillets distincts)** = **`0,0517`** (`p = 0,0005`), vs même cahier autre bifeuillet = `0,0397`, cahier adjacent (`|ΔQ|=1`) = `0,0397`, cahier distant (`|ΔQ|>=2`) = `0,0383`. La similarité lexicale retombe au plancher **dès que l'on quitte le bifeuillet**, sans rupture supplémentaire aux frontières de cahiers.
   - **Cahier T (Étoiles, Main 3, `23` pages)** : même feuillet = **`0,0881`** (`p = 0,0010`), **même bifeuillet** = **`0,0824`** (`p = 0,0005`), vs même cahier = `0,0595`.
   - **Cahier M (Bains, Main 2, `20` pages)** : même feuillet = **`0,0841`** (`p = 0,0200`), **même bifeuillet** = **`0,0818`** (`p = 0,0165`), vs même cahier = `0,0710`.
   - Les lacunes de folios manquants (`f11v->f13r`, `f108v->f111r`) ne montrent pas de chute anormale par rapport au fond intra-cahier (`f108v` et `f111r` appartiennent en fait au **même bifeuillet `T6`**, d'où leur fort cosinus MS `0,4285` malgré la perte du bifeuillet central `f109–f110` !).

2. **Audit anti-circularité des ordres de Layfield & Davis sur le cahier M (`f75–f84`)** (`q_verify_findings.py` Audit D) :
   - *Déjà essayé* : `S150` (`docs/ORDRE_DES_PAGES.md`) a constaté que le raccord des conduits `f78v–f81r` laisse `120/120` ordres séquentiels et `24/120` ordres emboîtés ouverts, sans répliquer les scores linguistiques de Layfield & Davis ; `S151` a échoué aux contrôles sur les transferts de pigment.
   - *Notre contrôle croisé à quatre métriques sur les `120` permutations (`ZL` et `IT`)* :

| Métrique (cahier M, 120 ordres) | Reliure actuelle (emboîtée, 9 ouv.) | 5 ouv. conjuguées seules | Davis Tab. 14 (4 ponts inter-feuilles) | Davis Tab. 15 (4 ponts inter-feuilles) |
|---|---:|---:|---:|---:|
| **TF-IDF pleine page** (ZL / IT) | `0,0705` (`47/120`) / `0,0650` (`82/120`) | `0,0752` / `0,0746` | **`0,0929` (`2/120`)** / `0,0782` (`37/120`) | `0,0871` (`9/120`) / **`0,1075` (`1/120`)** |
| **Jaccard mots rares `df<=4`** (ZL / IT) | `0,0259` (`7/120`) / `0,0204` (`47/120`) | `0,0309` / `0,0268` | `0,0173` (`46/120`) / `0,0149` (`94/120`) | `0,0208` (`6/120`) / `0,0268` (`4/120`) |
| **Bordure seule (`5 dern. -> 5 prem.`)** (ZL / IT) | `0,0131` (`22/120`) / `0,0170` (`53/120`) | `0,0105` / `0,0110` | `0,0170` (`9/120`) / `0,0144` (`21/120`) | `0,0085` (`83/120`) / `0,0113` (`47/120`) |
| **Excès directionnel de bordure** *(tail->head − head->tail)* (ZL / IT) | **`+0,0108` (`2/120`)** / `+0,0151` (`20/120`) | **`−0,0028` / `−0,0003`** | **`−0,0002` (`105/120`) / `−0,0020` (`117/120`)** | `+0,0054` (`30/120`) / `+0,0079` (`19/120`) |

   - *Lecture rigoureuse* : les rangs spectaculaires de Tab. 14 (`#2/120` en ZL) et Tab. 15 (`#1/120` en IT) en **TF-IDF pleine page** ne sont **pas** une validation indépendante : ils reflètent la fonction objectif globale (similarité de page) qui a servi à proposer ces ordres, et **le vainqueur bascule même entre ZL et IT**. Dès que l'on élimine l'effet « sujet de page entière » via l'**excès directionnel de bordure** (`5 dernières lignes du verso -> 5 premières du recto` moins `5 premières -> 5 dernières`), les 5 ouvertures conjuguées sont nulles (`−0,0028`/`−0,0003`), **Tab. 14 s'effondre en bas du classement (`105/120` ZL, `117/120` IT)**, et c'est au contraire la **reliure actuelle** qui culmine (`2/120` ZL, `20/120` IT), tirée par deux raccords de bordure forts : **`f75v -> f76r` (`exc = +0,044`)** et **`f80v -> f81r` (`exc = +0,043`)** !
   - *Test de validation/réfutation* : inspecter sur les scans pleine résolution et les textes exacts les transitions `f75v.fin -> f76r.début` et `f80v.fin -> f81r.début` (pour vérifier si elles correspondent à un vrai enchaînement local ou à un biais d'étiquettes/paragraphes courts), et étendre le test d'excès directionnel de bordure à tous les cahiers intacts (`A–G`, `T`) comme contrôle positif avant d'utiliser toute métrique lexicale pour ordonner le cahier M.

### 3.6 Marginalia et écritures étrangères (`$X`, `@Lx`) — **Piste faible / fausse piste** (comme clé directe)

L'inventaire complet de `ZL3b-n.txt` recense **`24` pages portant `$X`** (`12` mois zodiacaux `$X=M` sur `f70v1–f73v` ; `5` marques `$X=C` sur `f1v, f4r, f9v, f20r, f32r` ; `3` `$X=O` sur `f2v, f17r, f66r` ; `2` `$X=V` sur `f1r, f116v` ; `2` `$X=S` sur `f49v, f76r`) et **`3` loci `@Lx`** (`f17r.13`, `f66r.82`, `f116v.1`). Bilan critique :

- **`f1r` (table marginale à 3 colonnes, MSI Davis 2024)** : `P16` (`voynich_phase16/results/summary.json`) montre que la table couvre `~40%` des occurrences propres (`12 802 / 32 154` ZL, `15 559 / 37 759` IT) mais ne produit aucune ligne latine/allemande lisible sur les `1 852` lignes propres ; fonction indéterminée (exercice, clé partielle ou mauvais alignement).
- **`f116v` (`@Lx`, absent d'IT2a-n !)** : `P16/P17/P30` confirment que `oror.sheey` vs `aror.sheey` reste indécidable même sur `22` bandes MSI Lazarus brutes ; le seul rapprochement `aror/sheey` (`f104r`) dépend d'un blanc douteux, et `P17` obtient `0` bijection et `15–24` faux positifs homophoniques pour `six marix morix vix` (`voynich_phase17/results/crib_summary.json`).
- **`f17r` (locus `f17r.13,@Lx: oteeeon.oiil`, absent d'IT2a-n)** : `P44` note l'abstention des `3` lecteurs IA sur la marge supérieure malgré les bandes MSI Lazarus disponibles.
- **`f49v` (`$X=S`, série `1 2 3 4 5` + signes)** : `P42` teste `128` familles / `13 088` compteurs linéaires/cycliques -> échec unanime (`G = 1`).
- **`f57v` (4 répétitions d'une séquence de ~17 signes)** : `P41`, `S98`, `S100` confirment `f/p` à rang fixe et `r` répété (rangs 4 et 12), mais la prédiction hors ajustement échoue (`26/68` quarts en `S100`, `0/15` sur la colonne voisine en `S98`).
- **`f66r` (`@Lx` + colonne marginale + note `deſ/del`)** : `S15/S16/S99` réfutent la lecture « clef » à l'aveugle et toute prédiction des initiales ou finales par la colonne marginale.
- **Lacune mineure à noter** : aucune analyse systématique n'a encore croisé les `5` folios `$X=C` (`f1v, f4r, f9v, f20r, f32r`) ni `f76r` (`$X=S`) sur les scans natifs, et `f116v` manque dans `IT2a-n.txt` — mais rien n'indique un crib exploitable dans l'état actuel des données.

---

## 4. Feuille de route priorisée (strictement testable avec les données du dépôt)

Si l'équipe souhaite exploiter au maximum l'angle « illustrations / mise en page / codicologie » sans tomber dans la surinterprétation :

1. **Priorité 1 — Modéliser conjointement `<->` (`AFTER_DRAW` / `BEFORE_DRAW`) et la marge droite `x1` (C1 + C2)** : intégrer `register.json.gz` dans le protocole de `Round 7` et de `2026-12-26-debuts-de-ligne` pour (a) tester `CONT_END` vs `PARA_END` à `x1` apparié chez Main 2 vs Main 3, et (b) mesurer sur `AFTER_DRAW` la part « préfixe `y/d/s` ajouté » vs « mot choisi » afin de savoir si le scribe applique la même règle au bord d'une tige qu'au bord gauche du parchemin.
2. **Priorité 2 — Étendre la mesure directe des traverses (`S146`) à Main 2 (`cahier M`) et Main 3 hors T (`Q`, `H`) (C3)** : vérifier si la réponse au blanc supérieur sépare définitivement Main 3 de Main 2 (et aide à borner la transition sur `f115r`).
3. **Priorité 3 — Désenclaver `fRos` (C4)** : adjoindre une seconde transcription de `fRos` (hors `IT2a-n.txt`), cartographier l'appariement spatial des `9` rosettes/anneaux avec les `6` panneaux du revers (`f85–86`), et re-tester l'attribution paléographique `H4` vs `H2` de `fRos`.
4. **Priorité 4 — Tester l'hypothèse de composition sans espace sur les `17` jarres non ambiguës `@Lc` de `f99`/`f102` (C5)** : vérifier si les longueurs de `7,00` car., les `91,4%` d'hapax (`p=0,00031`) et les `0/35` `-r` (`p=0,0041`) s'expliquent par la concaténation graphique de deux mots dans la silhouette étroite des récipients.
5. **Priorité 5 — Auditer les deux raccords directionnels `f75v->f76r` et `f80v->f81r` et calibrer l'excès directionnel de bordure sur les cahiers intacts `A–G` et `T` (C6)** avant toute nouvelle affirmation sur l'ordre originel du cahier 13.
