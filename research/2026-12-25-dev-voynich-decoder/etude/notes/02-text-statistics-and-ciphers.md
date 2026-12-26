---
cursor:
  subagentId: "bc-5178fb73-cf5e-581a-9e24-78d5712e778e"
---

# Audit statistique, théorie de l'information et cryptanalyse quantitative du dépôt Voynich MS 408 (Angle 2/5)

- **Dépôt inspecté (lecture seule) :** `/agent/repos/voynich-research` (lien `/workspace`), révision Git exacte `718162ac949b85c81b750e18c725ccce730adf2b` (`main`, copie de travail propre, `python3 -B tools/check_handoff.py` validé sur 220 entrées cataloguées).
- **Date d'audit :** 25 décembre 2026.
- **Périmètre :** Inventaire des corpus/transcriptions présents physiquement, audit de 162 scripts lisant les fichiers IVTFF, et vérifications quantitatives indépendantes exécutées par scripts Python en lecture seule dans `/tmp/` (`exp1_entropy_and_lengths.py`, `exp2_line_and_paragraph_physics.py`, `exp3a_deep_tests.py`, `exp3b_ciphers_spatial_folios.py`, `exp4_verify_discoveries.py`, `exp4b_final_checks.py`).
- **Avertissement méthodologique :** Aucun constat de ce rapport ne constitue un déchiffrement, une identification de langue ou une lecture sémantique du MS 408.

---

## 0. Verdict brutalement honnête (synthèse exécutive)

**Non : aucune clé de chiffrement classique, aucune périodicité cachée, ni aucune solution de déchiffrement « évidente » n'a échappé aux 220 études du dépôt.** Nos vérifications indépendantes confirment solidement les conclusions négatives majeures du dépôt : absence de périodicité polyalphabétique ($d = 2\ldots 50$), échec des substitutions mono/homophoniques naïves (Naibbe) et des générateurs d'autocitation non régulés (Timm & Schinner).

**En revanche, notre audit met au jour 7 bugs/biais silencieux de parsing et 6 invariants quantitatifs majeurs qui n'avaient pas été mesurés — ou qui invalident directement plusieurs conclusions centrales du dépôt**, en particulier :

1. **L'illusion de « 16/16 » du générateur phare S79 (`fabriquer4.py` v4–v7) :** `Fabriquer4_B` et `Fabriquer7_B` échouent simultanément sur **5 invariants structurels** absents de `batterie.py` : (i) forme de la distribution des longueurs de mots (facteur de Fano `0,87–0,93` et asymétrie `+0,38/+0,46` contre `0,62` et `-0,015` dans le Voynich B), (ii) couplage physique intra-folio longueur de ligne × longueur de mot (`r = -0,002` contre `-0,743` dans le Voynich B), (iii) burstiness lexicale inter-folios de Montemurro–Zanette (`+0,030/+0,064` bit contre `+0,181` bit), (iv) débordement en 2e mot de ligne (`pos +1`, $Z = -8{,}57$) + allongement du dernier mot de paragraphe (`5,53` car. vs `4,46`), et (v) lois de PMI inter-espaces hors des 3 règles codées en dur (`-n → r-` à `0,02×`, `-r → a-` à `3,99×`, `-l → k-` à `2,49×`).
2. **Invalidation de l'« écho vertical depuis la ligne du dessus » (`meme_colonne` / `R["haut"]`) :** Le contrôle par décalage de ligne ($d_{\text{ligne}} = 1, 2, 3, 4, 5$) prouve que deux lignes **adjacentes** ($d_{\text{ligne}} = 1$, Levenshtein intérieur `0,2585` en B, `0,2448` en A) ne sont **pas plus semblables** que deux lignes séparées par 2 ou 3 rangées (`0,2595` en B, `0,2547` en A) ; en position 0, $d_{\text{ligne}} = 1$ est même *inférieur* (`0,2495` vs `0,262–0,270`). Le score `meme_colonne` de `batterie.py` est confondu par le gradient horizontal interne de la ligne + la dérive thématique du paragraphe.
3. **Réfutation du cadrage « premier mot seul » de S81, S79 et Round 8/8B :** L'anomalie de début de ligne ne s'arrête pas au mot `w[0]`. Même après conditionnement sur le **mot précédent exact `w[0]`**, le deuxième mot (`pos +1`) conserve un déficit massif de potences (`37,3%` vs `52,1%`, $Z = -8{,}57$ en B ; $Z = -2{,}43$ en A) et un excès d'initiales `d/y/s` (`27,0%` vs `19,8%`, $Z = +4{,}98$ en B) ainsi qu'un déficit de `q-` en A ($Z = -2{,}84$).
4. **Un invariant d'entropie à séparation parfaite (0 recouvrement sur 21 séries) — le « mur markovien d'ordre 2 » :** En validation croisée entrelacée 80/20 (lissage Witten-Bell, $N = 8\,500$ mots appariés), **10/10 strates Voynich** (ZL/IT, A/B, Mains 1–3, brut et glyphes composés) atteignent leur minimum exact à **$k^* = 2$** ($\Delta(h_2 \to h_3) = +0{,}008$ à $+0{,}052$ bit), contre **$k^* = 3$** pour **5/5** générateurs/chiffrements verbeux (`Naibbe`, `Timm`, `Fabriquer4`, `Fabriquer7`, $\Delta = -0{,}054$ à $-0{,}007$) et **$k^* = 4$** pour **6/6** langues naturelles ($\Delta(h_2 \to h_4) = -0{,}339$ à $-0{,}536$ bit). En parallèle, l'écart $L \cdot h_2 - H(W)$ tombe sous **$1{,}0$ bit/mot** dans le Voynich contre **$4{,}7$ à $8{,}3$ bits/mot** dans toutes les langues naturelles.
5. **Régime hybride de la frontière inter-mots (PMI inter-espaces vs intra-mot `r = +0,57` en B, `+0,60` en A) :** Sur espaces `.` fermes uniquement, `MI_corr(dernier ; premier) = +0,2064` bit ($Z = 266{,}9$) en B — encore `+0,1258` bit ($Z = 7{,}0$) entre paires d'hapax — puis s'effondre à **zéro exact** à travers un saut de ligne (`+0,0047` bit, $Z = 0{,}9$). Une moitié de ce signal reflète des **coupures variables à l'intérieur de composés** (`-r → a-`, `-l → k-`, `-l → s-`, fortement positifs *aussi* en intra-mot), l'autre un **véritable couplage de frontière** (`-y → q-`, `-y → r-`, `-n → c-`, interdiction quasi totale de `-n → r-` : `1` observé pour `48,6` attendus).

### Tableau maître de classification des constats

| # | Constat | Classification | Portée / impact |
|---|---|---|---|
| **C1** | **Mur markovien d'ordre 2 ($k^* = 2$) & densité lexicale ($L\cdot h_2 - H(W) < 1$ bit/mot)** | **Lacune évidente à combler** | Séparation sans recouvrement entre Voynich (10/10), générateurs/Naibbe (5/5, $k^*=3$) et langues naturelles (6/6, $k^*=4$). Contraint tout modèle crédible (chiffrement combinatoire, sténographie syllabique ou générateur). |
| **C2** | **Double physique de la ligne & du paragraphe (`pos +1` $Z=-8{,}57$, `r_within = -0,743`, `para_last` `5,53` vs `4,46` car., `para_top` intérieur `p/f = 18%`)** | **Lacune évidente à combler** | Invalide les modèles « premier mot seul » (S79, R8/R8B) et le simple retour à la ligne physique ; impose une génération/rédaction sensible à la fois à la marge droite *et* au rôle structurel de la ligne dans le paragraphe. |
| **C3** | **Régime hybride des frontières inter-mots (`MI = +0,206` en ligne vs `0,005` en saut de ligne ; `r(PMI_inter, PMI_intra) = +0,57/+0,60` ; `-n → r- = 0,02×`)** | **Solution candidate** *(pour la structure de segmentation & la modélisation — PAS un déchiffrement)* | Explique simultanément la chute de MI aux sauts de ligne, l'explosion de MI sur `,` (`+0,56` bit), et le fait que `Fabriquer4/7`, `Timm` et `Naibbe` échouent sur les transitions interdites/préférentielles. Ouvre une piste directe de re-segmentation morphologique/combinatoire testable. |
| **C4** | **Sous-dispersion binomiale des longueurs de mots (`Fano = 0,62` brut / `0,50` composé, `skew ≈ 0`) + compensation active autour du gallows (`r = -0,45` sur types uniques)** | **Lacune évidente à combler** | Réfute la queue markovienne de `Fabriquer4/7` (`Fano = 0,87–0,93`, `skew = +0,38/+0,46`) et distingue Voynich de Naibbe (`r = -0,097`). Impose un gabarit à nombre de cases borné ou une régulation active de longueur. |
| **C5** | **Invalidation de l'écho vertical adjacent (`d_line = 1` ≤ `d_line = 2..3`) et du test 2D `Nearest-X` vs `Same-J`** | **Piste faible / fausse piste** *(pour `R["haut"]` / copie verticale de la ligne précédente)* | Démontre que `meme_colonne` (`batterie.py:95`) est un artefact du gradient horizontal de ligne + topic du paragraphe ; invalide le mécanisme `R["haut"]` de S79. |
| **C6** | **7 bugs/biais silencieux de parsing (en-tête `#Properties` de Timm dans 7 scripts, pontage des `None`/`<->`, `=P0`/`=Pt`, `<@H=...>` sur `f115r`, `<~>` sur `f34r`, virgules `,`, `h2` sans `$`)** | **Lacune évidente à combler** | Fausse les benchmarks Timm de S77/S78/S79/S83, décale les métriques d'ordre et de début de ligne en A jusqu'à +19 %, et fait varier `part_mots_uniques` de `+3,8` pts selon le traitement de `,`. |
| **C7** | **Désintrication Main × Section (`$H × $I`) et burstiness Montemurro–Zanette (`+0,181` bit en B vs `+0,030` dans `Fabriquer7`, `-0,001` dans `Naibbe`, `+0,323` dans `Timm`)** | **Lacune évidente à combler** | Cahier M (Main 2 Biologique, `9,34` bits/mot, `q- = 24,9%`) est un outlier extrême noyé dans « Currier B » ; aucun générateur du dépôt ne reproduit la structure multi-échelles inter-folios. |
| **C8** | **Périodicité cryptanalytique $IC(d)$ ($d = 2\ldots 50$) et chiffrement polyalphabétique / transposition / grille** | **Piste faible / fausse piste** | Les pics à $d = 6, 12$ disparaissent presque entièrement sous brassage intra-ligne (`diff = +0,0012` à $d = 12$) ; aucune période de clé $p \in [2, 50]$. |
| **C9** | **Sur-similarité lexicale des bifeuillets conjugués à main et cahier constants** | **Piste faible / fausse piste** | Une fois main et cahier fixés, l'écart tombe à `+0,0195` (Welch $t = +1{,}19$, non significatif) : l'effet brut provient de l'alternance des mains/langues de Currier par bifeuillet. |

---

## 1. Objectif 1 : Inventaire des corpus/transcriptions et audit du parsing

### 1.1 Inventaire exact des transcriptions et témoins présents dans le dépôt

Sur les **8 éditions IVTFF** répertoriées dans `/agent/repos/voynich-research/sources/ivtff.csv`, **seules 2 sont physiquement présentes** dans Git (les 6 autres — `CD2a-n.txt` Currier, `FG2a-n.txt` FSG, `GC2a-n.txt` v101, `RF1b-e.txt`, `RF1b-er.txt`, `VT0e-n.txt` — sont en `opt_in_https`, absentes du dépôt). Les deux fichiers présents sont dupliqués à l'octet près dans 6 dossiers de phases (`voynich_20261028/data/`, `voynich_phase8/data/`, `voynich_phase14/data/`, `voynich_phase15/data/`, `voynich_phase16/data/`, `voynich_phase17/data/`) :

| Fichier canonique | Octets | SHA-256 (12 car.) | En-tête IVTFF | Folios | Loci | Types de locus | `[a:b]` | `{...}` | `@nnn;` | `,` (douteux) | `.` (fermes) | `'` | `<!...>` | `<->` | `<~>` |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `/agent/repos/voynich-research/voynich_20261028/data/ZL3b-n.txt` | 411 671 | `bf5b6d4ac1e3` | `#=IVTFF Eva- 2.0 M 5` | 227 | 5 385 | 50 | 817 | 446 | 178 | 2 748 | 30 129 | 104 | 863 | 758 | 6 |
| `/agent/repos/voynich-research/voynich_20261028/data/IT2a-n.txt` | 342 104 | `7f27a8b0feed` | `#=IVTFF EvaT 2.0 M 3` | 225 | 5 215 | 47 | 0 | 0 | 0 | 0 | 31 537 | 0 | 0 | 875 | 0 |

**Contrôles/témoins locaux présents dans le dépôt :**
- Latin naturel : `/agent/repos/voynich-research/voynich_20261028/controls/input/nathist_book16.txt` (Pline, Livre XVI, 8 998 mots), `/agent/repos/voynich-research/voynich_phase28/data/source_texts/latin.txt` (Apulée, >23 000 mots).
- Langues modernes : `/agent/repos/voynich-research/voynich_phase28/data/source_texts/italian.txt` (Manzoni), `/agent/repos/voynich-research/voynich_phase24/sources/austen_1342.txt` (Austen), `/agent/repos/voynich-research/voynich_phase37/sources/cervantes.txt` (Cervantès), `/agent/repos/voynich-research/voynich_phase37/sources/verne.txt` (Verne).
- Témoins chiffrés / synthétiques : `/agent/repos/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt` (chiffrement verbeux homophonique Naibbe sur Pline, 34 809 mots), `/agent/repos/voynich-research/voynich_phase6/data/timm_generated_text.txt` (sortie Java Timm & Schinner, 1 200 lignes de données + **35 lignes d'en-tête `#Properties`**).

**Trois limites structurelles des métadonnées IVTFF souvent ignorées :**
1. **Non-indépendance des métadonnées ZL / IT :** Sur les 225 folios communs (`IT2a` omet `f116v` et `fRos`), **0 en-tête de métadonnées (`$L`, `$H`, `$Q`, `$I`, `$B`) diffère** entre `ZL3b` et `IT2a`. IT2a ne vérifie donc pas indépendamment les strates de Currier ou de Davis.
2. **Couverture incomplète de `$L` :** `ZL3b` attribue `$L=A` à 114 folios et `$L=B` à 83 folios ; **30 folios n'ont aucun `$L`**, dont **10 folios portant 95 lignes de prose `P`** (`f65v` Herbier Main 3 + toute la prose astronomique/cosmologique de Main 4 : `f67r1, f67r2, f67v2, f68r1, f68r2, f68v2, f68v3, f69r, f70r2` — soit 547 mots de prose systématiquement écartés par les scripts filtrant sur `$L in {A, B}`).
3. **Basculement de main intra-page sur `f115r` :** L'en-tête déclare `$H=@`, avec balises en ligne `<@H=2>` (ligne 1, 12 lignes, 128 mots) et `<@H=3>` (ligne 13, 33 lignes, 331 mots).

### 1.2 Audit des 162 scripts lisant l'IVTFF : 7 bugs et biais silencieux quantifiés

| Bug / Biais | Fichiers et lignes exacts touchés | Mécanisme silencieux | Impact quantifié (avant → après correction) | Gravité |
|---|---|---|---|---|
| **B1. En-tête `#Properties` de Timm ingéré comme mots Voynich** | 7 scripts : `research/2026-12-08-message-ou-generateur/executer.py:43`, `mesures.py:98`, `research/2026-12-16-repertoire/repetition.py:48`, `research/2026-12-17-roues-combinatoires/roues.py:56`, `research/2026-12-18-listes-et-nombres/listes.py:95`, `research/2026-12-19-fabrication/batterie.py:107`, `research/2027-01-02-signes-interchangeables/fusion.py:84` | `open(...timm_generated_text.txt)` ne filtre pas `not l.startswith("#")`. `batterie.py` injecte **70 tokens parasites** (`#Properties`, `#text.lines_to_create=1200`, etc.) ; `fusion.py` injecte **15 mots `[a-z]+`** dont `token`, `tokens`, `of`, `of`, `of` + la ligne initiale `#text.initial_line=pchal shal shorchdy...` ! S76 avait corrigé l'erreur en erratum, mais S77, S78, S79 et S83 ont conservé le bug. | Dans `batterie.py` sur Timm : `repetition` `0,883 → 0,939` (`+0,056`), `entropie_signe_suivant_bits` `2,200 → 2,138` (`-0,062` bit), `debut_de_ligne_bits` `0,0700 → 0,0623`, `longueur_moyenne` `4,760 → 4,705`. | **Haute** (fausse directement les tableaux de référence Timm de S77–S79 & S83) |
| **B2. Pontage d'adjacence et glissement des bords de ligne** | `research/2026-12-08-message-ou-generateur/commun.py`, `research/2026-12-19-fabrication/batterie.py:71`, `fabriquer4.py:18-19`, `research/2026-12-26-debuts-de-ligne/debuts.py`, `research/2027-01-02-signes-interchangeables/fusion.py:45` | `<->` (742 coupures par dessin en prose A/B ZL, 769 en IT) est remplacé par un espace ordinaire, et `[w for w in l if w]` supprime les tokens `None` (`?`, `@nnn;`, et 88 mots à apostrophe `'`). Cela : (i) crée 591 fausses paires adjacentes en A et 304 en B ; (ii) décale les colonnes `j` ; (iii) promeut `l[1]` en faux début de ligne sur **66 lignes** (36 A, 30 B) et `l[-2]` en fausse fin sur **50 lignes** (18 A, 32 B). | À pages strictement identiques (114 pages A, 83 pages B) : en ZL A, `in_pairs` `9 637 → 9 046` (`-6,1%`), `rep_in` `1,9049 → 1,9653`, `start_JSD` `0,1340 → 0,1440` (`+7,5%`), `vert_exact` `0,975% → 0,935%` ; dans `batterie.py` (effet combiné B2+B3) : `sens_ordre_des_mots_ecart` ZL A `0,1737 → 0,2057` (`+18%`), IT A `0,1796 → 0,2137` (`+19%`), `debut_de_ligne_bits` ZL A `0,1293 → 0,1411` (`+9%`). | **Moyenne–Haute** (biais systématique de 5–19 % en Currier A) |
| **B3. Mauvais découpage des continuations `=P0` et `=Pt`** | `commun.py`, `batterie.py`, `debuts.py`, `fabriquer4.py` (traitent `=` comme nouvelle ligne) ; `research/2026-12-20-round-7/two_constraints.py:79-83` (exclut tout `=P0`, `=Pt`, `+Pb`, `@Pb`, `+P1`, `+Pc`, `+Pr`) | Selon la norme IVTFF 2.0.1 (`voynich_20261028/data/IVTFF_format.txt:751, 777`), `=` poursuit la **même ligne visuelle** (46 loci en prose A/B : 36 A, 10 B, dont 10 `=Pt` justifiés à droite comme `f1r.6, 10, 21, 28`). Traiter `=P*` comme nouvelle ligne fabrique de faux débuts de ligne. | En ZL A, `start_JSD` passe encore de `0,1440 → 0,1443` et `end_JSD` `0,0850 → 0,0857` (et 9 fausses frontières de ligne supprimées dans les 114 pages de `batterie.py`). | **Faible–Moyenne** |
| **B4. Traitement silencieux des virgules douteuses `,` (2 748 en ZL vs 0 en IT)** | `commun.py`, `batterie.py`, `fabriquer4.py`, `inventory.py:46` (séparent toujours `,` en espace) ; à l'inverse `IT2a` a figé ses propres décisions sans marquer `,` | Comme le démontre notre § 2.4, les paires séparées par `,` dans ZL ont une `MI_corr(last; first) = +0,5609` bit ($Z = 85{,}6$) et `LevSim = 0,120` (moitié des `.` fermes `0,240`) : une large proportion de `,` sont des **faux découpages intra-mots**. | Basculer `commas=split` → `commas=join` dans ZL B fait bondir les métriques lexicales centrales de S79/S82 : `part_mots_uniques` `0,6781 → 0,7157` (**`+3,8` pts**), `types_par_mot` `0,2067 → 0,2514` (**`+22%`**), `longueur_moyenne` `5,088 → 5,473`, `repetition` `1,334 → 1,538` (**`+15%`**). | **Très haute** (sensibilité majeure des métriques de vocabulaire S79/S82) |
| **B5. 61 scripts lisant `$H` ignorent `<@H=2>` / `<@H=3>` sur `f115r`** | Dont explicitement `research/2026-12-20-round-7/two_constraints.py:93-94, 104` (`re.sub(r'<(?:%|\$|@[^>]*)>','',a)` détruit `<@H=...>`) | Toutes les 45 lignes de `f115r` basculent dans `hand='?'` au lieu de 12 lignes Main 2 et 33 lignes Main 3. Or notre § 2.6 montre que L1–12 (`q- = 31,2%`, `-edy = 21,1%`) et L13–45 (`q- = 22,4%`, `-edy = 13,3%`) divergent réellement. | Perte de 459 mots classés en Main 2/3 dans Round 7 et dans 60 autres scripts. | **Moyenne** |
| **B6. `<~>` non géré dans 12 scripts, dont Round 8 / 8B `inventory.py:45`** | `research/2026-12-20-round-8/inventory.py:45` (`re.sub(r"<[^>]*>", lambda m: "._." if m[0] == "<->" else "", ...)`) | `<~>` est effacé au lieu de séparer les mots, ce qui colle 4 paires de mots en tokens chimériques sur **Currier B** (`f34r.4` : `chckhyoltchedy`, `f34r.5` : `arykeed`, `f34r.6` : `chesydaiin`, `f34r.8` : `checkhyys`). | **Vérification honnête :** après correction `zl.replace("<~>", " ")`, `INV.pairs(INV.inventory(...))` retourne exactement **75 paires éligibles contre 75 (`identical=True`)**. Le bug est réel dans le code mais **n'affecte pas** les 43 paires historiques de R8B. | **Faible** (bug prouvé, impact nul sur R8/R8B) |
| **B7. `h2` de `batterie.py:79-81` omet la fin de mot `$` + asymétrie `[a:b]` et regex `f\d+[rv]`** | `batterie.py:79-81` (`s = "^" + w` sans `$`) ; `commun.py` (choix systématique du 1er choix de `[a:b]` : `[o:a]` 89 vs `[a:o]` 50, `[s:r]` 55 vs `[r:s]` 35, 155 crochets imbriqués) ; 16 scripts (`two_constraints.py:56`) omettent `fRos` | L'absence de `$` dans `batterie.py` exclut la prédiction de fin de mot (qui est très contrainte en Voynich), gonflant artificiellement `h2`. Les 88 mots à apostrophe `'` en ZL (0 en IT) sont détruits en `None` alors que `{...}` (385 ligatures en prose A/B) sont aplaties en EVA brut. | Sur ZL B, `h1` avec `^/$` = `1,996` bit vs `2,176` bit sans `$` (**`+0,180` bit d'inflation** dans `batterie.py`). | **Moyenne** (fausse les comparaisons directes d'entropie avec la littérature) |

---

## 2. Objectif 2 : Vérification et approfondissement des anomalies statistiques et cryptanalytiques

### 2.1 Entropie conditionnelle ($h_1\ldots h_5$), mur markovien d'ordre 2 et densité lexicale

Les études antérieures du dépôt (S68, S79, S80, S97) mesurent surtout $h_1$ ou $h_2$ plug-in (biaisé à la baisse à petit $N$) en ASCII EVA brut. Nous avons calculé : (i) les entropies plug-in avec bornes `^` et `$` en EVA brut, glyphes composés (`cth/ckh/cph/cfh/ch/sh/eee/ee/iii/ii`) et super-glyphes (`+qo/aiin/iin`), (ii) l'entropie croisée hors-échantillon par **validation croisée entrelacée 80/20 avec lissage récursif de Witten-Bell** jusqu'à l'ordre 5 à taille **strictement égalisée** ($N = 8\,500$ mots), éliminant à la fois le biais de taille d'échantillon et la dérive de section entre début et fin du manuscrit, et (iii) le ratio entre l'entropie de mot $H(W)$ et le coût phonotactique $L \cdot h_2$ (`bits/w`).

| Corpus | Mode | $H(W)$ (bits) | `bits/w` ($h_2$) | Écart $L h_2 - H(W)$ | WB $h_1$ | WB $h_2$ | WB $h_3$ | WB $h_4$ | WB $h_5$ | $\Delta(2\to 3)$ | $\Delta(2\to 4)$ | Ordre optimal $k^*$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **ZL Prose A** | brut | 9,74 | 10,99 | **1,25** | 2,170 | 1,981 | 2,006 | 2,069 | 2,146 | **+0,024** | +0,087 | **2** |
| **ZL Prose A** | composé | 9,74 | 10,78 | **1,04** | 2,429 | 2,340 | 2,392 | 2,480 | 2,572 | **+0,052** | +0,140 | **2** |
| **ZL Prose B** | brut | 9,79 | 10,76 | **0,97** | 1,968 | 1,756 | 1,770 | 1,818 | 1,876 | **+0,013** | +0,062 | **2** |
| **ZL Prose B** | composé | 9,79 | 10,58 | **0,79** | 2,116 | 1,993 | 2,032 | 2,096 | 2,165 | **+0,040** | +0,103 | **2** |
| **IT Prose A** | brut | 9,79 | 11,10 | **1,31** | 2,135 | 1,934 | 1,949 | 2,006 | 2,076 | **+0,016** | +0,072 | **2** |
| **IT Prose B** | brut | 9,85 | 10,86 | **1,01** | 1,945 | 1,738 | 1,749 | 1,792 | 1,855 | **+0,011** | +0,054 | **2** |
| **IT Prose B** | composé | 9,85 | 10,68 | **0,83** | 2,083 | 1,951 | 1,986 | 2,052 | 2,120 | **+0,035** | +0,101 | **2** |
| **ZL Main 1 (P)** | brut | 9,63 | 10,86 | **1,23** | 2,149 | 1,958 | 1,979 | 2,041 | 2,118 | **+0,020** | +0,083 | **2** |
| **ZL Main 2 (P)** | brut | 9,13 | 10,09 | **0,96** | 1,895 | 1,695 | 1,709 | 1,759 | 1,819 | **+0,014** | +0,064 | **2** |
| **ZL Main 3 (P)** | brut | 9,87 | 11,11 | **1,24** | 2,022 | 1,835 | 1,843 | 1,895 | 1,960 | **+0,008** | +0,060 | **2** |
| *Naibbe (Pline)* | brut | 10,11 | 11,22 | 1,11 | 2,074 | 1,810 | 1,756 | 1,764 | 1,802 | **-0,054** | -0,046 | **3** |
| *Naibbe (Pline)* | composé | 10,11 | 11,02 | 0,91 | 2,267 | 2,060 | 2,024 | 2,056 | 2,115 | **-0,035** | -0,004 | **3** |
| *Timm (propre)* | brut | 9,20 | 10,38 | 1,18 | 2,024 | 1,844 | 1,811 | 1,812 | 1,839 | **-0,033** | -0,031 | **3** |
| *Fabriquer4 B* | brut | 10,19 | 11,02 | 0,83 | 2,086 | 1,813 | 1,783 | 1,804 | 1,843 | **-0,031** | -0,010 | **3** |
| *Fabriquer7 B* | brut | — | — | — | 2,022 | 1,809 | 1,803 | 1,829 | 1,875 | **-0,007** | +0,019 | **3** |
| Latin (Pline 16) | brut | 10,77 | 19,10 | **8,33** | 3,374 | 2,880 | 2,490 | 2,347 | 2,355 | **-0,390** | **-0,533** | **4** |
| Latin (Apulée) | brut | 11,77 | 20,04 | **8,27** | 3,359 | 2,888 | 2,564 | 2,454 | 2,481 | **-0,324** | **-0,434** | **4** |
| Italien (Manzoni) | brut | 9,77 | 14,91 | **5,14** | 3,158 | 2,711 | 2,409 | 2,317 | 2,332 | **-0,302** | **-0,395** | **4** |
| Anglais (Austen) | brut | 8,88 | 13,69 | **4,81** | 3,290 | 2,647 | 2,220 | 2,111 | 2,118 | **-0,427** | **-0,536** | **4** |
| Espagnol (Cerv.) | brut | 9,06 | 13,74 | **4,68** | 3,112 | 2,724 | 2,467 | 2,385 | 2,402 | **-0,256** | **-0,339** | **4** |
| Français (Verne) | brut | 9,45 | 14,75 | **5,30** | 3,242 | 2,698 | 2,394 | 2,283 | 2,290 | **-0,305** | **-0,416** | **4** |

**Ce que démontre ce tableau (Classification : *Lacune évidente à combler*) :**
1. **Trois régimes sans aucun chevauchement :** Toutes les strates Voynich (10/10, même en glyphes paléographiques composés !) plafonnent à **$k^* = 2$** — au-delà d'un contexte de 2 caractères, il n'existe **aucune information prédictive généralisable** à l'intérieur des mots. À l'opposé, les 6 langues naturelles gagnent **0,34 à 0,54 bit/caractère** entre l'ordre 2 et l'ordre 4 ($k^* = 4$) grâce à la mémorisation de racines lexicales longues et clairsemées. Fait remarquable : **même les générateurs synthétiques et le chiffrement verbeux Naibbe** conservent un gain à l'ordre 3 ($k^* = 3$) parce qu'ils reposent sur un lexique/carnet de codes fini (`reserve`/`NOYAU` ou tables Naibbe) dont les séquences de 3–4 signes se répètent !
2. **Densité lexicale quasi maximale :** L'entropie de mot du Voynich ($H(W) = 9{,}74\text{–}9{,}85$ bits) égale l'italien (`9,77`) et dépasse l'anglais (`8,88`) et le français (`9,45`), mais son coût phonotactique d'ordre 2 (`10,58–10,99` bits/mot) ne dépasse $H(W)$ que de **`0,79` à `1,25` bit/mot** (contre **`4,68` à `8,33` bits/mot** en langues naturelles). Autrement dit, **90 à 93 % de l'entropie lexicale du Voynich est déjà contenue dans ses transitions locales d'ordre 2** : son vocabulaire remplit quasi densément l'espace des formes autorisées par sa grammaire de positions.
3. **Pourquoi cela a échappé au dépôt :** `batterie.py` ne mesurait que $h_2$ plug-in (sans `$`, sans validation croisée, sans ordre 3–5). S80 (`2026-12-21-formation-des-mots`) a observé que 10 % des mots simulés par 2-grammes existent dans l'autre moitié du manuscrit, mais sans formaliser le mur d'ordre $k^* = 2$ ni le contraste contre Naibbe/Fabriquer ($k^* = 3$).

---

### 2.2 Distribution des longueurs de mots, sous-dispersion binomiale, loi d'abréviation et anomalie S132

| Corpus | $N$ | Moyenne $\mu$ | Écart-type $\sigma$ | **Fano $\sigma^2/\mu$** | **Asymétrie (skew)** | Part $\le 2$ | Part $\ge 9$ | Fano composé | Zipf $\alpha$ | Heaps $\beta$ | **ZLA (tokens)** | **Corr(av, ap) gallows (types)** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **ZL Prose A** | 11 194 | 4,79 | 1,78 | **0,665** | **+0,116** | 9,9 % | **2,1 %** | **0,544** | 0,972 | 0,729 | **-0,544** | **-0,441** |
| **ZL Prose B** | 23 039 | 5,09 | 1,78 | **0,621** | **-0,015** | 9,3 % | **2,5 %** | **0,499** | 1,047 | 0,695 | **-0,427** | **-0,452** |
| **IT Prose A** | 11 081 | 4,88 | 1,73 | **0,614** | +0,180 | 8,1 % | **2,3 %** | **0,508** | 0,945 | 0,743 | **-0,526** | — |
| **IT Prose B** | 22 797 | 5,16 | 1,68 | **0,549** | +0,055 | 7,3 % | **2,4 %** | **0,441** | 1,026 | 0,683 | **-0,406** | **-0,462** |
| **ZL Étiquettes (`L*`)** | 1 159 | **5,27** | 2,06 | 0,803 | **-0,150** | 10,3 % | 4,4 % | 0,692 | 0,527 | 0,942 | -0,593 | — |
| *Naibbe (Pline)* | 34 809 | 5,25 | 1,61 | **0,493** | +0,070 | 5,5 % | 2,4 % | 0,376 | 1,047 | 0,606 | -0,341 | **-0,097** |
| *Timm (propre)* | 10 832 | 4,70 | 1,56 | 0,517 | +0,174 | 9,1 % | 0,6 % | 0,406 | 0,922 | 0,801 | -0,460 | -0,496 |
| ***Fabriquer4 B*** | 23 039 | 5,14 | **2,11** | **0,869** | **+0,384** | 10,4 % | **5,8 %** | **0,709** | **0,734** | 0,644 | **-0,606** | -0,375 |
| ***Fabriquer7 B*** | 23 039 | 4,89 | **2,13** | **0,928** | **+0,463** | — | **5,2 %** | **0,747** | — | — | — | -0,346 |
| Latin (Apulée) | 23 000 | 6,08 | 2,65 | **1,158** | +0,304 | 10,7 % | 18,3 % | — | 0,793 | 0,817 | **-0,740** | — |
| Italien (Manzoni) | 23 000 | 4,63 | 2,73 | **1,609** | +0,735 | 27,1 % | 9,7 % | — | 0,966 | 0,716 | **-0,803** | — |
| Anglais (Austen) | 23 000 | 4,34 | 2,40 | **1,327** | +1,066 | 23,3 % | 7,7 % | — | 1,078 | 0,641 | **-0,739** | — |
| Français (Verne) | 23 000 | 4,59 | 2,80 | **1,711** | +0,860 | 30,9 % | 10,3 % | — | 1,070 | 0,697 | **-0,750** | — |

**Trois résultats majeurs (Classification : *Lacune évidente à combler*) :**
1. **Échec structurel de la queue markovienne de `Fabriquer4` et `Fabriquer7` :** Alors que toutes les langues naturelles sont **sur-dispersées** (`Fano = 1,16–1,71`, forte asymétrie droite `+0,30` à `+1,07`), le Voynich est **fortement sous-dispersé (quasi binomial)** (`Fano = 0,55–0,67` brut, `0,44–0,54` en glyphes composés) et presque parfaitement **symétrique** (`skew = -0,015` en ZL B, `-0,017` en Mains 2 et 3). Or `fabriquer4.py:31-39` engendre les mots neufs (`mot_neuf`) par une chaîne de Markov d'ordre 2, qui possède par nature une queue géométrique droite : `Fabriquer4_B` monte à `Fano = 0,869`, `skew = +0,384` et `>=9 car. = 5,8%` (plus du double du Voynich !), et **`Fabriquer7_B` (pourtant la version « améliorée » de S79) aggrave le défaut** (`Fano = 0,928`, `skew = +0,463`). `batterie.py` n'a jamais détecté cette divergence car elle ne mesurait que la moyenne (`longueur_moyenne`).
2. **Compensation active préfixe/suffixe autour du premier gallows (`k/t/p/f`) :** Sur les **types uniques** (éliminant l'effet de quelques mots très fréquents), la corrélation entre la longueur *avant* et la longueur *après* le premier gallows vaut **`r = -0,4519`** en ZL B ($N = 3\,154$ types), **`-0,4616`** en IT B et **`-0,4409`** en ZL A (et `-0,335` en tokens). En revanche, **Naibbe** — qui obtient pourtant un Fano de `0,493` via sa table fixe préfixe+suffixe — n'affiche que **`r = -0,0972`** (près de 5× plus faible !). Dans le Voynich, un préfixe long appelle activement un suffixe court (et inversement), comme dans un gabarit à budget de longueur fixe ou une écriture à abréviations compensées.
3. **Affaiblissement de la loi d'abréviation de Zipf (`ZLA_tok`) et décomposition de l'anomalie S132 (`e^n` vs `-dy/-y`) :** En langues naturelles, `corr(len, log freq)` pondérée par tokens vaut `-0,70` à `-0,80` (les mots grammaticaux ultra-fréquents ont 1–3 lettres). En Voynich B elle chute de moitié à **`-0,427`** (`-0,381` en Main 2) parce que les mots les plus fréquents (`qokeedy`, `qokedy`, `qokeey`, `chedy`, `shedy`, `daiin`) mesurent **5 à 7 caractères**. Quant à l'anomalie de **S132** (`research/2026-12-15-racines-et-table/RAPPORT.md`), nous confirmons que le taux de `-dy` chute de `68,0%` (`e^1`, $N=4\,139$) à `48,6%` (`e^2`, $N=2\,277$) et `29,0%` (`e^3`, $N=176$) **et persiste à toute longueur de préfixe fixée** (`pref_len = 1..4` : chute constante de `-20` à `-25` points !), mais **s'inverse à longueur totale fixée `L = 7`** (`e^1 : 63,1%` vs `e^2 : 88,1%`, porté par le gabarit `qokeedy` de 7 car. face à `qokedy`/`qokeey` de 6 car.). Le phénomène S132 est donc bien couplé à un système de gabarits de longueur privilégiés (`L = 5, 6, 7`).

---

### 2.3 Physique des frontières de ligne et de paragraphe : 4 constats réfutant les modèles « premier mot seul »

#### A. Le débordement au 2e mot de ligne (`pos +1`) et le gradient interne continu (`Q1 → Q4`)

Sur les lignes continues pures non finales de paragraphe ($\ge 7$ mots, sans `<->`, $N = 1\,554$ en ZL B, $N = 454$ en ZL A), le profil positionnel révèle que **l'anomalie de début de ligne ne s'arrête pas au mot `+0`** :

| Position (ZL B) | $N$ | Long. | Hapax % | `q-` % | `o-` % | `d/y/s-` % | `gal0` % | **`anyG` %** | `p/f` % | `-y` % | `-m/g` % | `-n` % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `+0` (1er mot) | 1 554 | 5,66 | 27,2 | 13,4 | 9,3 | **43,2** | 28,8 | 53,5 | 17,0 | 36,6 | 0,3 | 22,5 |
| **`+1` (2e mot)** | 1 554 | **5,08** | 10,8 | **17,2** | 20,7 | **25,9** | 5,0 | **44,9** | 2,7 | 46,7 | 0,2 | 14,2 |
| `+2` (3e mot) | 1 554 | 5,31 | 12,0 | **25,2** | 20,5 | **19,6** | 6,2 | **57,9** | 4,2 | 50,3 | 0,3 | 17,5 |
| `+3` | 1 554 | 5,27 | 10,7 | 24,3 | 23,6 | 18,7 | 5,1 | 58,4 | 4,2 | 49,5 | 0,2 | 16,1 |
| `-3` | 1 554 | 5,05 | 10,7 | 20,5 | 25,7 | 17,4 | 7,1 | 59,7 | 6,2 | 44,5 | 0,6 | 16,1 |
| `-2` (avant-dern.) | 1 554 | 5,10 | 12,0 | 18,7 | 23,9 | 16,7 | 7,7 | 60,0 | 6,0 | 45,1 | **1,6** | 19,9 |
| `-1` (dernier) | 1 554 | **4,57** | 24,3 | **11,7** | **26,8** | 19,3 | 4,7 | **41,8** | 5,8 | 39,4 | **22,5** | 9,9 |

**Test causal direct contre Round 8/8B et S79 (`fabriquer4.py:78-88` qui n'édite que `j == 0`) :** Pour vérifier si l'anomalie en `pos +1` n'est qu'un écho bigramme induit par `w[0]`, nous avons restreint aux lignes purement intérieures de paragraphe (`para_L1`, `para_mid`, excluant la 1re et la dernière ligne) et comparé `w[1]` à `w[j]` ($j \ge 2$) **conditionné sur exactement le même mot précédent `w[0] = a`** (permutation exacte sur 500 tirages, $N = 694$ paires appariées en ZL B, $N = 156$ en ZL A) :
- **ZL Currier B :** `any_gallows` observé = **`37,32%`** contre **`52,12%`** attendu sachant le `w[0]` exact (**`-14,80` pts, $Z = -8{,}57$**) ; `d/y/s-initial` = **`26,95%`** contre **`19,75%`** (**`+7,19` pts, $Z = +4{,}98$**). En revanche, la baisse de `q-` en B est expliquée par la finale de `w[0]` (`Z = -1,17`).
- **ZL Currier A :** `q-initial` = **`5,77%`** vs **`13,22%`** (**$Z = -2{,}84$**) ; `any_gallows` = **`39,10%`** vs **`48,12%`** (**$Z = -2{,}43$**).
- De plus, en **excluant strictement** `w[0]` et `w[-1]`, les 4 quartiles intérieurs (`Q1 → Q4`, $N = 13\,468$ mots en ZL B) exhibent un **gradient gauche-droite continu** : `d/y/s-` décroît (`22,3% → 18,6% → 18,3% → 17,0%`), `o-` croît (`20,8% → 22,5% → 24,6% → 24,5%`), `q-` décroît de `+2 (25,2%)` à `-2 (18,7%)`, et `-m/g` croît dès `Q4` (`0,2% → 0,4% → 0,5% → 1,0% → -2: 1,6% → -1: 22,5%`).

**Conséquence directe :** L'hypothèse de Round 8 / Round 8B selon laquelle un simple « mécanisme d'édition du premier mot » suffirait à résumer la physique de début de ligne est **structurellement incomplète** : la position `+1` et le profil interne entier de la ligne obéissent à des contraintes positionnelles propres (idem en IT2a).

#### B. Couplage intra-folio longueur de ligne × longueur de mot ET allongement de fin de paragraphe (`para_last`)

| Mesure (lignes P0 continues pures, non finales, $\ge 5$ mots) | ZL B ($N=1\,576$) | IT B ($N=1\,689$) | *Fabriquer4 B* | *Fabriquer7 B* | *Voynich B brassé (wrap 65 car.)* | *Latin Apulée (wrap 65 car.)* |
|---|---:|---:|---:|---:|---:|---:|
| **`r_within(mots/ligne, long. moy. mot)`** | **`-0,7429`** | `-0,3549` *(brut)* | **`-0,0021`** | **`-0,0091`** | `-0,9269` | `-0,9287` |
| **`r_within(car. avant dernier, long. dernier)`** | **`-0,3729`** | `-0,1184` *(brut)* | **`+0,0229`** | **`+0,0153`** | `-0,6385` | `-0,6886` |
| **$\Delta$ longueur dernier mot (`last - int`)** | **`-0,55` car.** | **`-0,60` car.** | — | — | **`+0,06` car.** | **`+0,08` car.** |

1. **Preuve d'une régulation physique de largeur manquée par `Fabriquer4/7` :** À l'intérieur d'un même folio (éliminant la variation de largeur entre cahiers), le nombre de mots par ligne et la longueur moyenne des mots sont corrélés à **`r = -0,7429`** (et la longueur du dernier mot à la place déjà occupée à **`r = -0,3729`**). `Fabriquer4_B` et `Fabriquer7_B` affichent `r ≈ 0,00` parce qu'ils recopient le nombre de mots par ligne `mep` sans réguler la largeur physique en caractères.
2. **Preuve qu'un simple retour à la ligne physique NE suffit PAS non plus :** Un retour à la ligne glouton à 65 caractères sur du Voynich B brassé donne un dernier mot **légèrement plus long** (`+0,06` car.), jamais plus court de `-0,55` car. ! Surtout, la comparaison entre **fin de ligne ordinaire** (`para_L1`/`para_mid`) et **fin de paragraphe** (`para_last`, $N = 471$ en ZL B, $N = 229$ en ZL A) révèle un **contraste massif indépendant de la longueur physique de la ligne** :
   - **Fin de ligne ordinaire (ZL B) :** `len = 4,46–4,47` car., `-m/g = 21,6–24,6%`, `-y = 38,2–40,3%` — et même sur des lignes ordinaires *plus courtes* de `>5` car. que la médiane du folio ($N=212$), `len = 4,69` et `-m/g = 16,0%`.
   - **Dernier mot de paragraphe (`para_last`, ZL B) :** **`len = 5,53` car. (`+1,07` car. plus long !)**, **`-m/g` divisé par 3 (`8,5%`)**, **`-y = 50,3%`** — et ce résultat est **identique quelle que soit la largeur de la ligne finale** : `<30` car. (`N=123` : `len = 5,50`, `-mg = 9,8%`), `30–49` car. (`N=239` : `len = 5,56`, `-mg = 6,7%`), `>=50` car. (`N=109` : **`len = 5,51`**, `-mg = 11,0%`) ! Même effet en ZL A (`5,41` vs `4,41–4,69`) et en IT B (`5,51` vs `4,35–4,40`). (Note : S141 `fin-des-recettes` avait étudié `chedy` et `-y` dans le cahier 20, sans relever ni modéliser cet allongement systématique de `+1,0` caractère ni la chute de `-m/g` à l'échelle de tout le manuscrit.)

#### C. Première ligne de paragraphe (`para_top_L0`) et étiquettes isolées (`L*`)

- **Enrichissement 16× de `p/f` sur tous les mots *intérieurs* de la 1re ligne de paragraphe :** En ZL B, `p/f` vaut `18,1%` sur les mots intérieurs (`N=3\,820`) et `19,0%` sur le dernier mot (`N=473`) de `para_top_L0`, contre **`1,1–1,2%`** sur toutes les lignes suivantes (`para_L1`, `para_mid`, `para_last`) ; en ZL A, **`20,6%`** (`N=1\,443`) contre **`1,0–1,4%`** (avec doublement du taux d'hapax : `20,0%` vs `8,3%` en B, `26,3%` vs `13,3%` en A, et allongement de `+0,45` car.). **S146** (`research/2026-12-15-blanc-au-dessus/RAPPORT.md`) a établi dans le cahier 20 que ce phénomène suit l'espace blanc laissé au-dessus par la fin du paragraphe précédent — mais **S79 (`fabriquer4..7`) n'a jamais intégré cet effet**, se contentant d'ajouter un signe orné sur le seul mot `j == 0`.
- **Signature des étiquettes (`L*`) :** Les 859 étiquettes mono-mot de `ZL3b` ont un profil distinct de la prose (`len = 5,62`, **`o- = 59,5%`**, **`q- = 1,4%`**, `anyG = 66,0%`, `p/f = 12,5%`, `bits/w(h2) = 12,99`, asymétrie négative `-0,150`). Surtout, les **étiquettes multi-mots** (`N = 132`) reproduisent en miniature la **même transition morphologique début → fin de ligne** : 1er mot (`o- = 56,8%`, `anyG = 65,9%`, `-y = 23,5%`, `-mg = 0,8%`, `-lr = 43,2%`) → dernier mot (`o- = 24,1%`, `anyG = 30,1%`, `-y = 45,1%`, `-mg = 12,0%`, `-lr = 25,6%`). La contrainte de bord s'applique donc jusqu'aux segments de 2 mots !

---

### 2.4 Discontinuité de frontière et régime hybride de la PMI inter-espaces (**Solution candidate** pour la segmentation/modélisation)

C'est l'un des constats quantitatifs les plus nets et les plus porteurs de l'audit. Nous avons séparé strictement les 5 types physiques de frontières entre mots consécutifs et mesuré l'information mutuelle `MI(dernier caractère du mot i ; premier caractère du mot i+1)` corrigée par 50 permutations exactes (`MI_corr`, $Z_{\text{perm}}$) :

| Type de frontière / Témoin | $N_{\text{paires}}$ | Rép. exacte | LevSim | `MI_raw` | **`MI_corr` (bits)** | **$Z_{\text{perm}}$** |
|---|---:|---:|---:|---:|---:|---:|
| **ZL B — intra-ligne `.` ferme (TOUT)** | 18 644 | 0,96 % | 0,2404 | 0,2150 | **`+0,2064`** | **266,9** |
| **ZL B — `.` ferme (paires types uniques)** | 15 774 | — | — | 0,1746 | **`+0,1641`** | **154,5** |
| **ZL B — `.` ferme (les 2 mots `len >= 3`)** | 16 068 | — | — | 0,1918 | **`+0,1825`** | **215,7** |
| **ZL B — `.` ferme (les 2 mots `freq <= 3`)** | 979 | — | — | 0,2409 | **`+0,1210`** | **12,9** |
| **ZL B — `.` ferme (les 2 mots HAPAX `freq=1`)** | 410 | — | — | 0,3560 | **`+0,1258`** | **7,0** |
| **ZL B — intra-ligne `,` douteux** | 1 614 | 0,31 % | **0,1203** | 0,6505 | **`+0,5609`** | **85,6** |
| **ZL B — à travers dessin `<->`** | 219 | 1,37 % | 0,1946 | 0,3341 | `+0,0992` | 3,1 |
| **ZL B — SAUT DE LIGNE (même paragraphe)** | 1 951 | **0,21 %** | **0,1807** | 0,0501 | **`+0,0047`** | **0,9** *(nul !)* |
| **ZL B — SAUT DE PARAGRAPHE (même page)** | 387 | 0,00 % | 0,2282 | 0,1449 | `+0,0256` | 1,6 *(nul !)* |
| **ZL A — intra-ligne `.` ferme** | 8 257 | 1,08 % | 0,2430 | 0,1176 | **`+0,0979`** | **68,1** |
| **ZL A — intra-ligne `,` douteux** | 789 | 0,38 % | 0,1493 | 0,6134 | **`+0,4498`** | **34,4** |
| **ZL A — à travers dessin `<->`** | 512 | 0,59 % | 0,2037 | 0,1399 | **`+0,0061`** | **0,4** *(nul !)* |
| **ZL A — SAUT DE LIGNE** | 1 280 | **0,16 %** | 0,1874 | 0,0731 | **`+0,0063`** | **0,9** *(nul !)* |
| **IT B — intra-ligne `.` ferme** | 20 093 | 0,92 % | 0,2361 | 0,2374 | **`+0,2296`** | **305,2** |
| **IT B — SAUT DE LIGNE** | 1 969 | 0,20 % | 0,1829 | 0,0552 | `+0,0102` | 2,3 |
| *Fabriquer4 B* (intra / saut de ligne) | 20 562 / 2 476 | — | — | 0,2017 / 0,0436 | `+0,1945` / `+0,0040` | 293,0 / 1,0 |
| *Fabriquer7 B* (intra / saut de ligne) | 20 562 / 2 476 | — | — | 0,1188 / 0,0377 | `+0,1110` / `-0,0048` | 176,9 / -1,0 |
| *Timm (propre)* (intra / saut de ligne) | 9 632 / 1 199 | — | — | 0,0239 / 0,0474 | **`+0,0135`** / `-0,0046` | 11,9 / -0,6 |
| *Naibbe (Pline)* (consécutifs) | 34 808 | — | — | 0,0059 | **`+0,0025`** | 6,8 |
| Latin / Italien / Anglais (consécutifs) | 19 999 | — | — | 0,076–0,089 | `+0,065` à `+0,078` | 70–94 |

**Quatre découvertes décisives dans ce tableau :**
1. **Productivité sur les mots jamais répétés :** Même quand les **deux mots sont des hapax (`freq = 1`)** sur des espaces `.` fermes, `MI_corr = +0,1258` bit ($Z = 7{,}0$). La règle inter-espaces ne vient donc pas de quelques bigrammes figés, elle est **activement productive** sur des mots rares.
2. **Effondrement total aux sauts de ligne (et aux dessins `<->` en A) :** `MI_corr` tombe de `+0,2064` ($Z=267$) à **`+0,0047` ($Z=0{,}9$)** en B et de `+0,0979` ($Z=68$) à **`+0,0063` ($Z=0{,}9$)** en A, tandis que la répétition exacte est divisée par 5–7 (`0,96% → 0,21%` en B, `1,08% → 0,16%` en A). En Currier A, même un **dessin au milieu d'une ligne (`<->`, $N=512$)** coupe complètement la MI (`+0,0061`, $Z = 0{,}4$) !
3. **Échec massif de `Fabriquer4_B`, `Fabriquer7_B`, `Timm` et `Naibbe` sur la matrice de PMI détaillée (`len >= 3` des deux côtés) :**

| Paire `fin → déb.` | ZL B (obs / att.) | **Ratio ZL B** | *Fabriquer4 B* | *Fabriquer7 B* | Exemples réels ZL B (`.` fermes) |
|---|---:|---:|---:|---:|---|
| **`-r → a-`** | 235 / 58,9 | **`3,99×`** | 1,15× | 1,22× | `dar.aiin` (5), `lor.aiin` (5), `sar.ain` (4), `char.aiin` (3) |
| **`-l → k-`** | 104 / 41,8 | **`2,49×`** | 0,96× | 1,26× | `shol.kedy` (3), `cheol.kaiin` (2), `chol.keedy` (2) |
| **`-l → t-`** | 57 / 30,3 | **`1,88×`** | 1,05× | 0,89× | `ol/shol/chol` + `t-` |
| **`-n → c-`** | 985 / 587,5 | **`1,68×`** | 0,95× | 0,95× | `daiin.chedy`, `qokaiin.chedy` |
| `-y → q-` *(codé en dur)* | 2 903 / 1 898,5 | `1,53×` | 1,63× | 1,27× | `qokeedy.qokedy` |
| **`-n → r-`** | **1 / 48,6** | **`0,02×`** | **1,01×** | **1,00×** | *Unique occurrence :* `odaiin.rain` |
| **`-n → k-`** | 12 / 71,9 | **`0,17×`** | 1,00× | 0,98× | Quasi interdit |
| **`-n → l-`** | 31 / 183,0 | **`0,17×`** | 0,99× | 0,98× | Quasi interdit |
| **`-r → r-`** | 5 / 29,4 | **`0,17×`** | 0,88× | 1,42× | Dissimilation forte |
| **`-y → a-`** | 53 / 256,0 | **`0,21×`** | 0,70× | 0,71× | Quasi interdit |
| **`-r → l-`** | 27 / 110,9 | **`0,24×`** | 1,17× | 1,11× | Quasi interdit |

`Fabriquer4_B` n'atteint `MI = +0,1945` que grâce aux **3 règles codées en dur** dans `fabriquer4.py:75-77` (`-y o- → qo-`, `-[rlns] qo- → o-`, `-[rl] d-`), et manque intégralement toutes les autres lois majeures (`-n → r-`, `-r → a-`, `-l → k-`, `-n → c-`, `-n → l-`, `-y → a-`). `Naibbe` (`+0,0025`) et `Timm` (`+0,0135`) échouent d'un à deux ordres de grandeur.

4. **Corrélation PMI inter-espaces vs PMI bigramme intra-mot (`r = +0,57` / `+0,60`) :** En comparant sur les paires communes (`exp >= 20`) la PMI *à travers un espace `.` ferme* et la PMI *à l'intérieur des mots*, on obtient :
   - **ZL Currier B** ($N = 37$ paires) : **Pearson `r = +0,5682`, Spearman `rho = +0,5619`** ($p < 0{,}0003$).
   - **ZL Currier A** ($N = 24$ paires) : **Pearson `r = +0,6046`, Spearman `rho = +0,5339`** ($p < 0{,}002$).
   - Cette corrélation décompose nettement **deux mécanismes coexistants** :
     - **Régime 1 — Coupures intra-composés (pseudo-espaces) :** `('r','a')` (`+1,99` inter / `+2,49` intra), `('l','k')` (`+1,30` / `+2,14`), `('l','s')` (`+0,46` / `+2,74`) en B ; `('y','t')` (`+1,00` / `+2,66`), `('y','k')` (`+0,90` / `+2,65`), `('l','d')` (`+0,49` / `+2,93`) en A. De nombreux espaces `.` tombent à l'intérieur d'unités combinatoires plus longues (`dar.aiin` = `daraiin`, `shol.kedy` = `sholkedy`) que le scribe **ne coupe jamais en fin de ligne** — d'où l'effondrement de MI au saut de ligne !
     - **Régime 2 — Couplage de vraie frontière (sandhi / grammaire locale) :** `('y','r')` (`+0,59` inter / **`-1,55` intra**), `('y','l')` (`+0,45` / **`-1,53`**), `('y','q')` (`+0,61` inter, `yq` quasi absent en intra-mot) et l'interdiction `-n → r-` (`1/48,6`).

---

### 2.5 Cryptanalyse quantitative : périodicité $IC(d)$, réfutation de l'écho vertical, répétitions immédiates et burstiness inter-folios

#### A. Indice de coïncidence $IC(d)$ et périodicité ($d = 1\ldots 50$) — **Piste faible / fausse piste**
Sur le flux continu sans espaces :
- `IC_0` vaut `0,0815` (ZL A), `0,0767` (ZL B), `0,0742` (ZL B composé), proche du latin (`0,0720`) et de Naibbe (`0,0765`).
- Des pics apparaissent à $d = 5\text{–}6$ (`0,1152` en B) et à l'harmonique $d = 12$ (`0,0944`, $Z = +3{,}37$ en B ; $d = 11$ en A ; $d = 10$ en glyphes composés).
- **Contrôle décisif par brassage des mots :** En mélangeant les mots **à l'intérieur de chaque ligne** (préservant exactement les mots et les longueurs de ligne, mais détruisant tout alignement de clé périodique), `IC(d=12)` vaut `0,09321` contre `0,09444` réel (**résidu `+0,00123`**), `d=18` donne **`-0,00135`** et `d=24` **`-0,00315`**. Seul `d=6` conserve `+0,00795` à cause des répétitions/similarités locales `w_t ≈ w_{t+1}` (longueur ~5–6 car.). **Verdict :** aucune clé polyalphabétique (Vigenère, Alberti), aucune grille périodique, ni aucune transposition par colonnes de période $p \in [2, 50]$ n'est présente.

#### B. Réfutation de l'écho vertical adjacent (`d_line = 1` vs `d_line = 2..5`) — **Piste faible / fausse piste**
Dans `research/2026-12-19-fabrication/batterie.py:95`, la métrique `meme_colonne` mesure la similarité entre `p[k][j]` et `p[k+1][j]` par rapport à des lignes mélangées en interne, et a motivé le paramètre `R["haut"]` (« copier depuis la ligne juste au-dessus ») dans `fabriquer1..7`. Notre contrôle par **décalage de ligne** ($d_{\text{ligne}} = 1\ldots 5$, lignes intérieures pures de paragraphe, excluant `para_top` et `para_last`) réfute cette interprétation :

| Décalage $d_{\text{ligne}}$ | ZL B `pos 0` Lev (`eq%`) | **ZL B intérieur `j` Lev (`eq%`)** | ZL B `end -1` Lev | ZL A `pos 0` Lev (`eq%`) | **ZL A intérieur `j` Lev (`eq%`)** |
|---|---:|---:|---:|---:|---:|
| **$d = 1$ (ligne adjacente)** | **0,2495** (0,84 %) | **0,2585** (1,55 %) | 0,2151 | **0,2147** (0,00 %) | **0,2448** (1,25 %) |
| **$d = 2$ (2 lignes plus bas)** | **0,2618** (1,31 %) | **0,2595** (1,50 %) | 0,2105 | **0,2411** (0,78 %) | **0,2547** (1,55 %) |
| **$d = 3$ (3 lignes plus bas)** | 0,2600 (1,52 %) | 0,2546 (1,57 %) | 0,2155 | 0,2458 (0,00 %) | 0,2464 (1,62 %) |
| $d = 4$ | 0,2700 (3,02 %) | 0,2481 (1,15 %) | 0,2049 | 0,2290 (0,00 %) | 0,2320 (0,29 %) |
| $d = 5$ | 0,2662 (3,14 %) | 0,2476 (1,72 %) | 0,2155 | 0,2192 (0,00 %) | 0,2377 (1,50 %) |

De même, notre test 2D désintriqué (`Nearest physical X` vs `Same word index J` lorsque $j_x \ne j_1$) affiche un écart `NearX - SameJ = +0,0188` ($Z = +4{,}22$) à $d = 1$ mais **un écart identique ou supérieur sur les témoins négatifs** $d = 3$ (`+0,0192`, $Z = +2{,}90$) et $d = 5$ (`+0,0278`, $Z = +3{,}12$) (et pareil en IT B : `+0,0163` à $d=1$ vs `+0,0145` à $d=3$ et `+0,0161` à $d=5$). **Explication mécanique complète :** ce n'est **pas** de la copie visuelle verticale depuis la ligne immédiatement au-dessus, mais la combinaison du **gradient horizontal de la ligne** (détruit quand `batterie.py` brasse chaque ligne) et de la **dérive lexicale locale à l'échelle du paragraphe**.

#### C. Autocorrélation inter-mots (`k = 1..12`), répétitions immédiates (`w w`, `w w w`) et burstiness Montemurro–Zanette (`Excess_I`)

| Corpus | `RepRatio` $k=1$ | $k=2$ | $k=3$ | $k=4$ | $\Delta\text{Lev}(k=1)$ | $\Delta\text{Lev}(k=2)$ | **`Excess_I` (100 mots, bits)** |
|---|---:|---:|---:|---:|---:|---:|---:|
| **ZL Prose A** | **1,67** | 1,83 | 1,81 | 1,87 | **+0,035** | +0,033 | **`+0,1372`** |
| **ZL Prose B** | **2,00** | **2,52** | 2,13 | 2,42 | +0,022 | **+0,031** | **`+0,1807`** |
| **ZL Main 2 / Main 3** | 1,60 / 2,11 | 2,28 / 2,20 | 1,98 / 1,82 | 2,53 / 1,69 | +0,019 / +0,032 | +0,035 / +0,036 | `+0,1741` / `+0,1313` |
| *Fabriquer4 B* | **1,00** | **1,22** | 1,27 | 1,41 | +0,006 | +0,008 | **`+0,0638`** *(3× trop faible)* |
| *Fabriquer7 B* | **1,01** | **1,16** | 1,19 | 1,00 | +0,016 | +0,009 | **`+0,0295`** *(6× trop faible)* |
| *Timm (propre)* | 1,52 | 2,30 | 1,99 | 2,31 | **+0,045** | +0,037 | **`+0,3231`** *(1,8× trop fort)* |
| *Naibbe (Pline)* | **0,35** | 0,80 | 0,97 | 0,93 | -0,006 | +0,004 | **`-0,0013`** *(nul !)* |
| Latin (Apulée) | **0,12** | 1,23 | 2,13 | 1,54 | -0,002 | +0,000 | `+0,0372` |
| Italien (Manzoni) | **0,30** | 1,23 | 1,58 | 1,50 | -0,002 | +0,006 | `+0,0929` |
| Anglais (Austen) | — | — | — | — | — | — | `+0,1242` |

- **Diagnostic impitoyable sur les générateurs et chiffrements :** En langues naturelles et dans Naibbe, la répétition immédiate `w w` est fortement **réprimée** (`RepRatio(k=1) = 0,12–0,35`). Dans le Voynich, elle est **enrichie à `1,67–2,15×`** (92 doublons et 3 triplets `chol/dy/chol` en A ; 184 doublons et 7 triplets `okaiin/qokedy/or/qokedy/ytaiin/sheol/qokeedy` en B) — et surtout **stratifiée en faveur des mots rares** : en ZL B, enrichissement de **`8,7×`** pour `freq 2–5`, **`6,1×`** pour `freq 6–30`, **`3,6×`** pour `freq 31–100`, contre `1,8×` pour `freq >100` (en A : `6,9×`, `5,3×`, `2,3×`, `1,4×`) ! Ce profil est incompatible avec une répétition accidentelle homogène et pointe vers une mémoire locale très courte (autocitation, réduplication ou répétition de termes thématiques/quantités).
- **L'échec caché de `Fabriquer4/7` sur la structure macro-lexicale :** `batterie.py` calculait `repetition` *à l'intérieur de chaque page*, masquant le fait qu'à l'échelle globale `Fabriquer4_B` et `Fabriquer7_B` s'effondrent à `RepRatio(k=1) = 1,00–1,01` et `Excess_I = +0,064 / +0,030` bit (3× à 6× sous le Voynich B `+0,181` bit), tandis que `Naibbe` tombe à `-0,0013` (zéro burstiness — le chiffrement homophonique détruit la corrélation thématique du latin !) et `Timm` explose à `+0,323` bit. **Aucun modèle du dépôt ne tombe dans la fenêtre réelle du MS 408.**

---

### 2.6 Désintrication Main de Davis × Section (`$H × $I`) et test des bifeuillets conjugués

Presque toute la série S68 / S73–83 / R8–8B agrège le manuscrit en deux blocs « Currier A » et « Currier B ». En croisant `$H × $I × $L` sur la prose `P` de `ZL3b` (`N >= 200` tokens), on découvre une hétérogénéité interne massive au sein même de Currier B :

| Main (`$H`) | Section (`$I`) | Currier (`$L`) | $N_{\text{tok}}$ | $V$ | Long. moy. | Fano | $h_1$ | $h_2$ | **`bits/w`** | **`q-` %** | **`-dy` %** | `-in` % |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **2** | **B (Biologique, Q=M)** | B | 6 226 | 1 390 | 5,00 | 0,589 | **1,798** | **1,557** | **9,34** | **24,9** | **30,1** | 13,5 |
| **2** | **H (Herbier B)** | B | 2 343 | 946 | 4,74 | 0,658 | **2,066** | **1,786** | **10,26** | **9,0** | 25,7 | 14,7 |
| **2** | T (Texte seul) | B | 1 782 | 730 | 4,90 | 0,632 | 1,990 | 1,714 | 10,11 | 15,9 | 20,7 | 17,8 |
| **2** | C (Cosmo.) | B | 428 | 271 | 5,13 | 0,599 | 1,907 | 1,550 | 9,49 | 16,1 | 22,4 | 20,1 |
| **3** | **S (Étoiles/Recettes, Q=T)** | B | 10 692 | 3 018 | **5,23** | 0,619 | **1,999** | **1,767** | **11,01** | **17,1** | **19,6** | 19,4 |
| **3** | **H (Herbier B)** | B | 532 | 323 | 5,04 | 0,622 | 1,914 | 1,595 | 9,64 | 13,3 | 22,6 | 22,6 |
| **3** | S (Étoiles A) | A | 747 | 453 | 4,93 | 0,652 | 2,066 | 1,774 | 10,52 | 13,4 | 5,9 | 10,2 |
| **5** | H (Herbier B) | B | 578 | 388 | 5,21 | 0,592 | 2,102 | 1,727 | 10,72 | 9,9 | **33,0** | **7,8** |
| **1** | H (Herbier A) | A | 7 938 | 2 426 | 4,74 | 0,673 | 2,107 | 1,862 | 10,69 | 8,9 | 6,1 | 15,7 |
| **1** | P (Pharmacie A) | A | 2 302 | 936 | 4,94 | 0,638 | 2,053 | 1,748 | 10,38 | 12,9 | 8,9 | 13,8 |
| **4** | A / C (Astro./Cosmo.) | **?** | 279 / 223 | 221 / 161 | 5,04 / 4,58 | 0,746 / 0,684 | 2,202 / 2,085 | 1,789 / 1,666 | 10,81 / 9,30 | 7,2 / 5,4 | 11,5 / 4,9 | 14,7 / 9,9 |

- **Double modulation Main × Section :** À l'intérieur de la **même Main 2**, la section Biologique (cahier M) chute à `9,34` bits/mot (`h2 = 1,557`, `q- = 24,9%`) contre `10,26` bits/mot (`q- = 9,0%` — presque 3× moins de `q-` !) dans l'Herbier B de la même main. Et entre Main 2 Biologique (`9,34` bits/mot) et Main 3 Étoiles (`11,01` bits/mot), l'écart atteint **`1,67` bit/mot** ! C'est aussi ce qui explique pourquoi, dans **Round 8B**, l'omission du cahier M faisait disparaître le support statistique. Toute modélisation future doit stratifier par **Main × Section** (et ne plus noyer le cahier M avec le cahier T).
- **Confirmation du basculement `<@H=2>` → `<@H=3>` sur `f115r` :** L1–12 (`N=128`) donnent `q- = 31,2%`, `-dy = 27,3%`, `-edy = 21,1%` ; L13–45 (`N=331`) donnent `q- = 22,4%`, `-dy = 20,5%`, `-edy = 13,3%`.
- **Résultat nul sur les bifeuillets conjugués (*Piste faible / fausse piste*) :** Brut (à Currier `$L` constant), la similarité cosinus lexicale vaut `0,4385` ($N=116$) sur bifeuillets conjugués contre `0,4025` ($N=774$) sur feuillets non conjugués du même cahier (et `0,2775` entre cahiers différents de même section). **Mais** dès qu'on fixe **même cahier + même main + même langue `$L$`** (feuillets non adjacents), l'écart tombe à `0,4365` ($N=114$) vs `0,4170` ($N=664$, $\Delta = +0,0195$, Welch $t = +1{,}19$, non significatif). La sur-similarité brute reflétait donc l'organisation des mains de Davis par bifeuillet, et non un lien lexical supplémentaire par feuille de parchemin.

---

## 3. Objectif 3 : Synthèse cryptanalytique et tests falsifiables prioritaires

### 3.1 Ce que les 6 invariants conjoints éliminent vs laissent ouvert

| Classe de mécanisme / chiffrement | Mur $k^*=2$ & $Lh_2-H(W)<1$ | Fano `0,50` + comp. gallows `-0,45` | `pos+1` ($Z=-8{,}6$) & `para_last` (`5,53`) | `r_within = -0,74` | `MI_in = +0,21` / `MI_lb = 0` & `r_PMI = +0,57` | Burstiness `+0,18` & `Rep(k=1)=2,0` | Statut quantitatif |
|---|:---:|:---:|:---:|:---:|:---:|:---:|---|
| Langue naturelle en clair (alphabet ou mono-alphabétique simple) | **Échec** ($k^*=4$, gap `5–8` bits) | **Échec** (Fano `1,16–1,71`) | **Échec** | Oui (wrap) | **Échec** (`MI_lb > 0`) | **Échec** (`Rep1 ≈ 0,2`) | **Écarté** |
| Polyalphabétique / Vigenère / Alberti / Transposition périodique | **Échec** | **Échec** | **Échec** | — | **Échec** | **Échec** | **Écarté** ($IC(d)$ plat) |
| Chiffrement homophonique verbeux à table fixe (type Naibbe) | **Échec partiel** ($k^*=3$) | **Échec** (`r = -0,097`) | **Échec** | — | **Échec total** (`+0,0025`) | **Échec total** (`Excess_I ≈ 0`, `Rep1=0,35`) | **Écarté en l'état** |
| Autocitation simple non régulée (type Timm & Schinner) | **Échec** ($k^*=3$) | Partiel | **Échec** | — | **Échec total** (`+0,0135`) | **Échec** (`+0,323`, 2× trop fort) | **Écarté en l'état** |
| Générateur S79 (`fabriquer4.py` v4–v7) | **Échec** ($k^*=3$) | **Échec** (Fano `0,87–0,93`) | **Échec** | **Échec** (`0,00`) | **Partiel** (manque 8/11 lois PMI) | **Échec** (`+0,03–0,06`, `Rep1=1,00`) | **Invalidé en l'état** |
| **Système combinatoire / sténographique / abréviatif à gabarits bornés + re-segmentation + mémoire locale contrainte par la ligne/marge** | Compatible *(à tester)* | Compatible *(si gabarit borné)* | Compatible *(si état de ligne)* | Compatible *(si justification)* | Compatible *(si composés + sandhi)* | Compatible *(si mémoire thématique)* | **Seule famille ouverte** *(sans préjuger d'un sens sous-jacent ou non)* |

### 3.2 Six tests falsifiables prioritaires à lancer (hors ce mandat en lecture seule)

1. **Test T1 — Re-segmentation par PMI hybride (`C3`, *Solution candidate*) :**
   - *Protocole :* Entraîner sur 50 % des cahiers (ex. cahiers pairs) un modèle de fusion/découpage des espaces qui recolle uniquement les paires `(w_i, w_{i+1})` appartenant au Régime 1 (`PMI_inter > +0,5` ET `PMI_intra > +1,0`, ex. `dar.aiin`, `shol.kedy`, `ol.shedy`, plus les `,` à forte PMI intra-mot), puis évaluer sur les cahiers impairs réservés.
   - *Critère de succès / falsification :* Si les espaces Voynich sont en partie des coupures intra-composés, la re-segmentation doit simultanément (a) réduire `MI_corr(last; first)` intra-ligne d'au moins 50 % sans créer d'anomalie aux sauts de ligne, (b) rapprocher le Fano factor et `k*` d'un régime lexical plus cohérent (ou au contraire montrer que `k*=2` survit même après fusion, ce qui falsifierait l'explication par sur-segmentation seule !), et (c) réduire la divergence ZL vs IT.
   - *Témoins :* Témoin positif = latin / italien artificiellement sur-segmenté par coupures probabilistes intra-mots ; témoin négatif = `Fabriquer4_B` (qui ne possède pas la corrélation `r(PMI_inter, PMI_intra) = +0,57`).

2. **Test T2 — Diagnostic complet de `pos +1` et du gradient interne `Q1 → Q4` comme discrimination des hypothèses de R8B (`C2`, *Lacune évidente à combler*) :**
   - *Protocole :* Étendre le cadre de Round 8B (paires de trigrammes sur feuilles distinctes) aux positions `j = 1` (`pos +1`), `j = -2`, et aux transitions `para_last`, stratifié par `Main × Section` (en traitant Main 2 Biologique et Main 3 Étoiles séparément !).
   - *Critère de falsification :* Tout mécanisme d'édition localisé au seul mot `j = 0` prédit un résidu nul en `pos +1` une fois `w[0]` fixé ; un résidu $|Z| > 3$ répliqué séparément dans le cahier M (Main 2) et le cahier T (Main 3) falsifie définitivement l'édition pure de `w[0]` au profit d'un état générationnel/syntaxique de début de ligne.

3. **Test T3 — Batterie de validation v2 (corrigeant B1–B7 et ajoutant les 5 invariants manquants) :**
   - *Protocole :* Remplacer `batterie.py` par un banc d'essai propre (sans `#Properties`, sans pontage `None`/`<->`, fusionnant `=P*`, respectant `<@H=...>`, avec `^/$` et lissage Witten-Bell) ajoutant obligatoirement : (1) `best_k` & $\Delta(h_2 \to h_3)$, (2) Fano & asymétrie de longueur + `corr(len_av, len_ap)` autour du gallows, (3) `r_within(nw, ml)` & contraste `para_last` (`len`, `-m/g`), (4) `MI_corr` sur les 11 paires PMI majeures (et 0 aux sauts de ligne), (5) `Excess_I` de Montemurro–Zanette + `RepRatio(k=1)` stratifié par fréquence. Remplacer `meme_colonne` par `d_line=1` *moins* `d_line=2`.
   - *Critère de falsification :* Aucun générateur (ni aucun chiffre candidat) ne doit être déclaré « indiscernable du Voynich » tant qu'il échoue sur l'un de ces 5 axes (aujourd'hui : `Fabriquer4/7`, `Timm` et `Naibbe` échouent tous sur au moins 4/5).

4. **Test T4 — Modèle à gabarit de longueur bornée / abréviation compensée vs Markov (`C1 + C4`) :**
   - *Protocole :* Tester si un modèle probabiliste à **cases finies** (type grammaire de Stolfi/Currier *crust–mantle–core* ou encodage syllabique/abréviatif à budget de traits constant, sans table lexicale fixe) reproduit **simultanément** $k^* = 2$, $L h_2 - H(W) < 1$ bit, `Fano ≈ 0,50` (composé), `skew ≈ 0`, et `corr(len_av, len_ap) ≈ -0,45` sur types uniques.
   - *Falsification :* Si un gabarit borné sans mémoire lexicale échoue à maintenir $H(W) \approx 9{,}8$ bits avec `Zipf α ≈ 1,05` et `Excess_I ≈ +0,18` bit, alors une véritable couche lexicale/thématique (ou un processus d'autocitation à mémoire de section) est indispensable en plus du gabarit.

5. **Test T5 — Contrôle paléographique du double mécanisme de fin de ligne (`para_mid` vs `para_last`, `C2`) :**
   - *Protocole :* Sur les scans IIIF déjà indexés pour S146 (cahier 20), mesurer la distance physique réelle en pixels entre le dernier mot et la marge droite pour les lignes `para_mid` vs `para_last` longues (`>=50` car.).
   - *Falsification :* Si les fins `para_last` longues qui approchent physiquement la marge droite restent longues (`5,51` car.) et pauvres en `-m/g` (`11%` vs `22–25%`), alors `-m/g` et la brièveté de fin de ligne ne sont **pas** une compression de marge mais une marque de continuation vers la ligne suivante (l'inverse exact d'un point final !).

6. **Test T6 — Ré-évaluation des chiffrements verbeux/nomenclateurs *sensibles au contexte* (au-delà de Naibbe) :**
   - *Protocole :* Naibbe échoue sur 4 axes parce que son tirage homophonique est i.i.d. (détruisant `Excess_I`, `Rep(k=1)` et `MI_in`). Tester formellement si un **nomenclateur / chiffrement syllabique à état ou abréviation médiévale sur latin/italien** (où chaque mot/syllabe choisit une variante conditionnée par la lettre précédente et la position dans la ligne) peut atteindre $k^* = 2$ et `Excess_I = +0,18` bit sans violer la loi d'abréviation (`ZLA = -0,43`).
   - *Falsification :* Tout encodage déterministe mot-à-mot d'une langue naturelle conserve `RepRatio(k=1) < 0,4` et `ZLA < -0,65` (sauf si les mots courts reçoivent des codes *plus longs* que les mots longs et que les mots consécutifs collisionnent) ; l'incapacité à produire simultanément `Rep(k=1) = 2,0` et `MI_lb = 0` réfuterait les chiffrements mot-à-mot simples.

---

## 4. Annexe : Reproductibilité exacte

- **État du dépôt vérifié :** `git -C /agent/repos/voynich-research rev-parse HEAD` $\to$ `718162ac949b85c81b750e18c725ccce730adf2b` ; `git -C /agent/repos/voynich-research status --ignored --short` $\to$ vide (aucun fichier modifié ou ajouté dans `/workspace`).
- **Scripts de vérification exécutés en lecture seule dans `/tmp/` (avec `python3 -B`) :**
  - `/tmp/audit_ivtff.py`, `/tmp/audit_parsers.py`, `/tmp/scan_all_parsers.py`, `/tmp/deep_parser_audit.py`, `/tmp/audit_bugs_quantified.py`, `/tmp/quantify_parser_distortions.py` (inventaire IVTFF, scan des 162 scripts, quantification des 7 bugs B1–B7).
  - `/tmp/vlib.py` (parseur IVTFF 2.0.1 propre respectant `<@H=...>`, `=P*`, `None` sans pontage, et générateur `Fabriquer4`/`Fabriquer7` via `REGLAGES4.json` et `REGLAGES7_A.json`).
  - `/tmp/exp1_entropy_and_lengths.py` (Tables 1–4 : $H_0, h_1\ldots h_3$ brut/composé/super-glyphes, Fano, asymétrie, Zipf, Heaps, ZLA).
  - `/tmp/exp2_line_and_paragraph_physics.py` (profils `+0..+5`, `-6..-1`, `Q1..Q4`, rôles de paragraphe, discontinuités `.`/`,`/`<->`/saut de ligne/saut de paragraphe, étiquettes `L*`).
  - `/tmp/exp3a_deep_tests.py` (entropie Witten-Bell $h_0\ldots h_5$, matrice `Hand × Section`, `f115r`, test `pos +1` conditionné sur `w[0]` exact, couplage intra-folio et témoin wrap 65 car., PMI détaillée, test S132).
  - `/tmp/exp3b_ciphers_spatial_folios.py` ($IC(d)$ et $MI(d)$ $d=1..50$, lags de mots $k=1..12$, test 2D `Nearest-X`/`Same-J`, forensique des répétitions `w w` / `w w w`, cosinus inter-folios, burstiness Montemurro–Zanette).
  - `/tmp/exp4_verify_discoveries.py` & `/tmp/exp4b_final_checks.py` (contrôles négatifs : $d_{\text{ligne}} = 1..5$, validation croisée entrelacée 80/20, comparaison PMI contre `Fabriquer4/7`, corrélation `PMI_inter` vs `PMI_intra`, $IC(d)$ sous brassage intra-ligne, compensation autour du gallows sur types uniques, test bifeuillets conjugués à main+cahier fixés, impact exact de `<~>` sur `f34r` dans Round 8 `inventory.py`).
- **Principaux fichiers sources du dépôt cités :**
  - `/agent/repos/voynich-research/AGENTS.md`
  - `/agent/repos/voynich-research/sources/ivtff.csv`
  - `/agent/repos/voynich-research/voynich_20261028/data/ZL3b-n.txt`
  - `/agent/repos/voynich-research/voynich_20261028/data/IT2a-n.txt`
  - `/agent/repos/voynich-research/voynich_20261028/data/IVTFF_format.txt`
  - `/agent/repos/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt`
  - `/agent/repos/voynich-research/voynich_phase6/data/timm_generated_text.txt`
  - `/agent/repos/voynich-research/research/2026-12-08-message-ou-generateur/commun.py`
  - `/agent/repos/voynich-research/research/2026-12-08-message-ou-generateur/executer.py`
  - `/agent/repos/voynich-research/research/2026-12-08-message-ou-generateur/mesures.py`
  - `/agent/repos/voynich-research/research/2026-12-15-blanc-au-dessus/RAPPORT.md`
  - `/agent/repos/voynich-research/research/2026-12-15-fin-des-recettes/RAPPORT.md`
  - `/agent/repos/voynich-research/research/2026-12-15-racines-et-table/RAPPORT.md`
  - `/agent/repos/voynich-research/research/2026-12-16-repertoire/repetition.py`
  - `/agent/repos/voynich-research/research/2026-12-17-roues-combinatoires/roues.py`
  - `/agent/repos/voynich-research/research/2026-12-18-listes-et-nombres/listes.py`
  - `/agent/repos/voynich-research/research/2026-12-19-fabrication/batterie.py`
  - `/agent/repos/voynich-research/research/2026-12-19-fabrication/fabriquer4.py`
  - `/agent/repos/voynich-research/research/2026-12-20-round-7/two_constraints.py`
  - `/agent/repos/voynich-research/research/2026-12-20-round-8/inventory.py`
  - `/agent/repos/voynich-research/research/2026-12-26-debuts-de-ligne/debuts.py`
  - `/agent/repos/voynich-research/research/2027-01-02-signes-interchangeables/fusion.py`
