---
cursor:
  subagentId: "bc-f8790e6c-e1ba-5335-b6af-34ce27ba1382"
---

# Audit forensique et cartographie des hypothèses du dépôt `voynich-research` (Angle 1/5)

- **Dépôt inspecté** : `/agent/repos/voynich-research` (lien `/workspace`), révision exacte `HEAD = 718162ac949b85c81b750e18c725ccce730adf2b` (`main`, arbre propre, **1 306 commits** du `b2b12b8b` le 29 octobre 2026 au `718162ac` le 20 décembre 2026).
- **Contrôle d’intégrité exécuté** : `python3 -B tools/check_handoff.py` depuis `/agent/repos/voynich-research` → **PASS** (vérifie la cohérence hors ligne du catalogue, des empreintes et de la navigation ; ne rejoue aucun solveur historique).
- **Statut épistémique strict** : **aucune lecture continue, langue, clé phonétique ou traduction du manuscrit Voynich (MS 408) n’est établie dans ce dépôt, ni dans le présent audit.**

---

## Verdict exécutif franc

**Rien de révolutionnaire ni aucun déchiffrement caché ne dort dans ce dépôt.** Le bilan prudent affiché par `/agent/repos/voynich-research/AGENTS.md` et `/agent/repos/voynich-research/README.md` est fondamentalement honnête sur son verdict négatif de traduction : aucune des 51 phases, des 161 études thématiques ni des Rounds 7, 8 et 8 bis n’a produit une clé qui se transfère sur des feuillets réservés en surpassant ses contrôles.

En revanche, l’audit forensique direct du code, des données brutes et des protocoles révèle **six constats majeurs que la lecture des seuls résumés masque ou déforme** :

1. **La principale « défaillance du générateur » célébrée par Round 7 (Contraste E : `m`/`g` en fin de ligne `wrap` vs `closure`, +16,26 pp ZL / +16,58 pp IT) souffre d’un double défaut.** D’une part, le générateur `v4` évalué dans `two_constraints.py:241` ne reçoit même pas d’indicateur de fin de paragraphe (son écart attendu est mécaniquement nul). D’autre part, dans le manuscrit lui-même, les lignes `closure` sont beaucoup plus courtes que les lignes `wrap` (40,0 car. / 6,65 mots contre 62,2 car. / 10,31 mots) : dès qu’on apparie par panneau et tranche de 10 caractères, l’écart s’effondre à **+4,30 pp (ZL) / +4,24 pp (IT)** — dans le bruit maximal de `v4` (+6,19 pp) — et sur les lignes de longueur relative `0,85–0,95`, les fins de paragraphe sont même **plus** riches en `m`/`g` (25,7 % vs 20,4 %), tandis que la somme `m/g + n` reste quasi conservée (~35 %). → **Lacune évidente à combler** (effet de marge droite vs poursuite du paragraphe) ; **Piste faible / fausse piste** sous l’interprétation « marqueur de poursuite du paragraphe ».
2. **Inversement, le signal inter-mots le plus massif du dépôt (Round 7 Contraste I : `-n` vs `-l` devant `(qo|o)?[ktl]`, +39,34 pp ZL / +34,60 pp IT, positif sur 13/13 bifeuillets et +44,18 pp hors cahier T) a été écarté par abstention purement procédurale.** L’abstention vient d’un manque d’UNE observation dans la moitié `even` (99/87 au lieu de 100/100) et du fait que 54/100 simulations `v4` échouaient elles-mêmes à atteindre 100 strates appariées. Nos vérifications sur ZL montrent un **quadripartage frontalier massif** (y compris hors `ol` : **+37,36 pp**), qui s’étend à `-o` (74,8 % de `[ktl]` nu en A et 74,2 % en B), `-l` (48,2 % nu en B contre 20,8 % en A), `-n`/`-r`/`-s` (88–95 % de `qo|o`, 5–11 % nu) et `-y`/`-d` (~50 % `qo`). → **Solution candidate** (pour le mécanisme de coupure d’espaces / morphophonologie / frontières d’unités) et **Lacune évidente à combler**.
3. **L’hypothèse « générateur sans message » (`v1`–`v7`, S79–S83) est plus faible qu’elle n’y paraît.** Malgré une fuite circulaire favorable dans `fabriquer4.py:16–25, 103–107` (la réserve de 420–1 445 mots et les marqueurs initiaux sont extraits de la section entière `V` puis évalués en recouvrement sur cette même `V`, face au split 50/50 du Voynich), `v4`–`v7` conservent **7 à 11 écarts sur 13**, échouent à généraliser de B à A, et ratent systématiquement le spectre zipfien (hapax 0,56 vs 0,68 ; classe moyenne 6–20 gonflée). De plus, dans `S83` (`fusion.py`), le verdict « non confirmé » repose sur un **piège du ratio** (`apres/avant`) : Voynich B a en réalité **le double** de la dépendance prédictive inter-mots de `v6_B` (`0,216` vs `0,106` bits, au-dessus du latin de Pline `0,163` !). → **Lacune évidente à combler**.
4. **Plusieurs résultats négatifs ou inachevés sont authentiquement solides mais souvent sur-interprétés hors de leur périmètre.** Le rejet exact du répertoire Naibbe publié de Greshko par automate (P47 : 384/404 lignes ZL et 805/807 IT rejetées *dans l’alphabet même* de Naibbe), le rejet de l’hébreu anagrammé homophonique sur Reddy B (S127 : 235/238 témoins vs 0/3 critères Voynich), et les signaux structurels locaux S146 (blanc au-dessus en cahier T), S132/S135 (dépendance début-fin `+0,24–0,27` bits sur 48/48 bifeuillets ; anti-corrélation `ee` devant `dy` vs `y`, `OR = 0,43–0,48`) et S89 (`t` vs `k` traversés en tête de mot `39/46` vs `5/32`) résistent à l’audit du code.
5. **Des trous d’archivage et bugs d’ingénierie cassent la traçabilité de segments entiers.** Les **14 phases P23–P36 ont exactement 0 fichier `.py`** dans le dépôt (214 références manquantes dans `sources/missing.csv`), trois recadrages de P31 étaient décalés (`f70v1_16`, `f71r_13`, `f71r_17`), et la phase 51 / `longbudget` (moteur phonétique Luo `xib`) a gaspillé son budget CPU dans deux `Conv1d(700, 700, 3)` exécutant **4,39 milliards de MAC par pas** pour un résultat multiplié par `context_weight = 0.0`, avant de planter à l’export sur `TypeError: int64 is not JSON serializable` — laissant les deux seuls essais terminés sans score publié dans Git et le Voynich jamais évalué.
6. **Le projet s’est enfermé dans un double optimum local.** Sur le plan cryptanalytique, seuls le **latin classique**, l’**italien (Dante/XIXe)** et l’**hébreu (anagrammé)** ont reçu des solveurs calibrés atteignant le Voynich, presque toujours en respectant les **espaces EVA** et une correspondance **1 signe (ou 1–2 morceaux) → 1 lettre**. Sur le plan méthodologique, une **« cascade de portes de calibration »** (au moins 12 études majeures arrêtées avant le manuscrit) et un basculement progressif vers la micro-réfutation de générateurs ad hoc (Round 8/8B réduit à 43 paires LCP dominées à 29/43 par le cahier M) ont consommé l’essentiel de l’effort sans jamais tester de vrais **syllabaires complets (Lasry 2024)**, de **sténographies contextuelles médiévales**, de **segmentation conjointe espace + glyphe**, ni d’autres familles linguistiques européennes ou non européennes.

---

## 1. Architecture, généalogie et inventaire quantitatif du dépôt

### 1.1 Structure matérielle et chronologie réelle (attention aux dates futures)

L’inspection directe de `/agent/repos/voynich-research/sources/research.json` (**220 entrées**), de `/agent/repos/voynich-research/sources/recovery.csv` (**588 références**, dont **214** manquantes dans `/agent/repos/voynich-research/sources/missing.csv`), de `git log` (**1 306 commits**) et des dossiers `voynich_*` / `research/` établit la répartition suivante :

| Bloc | Emplacement absolu | Entrées catalogue | Fichiers code (`.py`/`.java`) | État de reproductibilité |
|---|---|---:|---:|---|
| Phases 1–17 | `/agent/repos/voynich-research/voynich_20261028/` à `voynich_phase17/` | 17 (`snapshot_1_17`) | Présents (ex. P1: 8 `.py`, P4: 4, P6: 5, P10: 9, P17: 8) | Snapshot historique ; textes de rapports compilés sous `docs/phases/` |
| Phases 18–22 | `/agent/repos/voynich-research/voynich_phase18/` à `voynich_phase22/` | 5 (`restored_18_22`) | 37 `.py` restaurés (PR #9 / commit `7542c393`) | Reproductibles ; code restauré verbatim |
| **Phases 23–36** | `/agent/repos/voynich-research/voynich_phase23/` à `voynich_phase36/` | 14 (`partial_23_36`) | **0 `.py`, 0 `.java`** | **Lacune d’archivage majeure** : rapports/JSON seulement ; 64 manques rien que sur P25, 19 sur P29, 11 sur P28 |
| Phases 37–51 | `/agent/repos/voynich-research/voynich_phase37/` à `voynich_phase51/` | 15 (`replay_37_51`) | 82 `.py` + 1 `.java` (`P49 AuditHarness.java`) | Code restauré le 15 déc. ; P51 inachevée |
| Phase 51 Longbudget | `/agent/repos/voynich-research/voynich_phase51_longbudget/` | (rattaché P51) | **0 `.py`** (5 fichiers bilan/JSON) | Prédictions récupérées (`51001`, `51002`) absentes de Git ; `global_gate_evaluated: false` |
| Études S1–S161 | `/agent/repos/voynich-research/research/` (164 dossiers dont 19 sans `.py`) | 161 + 5 notes + 3 Rounds (`R7`, `R8`, `R8B`) | Majoritairement présents (145/164 dossiers ont `.py`) | Trois ères IA distinctes ; `R7`, `R8`, `R8B` avec kits scellés SHA-256 |

**Artefact chronologique à connaître impérativement** (documenté dans `/agent/repos/voynich-research/DECOUVERTES.md` et `/agent/repos/voynich-research/docs/JOURNAL.md`) :
- **Ère 1 (ChatGPT / Codex, 29 oct. – 18 nov. 2026)** : Phases P1–P51 et études S1–S67.
- **Ère 2 (Claude / Anthropic, exécutées les 8–9 déc. 2026)** : Études **S68–S83**, mais leurs dossiers ont été **datés artificiellement dans le futur du `2026-12-08` au `2027-01-02`** pour marquer l’ordre séquentiel ! Cela explique des anomalies apparentes dans les rapports (ex. la « Rectification du 14 décembre 2026 » sur S76 datée « 16 décembre 2026 »).
- **Ère 3 (Codex, 12–20 déc. 2026)** : Études **S84–S161**, notes `S161-model` / `suite`, puis **Round 7** (`4ddcea59`), **Round 8** (`36286723`) et **Round 8 bis** (`718162ac`).

### 1.2 Commande reproductible de contrôle d’inventaire

```sh
python3 -B /agent/repos/voynich-research/tools/check_handoff.py
python3 -B /agent/repos/voynich-research/tools/recover.py --available --ivtff --json
git -C /agent/repos/voynich-research rev-parse HEAD
git -C /agent/repos/voynich-research rev-list --count HEAD
```

---

## 2. Cartographie exhaustive des hypothèses, langues, chiffrements et modèles

### 2.1 Matrice des langues : ce qui a réellement reçu un test calibré

Un audit des 220 entrées de `/agent/repos/voynich-research/sources/research.json` et des rapports complets révèle une **extrême asymétrie linguistique** :

| Langue / famille | Entrées concernées | Test calibré (puissance ≥80 %) ayant réellement scoré le Voynich ? | Verdict dans le dépôt | Classement |
|---|---|---|---|---|
| **Latin (classique surtout : Pline, Columelle, etc.)** | P2, P4–P10, P18–P19, P49, S31, S34, S68, S73–S76, S104, S117 | **Oui** (P4, P6, P10, P18, P49, S68 B seul, S73 composés, S74 nuls/abrév., S75 ordres/anagrammes) | Écarté pour substitution simple, homophonie fixe ≤3, Naibbe 1–2 morceaux (B), nuls/abrév. 2 lettres, 4 ordres fixes, anagrammes par mot | **Piste faible** sous chiffrement simple EVA ; **Lacune** pour latin médiéval abrégé/sténo contextuelle |
| **Italien (Dante + romans XIXe)** | P2, P4, P6, P38, P49, S68, S73–S76, S101, S104 | **Partiel** (P4, P6, P49, S73 composés, S74, S75 ; **S68 Naibbe sans puissance** : 26,5–27,8 % témoin) | Écarté sur 1-signe-composé = 1-lettre (+ nuls, abrév., 4 ordres, anagrammes) ; **non concluant** sur Naibbe 1–2 morceaux (S68) | **Piste faible** (1-à-1) ; **Lacune** (modèle toscan/vénitien XVe, pas XIXe !) |
| **Hébreu** | S121, S125, S126, S127 | **Oui (1 famille seulement)** : S127 (anagramme intra-mot + homophonie 34→22 sur Reddy B, 235/238 témoins) | Écarté pour l’anagramme intra-mot à ordre des mots conservé (S127 : 0/3 critères Voynich) ; S125 montre que le classement 2016 de Hauer & Kondrak est reproduit par 30 simulations sans message | **Piste faible** (anagramme Hauer–Kondrak) ; **Lacune** (abjad sémitique non anagrammé / vocalisation) |
| **Allemand / haut-allemand** | S50, S51 (et mention P17 f116v) | **Non** (uniquement vérifications ponctuelles sur 3–4 groupes de f89r2) | Échec sur le 4e mot de f89r2 ; aucun solveur corpus calibré | **Lacune évidente à combler** |
| **Français / occitan** | S43, S55, P51 note Pelling f17r | **Non** (aucun solveur calibré sur prose) | Non testé systématiquement | **Lacune évidente à combler** |
| **Turc** | S130 (`lecture-orak`, hypothèse Ardic) | **Non** (borne de comptage sur finale `-ak`/`-ek` : ≥207 requis sur 2 343 lignes vs 104/3 840 témoin ; contrôle de roue incomplet) | Contrainte défavorable à la lecture constante, pas de solveur calibré | **Lacune évidente à combler** (ou piste faible pour Ardic seul) |
| **Arabe / judéo-arabe** | S42 (Pléiades/Aldébaran f68r3), S127 (2 témoins négatifs) | **Non** (zéro solveur calibré sur prose Voynich) | Échec sur table fixe f68r3 seulement | **Lacune évidente à combler** |
| **Gothique / vieil islandais** | P50, P51, `longbudget` | **Non** (utilisés uniquement en calibration du moteur Luo `xib`, jamais atteint le Voynich) | Calibration inachevée (2/5 graines, 0 score publié) | **Lacune évidente à combler** (outils phonétiques) |
| **Grec, langues slaves, finno-ougriennes, basque, persan, chinois, nahuatl, langues agglutinantes** | **0 entrée** de solveur calibré dans `research.json` | **Jamais testé** | Angle mort complet | **Lacune évidente à combler** |

### 2.2 Matrice des familles de chiffrement, codage, génération et ancrages matériels

| Famille / mécanisme | Études / phases principales | Résultat constaté | Solidité de la preuve | Classement |
|---|---|---|---|---|
| Substitution simple / homophonique fixe (1 signe ou signe composé → 1 lettre, ≤3 homophones) | P4, P6, P10, P49 (CTTS), S73, S128 | Écartée sur latin et italien (S73 : 94–100 % témoins vs 4,1–4,3 bits Voynich ; P49 : 0/8). S128 impose ≥26 valeurs pour 34 signes Reddy B si ≤2 homophones équiprobables | **Élevée** (dans le périmètre latin/italien + espaces EVA) | **Piste faible / fausse piste** |
| Substitution avec 2 tables positionnelles (initiale/finale ou après `y`) | P10, P18, P19, P27 | P10 : 99,99 % témoins, 0 lecture Voynich. P18 trouve un signal finale/latin… **reproduit par 4/6 Markov et Timm–Schinner en P19**. P27 : 8 échantillons hors bandes (mais un suffixe nul sort aussi) | **Élevée** (P19 tue l’illusion de P18) | **Piste faible / fausse piste** |
| Signes nuls (2 signes, 15 %) ou abréviations fixes (40 digrammes) | S74 | 8/8 témoins lus >99,9 %, Voynich reste à 4,0–4,5 bits sans gain d’ordre sur 16 combinaisons | **Élevée** pour ce sous-modèle étroit ; **nulle** pour une sténographie médiévale contextuelle multi-longueur | **Piste faible** (nuls/digrammes simples) ; **Lacune** (tachygraphie réelle) |
| Chiffre Naibbe (Greshko 2025) : répertoire exact publié | P1, P47, S68, S106, S108 | **Réfutation exacte** du répertoire publié par NFA (P47 : 404/3 151 ZL et 807/4 051 IT impossibles même sans espaces ni bords) ; S108 réfute le taux de perte d’espaces de 3 % (`p ≤ 2×10⁻⁸⁸`) ; S68 écarte 1–2 morceaux en B/latin (mais pas A ni italien) | **Très élevée** pour la table publiée ; **partielle** pour la famille générale (S106 montre qu’il faut ≥600 entrées sur 917 lignes) | **Piste faible / fausse piste** (table Greshko) ; **Lacune** (Naibbe/tables variables ≥600 entrées) |
| Transpositions simples & anagrammes intra-mot | S75 (latin/italien), S125–S127 (hébreu) | 4 ordres fixes écartés (32/32) ; anagrammes latin/italien écartés (Voynich 3,4–4,1 bits comme Timm vs 2,6–2,8 témoins) ; anagramme hébreu homophonique écarté (S127 : 235/238 témoins vs 0/3 Voynich) | **Élevée** pour anagrammes intra-mot à espaces fixes ; **nulle** pour transpositions par blocs/colonnes/grilles | **Piste faible / fausse piste** (anagramme par mot) ; **Lacune** (transposition multi-mots) |
| Répertoire mot-à-mot / nomenclateur continu | S76, S84, S104, S107 | S76 (répétitions immédiates 1,04–1,16 vs max 0,24 sur 47 textes) **rectifiée** par S84/S104 (le ratio n’est pas monotone avec les variantes). S104 écarte la copie continue d’un seul passage des 2 691 documents testés ; S107 ne confirme aucun des 43 doubles | **Conditionnelle** (ne couvre ni florilèges, ni recettes répétitives, ni textes hors bibliothèque, ni nomenclature à variantes) | **Lacune évidente à combler** |
| Décodeurs publics externes (Schechter, ZFD, Bax, Stalnecker, Caspari–Faccini, Averyanov, Ardic, Showerhead) | P11–P12, P40, P43, P51 note, S42, S130, S132 | P11 : scores inchangés après permutation des sens. P43 : modules Stalnecker reproduits sans valeur phonétique validée. P40 : 1/8 config compatible sans preuve. P51 note : Averyanov retire lui-même son alignement zodiacal (`p = 0,63`). S132 : bugs statistiques de Showerhead démontrés | **Très élevée** (audits exemplaires) | **Piste faible / fausse piste** (lectures sémantiques) |
| Roues combinatoires & rotation obligatoire de signes | S77, S102, S87 | S77 : 10–33 fins répétées sans direction privilégiée. S102 : 26 543/29 814 positions incompatibles avec rotation obligatoire même avec une table par vue. S87 : 78 systèmes additifs et permutations 3 états exclus | **Élevée** | **Piste faible / fausse piste** |
| Ancrages visuels, étiquettes-images, mois, couleurs, étoiles, bains, encrier | P17, P25–P26, P30–P35, P41–P42, P44–P46, S16–S67, S69–S72, S90, S103, S105, S161 | Aucun ancrage sémantique confirmé. S69 : 0 mot lié au bleu/rouge sur 119 herbiers (puissance 96–100 %). S70–S72 : 0 fin `r` sur 36 récipients, mais échoue sur tubes/bassins (`p = 0,55`). P31 : 10/12 mois sans légende autonome. S161 : arrêt calibration plume (75,8 % < 80 %) et non-identifiabilité physique | **Élevée** sur les échecs ; biais de taille d’échantillon (P25–P26 : ≤64 affectations) et manque d’expertise humaine paléographique | **Piste faible** (sans ancrage externe neuf) ; **Lacune** (expertise humaine sur f17r / f116v / herbiers) |
| Ordre des pages, reliure, marques matérielles et anneaux | P41, S90, S149–S151, S155, S158–S160 | f78v–f81r est un même bifeuillet (conduits cohérents, S150), ne classe pas les 120 ordres ; S151 : 6 taches f41r mais 0/3 contrôles ; S159 : 31/41 anneaux mais ordre alternatif identique sur chaque anneau (4 supports seulement) ; S155 : 52/46 ZL, 59/51 IT (>70 % abstentions) | **Élevée** (garde-fous excellents) | **Piste faible / fausse piste** (pour inférer l’ordre de lecture seul) |
| **Générateurs sans message (Timm–Schinner, fabrication `v1`–`v7`, R8/R8B)** | P19, P24, S79–S83, R7, R8, R8B | `v1`–`v7` approchent l’ordre/mises en page mais **échouent sur 7–11 mesures/13** (hapax, spectre, dépendance inter-mots `0,106` vs `0,216`, transfert B→A, Contraste I +39,3 pp). R8B rejette l’édition LCP du 1er mot sur 43 paires | **Sur-estimée dans le récit du dépôt** (voir Audits 1–4 ci-dessous) | **Lacune évidente à combler** (aucun générateur actuel ne reproduit le Voynich) |
| **Syllabaires / abugidas / segmentation conjointe espace+glyphe / sténographie contextuelle** | **P49 note explicitement : « Pas le solveur syllabique de Lasry (2024) »** ; P20–P22 arrêtés à 6/12 sans toucher le Voynich ; P28–P29 arrêtés avant Voynich | **Jamais testés sur le Voynich avec un solveur calibré !** | Angle mort total alors que Contraste I (+39,3 pp), S132 (couplage début-fin) et S89 (`cth`/`ckh`) pointent vers des unités sous- ou supra-lexicales | **Solution candidate** / **Lacune évidente à combler** |

---

## 3. Audit forensique approfondi : découvertes revendiquées, bugs, fuites et signaux oubliés

### Audit 1 — Round 7, Contraste E (`m`/`g` en fin de ligne : +16,26 pp ZL / +16,58 pp IT) : double biais démontré

- **Revendication du dépôt** : `/agent/repos/voynich-research/README.md`, `/agent/repos/voynich-research/DECOUVERTES.md` et `/agent/repos/voynich-research/research/2026-12-20-round-7/README.md` présentent le contraste E (`m`/`g` en fin de ligne de suite `wrap` vs fin de paragraphe `closure`) comme **le seul échec solidement établi du générateur `v4`** (+16,26 pp en ZL, +16,58 pp en IT, contre un maximum de +6,19 pp sur 100 tirages de `v4`), résumé dans `README.md` par : *« la fin de ligne dépend de la poursuite du paragraphe »*. (Seule une phrase discrète de `research/2026-12-20-round-7/METHODS_EN.md:88` reconnaît que le contrôle de marge horizontale ne sépare pas la cause de la position.)
- **Preuves forensiques exactes** (vérifiées sur les 1 837 lignes exactes de Round 7 : 1 438 `wrap`, 399 `closure`, via `/agent/repos/voynich-research/research/2026-12-20-round-7/two_constraints.py` et `/agent/repos/voynich-research/voynich_20261028/data/ZL3b-n.txt` + `IT2a-n.txt`) :
  1. **Défaut trivial du modèle nul `v4`** : dans `two_constraints.py:241`, le générateur exécute :
     `if i and i==total-1 and u()<R['marque_fin']: w=ending(w)`
     (hérité de `/agent/repos/voynich-research/research/2026-12-19-fabrication/fabriquer4.py:89–91`). `v4` ne reçoit **aucun indicateur de fin de paragraphe** ni aucune distance à la marge droite : il applique `ending(w)` uniformément à toute fin de ligne. Son écart attendu `E` est donc mécaniquement **0,00 pp** par construction (le max +6,19 pp n’est que la queue binomiale de 100 tirages autour de 0).
  2. **Confusion massive par la longueur de ligne / proximité de la marge droite** : en Currier B (ZL), les lignes `wrap` ont une longueur moyenne de **62,2 caractères / 10,31 mots** (médiane 64 / 10 ; `m`/`g` = **21,70 %**), alors que les lignes `closure` n’ont en moyenne que **40,0 caractères / 6,65 mots** (médiane 40 / 6 ; `m`/`g` = **8,27 %**). Or Round 7 n’a apparié le contraste E que sur le **panneau**, sans contrôler la longueur de ligne.
  3. **Effondrement du contraste dès qu’on contrôle la longueur de ligne** :
     - **Appariement par panneau + tranche de 10 caractères** : l’écart chute de **+16,26 pp à +4,30 pp en ZL** (`adj1 = 20,77 %`, `adj2 = 16,47 %`, `a = 487`, `b = 70`) et de **+16,58 pp à +4,24 pp en IT** (`adj1 = 20,73 %`, `adj2 = 16,49 %`, `a = 468`, `b = 72`) — **tous deux sous le maximum bruité de `v4` (+6,19 pp) !**
     - **Lignes pleines seules (`rel ≥ 0,90`, longueur / médiane des `wrap` du même panneau)** : **+3,18 pp en ZL** (`26,06 %` vs `22,89 %`, `a = 620`, `b = 31`). Pour `rel ≥ 0,85` : +6,16 pp (ZL) et +5,39 pp (IT).
     - **Stratification fine par longueur relative et conservation `m/g + n` (ZL)** :

| Longueur relative (`chars / médiane wrap panneau`) | Rôle | Effectif `n` | Taux `m`/`g` | Taux `-n` | Somme `m/g + n` |
|---|---|---:|---:|---:|---:|
| `[0,00 ; 0,50)` | `closure` | 111 | 9,0 % | 26,1 % | **35,1 %** |
| `[0,50 ; 0,70)` | `wrap` | 20 | **5,0 %** | 10,0 % | 15,0 % |
| `[0,50 ; 0,70)` | `closure` | 148 | **5,4 %** | 17,6 % | 23,0 % |
| `[0,70 ; 0,85)` | `wrap` | 60 | **8,3 %** | 11,7 % | 20,0 % |
| `[0,70 ; 0,85)` | `closure` | 83 | **6,0 %** | 18,1 % | 24,1 % |
| **`[0,85 ; 0,95)`** | `wrap` | 260 | **20,4 %** | 13,1 % | 33,5 % |
| **`[0,85 ; 0,95)`** | `closure` | 35 | **25,7 %** | 14,3 % | 40,0 % |
| `[0,95 ; 1,05)` | `wrap` | 778 | **25,6 %** | 9,6 % | **35,2 %** |
| `[0,95 ; 1,05)` | `closure` | 11 | 9,1 % | 27,3 % | **36,4 %** |

  4. **Vérification complémentaire sur coordonnées pixels `x` (cahier T, S146)** : dans `/agent/repos/voynich-research/research/2026-12-15-blanc-au-dessus/resultats/lines.csv` (186 lignes de fin de paragraphe du cahier T), les 17 `closure` en `m`/`g` ont une abscisse de fin plus élevée (`médiane x = 1 781 px`, moyenne 1 695 px) que les 169 autres (`médiane x = 1 601 px`, moyenne 1 613 px), passant de 1,9 % dans `[1 400, 1 700)` à 12,8–12,9 % au-delà de `1 700 px` (encore sous la marge droite ~2 200–2 500 px).
- **Pourquoi cela est passé inaperçu** : le protocole de Round 7 a figé l’appariement par panneau sans longueur de ligne, et testé un générateur (`v4`) dépourvu de tout mécanisme de marge ou de fin de paragraphe ; les résumés ont ensuite transformé un effet fortement confondu par la marge droite (`-n → -m` à l’approche du bord droit, où la somme `m/g + n ≈ 35 %` est quasi invariante entre fins courtes et lignes pleines !) en marqueur sémantique/discursif de « poursuite du paragraphe ».
- **Comment vérifier ou réfuter concrètement** : mesurer la distance exacte en pixels entre la fin du dernier mot et la marge droite réelle (ou l’obstacle dessiné) sur tous les panneaux de Currier B via la carte de Ryan Allen (`/agent/repos/voynich-research/research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/`), et comparer `wrap` vs `closure` à **distance-marge pixel appariée**, ainsi que le ratio `m/(m+n)` en fonction de la distance au bord droit.
- **Classement** : **Piste faible / fausse piste** (comme « marqueur de poursuite du paragraphe » réfutant un générateur) ; **Lacune évidente à combler** (allographie / abréviation de marge droite `-n → -m`).

---

### Audit 2 — Round 7, Contraste I (`-n` vs `-l` devant `(qo|o)?[ktl]`, +39,34 pp ZL / +34,60 pp IT) : signal massif occulté par une abstention procédurale

- **Ce qui a été tenté et pourquoi Round 7 s’est abstenu** : dans `/agent/repos/voynich-research/research/2026-12-20-round-7/results/B/effects.csv` et `METHODS_EN.md`, le Contraste I mesure la fréquence du préfixe `qo`/`o` sur un mot `(qo|o)?[ktl][a-z]+` après un mot fini par `-n` comparé à un mot fini par `-l`, apparié par `(panneau, radical)`. Le manuscrit obtient **+39,34 pp en ZL** (`99,19 %` vs `59,85 %`) et **+34,60 pp en IT**, positif sur **13/13 bifeuillets**, et grimpe même à **+44,18 pp** en retirant tout le cahier T (`results/B/sensitivity.csv`), alors que le maximum des 100 tirages `v4` est +13,92 pp (moyenne ≈ 0, car `two_constraints.py:210–214` et `fabriquer4.py:76` traitent `r, l, n, s` de manière identique et ne retirent jamais `o` pour créer un `[ktl]` nu).
  **Pourtant, Round 7 s’est abstenu sur I** uniquement parce que : (a) la sous-moitié `even` des bifeuillets avait **99 et 87** observations au lieu du plancher arbitraire de **100** (manqué d’**une seule** observation dans le bras 1 !), et (b) **54/100 simulations `v4` tombaient sous 100 paires appariées** — ce qui est en soi un second échec de `v4` (vocabulaire trop dispersé donc faible chevauchement de strates `(panneau, radical)`).
- **Preuves forensiques complémentaires obtenues par notre script** (`/tmp/audit_round7_deep.py` et `/tmp/audit_r7_r8_s146.py` sur `ZL3b-n.txt`) :
  1. **L’effet ne vient pas du seul mot `ol`** : en excluant totalement `left == 'ol'`, le contraste apparié reste de **+37,36 pp** (`99,47 %` après `-n` vs `62,11 %` après les autres mots en `-l` : `cheol`, `chol`, `qol`, `shol`, `al`, `dal`, `otal`, `l`) ; sur `ol` seul il atteint **+63,36 pp** (`97,56 %` vs `34,20 %`).
  2. **Structure quadripartite généralisée à toutes les finales, en Currier B ET Currier A** (toutes paires P0 non finales de ligne, ZL) :

| Finale du mot gauche | Currier B : effectif | B : `qo-` | B : `o-` | B : `(qo\|o)-` | B : **`[ktl]` nu** | Currier A : effectif | A : `(qo\|o)-` | A : **`[ktl]` nu** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`-o`** | 178 | 15,2 % | 10,7 % | 25,8 % | **74,2 %** | 147 | 25,2 % | **74,8 %** |
| **`-l`** | 992 | 20,0 % | 31,9 % | 51,8 % | **48,2 %** | 288 | 79,2 % | **20,8 %** |
| **`-y`** | 4 358 | **50,4 %** | 27,4 % | 77,7 % | 22,3 % | 799 | 63,3 % | 36,7 % |
| **`-d`** | 115 | **49,6 %** | 27,0 % | 76,5 % | 23,5 % | 12 | 100,0 % | 0,0 % |
| **`-s`** | 72 | 16,7 % | **62,5 %** | 79,2 % | 20,8 % | 36 | 97,2 % | 2,8 % |
| **`-r`** | 653 | 17,6 % | **70,8 %** | 88,4 % | 11,6 % | 228 | 89,0 % | 11,0 % |
| **`-n`** | 961 | 20,7 % | **74,2 %** | **94,9 %** | **5,1 %** | 215 | **92,6 %** | **7,4 %** |

- **Interprétation forensique** : c’est l’une des contraintes inter-mots les plus fortes jamais mesurées sur le Voynich, et elle pointe **contre l’hypothèse que les espaces EVA séparent des mots lexicaux indépendants** :
  - Après `-o`, 74 % des mots suivants en `[ktl]` sont **nus** (en A comme en B !), exactement ce qu’on attend si un espace coupe une unité `...o|kedy` (où le `o` appartient déjà au côté gauche).
  - Après `-l`, le taux de `[ktl]` nu explose à **48,2 % en Currier B** (vs 20,8 % en A) — dont 223 `k-`, 117 `l-`, 65 `t-` — suggérant soit un proclitique/préfixe détaché (`ol kedy` ≈ `okedy`/`qokedy`, `cheol kedy`), soit une contrainte phonotactique/syllabique propre au dialecte B.
  - Après `-n` et `-r`, `k/t/l` nu est presque **interdit** (5,1 % brut, **0,8 %** en strates appariées après `-n` !), tandis que `o-` atteint 71–74 % et `qo-` chute à 18–21 % (alors qu’après `-y`/`-d`, `qo-` domine à ~50 %).
- **Pourquoi cela est passé inaperçu** : rigidité du seuil à 100 observations par demi-split dans Round 7 (qui a laissé un échec à 99/100 éteindre un effet de +39,34 pp !), et focalisation historique sur la seule règle `y → qo` / `rlns → o` (héritée de P10 et codée en dur dans `fabriquer4.py:75–76`).
- **Comment vérifier ou réfuter concrètement** : (1) comparer les espaces certains (`.`) aux espaces incertains (`,`) et aux largeurs réelles d’espaces en pixels (carte d’Allen) pour les paires `-o + [ktl]`, `-l + [ktl]` et `-n + o[ktl]` ; (2) tester si fusionner `-o + [ktl]` et `ol + [ktl]` réduit l’entropie de bigrammes inter-mots et rapproche la distribution de longueurs des mots B de celle de A ; (3) tester en aveugle si ce couplage frontalier survit au sein d’un texte syllabique ou agglutinant soumis à des coupures d’espaces intra-mots.
- **Classement** : **Solution candidate** (pour la nature des espaces et de la morphologie/segmentation sous-jacente) et **Lacune évidente à combler**.

---

### Audit 3 — Série Claude `S79`–`S83` (`fabriquer4.py` v1–v7 et `fusion.py`) : fuite circulaire, piège du ratio et défaut rétroactif de MI

1. **Fuite circulaire favorable dans `S79`/`S82` (`/agent/repos/voynich-research/research/2026-12-19-fabrication/fabriquer4.py:16–25, 103–107`)** :
   - `section(L, n_reserve)` charge **toute** la section `L` de `ZL3b-n.txt`, initialise la réserve de mots avec les `n_reserve` (420 à **1 445**) formes les plus fréquentes de `L`, entraîne `F3.CHAINE` sur ces mots réels, extrait la table d’excès des initiales de ligne/paragraphe `marques` de toute la section `L`, puis évalue `mots_existants` et `formes_existantes` contre `V = set(c)` (cette **même** section entière !), alors que la cible du Voynich est calculée par **moitiés disjointes** (`moitié 1` vs `moitié 2` : 0,83 / 0,40).
   - **Conséquence paradoxale** : *même avec cet avantage circulaire massif*, les versions `v4`–`v7` conservent **7 à 11 écarts sur 13**, échouent à transférer les réglages de B vers A (9–10 écarts), et n’arrivent jamais à concilier les **formes uniques** (0,55–0,57 vs 0,68–0,69), les **formes existantes** (0,29 vs 0,40) et le **spectre de fréquences** (classe 6–20 gonflée à 31,6 % vs 18,5 % en A). Cela affaiblit fortement le récit implicite selon lequel « 6 gestes sans message suffisent presque à reproduire le Voynich ».
2. **Piège du ratio dans `S83` (`/agent/repos/voynich-research/research/2027-01-02-signes-interchangeables/fusion.py:59–61, 89` et `RESULTATS.json`)** :
   - S83 teste la fusion de signes interchangeables de Tessio22 (`iin/in/ir/r/l`, `ch/sh/cth/ckh`, `k/t`, `d/s`) via le gain prédictif bigramme Witten-Bell en validation croisée 2-fold inter-pages (moins le témoin mélangé).
   - S83 conclut « non confirmé » parce que le **rapport `apres / avant`** est de `1,16` (ZL B) et `1,38` (IT B) contre `1,64` pour `fabrique_v6_B`.
   - **Ce que le ratio masque complètement** : regardez les valeurs **absolues** dans `RESULTATS.json` :
     - **Voynich B (ZL)** : **`0,2160` → `0,2515` bits/mot** (rang 98,5 % parmi 200 fusions aléatoires) ; **Voynich B (IT)** : **`0,1857` → `0,2556` bits/mot** (rang 100 %).
     - **Latin de Pline (sans fusion)** : **`0,1629` bits/mot** — *inférieur* à Voynich B avant même toute fusion !
     - **Texte fabriqué `v6_B`** : **`0,1061` → `0,1738` bits/mot** — **la moitié** de Voynich B avant fusion, et encore **-0,078 bit en dessous** après fusion !
     - **Timm & Schinner** : `0,1425` → `0,1072` bits/mot (baisse à `0,75x`).
   - En outre, la hausse de `v6` (`0,106 → 0,174`) est en partie triviale : `v6` crée ses variantes par retouche locale et applique la règle `r/l/n/s → o/qo`, de sorte que fusionner `k/t`, `ch/sh`, `d/s` et `r/l/in/iin` efface les retouches mêmes du générateur !
3. **Bug rétroactif documenté dans `S68` (`mesures.py`)** : l’information mutuelle empirique brute diminuée d’un mélange (`S68`) donnait une dépendance **négative (`-0,10`) sur le latin de Pline** à cause du biais de Miller–Madow sur textes courts (le mélange accroît le nombre de bigrammes uniques, gonflant la référence soustraite). S83 a honnêtement consigné ce défaut, mais il invalide l’ancienne mesure « ordre des mots » de `S68`.
- **Comment vérifier ou réfuter concrètement** : décomposer les **0,216 bits/mot** de dépendance inter-mots de Voynich B dans `fusion.py` en retirant successivement (a) les accords de frontière (`y → qo`, `-n/-r → o`, `-l/-o → bare`), (b) les répétitions immédiates, et (c) les paires de mots-outils (`ol`, `daiin`, `chedy`, `shedy`, `qokedy`) pour mesurer combien de dépendance lexicale/syntaxique **réelle** survit au-delà de l’accord frontalier.
- **Classement** : **Lacune évidente à combler** (l’écart de `0,216` vs `0,106` bits entre Voynich B et `v6`, ainsi que l’échec persistant du spectre zipfien de `v1`–`v7`, restent inexpliqués).

---

### Audit 4 — Round 8 et Round 8 bis (`generate.py`, `score.py`, `pairs.csv`) : discipline exemplaire, mais cible ultra-étroite et asymétrie suffixale inverse

- **Ce qui est exemplaire** : `/agent/repos/voynich-research/research/2026-12-20-round-8/` et `2026-12-20-round-8b/` atteignent le plus haut niveau de discipline expérimentale du dépôt (flux scellés SHA-256, double vérifieur indépendant `score.py` vs `verifier.py`, arrêt honnête de R8 quand les contrôles `independent` et `formula` ont atteint 15/200 et 14/200 > cap de 10/200, refus explicite de revendiquer une validation externe dans R8B, divulgation explicite du rôle de `f80v.20` et du cahier M).
- **Ce que notre audit forensique du code et des 43 paires révèle** (`/tmp/audit_r8b_pairs.py` sur `/agent/repos/voynich-research/research/2026-12-20-round-8b/results/pairs.csv`, `research/2026-12-20-round-8/generate.py:100–118`, `score.py:35–44`) :
  1. **Hypothèse ultra-étroite codée en dur** : `generate.py:100` définit `retouch()` exclusivement comme *« conserver un préfixe strict aléatoire et régénérer la queue par chaîne V6 »*, et `score.py:35` ne mesure que le **plus long préfixe commun (`LCP`)** après retrait de `qo`/`o` (en renvoyant 0 si les mots sont identiques).
  2. **Sur les 43 paires historiques (33 trigrammes), la similarité de suffixe et de Levenshtein est NÉGATIVE (flanc droit PLUS similaire que le flanc gauche !)** :

| Métrique sur les 43 paires (33 trigrammes) | ZL macro (par trigramme) | ZL micro (43 paires) | IT macro (par trigramme) | IT micro (43 paires) |
|---|---:|---:|---:|---:|
| Score R8B publié (`LCP` après retrait `qo`/`o`) | `-0,00842` | `+0,00194` | `+0,00370` | `+0,01124` |
| Préfixe brut (`pref_sim`) | `-0,00216` | `-0,03965` | `+0,00996` | `-0,03034` |
| **Suffixe brut (`suf_sim`)** | **`-0,08199`** | **`-0,06124`** | **`-0,08704`** | **`-0,06512`** |
| **Distance d’édition (`lev_sim`, hors égalité)** | **`-0,01301`** | **`-0,04297`** | **`-0,02790`** | **`-0,05439`** |
| Égalités exactes (`left` vs `right`) | `0/43` vs `0/43` | `0` | `0/43` vs `0/43` | `0` |

  3. **Exemples concrets de paires invisibles pour `LCP` (`pref = 0`, `suf ≥ 0,40`)** : 3 à gauche (`ol`/`chol`, `olchedy`/`shedy`, `shedy`/`otedy`) contre **7 à droite** (`lor`/`chealror`, `ydy`/`opchedy`, `or`/`ror`, `lchedy`/`shecthedy`, `lkedy`/`chedy`, `chedy`/`lchdy`, `olkeedy`/`chedy`).
  4. **Fragilité d’échantillon** : **29/43 paires** touchent le seul cahier M (`f75`–`f84`, bains), et **un seul espace** à `f80v.20` (`ysheeyqorar` en ZL → `delta = 0`, vs `qorar` face à `qoeedy` en IT → `delta = +2/5`) fait basculer le signe de la moyenne globale (`-0,0084` ZL vs `+0,0037` IT).
- **Pourquoi cela est passé inaperçu** : deux rounds complets (72 fichiers, 1 600 livres simulés) ont été consacrés à une prédiction très particulière (retouche LCP du mot *précédant* un trigramme répété), où même un succès n’aurait testé ni la copie générale, ni la retouche de préfixe préservant le suffixe, ni la présence ou l’absence de message.
- **Classement** : **Piste faible / fausse piste** (retouche LCP du premier mot comme test discriminant global) ; **Lacune évidente à combler** (vérifier si l’excès de similarité suffixale à *droite* de `-0,082` est un artefact de la grammaire positionnelle des trigrammes répétés ou une contrainte syntagmatique réelle).

---

### Audit 5 — Phases récentes 47, 49, 50–51 et `longbudget`

1. **Phase 47 — Automate NFA sur Naibbe (`/agent/repos/voynich-research/voynich_phase47/src/analyse.py` et `results/SUMMARY.json`)** :
   - **Audit du code** : mathématiquement irréprochable. L’automate teste l’appartenance au langage `(U ∪ P·S)*` avec bords ouverts et suppression arbitraire des espaces, puis extrait pour chaque ligne rejetée un **facteur minimal interdit certifié** (`not run(f)` mais `run(f[1:])` et `run(f[:-1])`).
   - **Vérification clé** : les rejets ne sont **pas** un artefact de lettres EVA rares hors table ! Sur 404 lignes rejetées en ZL (sur 3 151), **384** sont intégralement dans l’alphabet même de Naibbe (et **805 sur 807** en IT !). Principaux facteurs impossibles : `shk` (35 ZL / 45 IT), `aiinchk` (22/29), `id` (15/16), `iil` (15/14), `fsh` (12/17), `sht` (11/15), `qk` (9/14), `eeee` (7/13), `hh` (52 IT).
   - **Classement** : **Piste faible / fausse piste** (pour le répertoire exact de Greshko 2025) ; reste une **Lacune** pour des chiffres à cartes/tables étendues non publiées.
2. **Phase 49 — Solveur homophonique CTTS (`/agent/repos/voynich-research/voynich_phase49/src/manuscript_evaluate.py`, `MANUSCRIPT_PROTOCOL.json`, `results/MANUSCRIPT_SUMMARY.json` & `MANUSCRIPT_OUTPUTS.json`)** :
   - **Constat forensique** : 8/8 témoins retrouvés sans erreur, **0/8** candidats Voynich passe le filtre. Plus frappant : sur **5 des 8 cellules** (les 4 cellules `A1` et `B2_atoms` latin), le Voynich obtient un score de transfert **inférieur** à son propre générateur de Markov d’ordre 2 (`A1_eva` latin : **6,637 M** Voynich vs **9,572 M** Markov-2 vs **12,110 M** plancher !).
   - **Explication établie par notre audit** (`/tmp/audit_e_quire_and_p49.py`) :
     - `A1_eva` manuscrit s’effondre de **-28,3 %** entre ajustement (`9,262 M`) et transfert (`6,637 M`), alors que `markov2` ne perd que **-1,1 %** (`9,679 M → 9,572 M`). Raison : `MANUSCRIPT_PROTOCOL.json` répartit les feuillets par `SHA256(folio) % 3`, ce qui place en transfert des feuillets botaniques différents (corpus non stationnaire), tandis que `markov2` est **stationnaire** entre fit et transfert !
     - Surtout, **dégénérescence homophonique** : sur les 8 essais Voynich, les 20–26 unités d’entrée s’effondrent sur seulement **11 à 15 lettres de sortie** (sur 20–21), en sur-concentrant les lettres fréquentes — et même en ajustement (`7,47–9,26 M`), aucun essai n’approche le plancher de calibration (`12,11 M` latin, `13,21 M` italien).
     - **Lacune reconnue explicitement** par P49 (`research.json`): CTTS est un solveur **homophonique lettre-à-lettre** (`maxHomophones=3`), **pas le solveur syllabique de Lasry (2024)**.
   - **Classement** : **Piste faible / fausse piste** (homophonie ≤3 lettres latin/italien) ; **Lacune évidente à combler** (véritable solveur syllabique type Lasry 2024).
3. **Phases 50–51 et `voynich_phase51_longbudget/` — Moteur phonétique Luo (`j-luo93/xib`)** :
   - **Double bug d’ingénierie identifié dans le dépôt** :
     1. Dans `/agent/repos/voynich-research/voynich_phase51/STATIC_PERFORMANCE_AUDIT.md`, l’audit statique de `upstream/xib/xib/model/extract_model.py:137–157, 247–265, 862–866` révèle que la configuration `FinalNon` fixe `context_weight = 0.0`, **mais exécute quand même à chaque pas deux convolutions `Conv1d(700, 700, 3, padding=1)` représentant 4 392 360 000 MAC par pas** pour un tenseur ensuite multiplié par `0.0` ! C’est ce qui a fait exploser le temps CPU (~6 010 s par essai de 3 000 pas sur gothique → vieil islandais, 46 séquences d’apprentissage / 16 de test) et bloqué la calibration à 2/5 essais.
     2. Dans `/agent/repos/voynich-research/voynich_phase51_longbudget/fin_deux_essais/RAPPORT.md` et `STATUS.json`, les deux essais terminés (`51001`, `51002`) ont planté à l’export sur `TypeError: Object of type int64 is not JSON serializable`, leurs prédictions récupérées (`export_recovery_two/51001` et `51002`) sont absentes de Git, et **`global_gate_evaluated: false`**, **`permutation_statistics_computed: false`** — le Voynich n’a jamais été soumis au modèle.
   - **Comment vérifier ou réfuter concrètement** : corriger le cast `int()` sur la sérialisation JSON et exécuter le test d’équivalence numérique en détachant `known_ctx_repr` / court-circuitant les deux `Conv1d(700, 700, 3)` sous `context_weight == 0.0` (ou exécuter sur GPU), achever les 5 graines de calibration gothique/vieil islandais, et n’appliquer au Voynich que si le critère 5/5 passe.
   - **Classement** : **Lacune évidente à combler** (expérience techniquement avortée par un goulot d’étranglement trivial du code amont).

---

### Audit 6 — Phases anciennes P1–P36 et études majeures (`S68`–`S161`) : tri entre signaux solides et failles avérées

#### A. Signaux et audits qui résistent à la vérification forensique du code

| Étude / Phase | Chemin absolu vérifié | Ce qui tient solidement | Limite exacte à ne jamais gommer | Classement |
|---|---|---|---|---|
| **S146** (Le blanc au-dessus) | `/agent/repos/voynich-research/research/2026-12-15-blanc-au-dessus/calibrate146.py`, `compare146.py` | Permutation **intra-page** des fins de ligne supérieure (`d.expected` centré par `x` et page, résidus centrés par `page × glyphe` puis `ligne`). `p`/`f` montent de `71/519` sous la ligne à `114/369` au-delà de sa fin ; la traverse monte dans `61/72` comparaisons (`k`) et `27/38` (`t`) à signe et ligne identiques | Restreint au **seul cahier T** (f103–f116, main 3, 186 lignes) ; montre une adaptation de mise en page/geste, pas de sémantique | **Signal matériel solide** (à étendre aux autres cahiers : **Lacune**) |
| **S132 & S135** (Audit Showerhead) | `/agent/repos/voynich-research/research/2026-12-15-racines-et-table/RAPPORT.md`, `research/2026-12-15-place-restante/RAPPORT.md` | (1) Le début du mot prédit sa fin de `+0,239` à `+0,274` bits sur **48/48 bifeuillets** (28/28 A + 20/20 B, ZL et IT). (2) `ee` est anti-corrélé avec `dy` vs `y` (`OR = 0,43–0,48` ; `-14,91 pp`, `p = 0,000599` sur 1 126 concordants même après restitution maximale du dernier mot qui ne comble au plus que `24,4 %`). (3) Démontre les 2 bugs de Showerhead (filtre de pages gonflant les fausses alertes de 26 à 448/1000 ; biais visuel des racines tombant de `-6,58 pp, p=6e-5` à `-1,53 pp, p=0,29` en relecture masquée) | S135 : si on autorise le raccourcissement sur les **2 dernières positions**, `p` monte à `0,0369` (> 0,01). S132 : la contrainte début-fin n’implique pas une table matérielle | **Solution candidate** (contrainte interne forte sur la morphologie/le codage des mots) |
| **S89** (Gestes du scribe) | `/agent/repos/voynich-research/research/2026-12-14-gestes-du-scribe/RAPPORT.md` | Asymétrie massive en tête de mot entre `t` traversé (`cth` vs `tch` : **39/46 ZL**, **44/54 IT**) et `k` traversé (`ckh` vs `kch` : **5/32 ZL**, **7/39 IT** ; `p = 0,00208 ZL / 0,000266 IT`), **nulle** après préfixe (`15/31` vs `17/33`). Élargissement géométrique (+11,12 %) s’effondre à +4,21 % (IC incluant 0) sur les 66 paires concordantes. **Résultat critique sur les lecteurs IA** : 0/20 et 1/20 détections d’un changement de 10 % d’écartement ! | 62/78 exemples initiaux ZL viennent de la main 1 A ; la décomposition par position est post-hoc ; lecteur d’ordre arrêté au contrôle (`76/96` vs `77` requis) | **Signal graphique solide** ; **Lacune** (lecteur d’ordre + expertise humaine) |
| **S104 & S108** (Auto-corrections rigoureuses) | `/agent/repos/voynich-research/research/2026-12-14-codes-et-passages/RAPPORT.md`, `research/2026-12-14-blancs-au-hasard/RAPPORT.md` | S104 corrige l’erreur de S76 (le rapport des répétitions monte 2 112 fois et baisse 2 508 fois sur 5 832 cas avec variantes) et écarte la copie continue de 2 691 sources. S108 réfute le taux Naibbe 3 % (`p ≤ 2×10⁻⁸⁸`) et prouve par simulation que filtrer les lignes difficiles crée **100/100 fausses alertes** de « protection des blancs devant `q` » | S104 échoue à 90 % de sensibilité (88,4 %) sur son contrôle apparié tardif et retire toute exclusion générale « 1 lettre par groupe » | **Audits modèles** (garde-fous indispensables) |
| **S127** (Hébreu anagrammé) | `/agent/repos/voynich-research/research/2026-12-15-ordre-des-mots/RAPPORT.md` | 235/238 correspondances retrouvées sur 7 livres hébreux, 0/55 faux positifs ; sur Voynich B (fit f75–84, test f103–116), échoue aux 3 critères (`62,94 % < 75 %`, `52,35 % < 55 %`, `10,34 % < 12 %`, et seulement 4 paires inédites) | Coupure fit/test traverse un changement de section (bains → recettes) ; ne couvre pas l’hébreu non anagrammé ou une autre segmentation | **Piste faible / fausse piste** (anagramme Hauer–Kondrak) |
| **Round 7 Tâche A** (Classifieur Gaskell & Bowern) | `/agent/repos/voynich-research/research/2026-12-20-round-7/compare.py`, `results/A/decisions.json` | Démontre que la batterie Gaskell–Bowern échoue dès la calibration croisée par langue/source (13/35 pseudo-textes ratés, et les 2 textes latins abrégés basculent vers `G` sur les blocs de 160 mots) | Montre l’impuissance des classifieurs stylistiques globaux à séparer « langue abrégée » et « charabia » | **Piste faible / fausse piste** (classifieurs bag-of-metrics globaux) |

#### B. Failles, bugs, contradictions et trous d’archivage identifiés dans les phases antérieures

1. **Phase 4 (`docs/phases/04_rapport_integral.txt`) — Métrique trompeuse démontrée dès le début** : sur le contrôle latin, le solveur homophonique commet 921 erreurs sur 28 640 lettres (`f→t`, `g→t`, `x→s`), **mais sa sortie erronée obtient un meilleur score de 4-grammes (`14,589` bits) que le texte latin exact (`14,835` bits)** ! Ce biais structurel des modèles n-grammes de caractères favorisant la sur-concentration des lettres fréquentes ressurgit en Phase 49 (CTTS collapsant 22–26 unités sur 11–15 lettres). → **Piste faible** (scores n-grammes sans contrôle de dégénérescence/transfert lexical).
2. **Phases 18 → 19 (`voynich_phase18/RAPPORT.md`, `voynich_phase19/RAPPORT.md`) — Faux positif typique tué par contrôle génératif** : le signal « table finale / modèle latin » de P18 est intégralement reproduit par **4/6 textes de Markov** et par **Timm–Schinner** en P19. Preuve directe qu’un simple témoin mélangé (shuffle) est un **modèle nul insuffisant** pour le Voynich.
3. **Phases 23–36 (`voynich_phase23/` à `voynich_phase36/`) — Trou noir de code (0 `.py`) et recadrages erronés** :
   - Aucun script exécutable n’est présent dans le dépôt pour 14 phases entières ; **214 fichiers sources manquent** (`sources/missing.csv`), dont `atlas_regions.json` (P26), 64 pièces de P25 (y compris les cartes du kit de revue aveugle), 19 de P29 (dont 4 `truth.json`), et les scripts de P23–P36.
   - Trois recadrages de P31 (`f70v1_16`, `f71r_13`, `f71r_17`, signalés par `/agent/repos/voynich-research/tools/guide.py:125`) étaient mal localisés.
   - P25 (étiquettes répétées vs traits visuels) a été arrêté à 5 folios au lieu des 6 requis (contraste `-0,019`, `p = 0,625`, ≤64 affectations possibles en P26 sous les 100 exigées) : **absence de preuve par manque d’effectif, pas preuve d’absence**.
4. **S75 (`research/2026-12-15-transposition/RAPPORT.md:36–58`) — Fausse piste d’anagramme démasquée par Timm–Schinner** : le Voynich obtenait un gain apparemment spectaculaire de `+1,02 à +1,23 bit` sur les anagrammes (passant la condition 1 sur 4/4 cas), mais le contrôle ajouté sur Timm–Schinner obtenait **`+1,19` et `+1,28` bit** (pour le même plancher de 3,4–4,1 bits vs 2,6–2,8 pour les vrais messages) — illustrant encore que le shuffle intra-page est un modèle nul trop faible.
5. **S161 & physique de la plume (`research/2026-12-16-retour-a-lencrier/` et `physique-de-la-plume/`)** : calibration arrêtée à la plume métallique (5 835/7 701 = 75,8 % < 80 %), et la modélisation physique démontre qu’une **pause de 5 s** ou un **ralentissement du geste** (7,11 s / 16,10 s) reproduisent exactement le même profil de dépôt d’encre qu’une recharge à l’encrier sur 700 tranches. → **Piste faible / fausse piste** (détection de recharges par la seule densité optique photographique).

---

## 4. Diagnostic de trajectoire : optimum local et angles morts méthodologiques

### 4.1 La « cascade des portes de calibration » (12+ études stoppées avant de toucher le manuscrit)

La politique du dépôt (exiger 100 % ou un seuil très strict sur contrôles positifs avant de scorer le manuscrit) a efficacement empêché les faux déchiffrements — **mais elle a créé un effet pervers systémique** : dès qu’un modèle s’approche de la vraie difficulté du Voynich (espaces incertains/supprimés, unités ambiguës, abréviations historiques, modèles phonétiques), son solveur n’atteint pas le seuil de calibration strict et la piste est **abandonnée définitivement sans jamais tester le manuscrit ni itérer l’algorithme** !

Preuve directe issue de `/agent/repos/voynich-research/sources/research.json` (**12 études majeures stoppées avant tout score Voynich**, plus Round 8) :

| ID | Hypothèse pourtant cruciale | Score obtenu au contrôle | Seuil exigé | Sort |
|---|---|---|---|---|
| **P20** | Clés inconnues + **espaces supprimés** (HHK) | 1/12 | 12/12 | **Abandonnée** |
| **P21** | Découpage avec mots inconnus | 5/12 (vs 0/12 fermé) | 12/12 | **Abandonnée** |
| **P22** | Correction des fusions de mots | 6/12 (0 coupure rétablie) | 12/12 | **Abandonnée** |
| **P26** | Nouveau test image–étiquette | ≤64 affectations | ≥100 | **Non relancée** |
| **P28** | **Signes ajoutés ou lettres multi-signes** | **22/24** | **24/24** | **Abandonnée à 2 cas près !** |
| **P29** | Signes rares, abstention et **ambiguïté des unités** | 5/24 | 24/24 | **Abandonnée** |
| **P36** | Équivalence de signes en début de ligne | 3/12 | 10/12 | **Abandonnée** |
| **P37** | Correction de P36 | 12 clés mais 1 mélangée acceptée | 0 faux positif | **Abandonnée** |
| **P51 / LB** | **Alignement phonétique neuronal (`xib` Luo)** | 2/5 graines finies (bug 4,39 G-MAC + `int64`) | 5/5 | **Inachevée / suspendue** |
| **S89** | **Lecteur d’ordre des traits (`cth`/`ckh`) + abréviations latines PEN** | **87, 79, 79, 76 / 96** (manqué d’**1 essai** !) | 77/96 | **Abandonnée** |
| **S158** | Grandes initiales et début des cercles (main 4) | 5/8 | 6/8 | **Abandonnée** |
| **S161** | Retour à l’encrier à la plume | 75,8 % (5 835/7 701) | 80 % | **Abandonnée** |
| **R8** | Retouche du premier mot (800 livres) | 15/200 et 14/200 faux positifs | ≤10/200 | **Score Voynich retenu** (rouvert en R8B) |

**Constat frappant** : regardez **P20–P22** (espaces supprimés), **P28–P29** (unités multi-signes : 22/24 !), **P51** (moteur phonétique Luo) et **S89** (abréviations historiques : 76/96 vs 77) — **ce sont précisément les seuls essais du dépôt qui sortaient du cadre naïf « 1 signe EVA = 1 lettre à espaces fixes »**, et **tous** ont été arrêtés à la porte d’entrée avant de voir le manuscrit !

### 4.2 L’optimum local du dépôt et les 5 angles morts non explorés

La trajectoire du projet (octobre → décembre 2026) dessine un **basculement clair** :
1. **Oct.–nov. (P1–P51)** : test massif de chiffrements simples (latin/italien, EVA, espaces fixes) → échecs propres → tentative d’outils plus ambitieux (P20–P22, P28–P29, P50–P51) → blocage aux portes de calibration.
2. **8–9 déc. (Claude S68–S83)** : rejet rapide des variantes 1-à-1/Naibbe sur latin/italien, puis **basculement vers l’ingénierie d’un générateur sans message (`v1`–`v7`)** ajusté de manière itérative sur une batterie de 11–13 métriques choisies par le projet lui-même.
3. **12–20 déc. (Codex S84–S161, R7, R8, R8B)** : excellence croissante dans la rigueur statistique et les protocoles scellés, mais **rétrécissement progressif de l’objet** vers la critique d’hypothèses externes ponctuelles et des micro-tests locaux sur générateurs (`R8B` : 43 paires LCP).

Ce parcours laisse **cinq angles morts méthodologiques majeurs** :

1. **Segmentation conjointe glyphes + espaces (liée au Contraste I)** : presque toutes les expériences acceptent la tokenisation EVA par espaces comme frontière de mot, alors même que Contraste I (`-o` → 74,8 % `[ktl]` nu ; `-l` → 48,2 % nu en B ; `-n`/`-r` → 90–95 % `o`/`qo`), S89 (`cth`/`ckh`), S106 et S132 montrent des couplages massifs *à travers* les espaces et *à l’intérieur* des groupes.
2. **Véritable modèle syllabique / abugida / abjad vocalisé (type Lasry 2024)** : explicitement absent de P49, jamais testé avec un solveur calibré, alors qu’il s’accorde naturellement avec la faible entropie conditionnelle intra-mot (`h2 ≈ 2,18` bits) et la dépendance début-fin de S132 (`+0,24–0,27` bits).
3. **Sténographie / tachygraphie médiévale véritablement contextuelle** : S74 n’a testé que 40 digrammes fixes en substitution simple ; S89 a échoué sur les alignements PEN sans atteindre le manuscrit ; aucun système d’abréviations par suspension/contraction/sigles dépendant de la position dans le mot ou de terminaisons casuelles n’a été évalué.
4. **Diversité linguistique réelle** : en dehors du latin classique, de l’italien (majoritairement XIXe pour le modèle élargi de S68 !) et de l’hébreu anagrammé (S127), **aucune langue** (ni latin médiéval pharmaceutique/herboriste abrégé, ni occitan/ancien français/haut-allemand/italien du Nord XVe, ni grec/arabe/turc/langues agglutinantes ou tonales) n’a subi un test calibré atteignant le Voynich.
5. **Reproductibilité et expertise humaine** : 14 phases (P23–P36) sans code, 214 pièces manquantes, et démonstration directe en S89 que les lecteurs visuels IA échouent sur des écarts géométriques de 10 % (0–1/20) tandis que S132 montre la fragilité des codages botaniques non standardisés.

---

## 5. Tableau de classement complet et plan concret de vérification / réfutation

| Élément audité | Preuves exactes (chemins / chiffres / commits) | Pourquoi mal lu ou inaperçu | Test concret de vérification / réfutation | Classement |
|---|---|---|---|---|
| **1. Couplage frontalier `-o`/`-l`/`-n`/`-r`/`-y` → `(qo\|o\|nu)[ktl]` (Round 7 Contraste I)** | `/agent/repos/voynich-research/research/2026-12-20-round-7/results/B/effects.csv`, `two_constraints.py:210–214`, `ZL3b-n.txt` : **+39,34 pp ZL / +34,60 pp IT**, 13/13 bifeuillets, **+37,36 pp hors `ol`**, `-o` → 74,8 % nu, `-l` → 48,2 % nu en B vs 20,8 % en A | Abstention procédurale de R7 sur 99/100 obs (`even`) et 54/100 échecs de `v4` | Mesurer la largeur réelle d’espace en pixels (carte d’Allen) et le taux de virgules `,` pour `-o [ktl]` et `-l [ktl]` vs `-n o[ktl]` ; tester si la re-fusion réduit l’entropie et rapproche A et B | **Solution candidate** (mécanisme de segmentation / morphologie) & **Lacune évidente à combler** |
| **2. Solveur syllabique / abugida + segmentation conjointe (Lasry 2024, suite P28/P49)** | `/agent/repos/voynich-research/voynich_phase49/RAPPORT.md` (« Pas le solveur syllabique de Lasry »), `voynich_phase28/RAPPORT.md` (22/24 stoppé), `S132` (`+0,24–0,27` bits début-fin, 48/48 bifeuillets), `S135` (`ee` vs `dy`/`y`, `OR = 0,43–0,48`) | Bloqué par la cascade de calibration (P20–22, P28–29) et focalisation 1-glyphe = 1-lettre | Implémenter un solveur syllabique/VC-CV calibré sur textes médiévaux (latin, italien XVe, allemand, occitan, hébreu/arabe, turc) avec segmentation libre, et vérifier s’il bat un modèle nul *non stationnaire* par feuillets | **Solution candidate** & **Lacune évidente à combler** |
| **3. Dépendance inter-mots absolue (`0,216` bits Voynich B vs `0,106` `v6` et `0,163` latin) + spectre zipfien (`S79`–`S83`)** | `/agent/repos/voynich-research/research/2027-01-02-signes-interchangeables/RESULTATS.json`, `fusion.py:61,89`, `research/2026-12-19-fabrication/fabriquer4.py:16–25,103–107` (7–11 écarts/13 malgré fuite `V`) | Masqué par le piège du ratio `apres/avant` dans S83 et par les résumés optimistes sur `v1`–`v4` | Décomposer les `0,216` bits de Voynich B par ablation (accord frontalier vs mots fréquents vs contenu lexical) et évaluer tout générateur en split strict 50/50 sans fuite de `V` | **Lacune évidente à combler** |
| **4. Moteur phonétique neuronal Luo (`xib`, P50–P51 & `longbudget`)** | `/agent/repos/voynich-research/voynich_phase51/STATIC_PERFORMANCE_AUDIT.md` (4,39 G-MAC/pas × `context_weight=0.0`), `voynich_phase51_longbudget/STATUS.json` (`int64` JSON crash, `global_gate_evaluated: false`) | Timeout CPU dû aux deux `Conv1d(700, 700, 3)` inutiles + crash de sérialisation | Corriger le cast `int()`, valider l’équivalence numérique en court-circuitant les convolutions à poids nul (ou sur GPU), terminer les 5 graines de calibration et publier les scores avant tout essai Voynich | **Lacune évidente à combler** |
| **5. Ré-analyse du Contraste E de Round 7 (`m`/`g` en fin de ligne) sur distance pixel à la marge droite** | `/agent/repos/voynich-research/research/2026-12-20-round-7/two_constraints.py:241`, `results/B/effects.csv` (+16,26 pp → **+4,30 pp ZL / +4,24 pp IT** par tranche de 10 car., **+3,18 pp** `rel≥0,90`, `m/g+n ≈ 35 %`) | Modèle nul `v4` dépourvu d’indicateur de fin de paragraphe + absence d’appariement sur la longueur de ligne | Modéliser `P(m/g | m/g ou n)` en fonction de la distance exacte en pixels à la marge droite / au dessin (carte d’Allen) pour `wrap` vs `closure` ; tester aussi l’asymétrie `S146` hors cahier T | **Lacune évidente à combler** (allographie de marge) ; **Piste faible / fausse piste** (marqueur de poursuite) |
| **6. Élargissement linguistique réel (latin médiéval abrégé, italien XVe, occitan, haut-allemand, arabe, turc, langues agglutinantes)** | `/agent/repos/voynich-research/sources/research.json` (seuls latin classique, italien XIXe/Dante et hébreu anagrammé calibrés sur le Voynich ; S68 échoue même en italien à 26,5 %) | Inertie des premiers corpus téléchargés (Latin Library + Dante/romans XIXe) | Remplacer le modèle italien XIXe par des herbiers/recettes XVe (toscan/vénitien/latin médiéval abrégé) et tester au moins 1 langue agglutinante et 1 abjad non anagrammé avec puissance ≥80 % | **Lacune évidente à combler** |
| **7. Trou d’archivage P23–P36 (0 `.py`, 214 fichiers manquants) et biais des lecteurs IA sur images** | `/agent/repos/voynich-research/sources/missing.csv` (214 lignes : P25=64, P29=19, P28=11), `tools/guide.py:125` (3 recadrages P31 erronés), `S89` (0–1/20 détections à 10 %), `S132` (relecture masquée des racines `p=0,29`) | Résumés narratifs citant P23–P36 sans signaler l’absence totale de code dans Git | Restaurer/archiver les scripts et JSON manquants si disponibles hors Git, et proscrire toute micro-mesure visuelle par lecteur IA non calibré sur des perturbations de 10 % | **Lacune évidente à combler** |
| **8. Retouche LCP du premier mot sur trigrammes répétés (Round 8 / Round 8B)** | `/agent/repos/voynich-research/research/2026-12-20-round-8/generate.py:100`, `score.py:35`, `research/2026-12-20-round-8b/results/pairs.csv` (ZL `-0,0084`, IT `+0,0037`, suffixe **`-0,0820`**, 29/43 en cahier M, bascule sur `f80v.20`) | Surcharge d’infrastructure sur 43 paires fragiles et 1 seule métrique (`LCP`) | Ne pas réinvestir dans `LCP` premier mot ; éventuellement vérifier séparément pourquoi la similarité **suffixale** est plus forte à *droite* (`-0,082`) sur les 43 paires | **Piste faible / fausse piste** |
| **9. Homophonie simple ≤3 / substitution positionnelle / Naibbe Greshko exact / anagrammes par mot / roues / encrier optique / Gaskell–Bowern** | `P4`, `P6`, `P10`, `P18–P19`, `P47` (384/404 ZL, 805/807 IT dans l’alphabet Naibbe), `P49` (0/8), `S73–S75`, `S77`, `S102`, `S108` (`p≤2×10⁻⁸⁸`), `S127` (0/3), `S161`, `R7 Tâche A` | Déjà solidement réfutés dans le dépôt (avec contrôles positifs vérifiés) | Ne relancer aucune de ces hypothèses sans modifier radicalement le mécanisme (ex. nouvelle segmentation ou modèle syllabique) | **Piste faible / fausse piste** |

---

## Commandes reproductibles de vérification de cet audit

Les scripts de vérification ont été placés hors dépôt dans `/tmp/` (aucun fichier suivi de `/agent/repos/voynich-research` n’a été modifié) :

```sh
# 1. Contrôle d'intégrité du dépôt (lecture seule)
python3 -B /agent/repos/voynich-research/tools/check_handoff.py
git -C /agent/repos/voynich-research status --short

# 2. Reproduction de l'audit Round 7 (Contraste E longueur-apparié, conservation m/g+n, Contraste I hors 'ol' et A vs B)
python3 -B /tmp/audit_round7_deep.py
python3 -B /tmp/audit_r7_r8_s146.py
python3 -B /tmp/audit_e_quire_and_p49.py

# 3. Reproduction de l'audit Round 8B (prefix vs suffix vs Levenshtein sur les 43 paires, poids cahier M, f80v.20)
python3 -B /tmp/audit_r8b_pairs.py

# 4. Inventaire global des 220 entrées, couverture code P1..P51 et cascade des portes de calibration
python3 -B /tmp/audit_global_inventory.py
python3 -B /tmp/audit_final_checks.py
```
