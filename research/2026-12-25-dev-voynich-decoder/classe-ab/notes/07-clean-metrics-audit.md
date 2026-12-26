---
cursor:
  subagentId: "bc-f8a028f1-4978-514c-a338-1a57c0ae70e7"
---

# Audit métrologique propre — Quantification avant/après des 5 biais identifiés (Étape 1)

- **Dépôt audité (lecture seule stricte)** : `/agent/repos/voynich-research`, révision exacte `718162ac949b85c81b750e18c725ccce730adf2b` (`main`, `git status --short` vide avant et après exécution ; aucune branche, aucun commit, aucune modification du dépôt).
- **Livrables produits (dans `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/`)** :
  1. Module d'E/S réutilisable (stdlib Python pure, auto-testé) : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step1-clean-metrics/voynich_clean_io.py`
  2. Script d'audit complet reproductible à graines fixées : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step1-clean-metrics/run_clean_audit.py`
  3. Résultats structurés complets : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step1-clean-metrics/results.json`
  4. Présent rapport : `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/07-clean-metrics-audit.md`
- **Entrées épinglées (SHA-256 vérifiés au lancement)** :
  - `voynich_20261028/data/ZL3b-n.txt` : `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`
  - `voynich_20261028/data/IT2a-n.txt` : `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5`
  - `voynich_phase6/data/timm_generated_text.txt` : `75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2`
  - `research/2026-12-19-fabrication/REGLAGES4.json` : `d9666f09586a3e652ca7fa4f2975fcc71e52dee68778889ed2002568fbf73937`
- **Règle d'interprétation** : cet audit établit des **mesures propres** et quantifie des **artefacts de code/données** ; aucun déchiffrement, aucune langue ni aucun sens n'est établi ici.

---

## Synthèse exécutive — Tableau des 5 biais avant / après

| # | Biais et localisation exacte | Métrique clé affectée | Avant (biaisé) | Après (propre) | Delta exact | Impact sur les conclusions du dépôt |
|---|---|---|---|---|---|---|
| **1** | **Fuite circulaire** dans `research/2026-12-19-fabrication/fabriquer4.py:16-25, 103-107` (50 graines `301..350`) | `mots_existants` de `v4_B` (`REGLAGES4`), vs réf. Voynich B (`0.8273` / `0.8205` / `0.8143`) | `0.8033` (écart apparent `-2,40 pp`) | `0.7464` (pages 50/50, écart **`-7,42 pp`**) ; `0.7406` (bifolios, écart **`-7,37 pp`**) | **`-5,70 pp`** (pages) / **`-6,27 pp`** (bifolios) | L'écart de `v4_B` face au Voynich B **triple** (`-2,4` → `-7,4 pp`). En Section A (`REGLAGES4_A`), un faux dépassement (`+2,64 pp`) s'inverse en **déficit `-5,29 pp`** (pages) / **`-5,87 pp`** (bifolios, chute de `-9,01` à `-10,45 pp`). |
| **2a** | **Witten-Bell non calibré** dans `research/2027-01-02-signes-interchangeables/fusion.py:25-54` (S83) | Gain bigramme OOS (bits/paire) : `ZL_B` vs `v4_B` vs `latin_apuleius_23k` | `WB_bug` (`obs < 0`, `nul < 0`) : `ZL_B = +0.2153`, `v4_B = +0.0865`, `Pliny = +0.1630` | `Dir_wb1` (bifolios, `nul ≈ 0`) : `ZL_B = +0.04473`, `v4_B = +0.00287`, `Apuleius_23k = +0.07938` | `v4_B` chute **×30–55** ; le rang `ZL_B` vs latin **s'inverse** à longueur égale | La « dépendance » de `v4_B` (`0.087`) et `v6_B` (`0.108`) sous `fusion.py` était à **>95 % un artefact d'overfitting**. En vrai gain OOS, `ZL_B` (`0.045–0.054`) surpasse `v4_B`/`v6_B` d'un facteur **9–18×** tout en restant à **~56 %** du latin d'Apulée de même longueur (`0.079`). |
| **2b** | **`REGLAGES6_A.json` appliqué à Section B** dans `fusion.py:86` (`REGLAGES6_B.json` **n'existe pas** dans le dépôt) | Gain `Dir_wb1` sur `v6_B` (moyenne 10 graines `2001..2010`, bifolios) avant → après S83 | `v6_B_orig_R6A` (`accord=0.28`) : `0.00308 → 0.00989` ($\Delta = +0.00681$) | `v6_B_corr_R4` (`accord=0.669`) : `0.00506 → 0.01840` ($\Delta = +0.01334$) ; `v6_B_accordB` : `0.00584 → 0.01852` | Gain avant **+64 % à +90 %**, gain après **+86 % à +87 %** | Nuance factuelle établie : `REGLAGES6_B.json` est absent du dépôt (v6 n'a été réglé que sur A). Rétablir les paramètres B quasi-double le gain post-fusion de `v6_B` (`0.0099 → 0.0184`), qui reste toutefois **4× sous `ZL_B`** (`0.07454`, $\Delta = +0.02981$). |
| **3** | **En-tête Java `#Properties` de Timm** ingéré comme texte dans **7 scripts** (35 lignes, 70 tokens, max 47 car.) | `fano_len`, `skewness`, `h2_clean`, `Dir_wb1` (S83), `chaines_debuts` (`listes.py`) | `fano = 0.8468`, `skew = 6.249`, `h2 = 2.0822`, `Dir_wb1 = 0.02401`, `chaines = 1.37` | `fano = 0.5173`, `skew = 0.174`, `h2 = 2.0226`, `Dir_wb1 = 0.01884`, `chaines = 1.22` | `fano` **`-38,9 %`**, `Dir_wb1` **`-21,5 %`**, `h2` **`-0.0596` bits**, `chaines` **`-0.15`** | Timm propre est **plus sous-poissonien que le Voynich B** (`0.517` vs `0.621`), non l'inverse. L'en-tête gonflait sa dépendance bigramme OOS de **+22 à +32 %** (`Dir_wb1` / `Dir_lap1`) et ses chaînes de débuts de ligne de **+12 %**. |
| **4** | **Trois biais IVTFF** : `f115r` (`<@H=2>/<@H=3>` ignoré dans 59/75 scripts), pontage `<->`/`None` (`commun.py:47`, `batterie.py:71`), `$` omis dans `h2` (`batterie.py:79`) | Compte H2/H3, `sens_ordre` (ZL_A), `h2` (ZL_B vs Timm vs Latin) | `H@ = 45` lignes (43 en R7) ; `ZL_A sens_ordre = 0.1738` (ponté) ; `h2_no_$`: `ZL_B = 2.1763`, `Timm = 2.1376`, `v4_B = 2.1936` | `H2 +12` / `H3 +33` lignes (`H@ = 0`) ; `ZL_A sens_ordre = 0.1958` (propre) ; `h2_with_$`: `ZL_B = 1.9961`, `Timm = 2.0226`, `v4_B = 2.0681` | `ZL_A sens_ordre` **dilué de `-11,22 %`** par `+591` fausses paires ; `h2` gonflé de **`+0.180` bits** sur Voynich B vs **`+0.011`** sur Latin | Le pontage **dilue** (sous-estime) le signal local (`-11,2 %` sur ZL_A). L'omission de `$` crée un biais **16× plus fort** sur Voynich que sur le latin, **inverse le signe** `Timm_clean - ZL_B` (`-0.039` → `+0.026` bits) et masque **75 %** de l'erreur `h2` de `v4_B` (`+0.018` → `+0.072` bits). |
| **5** | **Absence de `fRos` (`$H=4 $L=B`) et `f116v` dans `IT2a-n.txt`** (227 vs 225 folios) | Profil `H4` (`ed/d`, `edy/dy`, tokens), `Dir_wb1` en split par pages vs bifolios | `ZL_full` : `H4 all ed/d = 0.1937` (`3 559` tok.), `B prose page-split Dir_wb1 = 0.05370` | `ZL_aligned_IT` : `H4 all ed/d = 0.1541` (`3 033` tok.), `B prose page-split Dir_wb1 = 0.04866` (bifolios : `0.04473 → 0.04467`) | `H4 ed/d` **`+25,7 %`** (prose **`+58,3 %`**) ; artefact de parité pages **`-0.00504` bits (`-9,4 %`)** | `fRos` est l'unique folio `$H=4 $L=B` (et ses 10 plus proches voisins TF-IDF sont tous Langue B, dont 4/8 dans `f85–f86`). En outre, son retrait décale la parité d'un découpage naïf `pages[0::2]` (`-9,4 %`), artefact totalement absent en découpage par bifolios (`-0,00006` bits). |

---

## 1. Biais 1 — Fuite circulaire dans `fabriquer4.py`

### 1.1 Diagnostic de code exact et nuance forensique sur les archives

Dans `research/2026-12-19-fabrication/fabriquer4.py`:
- **Lignes 16–25 (`section(L, reserve_n)`)** : la réserve `reserve` (les `reserve_n` mots les plus fréquents), la chaîne de caractères `F3.CHAINE = apprendre(reserve)` et les marques de position `marques` sont ajustées sur **100 % des pages** de la section `L` (`pages = debuts.lire(L)`).
- **Lignes 103–107 (`mesurer(L, R, graine)`)** : la simulation génère sur la mise en page complète `mep` de la même section `L`, puis évalue `mots_existants` et `formes_existantes` contre `V = set(c)` — le vocabulaire de **cette même section complète** dont proviennent directement `reserve` et `F3.CHAINE`.
- **Asymétrie avec les références Voynich archivées (`FORMES.json`)** : notre vérification montre que les références archivées dans `research/2026-12-19-fabrication/FORMES.json` (`B`: `mots = 0.827` [`0.82727`], `formes = 0.399` [`0.39889`] ; `A`: `mots = 0.760` [`0.75983`], `formes = 0.393` [`0.39267`]) correspondent **exactement** au test unidirectionnel hors échantillon des pages impaires `pages[1::2]` évaluées contre le vocabulaire des pages paires `V(pages[0::2])` (un seul sens, sans symétrisation 2-fold). Ainsi, `fabriquer4.py` comparait un score synthétique **en-échantillon 100 %** à un score Voynich **hors-échantillon 50 %**.
- **Nuance forensique sur le flux PRNG (`EVALUATION4.json` vs `HEAD 718162a`)** : notre réimplémentation autonome `v4_fabriquer` reproduit **au bit près** la version courante `HEAD` (`718162a`) de `fabriquer4.py` :
  - `REGLAGES4.json`, graine `301` : `mots_existants = 0.7933`, `formes_existantes = 0.2914` (identique au résultat direct de `fabriquer4.mesurer("B", R4, 301)`).
  - `REGLAGES4b.json`, graine `401` : `mots_existants = 0.7963`, `formes_existantes = 0.2920` (identique au résultat direct de `fabriquer4.mesurer("B", R4b, 401)`).
  - Si `EVALUATION4.json` (généré le 27 décembre) enregistrait `0.8032` à la graine `301` (moyenne 30 graines `0.80317`), c'est parce que `fabriquer4.py` a été édité en place ultérieurement pour ajouter les tirages `r.random()` des paramètres `noyau` (ligne 55) et `neuf` (ligne 68) introduits pour v5/v7, décalant la séquence PRNG par graine tout en laissant la loi de distribution strictement inchangée (notre moyenne sur 50 graines en protocole `a` est `0.80332 ± 0.00372`, contre `0.80317` dans `EVALUATION4.json` ; et `0.79840 ± 0.00290` contre `0.79708` dans `EVALUATION4b.json`).

### 1.2 Références Voynich exactes sous les 3 protocoles (`ZL3b-n` prose)

| Section | Protocole | Unités (Fold 0 / Fold 1) | Tokens (F0 / F1) | `mots_existants` (F0→F1 / F1→F0 / **Moy. 2-fold**) | `formes_existantes` (F0→F1 / F1→F0 / **Moy. 2-fold**) |
|---|---|---|---|---|---|
| **Voynich B** (83 p., 23 039 tok., 4 762 types) | `FORMES.json` (archivé, 1 sens `odd in even`) | 42 p. / 41 p. | 11 333 / 11 706 | `0.82727` (`0.827` archivé) | `0.39889` (`0.399` archivé) |
| **Voynich B** | **(b) Split pages 50/50 symétrique 2-fold** | 42 p. / 41 p. | 11 333 / 11 706 | `0.81382` / `0.82727` / **`0.82054`** | `0.38174` / `0.39889` / **`0.39032`** |
| **Voynich B** | **(c) Split bifolios impairs/pairs 2-fold** | 45 p. (11 feuilles) / 38 p. (9 feuilles) | 12 609 / 10 430 | `0.81355` / `0.81496` / **`0.81425`** | `0.36455` / `0.39922` / **`0.38188`** |
| **Voynich A** (114 p., 11 194 tok., 3 198 types) | `FORMES.json` (archivé, 1 sens `odd in even`) | 57 p. / 57 p. | 5 777 / 5 417 | `0.75983` (`0.760` archivé) | `0.39267` (`0.393` archivé) |
| **Voynich A** | **(b) Split pages 50/50 symétrique 2-fold** | 57 p. / 57 p. | 5 777 / 5 417 | `0.73827` / `0.75983` / **`0.74905`** | `0.35961` / `0.39267` / **`0.37614`** |
| **Voynich A** | **(c) Split bifolios impairs/pairs 2-fold** | 60 p. (14 feuilles) / 54 p. (14 feuilles) | 5 650 / 5 544 | `0.73221` / `0.74874` / **`0.74047`** | `0.35608` / `0.37533` / **`0.36570`** |

On observe déjà un résultat méthodologique important sur le manuscrit lui-même : passer du split alterné par pages `(b)` au split strict par bifolios physiques `(c)` réduit le recouvrement lexical réel du Voynich de `-0,63 pp` en B (`0.8205 → 0.8143`) et `-0,86 pp` en A (`0.7491 → 0.7405`), reflet direct de la **localité lexicale intra-bifolio** (les pages paires/impaires d'un split alterné partagent fréquemment le même bifolio physique).

### 1.3 Résultats avant / après sur 50 graines fixées (`301..350`)

Chaque configuration est évaluée sur 50 graines (`301..350`) dans les trois protocoles : **(a)** protocole original avec fuite (train 100 %, eval sur 100 %), **(b)** split strict 50/50 par pages (2-fold symétrique : train `pages[0::2]` → génère sur `mep(pages[1::2])` → évalue contre `V(pages[1::2])`, puis inverse avec graine `g + 10000`), **(c)** split strict par bifolios physiques impairs vs pairs (2-fold symétrique, graine inverse `g + 20000`).

#### Recouvrement lexical (`mots_existants` et `formes_existantes`)

| Configuration | Protocole | `mots_existants` (moy. ± sd [min..max]) | Réf. Voynich appariée | Écart vs Voynich | Fuite (`prot - a`) | `formes_existantes` (moy. ± sd) | Réf. Voynich | Écart vs Voynich |
|---|---|---|---|---|---|---|---|---|
| **`v4_B` (`REGLAGES4`)** | **(a) Original biaisé** | `0.80332 ± 0.00372` `[0.7933..0.8093]` | `0.82727` | `-0.02395` (`-2,40 pp`) | — | `0.30188 ± 0.00398` | `0.39889` | `-0.09701` (`-9,70 pp`) |
| **`v4_B` (`REGLAGES4`)** | **(b) Pages 50/50** | **`0.74636 ± 0.00360`** `[0.7374..0.7535]` | `0.82054` | **`-0.07418` (`-7,42 pp`)** | **`-0.05696` (`-5,70 pp`)** | `0.30611 ± 0.00369` | `0.39032` | `-0.08421` (`-8,42 pp`) |
| **`v4_B` (`REGLAGES4`)** | **(c) Bifolios strict** | **`0.74058 ± 0.00282`** `[0.7354..0.7483]` | `0.81425` | **`-0.07367` (`-7,37 pp`)** | **`-0.06274` (`-6,27 pp`)** | `0.30365 ± 0.00374` | `0.38188` | `-0.07823` (`-7,82 pp`) |
| **`v4_B` (`REGLAGES4b`)** | **(a) Original biaisé** | `0.79840 ± 0.00290` `[0.7898..0.8038]` | `0.82727` | `-0.02887` (`-2,89 pp`) | — | `0.29642 ± 0.00420` | `0.39889` | `-0.10247` (`-10,25 pp`) |
| **`v4_B` (`REGLAGES4b`)** | **(b) Pages 50/50** | **`0.74481 ± 0.00364`** `[0.7349..0.7524]` | `0.82054` | **`-0.07573` (`-7,57 pp`)** | **`-0.05359` (`-5,36 pp`)** | `0.30433 ± 0.00388` | `0.39032` | `-0.08599` (`-8,60 pp`) |
| **`v4_B` (`REGLAGES4b`)** | **(c) Bifolios strict** | **`0.73823 ± 0.00339`** `[0.7313..0.7449]` | `0.81425` | **`-0.07602` (`-7,60 pp`)** | **`-0.06017` (`-6,02 pp`)** | `0.30116 ± 0.00343` | `0.38188` | `-0.08072` (`-8,07 pp`) |
| **`v4_A` (`REGLAGES4_A`)** | **(a) Original biaisé** | `0.78624 ± 0.00583` `[0.7713..0.8002]` | `0.75983` | **`+0.02641` (`+2,64 pp`)** | — | `0.34254 ± 0.00641` | `0.39267` | `-0.05013` (`-5,01 pp`) |
| **`v4_A` (`REGLAGES4_A`)** | **(b) Pages 50/50** | **`0.69618 ± 0.00606`** `[0.6841..0.7110]` | `0.74905` | **`-0.05287` (`-5,29 pp`)** | **`-0.09006` (`-9,01 pp`)** | `0.33815 ± 0.00571` | `0.37614` | `-0.03799` (`-3,80 pp`) |
| **`v4_A` (`REGLAGES4_A`)** | **(c) Bifolios strict** | **`0.68173 ± 0.00596`** `[0.6677..0.6940]` | `0.74047` | **`-0.05874` (`-5,87 pp`)** | **`-0.10451` (`-10,45 pp`)** | `0.32695 ± 0.00565` | `0.36570` | `-0.03875` (`-3,88 pp`) |

*Pourquoi `formes_existantes` reste-t-il autour de `0.301–0.306` en B (contre `0.382–0.390` pour Voynich B) ?* Parce qu'un texte synthétique moitié moins long (1 fold sur 2) engendre proportionnellement moins de types-bruit uniques au dénominateur (`set(fab)`), ce qui compense la réduction de taille du vocabulaire cible `V_test` (`~3 100` types au lieu de `4 762`), tout en maintenant un déficit massif de **`-7,8 à -8,6 pp`** sur les types. Sur les occurrences (`mots_existants`), la fuite pure atteint **`+5,70` à `+6,27 pp`** en B et **`+9,01` à `+10,45 pp`** en A — où elle renversait complètement le sens de la comparaison (de `+2,64 pp` apparent à `-5,87 pp` réel).

#### Autres métriques de `batterie.py` (moyenne sur 50 graines) — Écarts structurels persistants de `v4`

| Métrique | Voynich B (réel) | `v4_B` R4 (a) | `v4_B` R4 (c, bifolios) | `v4_B` R4b (c, bifolios) | Voynich A (réel) | `v4_A` R4_A (c, bifolios) |
|---|---|---|---|---|---|---|
| `h2_clean_with_dollar_bits` | **`1.9961`** | `2.0681` (`+0.0720`) | **`2.0911`** (`+0.0950`) | **`2.0885`** (`+0.0924`) | **`2.1431`** | `2.1586` (`+0.0155`) |
| `entropie_signe_suivant_bits` (sans `$`) | `2.1760` | `2.1936` (`+0.0176`) | `2.2175` (`+0.0415`) | `2.2189` (`+0.0429`) | `2.3190` | `2.2938` (`-0.0253`) |
| `fano_longueur` ($\sigma^2/\mu$) | **`0.6205`** | `0.8584` (`+0.2379`) | **`0.8615`** (`+0.2410`) | **`0.8172`** (`+0.1967`) | **`0.6647`** | **`0.8090`** (`+0.1443`) |
| `part_mots_uniques` (hapax/types) | **`0.6781`** | `0.5884` (`-0.0897`) | `0.6058` (`-0.0723`) | `0.5798` (`-0.0983`) | **`0.6876`** | `0.5655` (`-0.1221`) |
| `repetition_immediate_rapport` | **`1.347`** | `0.906` (`-0.441`) | `0.885` (`-0.462`) | `0.964` (`-0.383`) | **`1.215`** | `1.005` (`-0.210`) |
| `ressemblance_voisins_ecart` | **`0.0124`** | `0.0043` (`-0.0081`) | `0.0043` (`-0.0081`) | `0.0132` (`+0.0008`) | **`0.0177`** | `0.0138` (`-0.0040`) |
| `fin_de_ligne_bits` | **`0.0958`** | `0.0628` (`-0.0330`) | `0.0587` (`-0.0372`) | `0.0924` (`-0.0034`) | `0.0858` | `0.0798` (`-0.0060`) |
| `sens_ordre_des_mots_ecart` | `0.2042` | `0.2712` (`+0.0670`) | `0.2996` (`+0.0954`) | `0.2160` (`+0.0118`) | `0.1726` | `0.1787` (`+0.0061`) |

Même sans parler des bigrammes de mots (Biais 2), `v4_B` échoue simultanément hors échantillon sur `mots_existants` (`-7,4 pp`), `formes_existantes` (`-7,8 pp`), `fano_longueur` (`+0.20` à `+0.24`), `part_mots_uniques` (`-7,2` à `-9,8 pp`), `repetition_immediate` (`0.89–0.96` vs `1.35`) et `h2_clean` (`+0.092` à `+0.095` bits).

---

## 2. Biais 2 — Double bug dans `fusion.py` (S83)

### 2.1 Bug 2a (`fusion.py:25-54`) : décomposition mathématique du Witten-Bell non calibré

Dans `research/2027-01-02-signes-interchangeables/fusion.py:25-41`, le gain d'entropie croisée hors échantillon par paire de test $(a, b)$ est défini par :
$$\log_2 \frac{P_b(b \mid a)}{P_u(b)}, \quad P_b(b \mid a) = \lambda_a \frac{c(a,b)}{N_a} + (1 - \lambda_a) P_u(b), \quad \lambda_a = \frac{N_a}{N_a + T_a} \in [0.5, 1)$$
avec $P_u(b) = (c(b) + 1) / (N + V)$ (Laplace add-1). Or, sur un corpus clairsemé de ~10–23k mots découpé 50/50, la grande majorité des paires $(a, b)$ de test dont le mot $a$ est vu en apprentissage ont un successeur $b$ **jamais observé après $a$** ($c(a,b)=0$, soit `miss_rate = 64–77 %`). Pour chaque *miss*, $\log_2(P_b/P_u) = \log_2(1 - \lambda_a) \le -1.0$ bit !

Notre décomposition exacte sur `ZL_B` (reproduction du protocole legacy de `fusion.py:81`, `obs_minus_nul = +0.2067` vs `0.2160` archivé dans `RESULTATS.json` à bruit Monte Carlo près) expose le mécanisme :
- **Avant fusion (`ZL_B` legacy)** : `hit_rate = 18.29 %` (`hit_contrib = +0.3256` bits), **`miss_rate = 64.52 %`** (`mean_lam_seen = 0.5408`, **`miss_contrib = -0.7097` bits**), `oov_a_rate = 17.19 %` (`0` bit) → **`obs = -0.3841` bits < 0** et **`nul = -0.5908` bits < 0** !
- **Sur `v4_B_R4` (page split)** : `hit_rate = 7.2 %`, `miss_rate = 76.3 %`, `obs = -0.6083` bits, `nul = -0.6949` bits → **différence fantôme `obs - nul = +0.0865` bits**, alors qu'un modèle bigramme qui fait **-0.61 bits pire que l'unigramme** ne prédit rien.
- **Même avec l'unigramme Witten-Bell proprement normalisé** (`wb_std_proper_beta1`, $P_{\text{WB}}^{(1)}(b) = c(b)/(N+T)$ si vu, $T/(N+T)$ sinon, avec $\beta=1$), le problème persiste intact (`ZL_B`: `obs = -0.3714`, `nul = -0.5890`, `diff = +0.2177` ; `v4_B`: `obs = -0.6054`, `nul = -0.6927`, `diff = +0.0873`). La cause racine n'est donc pas seulement la normalisation de $P_u$, mais le **sous-lissage sévère** de $\lambda_a = N_a/(N_a + T_a)$ sur des bigrammes lexicaux rares.
- **Correction propre (validation croisée imbriquée)** : calibrer $\beta$ dans $\lambda_a = N_a / (N_a + \beta T_a)$ (`wb_calibrated`) ou utiliser un lissage de Dirichlet hors échantillon $P_b(b \mid a) = (c(a,b) + \alpha P_u(b)) / (N_a + \alpha)$ avec $\alpha$ sélectionné par CV imbriquée sur chaque fold d'entraînement uniquement (`dirichlet_wb1` et `dirichlet_lap1`) ramène systématiquement **`nul_check ≈ 0.0000` bits** (`[-0.0012, +0.0007]` sur l'ensemble des 25 lignes testées) et rend `obs ≥ 0` directement interprétable en bits réels de gain prédictif.

### 2.2 Bug 2b (`fusion.py:86`) : audit exact du système de fichiers (`REGLAGES6_B.json` inexistant)

L'audit direct de `research/2026-12-19-fabrication/` établit une nuance factuelle essentielle :
- **`REGLAGES6_B.json` n'existe pas dans le dépôt.** Les 12 fichiers présents sont : `REGLAGES.json`, `REGLAGES2.json`, `REGLAGES2_A.json`, `REGLAGES3.json`, `REGLAGES3_A.json`, `REGLAGES3_bruit.json`, `REGLAGES4.json`, `REGLAGES4_A.json`, `REGLAGES4b.json`, `REGLAGES5_A.json`, `REGLAGES6_A.json`, `REGLAGES7_A.json`.
- Comme documenté dans `research/2026-12-30-formes-uniques/RAPPORT.md:158-159`, la version 6 n'a été réglée que sur la section A (`REGLAGES6_A.json` : `accord = 0.28`, `gauche = 0.273`, `reserve = 786`, `neuf = 0.073`, `variantes_jetables = 1`, `tel_quel = 0.216`) puis appliquée « sans retouche » à la section B dans `fusion.py:86`.
- Or, en Section B, le paramètre d'accord adjacent `accord` est **2,4× plus élevé** (`0.669` dans `REGLAGES4.json`, `0.557` dans `REGLAGES4b.json`), avec une réserve plus compacte (`521` / `480` vs `786`) et `gauche` plus bas (`0.078` / `0.198` vs `0.273`).
- Pour isoler exactement l'effet du Bug 2b sans inventer de réglage arbitraire, nous comparons 4 variantes contrôlées de `v6_B` :
  1. `v6_B_orig_R6A` : `REGLAGES6_A.json` tel qu'utilisé dans `fusion.py:86` (`accord = 0.28`).
  2. `v6_B_accordB` : `REGLAGES6_A.json` avec le seul `accord = 0.669` de `REGLAGES4.json`.
  3. `v6_B_corr_R4` : tous les paramètres de `REGLAGES4.json` (B) + mécanisme v6 (`neuf = 0.073`, `variantes_jetables = 1`).
  4. `v6_B_corr_R4b` : tous les paramètres de `REGLAGES4b.json` (B) + mécanisme v6 (`neuf = 0.073`, `variantes_jetables = 1`).

### 2.3 Tableau comparatif complet (5 estimateurs, avant → après fusion S83)

Tous les textes Voynich sont parsés proprement (sans pontage `<->`/`None`, avec `<@H=...>`). Les valeurs `nul_check` des 3 estimateurs calibrés sont toutes comprises entre `-0.0012` et `+0.0007` bits.

| Corpus | Split | `WB_bug` (`obs-nul`) av. → ap. (×) | `WB_std β=1` (`obs-nul`) av. → ap. | **`WB_cal`** (bits) av. → ap. (×) | **`Dir_wb1`** (bits) av. → ap. ($\Delta$ / ×) | **`Dir_lap1`** (bits) av. → ap. (×) |
|---|---|---|---|---|---|---|
| **`ZL_B`** | Pages 50/50 | `0.2153 → 0.2611` (`1.21`) | `0.2177 → 0.2639` | `0.03653 → 0.06407` (`1.75`) | **`0.05370 → 0.08047`** (`+0.0268` / `1.50`) | `0.04992 → 0.07404` (`1.48`) |
| **`ZL_B`** | **Bifolios strict** | `0.2007 → 0.2641` (`1.32`) | `0.2027 → 0.2668` | **`0.02970 → 0.05818`** (`1.96`) | **`0.04473 → 0.07454`** (**`+0.0298`** / `1.67`) | **`0.04142 → 0.06836`** (`1.65`) |
| **`IT_B`** | Pages 50/50 | `0.1930 → 0.2587` (`1.34`) | `0.1954 → 0.2617` | `0.02603 → 0.05948` (`2.29`) | **`0.04279 → 0.08005`** (`+0.0373` / `1.87`) | `0.03903 → 0.07353` (`1.88`) |
| **`IT_B`** | **Bifolios strict** | `0.1791 → 0.2410` (`1.35`) | `0.1811 → 0.2435` | **`0.02166 → 0.05078`** (`2.34`) | **`0.03656 → 0.06830`** (**`+0.0317`** / `1.87`) | **`0.03325 → 0.06231`** (`1.87`) |
| **`ZL_A`** | Pages 50/50 | `0.1260 → 0.1840` (`1.46`) | `0.1288 → 0.1870` | `0.01504 → 0.03301` (`2.20`) | `0.02648 → 0.03968` (`+0.0132` / `1.50`) | `0.02258 → 0.03326` (`1.47`) |
| **`ZL_A`** | **Bifolios strict** | `0.1196 → 0.1533` (`1.28`) | `0.1223 → 0.1562` | `0.01349 → 0.02552` (`1.89`) | **`0.02548 → 0.03275`** (`+0.0073` / `1.29`) | `0.02160 → 0.02655` (`1.23`) |
| **`IT_A`** | **Bifolios strict** | `0.0945 → 0.1152` (`1.22`) | `0.0971 → 0.1170` | `0.00744 → 0.01403` (`1.89`) | **`0.01679 → 0.01907`** (`+0.0023` / `1.14`) | `0.01317 → 0.01331` (`1.01`) |
| **`v4_B_R4`** (gr. 2001) | Pages 50/50 | `0.0865 → 0.1432` (`1.66`) | `0.0873 → 0.1445` | `0.00875 → 0.02237` (`2.56`) | `0.00117 → 0.01040` (`+0.0092` / `8.89`) | **`0.00157`** → `0.00743` (`4.73`) |
| **`v4_B_R4`** (gr. 2001) | Bifolios strict | `0.0945 → 0.1376` (`1.46`) | `0.0954 → 0.1385` | `0.00931 → 0.02415` (`2.59`) | `0.00287 → 0.00881` (`+0.0059` / `3.07`) | `0.00156 → 0.00678` (`4.35`) |
| **`v4_B_R4b`** (gr. 2001) | Bifolios strict | `0.0730 → 0.1102` (`1.51`) | `0.0737 → 0.1108` | `0.00613 → 0.01099` (`1.79`) | `0.00236 → 0.00541` (`+0.0031` / `2.29`) | `0.00137 → 0.00321` (`2.34`) |
| **`v6_A`** (gr. 2001) | Bifolios strict | `0.0799 → 0.1814` (`2.27`) | `0.0811 → 0.1845` | `0.00823 → 0.03228` (`3.92`) | `0.00231 → 0.01754` (`+0.0152` / `7.59`) | `0.00190 → 0.01169` (`6.15`) |
| **`v6_B_orig_R6A`** (gr. 2001) | Bifolios strict | `0.1224 → 0.1798` (`1.47`) | `0.1234 → 0.1812` | `0.01749 → 0.03772` (`2.16`) | `0.00178 → 0.00686` (`+0.0051` / `3.85`) | `0.00169 → 0.00657` (`3.89`) |
| **`v6_B_accordB`** (gr. 2001) | Bifolios strict | `0.1204 → 0.1973` (`1.64`) | `0.1220 → 0.1991` | `0.01434 → 0.03807` (`2.66`) | `0.00393 → 0.01483` (`+0.0109` / `3.77`) | `0.00187 → 0.01119` (`5.98`) |
| **`v6_B_corr_R4`** (gr. 2001) | Bifolios strict | `0.1256 → 0.1930` (`1.54`) | `0.1269 → 0.1945` | `0.01243 → 0.03279` (`2.64`) | `0.00472 → 0.01882` (`+0.0141` / `3.99`) | `0.00324 → 0.01526` (`4.71`) |
| **`v6_B_corr_R4b`** (gr. 2001) | Bifolios strict | `0.1079 → 0.1683` (`1.56`) | `0.1090 → 0.1700` | `0.00930 → 0.02978` (`3.20`) | `0.00411 → 0.02098` (`+0.0169` / `5.11`) | `0.00354 → 0.01724` (`4.87`) |
| **`Timm_raw`** | Pages 50/50 | `0.1321 → 0.1196` (`0.91`) | `0.1362 → 0.1227` | `0.01917 → 0.01890` (`0.99`) | `0.02401 → 0.01610` (`-0.0079` / `0.67`) | `0.01938 → 0.00924` (`0.48`) |
| **`Timm_clean`** | Pages 50/50 | `0.1164 → 0.1060` (`0.91`) | `0.1188 → 0.1075` | `0.01412 → 0.01321` (`0.94`) | **`0.01884 → 0.01198`** (`-0.0069` / `0.64`) | `0.01322 → 0.00641` (`0.49`) |
| **`latin_pline16`** (9,0k) | Pages 50/50 | `0.1630` (non fus.) | `0.1729` | `0.04642` | **`0.04127`** | `0.03128` |
| **`latin_apuleius_23k`** (23k) | Pages 50/50 | `0.2630` (non fus.) | `0.2732` | **`0.10105`** | **`0.07938`** | `0.06880` |
| **`latin_apuleius_full`** (53k) | Pages 50/50 | `0.3419` (non fus.) | `0.3512` | `0.13322` | `0.11846` | `0.10845` |
| **`italian_manzoni_23k`** (23k) | Pages 50/50 | `0.7942` (non fus.) | `0.8216` | `0.44931` | **`0.38445`** | `0.36032` |
| **`italian_manzoni_slice2_23k`** | Pages 50/50 | `0.7001` (non fus.) | `0.7261` | `0.37043` | **`0.34055`** | `0.31179` |

### 2.4 Stabilité multi-graines de `v6_B` (`2001..2010`, 10 graines, split bifolios strict)

| Variante `v6_B` / `v4_B` | `WB_bug` av. → ap. | `WB_cal` av. → ap. | **`Dir_wb1` avant** (moy. ± sd) | **`Dir_wb1` après** (moy. ± sd) | $\Delta$ absolu (`Dir_wb1`) | `Dir_lap1` av. → ap. |
|---|---|---|---|---|---|---|
| `v4_B_R4` | `0.0933 → 0.1559` | `0.00844 → 0.02492` | `0.00238 ± 0.00176` | `0.01142 ± 0.00320` | `+0.00904` | `0.00140 → 0.00865` |
| `v6_B_orig_R6A` (`accord=0.28`) | `0.1188 → 0.1725` | `0.01500 → 0.03473` | **`0.00308 ± 0.00108`** | **`0.00989 ± 0.00247`** | **`+0.00681`** | `0.00184 → 0.00756` |
| `v6_B_accordB` (`accord=0.669`) | `0.1345 → 0.1998` | `0.01624 → 0.03962` | **`0.00584 ± 0.00185`** | **`0.01852 ± 0.00347`** | **`+0.01268`** | `0.00425 → 0.01516` |
| `v6_B_corr_R4` (param. B + v6) | `0.1202 → 0.1836` | `0.01285 → 0.03305` | **`0.00506 ± 0.00115`** | **`0.01840 ± 0.00234`** | **`+0.01334`** | `0.00353 → 0.01466` |
| `v6_B_corr_R4b` (param. 4b + v6) | `0.1000 → 0.1629` | `0.00945 → 0.02587` | **`0.00530 ± 0.00184`** | **`0.01721 ± 0.00387`** | **`+0.01191`** | `0.00392 → 0.01345` |
| *Référence `ZL_B` (bifolios)* | *`0.2007 → 0.2641`* | *`0.02970 → 0.05818`* | ***`0.04473`*** | ***`0.07454`*** | ***`+0.02981`*** | *`0.04142 → 0.06836`* |

### 2.5 Ce que change la correction du Biais 2

1. **Disparition de la fausse proximité `v4/v6` vs `ZL_B`** : sous le bug Witten-Bell, `v6_B` (`0.119`) atteignait ~60 % de `ZL_B` (`0.201`) ; en gain OOS propre (`Dir_wb1`, bifolios), `v6_B_orig_R6A` (`0.00308`) n'atteint que **6,9 %** de `ZL_B` (`0.04473`), et même `v6_B_corr_R4` (`0.00506`) n'en atteint que **11,3 %**.
2. **Correction de l'inversion contre le latin** : l'affirmation de `research/2027-01-02-signes-interchangeables/RAPPORT.md:42` selon laquelle « avant toute fusion, les pages B du Voynich ont déjà une dépendance supérieure à celle du latin » venait à la fois de la taille réduite de Pline livre 16 (`9,0k` mots vs `23k` pour Voynich B) **et** de l'artefact Witten-Bell (`0.216 > 0.163`). À longueur appariée (`23k` mots), `latin_apuleius_23k` obtient **`0.07938` bits** (`Dir_wb1`) et `0.10105` (`WB_cal`), soit **1,8× à 3,4× `ZL_B` avant fusion** (`0.04473` / `0.02970`) ; l'italien de Manzoni (`23k`) atteint **`0.341–0.384` bits** (7,6–8,6× `ZL_B`).
3. **Instabilité du ratio multiplicatif `après / avant`** : sur les générateurs `v4`/`v6`, la valeur `avant` est quasi nulle (`0.0008–0.0058`), ce qui fait exploser le ratio (`×2` à `×71` selon la graine !). En **delta absolu ($\Delta$ bits)**, `ZL_B` (`+0.0298` bits) et `IT_B` (`+0.0317` bits) montrent une hausse absolue **2,2× à 4,4× supérieure** à `v6_B` (`+0.0068` sur `R6A`, `+0.0127–0.0133` sur `R4/accordB`), tandis que `Timm_clean` **baisse** (`-0.0069` bits, `×0.64`).

---

## 3. Biais 3 — Ingestion de l'en-tête `#Properties` de Timm dans 7 scripts

### 3.1 Inventaire vérifié des 7 scripts affectés et pollution exacte

Le fichier `voynich_phase6/data/timm_generated_text.txt` (1 236 lignes brutes, 1 235 non vides) commence par **35 lignes de commentaires Java `#...`** contenant **70 tokens** (dont **15 tokens purement alphabétiques `[a-z]+`** : `shal`, `shorchdy`, `okeor`, `okain`, `shedy`, `pchedy`, `qotchedy`, `qotar`, `ol`, `lkar`, `token`, `tokens`, `of`, `of`, `of`, et un token maximal de **47 caractères** : `#method.morph.use_word_final_substitutions=true`), suivis de **1 200 lignes de données** propres (**10 832 tokens**, longueur maximale **13 caractères**, 0 token `>15` car.).

Les **7 scripts** qui lisent ce fichier sans filtrer les lignes commençant par `#` ont tous été vérifiés ligne par ligne :
1. `research/2026-12-08-message-ou-generateur/executer.py:43`
2. `research/2026-12-08-message-ou-generateur/mesures.py:98`
3. `research/2026-12-16-repertoire/repetition.py:48`
4. `research/2026-12-17-roues-combinatoires/roues.py:56`
5. `research/2026-12-18-listes-et-nombres/listes.py:95`
6. `research/2026-12-19-fabrication/batterie.py:107`
7. `research/2027-01-02-signes-interchangeables/fusion.py:84`

*(Note de périmètre : `research/2026-12-12-initiales-masquees/src/repeats.py:38-40` conserve volontairement ces lignes avec le commentaire explicite `# Preserve the published Timm calculation here only, with its comment lines.` afin de rejouer `repetition.py:48`, tandis que sa propre analyse propre à la ligne 229 retire bien `#`.)* En outre, l'ingestion des 35 lignes d'en-tête décale toutes les frontières de pages de 30 lignes sur l'ensemble du fichier (`1 235` vs `1 200` lignes).

### 3.2 Impact quantitatif avant / après sur toutes les métriques affectées

| Famille / Script | Métrique | Timm brut (`10 902` tok.) | Timm propre (`10 832` tok.) | Delta (`propre - brut`) | Variation relative |
|---|---|---|---|---|---|
| **Longueur** | `mean_len` | `4.7600` | `4.7047` | `-0.0553` | `-1,16 %` |
| **Longueur** | `variance` | `4.0307` | `2.4336` | **`-1.5971`** | **`-39,6 %`** |
| **Longueur** | **`fano_len` ($\sigma^2/\mu$)** | **`0.8468`** | **`0.5173`** | **`-0.3295`** | **`-38,9 %`** |
| **Longueur** | **`skewness`** | **`6.2489`** | **`0.1737`** | **`-6.0752`** | **`-97,2 %` (÷36)** |
| **Longueur** | `max_len` / `count_gt_15` | `47` / `22` | `13` / `0` | `-34` / `-22` | `-100 %` (`>15`) |
| **Entropie car.** | `h2` legacy (sans `$`) | `2.20044` | `2.13764` | **`-0.06280` bits** | `-2,85 %` |
| **Entropie car.** | **`h2` propre (avec `$`)** | **`2.08222`** | **`2.02261`** | **`-0.05961` bits** | `-2,86 %` |
| **S83 (`fusion.py`)** | `WB_bug` (`obs - nul`) avant → après | `0.13211 → 0.11960` | `0.11645 → 0.10598` | `-0.01566` / `-0.01362` | `-11,9 %` / `-11,4 %` |
| **S83 (`fusion.py`)** | **`WB_cal` avant → après** | `0.01917 → 0.01890` | **`0.01412 → 0.01321`** | `-0.00505` / `-0.00569` | **`-26,3 %`** / `-30,1 %` |
| **S83 (`fusion.py`)** | **`Dir_wb1` avant → après** | `0.02401 → 0.01610` | **`0.01884 → 0.01198`** | `-0.00517` / `-0.00412` | **`-21,5 %`** / `-25,6 %` |
| **S83 (`fusion.py`)** | **`Dir_lap1` avant → après** | `0.01938 → 0.00924` | **`0.01322 → 0.00641`** | `-0.00616` / `-0.00283` | **`-31,8 %`** / `-30,6 %` |
| **`Excess_I`** (blocs 100 m., `min_f=5`, 50 shuf., gr. `20261225`) | `excess_i_token_weighted_bits` (réf. `ZL_B = 0.23267`) | `0.41979` | **`0.40030`** | `-0.01949` bits | `-4,64 %` |
| **`Excess_I`** | `excess_i_type_mean_bits` (réf. `ZL_B = 0.10084`) | `0.42429` | `0.40911` | `-0.01518` bits | `-3,58 %` |
| **`Rep_ratio(k=1)`** | Global (`ZL_B = 2.0029`) | `1.5402` (`104/67.52`) | `1.5168` (`103/67.91`) | `-0.0234` | `-1,52 %` |
| **`Rep_ratio(k=1)`** | Strate rare `freq 2..5` (`ZL_B = 11.21`) | `20.4157` (`8/0.392`) | **`17.9253`** (`7/0.391`) | `-2.4904` | `-12,2 %` |
| **`repetition.py`** | 9k (`d1 / d2 / d3`) | `0.890 / 1.269 / 1.039` | `0.892 / 1.271 / 1.041` | `+0.002 / +0.002 / +0.002` | quasi nul |
| **`repetition.py`** | Texte complet (`d1 / d2 / d3`) | `0.849 / 1.270 / 1.103` | `0.874 / 1.320 / 1.137` | `+0.025 / +0.050 / +0.034` | `+2,9 %` à `+3,9 %` |
| **`batterie.py`** (`gr=1, n=30`) | `debut_de_ligne_bits` | `0.0700` | **`0.0623`** | `-0.0077` | **`-11,0 %`** |
| **`batterie.py`** | `repetition_immediate_rapport` | `0.883` | `0.939` | `+0.056` | `+6,3 %` |
| **`batterie.py`** | `ressemblance_voisins_ecart` | `0.0257` | `0.0284` | `+0.0027` | `+10,5 %` |
| **`mesures.py`** (`gr=7`) | `ordre_bits` / `debut_de_ligne_bits` | `0.0734` / `0.0691` | `0.0668` / **`0.0593`** | `-0.0066` / `-0.0098` | `-9,0 %` / **`-14,2 %`** |
| **`listes.py`** (`gr=20261218`) | **`chaines_debuts_de_ligne` rapport** | **`1.37`** (`0.0277 / 0.0201`) | **`1.22`** (`0.0233 / 0.0191`) | **`-0.15`** | **`-10,9 %`** |
| **`listes.py`** | `alignement_vertical` / `suites_repetees` | `1.61` / `1.69` | `1.56` / `1.65` | `-0.05` / `-0.04` | `-3,1 %` / `-2,4 %` |
| **`roues.py`** | `rapport` / `sens_fins` / `sens_debuts` | `1.054` / `-0.1540` / `0.1497` | `1.057` / `-0.1455` / `0.1465` | `+0.003` / `+0.0085` / `-0.0032` | faible |

**Conclusion Biais 3** : l'en-tête `#Properties` ne change pas les conclusions qualitatives de `roues.py` ni le fait que Timm garde un `Excess_I` élevé (`0.400` bits, 1,7× `ZL_B`) et baisse après fusion S83 (`0.0188 → 0.0120`), mais il **faussait gravement** : (i) la distribution de longueurs (`fano` `0.847 → 0.517`, `skewness` `6.25 → 0.17`), (ii) `h2` (`-0.060` bits), (iii) la dépendance bigramme OOS de Timm (`-21,5 %` à `-31,8 %`), et (iv) les métriques de début de ligne (`listes.py` `1.37 → 1.22`, `mesures.py` `-14,2 %`).

---

## 4. Biais 4 — `f115r` (`<@H=2>/<@H=3>`), pontage `<->`/`None`/`<~>`, et `$` manquant dans `h2`

### 4.1 `f115r` et recensement complet des parseurs de main dans le dépôt

- **Unicité de `f115r`** : `f115r` est **l'unique folio** dans **à la fois** `ZL3b-n.txt` (en-tête ligne `8271` : `$Q=T $P=U $F=y $B=2 $I=S $L=B $H=@`, `<@H=2>` ligne `8277` à `f115r.1`, `<@H=3>` ligne `8297` à `f115r.13`) et `IT2a-n.txt` (lignes `5302`, `5303`, `5315`) portant `$H=@` ou une balise inline `<@...>`. Aucun autre folio du manuscrit ne contient de balise `<@...>`.
- **Découpage exact** : **12 lignes** (`f115r.1–12`) appartiennent à la **Main 2** (`128` tokens propres en ZL + `1` illisible sur `f115r.1` ; `120` tokens propres en IT) et **33 lignes** (`f115r.13–45`) à la **Main 3** (`331` tokens propres en ZL + `1` illisible sur `f115r.22` ; `324` tokens propres en IT). Total : **45 lignes `P0`** (`459` tokens ZL, `444` tokens IT), dont **43 lignes** entrent dans `research/2026-12-20-round-7/data/common-loci.csv` (`11` H2 et `32` H3, les 2 lignes avec illisible ZL étant exclues par le filtre Round 7).
- **Recensement sur tout le dépôt (`75` scripts Python parsant `$H` dans les fichiers IVTFF)** :
  - **9 scripts** suivent correctement les balises inline `<@H=...>` (`initiales-masquees/src/corpus.py`, `verify101.py`, `locate112.py`, `messages-en-double/corpus.py`, `remplissage/pages.py`, `rotation-des-signes/manuscript.py`, `recettes141.py`, `audit155.py`, `round-8/inventory.py`).
  - **7 scripts** traitent explicitement `f115r` ou `@`.
  - **3 scripts** suppriment `<@H=...>` par regex sans mettre à jour la main (`robust.py`, `frontieres136.py`, `lines155.py`) — auxquels s'ajoute `two_constraints.py:93-94, 104` qui mappe `$H=@` vers `hand='?'` tout en effaçant `<@H=2>`/`<@H=3>`.
  - **56 scripts** ignorent complètement `<@H=...>`.

#### Récupération exacte des comptes H2 / H3 et impact sur Round 7 (Contrastes E et I) et `sens_ordre`

| Indicateur / Strate | Avant (en-tête seul, `H@`/`H?`) | Après (balises `<@H=2>/<@H=3>`) | Delta |
|---|---|---|---|
| **ZL prose `H2` / `H3` / `H@`** (lignes ; tokens) | `1 228` (`10 779`) / `1 186` (`11 685`) / `45` (`459`) | **`1 240` (`10 907`) / `1 219` (`12 016`) / `0` (`0`)** | `H2: +12` (`+128`), `H3: +33` (`+331`) |
| **IT prose `H2` / `H3` / `H@`** (lignes ; tokens) | `1 228` (`10 704`) / `1 185` (`11 551`) / `45` (`444`) | **`1 240` (`10 824`) / `1 218` (`11 875`) / `0` (`0`)** | `H2: +12` (`+120`), `H3: +33` (`+324`) |
| **Round 7 `common-loci.csv` (`1 837` lignes)** : `H2` / `H3` / `H?` | `817` / `927` / `43` | **`828` / `959` / `0`** | `H2: +11`, `H3: +32`, `H?: -43` |
| **R7 `1 837` `B_all` Contraste E / Contraste I** (ZL) | `E gap = +0.16265` / `I gap = +0.39341` | `E gap = +0.16265` / `I gap = +0.39341` | **`0.00000`** (invariant car `$L=B` inclus) |
| **R7 `1 837` `ZL H2` Contraste E** (`gap`, strates, feuilles) | `+0.09071` (`38` strates, `11` feuilles) | **`+0.09208`** (`39` strates, **`12` feuilles**) | `+0.00137` (`+1` feuille) |
| **R7 `1 837` `ZL H3` Contraste E** (`gap`, strates, feuilles) | `+0.20590` (`25` strates, `7` feuilles) | **`+0.20630`** (`26` strates, `7` feuilles) | `+0.00040` (`+1` strate) |
| **R7 `1 837` `IT H2` / `IT H3` Contraste E** (`gap`) | `+0.10196` / `+0.20508` | `+0.10303` / `+0.20551` | `+0.00107` / `+0.00043` |
| **Tous `B P0` (`2 258` ZL) `H2` Contraste I** (`gap`, strates, feuilles) | `+0.41819` (`65` str., `8` f.) | **`+0.42482`** (`66` str., **`9` f.**) | `+0.00663` (`+1` strate/feuille) |
| **Réplication bifolios impairs vs pairs (R7 `1 837`, ZL)** | Contraste E : impairs `+0.12571` (`10` f.), pairs `+0.20583` (`9` f.) | Contraste I : impairs `+0.39471` (`7` f.), pairs `+0.39145` (`6` f.) | **Répliqué sur les 2 moitiés disjointes** |
| **Réplication bifolios impairs vs pairs (R7 `1 837`, IT)** | Contraste E : impairs `+0.13449`, pairs `+0.20243` | Contraste I : impairs `+0.35074`, pairs `+0.33901` | **Répliqué sur les 2 moitiés disjointes** |
| **`sens_ordre` (moy. 10 gr., non ponté) `ZL H2` / `ZL H3` (toute prose)** | `0.21029` (`9 349` p.) / `0.24590` (`10 426` p.) | `0.20770` (`9 465` p.) / `0.24836` (`10 723` p.) | `-0.00259` / `+0.00246` |
| **`sens_ordre` (moy. 10 gr., non ponté) `IT H2` / `IT H3` (toute prose)** | `0.17029` (`9 307` p.) / `0.21840` (`10 332` p.) | `0.17091` (`9 415` p.) / **`0.20359`** (`10 623` p.) | `+0.00062` / **`-0.01481`** |

*(Précision : `ZL H3` toute prose comprend `1 133` lignes en Langue B, `80` lignes en Langue A et `6` lignes `$L=?`, soit `1 219` lignes et `10 723` paires propres ; le sous-ensemble `ZL_H3_B` ci-dessous restreint à `$L=B` compte `1 133` lignes et `10 028` paires propres.)*

### 4.2 Pontage des trous `<->`, `None` (illisibles) et `<~>` (`commun.py:47`, `batterie.py:71`, `inventory.py:45`)

Dans `research/2026-12-08-message-ou-generateur/commun.py:47`, `re.sub(r"<->", " ", ...)` transforme les interruptions de dessin en simple espace ; dans `batterie.py:71`, `[w for w in l if w]` supprime les `None` (mots illisibles) et recolle artificiellement le mot précédent au mot suivant ; enfin `inventory.py:45` supprime `<~>` sans séparateur, concaténant **6 paires** sur `f34r.4–9` en ZL (`ZL:1416–1422`, 0 occurrence en IT).

| Sous-corpus prose | Lignes (avec trou) | Paires propres | Paires pontées (**+fausses**, dont `<->`/`<~>` + `None`) | `sens_ordre` (10 gr.) ponté → propre (**delta / %**) | `Dir_wb1` ponté → propre | `rep_rate` ponté → propre | `sim_voisins` ponté → propre |
|---|---|---|---|---|---|---|---|
| **`ZL_A`** | `1 557` (**`515`**, `33,1 %`) | `9 046` | `9 637` (**`+591`**, `+6,5 %` : `518` + `73`) | `0.17379 →` **`0.19575`** (**`-0.02197`**, **`-11,22 %`**) | `0.02460 →` **`0.02648`** (`-7,1 %`) | `0.00986 → 0.01017` | `0.23331 → 0.23483` |
| **`IT_A`** | `1 557` (`476`, `30,6 %`) | `8 952` | `9 524` (**`+572`**, `+6,4 %` : `556` + `16`) | `0.18256 →` **`0.19388`** (**`-0.01132`**, **`-5,84 %`**) | `0.01623 →` **`0.01892`** (`-14,2 %`) | `0.01071 → 0.01106` | `0.24023 → 0.24270` |
| **`ZL_B`** | `2 477` (`307`, `12,4 %`) | `20 258` | `20 562` (**`+304`**, `+1,5 %` : `220` dont `6 <~>` + `84`) | `0.20343 → 0.20546` (`-0.00204`, `-0,99 %`) | `0.05139 →` **`0.05370`** (`-4,3 %`) | `0.00919 → 0.00908` | `0.23041 → 0.23083` |
| **`IT_B`** | `2 466` (`193`, `7,8 %`) | `20 097` | `20 331` (**`+234`**, `+1,2 %` : `213` + `21`) | `0.17656 → 0.17748` (`-0.00092`, `-0,52 %`) | `0.04185 → 0.04279` (`-2,2 %`) | `0.00920 → 0.00916` | `0.23558 → 0.23607` |
| **`ZL_H2_B`** | `1 239` (`189`, `15,3 %`) | `9 465` | `9 668` (`+203` : `167` + `36`) | `0.20445 → 0.20770` (`-0.00325`, `-1,57 %`) | `0.04274 →` **`0.04500`** (`-5,0 %`) | `0.01014 → 0.00993` | `0.22452 → 0.22530` |
| **`ZL_H3_B`** | `1 133` (`82`, `7,2 %`) | `10 028` | `10 091` (`+63` : `17` + `46`) | `0.24582 → 0.24582` (`0.00000`) | `0.02518 → 0.02577` (`-2,3 %`) | `0.00832 → 0.00828` | `0.23301 → 0.23308` |

**Résultat directionnel majeur** : le pontage ne *gonfle* pas la structure locale, il la **dilue** systématiquement. Les paires fabriquées à travers une tige botanique (`<->`) ou un mot illisible (`None`) ne sont pas des bigrammes adjacents réels ; les injecter dans le texte abaisse artificiellement `sens_ordre` de **`-11,22 %`** sur `ZL_A` (et `-5,84 %` sur `IT_A`) ainsi que `Dir_wb1` de **`-4,3 %` à `-14,2 %`** sur l'ensemble des sections.

### 4.3 Omission de la borne finale `$` dans `h2` (`batterie.py:79` : `s = "^" + w`)

| Corpus | Tokens | `h2` legacy (sans `$`, `^` seul) | **`h2` propre (avec `^` et `$`)** | Inflation par omission de `$` (bits/car.) |
|---|---|---|---|---|
| **`ZL_B` prose** | `23 039` | `2.17631` | **`1.99613`** *(passe sous 2,0 bits !)* | **`+0.18018`** |
| **`IT_B` prose** | `22 797` | `2.18706` | **`2.00421`** | **`+0.18285`** |
| **`ZL_H2` prose** (après `f115r`) | `10 907` | `2.12528` | **`1.94022`** | **`+0.18507`** |
| **`IT_H2` prose** (après `f115r`) | `10 824` | `2.14044` | **`1.95154`** | **`+0.18890`** |
| **`ZL_H3` prose** (après `f115r`) | `12 016` | `2.19696` | **`2.02351`** | **`+0.17346`** |
| **`IT_H3` prose** (après `f115r`) | `11 875` | `2.20390` | **`2.02883`** | **`+0.17507`** |
| **`ZL_A` prose** | `11 194` | `2.31877` | **`2.14313`** | **`+0.17564`** |
| **`IT_A` prose** | `11 081` | `2.31170` | **`2.13938`** | **`+0.17231`** |
| **`Timm_clean`** | `10 832` | `2.13764` | **`2.02261`** | **`+0.11502`** |
| **`v4_B` (`REGLAGES4`, moy. 50 gr., a / c)** | `23 039` | `2.19356` / `2.21746` | **`2.06805` / `2.09113`** | `+0.12551` / `+0.12633` |
| **`italian_manzoni_23k`** | `23 000` | `3.22261` | `3.13736` | `+0.08525` |
| **`latin_apuleius_23k`** | `23 000` | `3.35513` | `3.34358` | **`+0.01155`** |
| **`latin_pline16`** | `8 998` | `3.36547` | `3.35485` | **`+0.01062`** |

**Conséquence critique de cette asymétrie (16× plus forte sur le Voynich que sur le latin)** :
1. En Voynich, les finales rigides (`y`, `n`, `m`, `r`, `l`) prédisent presque déterministiquement la fin de mot `$`. Omettre `$` supprime la transition la moins entropique du script, ce qui gonfle `h2` de **`+0.180` bits** sur Voynich B (et **`+0.185`–`+0.189`** sur la Main 2) contre seulement **`+0.011` bits** en latin.
2. **Inversion de signe `Timm_clean` vs `ZL_B`** : sans `$`, `Timm_clean` (`2.138`) semblait avoir une entropie *inférieure* à `ZL_B` (`2.176`, écart `-0.039` bits) ; avec `$`, l'ordre s'inverse : `ZL_B` (`1.9961`) est **en dessous** de `Timm_clean` (`2.0226`, écart **`+0.0265` bits**).
3. **Quadruplement de l'erreur `h2` de `v4_B`** : sans `$`, `v4_B` (protocole `a`) ne dépassait `ZL_B` que de `+0.0176` bits (`2.1936` vs `2.1760`) ; avec `$`, l'écart **quadruple** à **`+0.0720` bits** (`2.0681` vs `1.9961`), et monte à **`+0.0950` bits** hors échantillon (bifolios, `2.0911` vs `1.9961`).

---

## 5. Biais 5 — Absence de `fRos` et `f116v` dans `IT2a-n.txt` (comparaison à 3 séries)

### 5.1 Inventaire différentiel exact `ZL3b-n` vs `IT2a-n`

- **Folios** : `227` dans `ZL3b-n.txt` vs `225` dans `IT2a-n.txt` (`225` folios partagés, **0 différence de métadonnées d'en-tête** sur ces 225 folios).
- **2 folios présents uniquement dans ZL** :
  - **`fRos`** (`ZL:5253`, `$Q=N $P=D $B=1 $I=C $L=B $H=4 $C=3`) : **160 loci** (`11` prose `Pb`, `0` `P0`, `137` étiquettes `L0`, `12` circulaires `Ca`/`Cc`), **526 tokens propres** (`37` en prose `Pb`, `14` illisibles). **`fRos` est l'unique folio de tout le manuscrit combinant `$H=4` et `$L=B`.**
  - **`f116v`** (`ZL:8499`, `$Q=T $P=X $F=z $B=1 $I=T $H=3 $X=V`, sans `$L=`) : **1 locus** `@Lx`, **2 tokens propres**.
- **Loci différentiels sur les 225 folios partagés** : `5 214` loci communs (dont `2 719` présentent au moins une différence de token entre ZL et IT), **`10` loci ZL-uniquement** (9 étiquettes `L*` et **1 ligne de prose `+P0`**, `f106r.29`, 11 tokens), et **`1` locus IT-uniquement** (`f89v2.26`, `!Lf`, 0 token propre).

### 5.2 Comparaison complète à 3 séries : `ZL_full` vs `ZL_aligned_IT` vs `IT_full`

La comparaison sépare proprement l'**effet de couverture (`ZL_full − ZL_aligned_IT`)**, dû uniquement à `fRos` et `f116v`, de l'**effet de transcription (`ZL_aligned_IT − IT_full`)** à folios rigoureusement identiques.

#### Profils linguistiques et morphologiques

| Strate | Série | Folios / Loci / Tokens | Types / TTR | `mean_len` / `fano_len` | `h2` propre (`$`) | `ed/d` | `edy/dy` | `qo_rate` | `edy_rate` | `ch/(ch+sh)` |
|---|---|---|---|---|---|---|---|---|---|---|
| **Langue B prose** | `ZL_full` | `83` / `2 478` / `23 039` | `4 762` / `0.2067` | `5.088` / `0.6205` | `1.9961` | `0.5518` | `0.7260` | `0.1767` | `0.1728` | `0.6843` |
| **Langue B prose** | `ZL_aligned_IT` | `82` / `2 467` / `23 002` | `4 754` / `0.2067` | `5.088` / `0.6203` | `1.9958` | `0.5520` | `0.7261` | `0.1768` | `0.1729` | `0.6841` |
| **Langue B prose** | `IT_full` | `82` / `2 466` / `22 797` | `4 813` / `0.2111` | `5.159` / `0.5486` | `2.0042` | `0.5496` | `0.7246` | `0.1785` | `0.1748` | `0.6847` |
| **Langue B tous loci** | `ZL_full` | `83` / `2 809` / `23 901` | `4 990` / `0.2088` | `5.076` / `0.6302` | `2.0120` | `0.5432` | `0.7203` | `0.1713` | `0.1701` | `0.6853` |
| **Langue B tous loci** | `ZL_aligned_IT` | `82` / `2 649` / `23 375` | `4 845` / `0.2073` | `5.081` / `0.6255` | `2.0019` | `0.5489` | `0.7244` | `0.1747` | `0.1719` | `0.6843` |
| **Langue B tous loci** | `IT_full` | `82` / `2 648` / `23 175` | `4 917` / `0.2122` | `5.151` / `0.5554` | `2.0113` | `0.5462` | `0.7223` | `0.1764` | `0.1736` | `0.6851` |
| **Main 4 prose** | `ZL_full` | `10` / `100` / **`539`** | `381` / `0.7069` | `4.855` / `0.7324` | `2.2208` | **`0.0833`** | **`0.1633`** | `0.0594` | **`0.0148`** | `0.6898` |
| **Main 4 prose** | `ZL_aligned_IT` | `9` / `89` / **`502`** | `356` / `0.7092` | `4.837` / `0.7309` | `2.2153` | **`0.0526`** | **`0.0930`** | `0.0558` | **`0.0080`** | `0.6784` |
| **Main 4 prose** | `IT_full` | `9` / `89` / `489` | `358` / `0.7321` | `4.963` / `0.6631` | `2.2350` | `0.0448` | `0.0930` | `0.0552` | `0.0082` | `0.6881` |
| **Main 4 tous loci** | `ZL_full` | `27` / `894` / **`3 559`** | `1 740` / `0.4889` | `5.060` / `0.7694` | `2.2534` | **`0.1937`** | **`0.2777`** | `0.0233` | **`0.0360`** | `0.7616` |
| **Main 4 tous loci** | `ZL_aligned_IT` | `26` / `734` / **`3 033`** | `1 514` / `0.4992` | `5.097` / `0.7562` | `2.2316` | **`0.1541`** | **`0.2204`** | `0.0237` | **`0.0264`** | `0.7618` |
| **Main 4 tous loci** | `IT_full` | `26` / `732` / `3 014` | `1 587` / `0.5265` | `5.133` / `0.7195` | `2.2858` | `0.1369` | `0.1972` | `0.0236` | `0.0232` | `0.7675` |
| *`fRos` seul (ZL)* | *tous loci / prose Pb* | *`1` / `160` (`526`) — `11` (`37`)* | *`351` / `0.6673`* | *`4.844` / `0.8388`* | *`2.1563`* | ***`0.3347`*** | ***`0.4898`*** | *`0.0209`* | ***`0.0913`*** | *`0.7603`* |

**Coup de projecteur sur `fRos`** :
- En incluant `fRos` dans la Main 4, le volume de la Main 4 augmente de **`+17,3 %`** (`3 033 → 3 559` tokens), son ratio `ed/d` bondit de **`+25,7 %`** sur tous les loci (`0.1541 → 0.1937`) et de **`+58,3 %`** en prose (`0.0526 → 0.0833`), `edy/dy` bondit de **`+26,0 %`** (`0.2204 → 0.2777`, et **`+75,5 %`** en prose `0.0930 → 0.1633`), et `edy_rate` augmente de **`+36,4 %`** (`0.0264 → 0.0360`) !
- Parallèlement, sur l'ensemble des 227 folios ZL en TF-IDF page par page, **aucun des 10 plus proches voisins de `fRos` n'est de la Main 4** : les **10 sur 10** sont de **Langue B** (`6` Main 2 + `4` Main 3), dont **4 parmi les 8 premiers** proviennent du **même dépliant physique `f85–f86` (`Q=N`)** (`#1 f85r2` cos `0.236`, `#4 f85r1` `0.229`, `#6 f86v4` `0.221`, `#8 f86v5` `0.208`). Toute comparaison ZL vs IT portant sur la Main 4 sans alignement de `fRos` confond donc une différence de transcription avec l'inclusion d'un folio lexicalement et morphologiquement **Langue B**.

#### Gain bigramme OOS (Dirichlet), Contrastes E/I et localité par bifolio (3 séries)

| Test / Métrique | `ZL_full` | `ZL_aligned_IT` | `IT_full` | Effet couverture (`ZL_full - ZL_al`) | Effet transcription (`ZL_al - IT`) |
|---|---|---|---|---|---|
| **`Dir_wb1` Langue B prose — split pages 50/50** | **`+0.05370`** | **`+0.04866`** | `+0.04279` | **`+0.00504` (`+9,4 %` ! artefact de parité)** | `+0.00587` |
| **`Dir_wb1` Langue B prose — split bifolios strict** | **`+0.04473`** | **`+0.04467`** | `+0.03656` | **`+0.00006` (invariant !)** | **`+0.00811`** |
| **`Dir_wb1` Langue B tous loci — split pages 50/50** | `+0.05567` | `+0.04916` | `+0.04380` | **`+0.00651` (parité + `fRos`)** | `+0.00536` |
| **`Dir_wb1` Langue B tous loci — split bifolios** | `+0.04690` | `+0.04531` | `+0.03692` | `+0.00159` | `+0.00839` |
| **`Dir_wb1` Main 4 tous loci — split pages 50/50** | `+0.00401` | `+0.00297` | `+0.00238` | `+0.00104` | `+0.00059` |
| **Contraste E / I `B P0`** (`gap`) | `+0.17225` / `+0.40071` | `+0.17225` / `+0.40071` | `+0.16801` / `+0.33757` | `0.00000` / `0.00000` (`fRos` = `0 P0`) | `+0.00424` / `+0.06314` |
| **Contraste E / I `B toute prose P`** (`gap`) | `+0.16500` / `+0.40298` | `+0.16611` / `+0.40298` | `+0.16689` / `+0.34008` | `-0.00111` / `0.00000` | `-0.00079` / `+0.06290` |
| **Localité bifolios (`d ≥ 2`, 11 str., 24 paires, 5 000 perm.) `tfidf`** | `+0.05214` (`p=0.00020`) | `+0.05217` (`p=0.00020`) | `+0.05105` (`p=0.00080`) | `-0.00003` (invariant) | `+0.00112` |
| **Localité bifolios `rare_tfidf` (`2 ≤ df ≤ 4`)** | `+0.01664` (`p=0.01560`) | `+0.01664` (`p=0.01560`) | `+0.00638` (`p=0.19036`) | `0.00000` | `+0.01026` (`Herbal A` : `p=0.0128 → 0.214`, mais `Q=T` : `p=0.098 → 0.0148`) |
| **Localité bifolios `morph_L1`** | `+0.01378` (`p=0.00020`) | `+0.01378` (`p=0.00020`) | `+0.01326` (`p=0.00020`) | `0.00000` | `+0.00052` |

**Découverte méthodologique bonus sur le split alterné `pages[0::2]`** : en comparant `ZL_full` (`83` pages B prose) à `ZL_aligned_IT` (`82` pages B prose, simplement sans `fRos`), `Dir_wb1` en découpage alterné `pages[0::2]` chute de **`-0.00504` bits (`-9,4 %` !)** alors que `fRos` ne contient que `37` tokens de prose (`0,16 %` du corpus B) ! L'explication est purement structurelle : `fRos` se trouvant au milieu de la séquence (`Q=N`), son retrait **inverse la parité pair/impair** de toutes les pages suivantes (`f85–f116`), ce qui modifie l'appariement recto/verso entre les deux moitiés. À l'inverse, sous le **découpage strict par bifolios physiques impairs/pairs**, `ZL_full` (`+0.04473`) et `ZL_aligned_IT` (`+0.04467`) sont identiques à `0.00006` bit près, prouvant que le split par bifolios est à la fois codicologiquement sans fuite **et** immunisé contre les décalages d'indexation.

---

## 6. Module propre réutilisable (`voynich_clean_io.py`) et règles pour les Étapes 2–5

Le module `/cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step1-clean-metrics/voynich_clean_io.py` (stdlib Python pure, auto-testé avec `assert` sur l'alignement exact avec `commun.lire_ivtff`, `f115r`, `<->`/`<~>`/`None`, Timm et `ZL`/`IT`) expose une API directe pour les étapes suivantes :
- `parse_ivtff(path, track_inline_hand=True)` : suit `<@H=2>/<@H=3>` sur `f115r`, préserve la structure par segments sans jamais ponter `<->`, `<~>` ni `None`, distingue `P0` / `P*` / étiquettes et calcule les métadonnées physiques `(quire, bifolio, sheet, leaf, language, hand, illustration)`.
- `line_word_pairs(line, bridge_gaps=False)` et `count_bridging_artifacts(pages)` : extraction propre de bigrammes adjacents sans faux couples.
- `split_by_bifolio_parity(pages)` : découpage hors échantillon strict par parité de bifolio physique (recommandé par défaut sur tout le projet, en remplacement de `pages[0::2]`).
- `load_timm(strip_comments=True)` et `audit_timm_header()` : chargement propre sans les 35 lignes `#Properties`.
- `align_editions(zl_pages, it_pages)` : produit systématiquement les 3 séries `(ZL_full, ZL_aligned_IT, IT_full)`.
- `verify_pin(rel_path)` : vérification SHA-256 des sources avant calcul.

### Règles métrologiques acquises pour les Étapes 2–5
1. **Toujours entraîner et évaluer hors échantillon sur des bifolios physiques disjoints** (`split_by_bifolio_parity`) — jamais de vocabulaire ni de modèles appris sur le même jeu que le test, ni de découpage alterné `pages[0::2]` sensible aux décalages d'index et à la localité intra-bifolio.
2. **Toujours mesurer le gain bigramme hors échantillon par estimateur calibré** (`Dirichlet` ou `Witten-Bell` avec hyperparamètre choisi par CV imbriquée sur l'entraînement seul, en vérifiant `nul_check ≈ 0`) et rapporter les **deltas absolus en bits** en plus des ratios.
3. **Toujours inclure `^` et `$` dans `h2`** (et rapporter `fano_len` sur corpus propre sans `#Properties`).
4. **Toujours activer `track_inline_hand=True` (`f115r`) et `bridge_gaps=False` (`<->`, `<~>`, `None`)**.
5. **Toujours confronter `ZL_full`, `ZL_aligned_IT` et `IT_full`** dès qu'une mesure compare les deux éditions ou inclut la Main 4 (`fRos`).

---

## 7. Journal de reproductibilité et intégrité

- **Commandes exécutées** :
  - `python3 -B /cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step1-clean-metrics/voynich_clean_io.py` → `ALL SELF-TESTS PASSED.` (code de sortie `0`).
  - `python3 -B /cursor/stores/bc-68ddfe71-85ac-5df9-9421-1d8dea8aea73/internal/step1-clean-metrics/run_clean_audit.py` → `ALL 5 BIASES AUDITED SUCCESSFULLY` en `560.03 s` (code de sortie `0`), sortie `results.json` (`279 Ko`).
- **Graines fixées consignées dans `results.json["metadata"]["fixed_seeds"]`** : Biais 1 `301..350` (50 graines) ; Biais 2 `rng=20270102`, `v6` graine `2001` et multi-graines `2001..2010` (10 graines) ; Biais 3 `Excess_I=20261225`, `batterie=1`, `mesures=7`, `listes=20261218` ; Biais 4 `sens_ordre=1..10` ; Biais 5 permutations bifolios `seed=20261225`, `n_perm=5000`.
- **Intégrité du dépôt vérifiée** : `git -C /agent/repos/voynich-research rev-parse HEAD` = `718162ac949b85c81b750e18c725ccce730adf2b`, `git -C /agent/repos/voynich-research status --short --ignored` entièrement vide.
