# Reprendre l’enquête Voynich

**20 décembre 2026 · [Round 8 bis](../research/2026-12-20-round-8b/README.md).** Un seuil calculé sur le premier lot réussit sur un second lot de 800 livres, avec les mêmes simulateurs. L’examen de 43 paires du groupe B écarte la retouche du premier mot au réglage testé. Le score du manuscrit est désormais connu. [Dossier des deux tours](../sources/README.md#round-8b) · [Méthode et limites](../research/2026-12-20-round-8b/METHODS_EN.md).

**20 décembre 2026 · [Round 8](../research/2026-12-20-round-8/README.md).** La piste des blocs de quatre mots s’arrête au test sur 800 livres simulés. Deux taux de fausses alertes dépassent la limite prévue. Le manuscrit a fourni la géométrie et des fréquences connues. Il n’a reçu aucun score de retouche. [Dossier autonome](../sources/README.md#round-8) · [Critères de reprise](PISTES.md).

**20 décembre 2026 · [Arrêt au Round 7](../research/2026-12-20-round-7/README.md).** L’effet de fin de ligne résiste aux comparaisons prévues dans le groupe B. L’association entre signes voisins reste descriptive. Les contrôles ne permettent pas d’attribuer une langue ou une intention au manuscrit. [English summary](../research/2026-12-20-round-7/SUMMARY_EN.md) · [Rapport PDF](../research/2026-12-20-round-7/Voynich-Round-7-2026-12-20.pdf) · [Conditions de reprise](PISTES.md).

**Bilan antérieur du 16 décembre 2026.** On sait prédire certains choix de tracé et certaines successions de signes. On ne dispose d’aucune règle capable de lire un passage nouveau avec une vérification indépendante. Le manuscrit reste indéchiffré dans ce projet.

[Accueil](../README.md) · [Instructions pour les agents](../AGENTS.md) · [Sources](../sources/README.md) · [Contribuer](../CONTRIBUTING.md) · [Résultats détaillés](../DECOUVERTES.md)

## Consulter les travaux sans installer d’outils

[Télécharger les rapports et registres, 1,56 Mo](https://raw.githubusercontent.com/alxbouchard/voynich-research/main/sources/Voynich_reprise_217_76b96cd.zip) · [Copie Drive](https://drive.google.com/file/d/1eBTsj3h_FbT_bkw25G4fz72NrpY6xYjO/view) · [Mode d’emploi et vérification](../sources/README.md). Extraire puis ouvrir `START_HERE.md`. Cette archive antérieure au Round 7 conserve le texte des 215 rapports, avec les numéros de ligne et les liens vers la version étudiée. Consulter la version en ligne pour les images et les annexes. Pour les changements ultérieurs, voir le [journal](JOURNAL.md).

## Trouver le bon point de départ

- Les [51 phases](PHASES.md) portent les identifiants `P1` à `P51`. Le [bilan](BILAN.md) associe question, observation et limite.
- Les [161 études thématiques](../DECOUVERTES.md) portent les identifiants `S1` à `S161`. Les deux séries sont distinctes. Dans les premières entrées, le numéro est un repère éditorial ajouté après coup. Les études 158 à 160 partagent un rapport.
- L’[index JSON](../sources/research.json) contient 220 entrées. Aux phases et aux études s’ajoutent cinq compléments historiques et les dossiers `R7`, `R8` et `R8B`. Le relevé analysé dans R7 conserve les 217 entrées de départ. Les réserves, corrections et limites font partie du résultat. Lire aussi les fichiers `METHODS`, `DECISIONS` et `APRES` quand ils existent.

Pour un exemple de restauration, consulter [les quatre cas historiques de P29](../voynich_phase29/sources/README.md). Le [plan d’acquisition à jour](../sources/acquisition.json) inclut les ajouts postérieurs au dossier de lecture.

Depuis la racine, avec Python 3.9 ou plus récent, sans installation ni réseau pour ces commandes.

```sh
python3 -B tools/check_handoff.py
python3 -B tools/guide.py search légende
python3 -B tools/guide.py phase 25
python3 -B tools/guide.py study 146
python3 -B tools/guide.py sources S146 --json
python3 -B tools/guide.py entry S161-model-followup
python3 -B tools/guide.py entry R8B
python3 -B tools/guide.py entry R8
python3 -B tools/guide.py entry R7
python3 -B tools/guide.py opening f78v-f81r
python3 -B tools/recover.py --available --ivtff --json
```

## Ce qu’il faut conserver d’une enquête à l’autre

| Question | Ce que montrent les dossiers | Limite à conserver |
|---|---|---|
| Les étiquettes nomment-elles les dessins ? | [P23](../voynich_phase23/RAPPORT.md) retrouve des débuts d’étiquettes particuliers. [P25](../voynich_phase25/RAPPORT.md) mesure un contraste de −0,019 avec p = 0,625. [P26](../voynich_phase26/RAPPORT.md) trouve au mieux 64 affectations admissibles pour un seuil de 100. | Échantillon insuffisant pour cette comparaison. Impossible d’en tirer une traduction ou d’exclure toute relation image-texte. |
| Peut-on retrouver une clé ? | [S127](../research/2026-12-15-ordre-des-mots/RAPPORT.md) retrouve 235 correspondances sur 238 sur sept livres artificiellement encodés. Sur 23 autres pages du Voynich après ajustement sur 20, l’ordre est prédit à 52,35 % pour 55 % requis. | Les trois critères manquent sur le manuscrit. Ce test particulier ne tranche pas la langue. [P51 et sa prolongation](../voynich_phase51_longbudget/fin_deux_essais/RAPPORT.md) n’ont mené que deux essais sur cinq au point prévu. |
| Le scribe adapte-t-il ses signes ? | En [S146](../research/2026-12-15-blanc-au-dessus/RAPPORT.md), pour 949 sites sur 184 lignes, l’association entre hauteur et espace libre est positive sur 20 pages sur 21. f104r est l’exception. Pour le choix du signe, le bilan est de 14 sur 21. | Six supports dans ce décompte. Contrôler l’emplacement, la main et l’espace disponible avant d’attribuer une différence à la langue. [Recompter S127 et S146](../tools/recount_127_146.py). |
| Les feuillets ont-ils changé d’ordre ? | [S90, S149 à S151](ORDRE_DES_PAGES.md) distinguent les deux moitiés d’une feuille des passages entre feuilles. Le raccord plausible 78v–81r est commun aux 120 ordres successifs du cahier 13 à orientation fixée. | Ce raccord ne permet pas de choisir l’ordre. Le repérage automatique des transferts de pigment a échoué aux trois contrôles supplémentaires. |
| La régularité suffit-elle à expliquer le texte ? | [S159](../research/2026-12-15-le-debut-du-cercle/RAPPORT.md) préfère l’ordre transcrit à l’inverse dans 31 anneaux sur 41, sur quatre supports. Sur chacun, un autre ordre donne le même score. Le test réussit aussi sur des suites construites sans message. | Un mécanisme imitatif peut satisfaire ce critère. On ignore si le manuscrit véhicule un message, et l’intention de ses auteurs reste hors de portée de ce test. |
| Une reprise d’encre révèle-t-elle une pause ou une copie ? | [S161](../research/2026-12-16-retour-a-lencrier/RAPPORT.md) localise 5 835 des 7 701 sauts artificiels forts à la pointe métallique, soit 75,8 % pour 80 % exigés. Les neuf reprises au pinceau proviennent d’un seul artiste. | Arrêt avant mesure sur le Voynich. Dans la [simulation](../research/2026-12-16-physique-de-la-plume/suite/README.md), la vitesse et la redistribution d’encre suffisent à rendre des histoires différentes compatibles avec le profil observé. |

## Retrouver le matériel d’un résultat

`python3 -B tools/guide.py sources S7` montre les commandes non résolues et leurs lignes. `--json` fournit les [documents](../sources/documents.csv), les [liens des rapports](../sources/links.csv), les [sources dans les tables et fichiers JSON](../sources/references.csv), les [appels de scripts](../sources/commands.csv) et les [pièces inventoriées](../sources/recovery.csv). Remplacer `S7` par une autre étude ou une phase. Une liste vide peut traduire une lacune de l’inventaire. Toujours relire le rapport.

## Exemple vérifiable en une minute

```sh
python3 -B tools/guide.py folio f82v.44
python3 -B tools/guide.py folio f82v.45 --json
```

1. [ZL, ligne 4912](../voynich_20261028/data/ZL3b-n.txt#L4912) et [IT, ligne 3265](../voynich_20261028/data/IT2a-n.txt#L3265) portent `<f82v.44,~Ln>     okol`. Au locus voisin `f82v.45`, les lectures sont `okoldy` et `otoldy`. Conserver cette divergence.
2. Ouvrir le [détail Yale](https://collections.library.yale.edu/iiif/2/1006223/1750,2380,610,640/full/0/default.jpg) ou retrouver la [région d’origine](../sources/regions.csv) dans l’archive de recadrages. L’[audit P14, entrée 9](../voynich_phase14/results/image_audit.json) situe la forme à gauche d’une figure au bord d’un bassin vert. Le cadrage a été fait en connaissance du texte.
3. Le voisinage est observable. Le référent demeure inconnu. Il pourrait s’agir d’un nom propre, d’une action, d’un attribut, d’un terme lié au bassin ou d’autre chose. Rien ne permet de traduire `okol` par « femme » ou d’établir une grossesse.

Sur un dépliant, vérifier le panneau et le cadrage. `f70v1.16` illustre un premier recadrage erroné puis une correction exploratoire. Une édition vide reste une absence de lecture. Les systèmes de transcription diffèrent et certaines éditions dérivent d’autres.

## Les contributions les plus utiles

1. **Récupérer une preuve manquante.** Rechercher un fichier précis dans la [liste des pièces recherchées](../sources/missing.csv) puis [vérifier la copie hors ligne](../CONTRIBUTING.md#verifier-une-copie), par exemple `atlas_regions.json` de P26 ou le code absent des phases 23 à 36. Fournir une source redistribuable et une empreinte. Une reconstruction différente mérite une entrée distincte.
2. **Fournir des témoins indépendants.** Pour la plume, voir le [plan du pilote](../research/2026-12-16-retour-a-lencrier/pilot/README.md) et ses [critères d’arrêt](../research/2026-12-16-retour-a-lencrier/pilot/DECISIONS.md). Une tâche documentée, la vidéo des trempages et l’image finale permettent de tester la mesure avant de discuter de copie. Pour les images, distinguer une nouvelle annotation aveugle et une réserve de feuillets réellement intacte.
3. **Vérifier une cote ou une lecture historique.** Le [dossier Prague–Rome](../research/2026-12-15-prague-rome/RAPPORT.md) documente la mention d’un envoi en 1639. La [vérification du 17 décembre](https://github.com/alxbouchard/voynich-research/blob/c4308acf52351f65010008b64f8b0e95db5e07ef/research/2026-12-15-prague-rome/2026-12-17-gate/README.md) couvre le 354r et le 127v. Les lignes restent à localiser. Consulter aussi le [relevé du 21 décembre](../research/2026-12-15-prague-rome/2026-12-21-moretus/README.md) pour les cotes de Prague, Rome, Paris et Vienne. À [Żagań](../research/2026-12-15-prague-rome/2026-12-21-moretus/ZAGAN.md), vérifier en priorité M.III.48 et les gardes des [exemplaires candidats](../research/2026-12-15-prague-rome/2026-12-21-moretus/copies.csv). Le [registre complémentaire](../research/2026-12-15-prague-rome/2026-12-21-moretus/registre/README.md) réunit les originaux d’Anvers, la notice de Vienne, le témoin de Prague et les contrôles sur la lettre de Yale. Le [dossier de Paris](../research/2026-12-15-prague-rome/2026-12-21-moretus/registre/paris/README.md) distingue une œuvre et son exemplaire. Pour le legs de Marci, vérifier la pièce 44 de DJ I 8. Pour Rome, distinguer la ligne initiale du [renvoi au crayon](../research/2026-12-15-prague-rome/2026-12-21-moretus/registre/paris/INDEX.md). Les [demandes aux dépôts](../research/2026-12-15-prague-rome/2026-12-21-moretus/registre/DEMANDES.md) ne sont pas parties.

Le parcours de l’atlas porte sur 213 vues et 342 grandes régions d’après P26. Les 970 loci sans examen individuel dans P25–26 ne sont pas des couples validés. Les anciens feuillets réservés déjà vus ne peuvent servir de validation aveugle pour une nouvelle hypothèse. [Avant de lancer un test](PISTES.md), indiquer les deux résultats discriminants et vérifier que les données permettraient de les observer.
