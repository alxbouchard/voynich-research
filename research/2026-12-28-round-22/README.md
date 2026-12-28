# Round 22 · Vienne et Naples, 81 paires lisibles sur les 96 nécessaires

**Arrêt avant la reconnaissance et avant toute application au Voynich.** Le 28 décembre 2026 UTC, deux lecteurs ont examiné séparément les mêmes 515 dessins. Sur les 132 paires candidates, 81 permettent aux deux lecteurs de distinguer le feuillage et la racine dans les deux livres. Il en manque 15. Aucune précision de reconnaissance n’a été mesurée.

[English summary and methods](SUMMARY_EN.md) · [Protocole initial](PROTOCOLE.md) · [Vérification hors ligne](REPRODUCTION.md) · [Discussion nº 77](https://github.com/alxbouchard/voynich-research/issues/77#issuecomment-8137417756)

## Pourquoi deux groupes de 48 ?

La question est de savoir si les petites figures végétales reprennent les modèles de grandes planches. Sur deux herbiers dont les correspondances sont connues, un lecteur devait chercher le modèle à partir des feuilles seules et un autre à partir des racines seules. Une même forme très commune peut attirer les deux lecteurs. Pour mesurer ce risque, nous avions prévu une galerie de 131 dessins de Vienne, avec la bonne réponse pour 48 demandes de Naples et sans elle pour 48 autres. Dans le second groupe, même un accord très convaincant serait une fausse reconnaissance.

Le [protocole enregistré avant les lectures](https://github.com/alxbouchard/voynich-research/blob/d6eb821bf73967be1fb1bfc886224435de8a46b5/research/2026-12-28-round-22/PROTOCOLE.md) impose de vérifier d’abord si chaque partie est utilisable. C’est le seul stade atteint. Les 96 paires exigées ici sont des témoins historiques. Le plafond de 96 petites figures du Voynich mentionné dans la discussion concerne une autre population.

## Où perd-on les paires ?

Les deux herbiers de la tradition de Dioscoride sont le *Juliana Anicia Codex* de Vienne (JAC) et le *Codex Neapolitanus* de Naples (NAP). Les sujets du [catalogue de Purdue](https://tulip.hort.purdue.edu/herbalimages/index.php) donnent une correspondance documentaire. Elle ne démontre ni une copie directe ni une identité botanique certaine.

Dans la version locale, 350 sujets ont une entrée unique dans chaque livre. Le retrait des sujets déjà ciblés par les études [90](../2026-12-14-manuscrits-apparentes/RAPPORT.md) et [138](../2026-12-15-feuilles-et-ombelles/RAPPORT.md) enlève 148 paires. Écarter aussi les pages de Naples portant un sujet déjà ciblé en enlève 70 autres. Il reste 132 sujets sur 66 pages de Naples et 128 pages de Vienne. Les deux livres ont déjà servi dans le projet. Certains dessins ont pu figurer parmi les choix proposés auparavant.

| Décision après les quatre avis par paire | Paires |
| --- | ---: |
| Deux dessins utilisables | **81** |
| Difficulté à Vienne seulement | 31 |
| Difficulté à Naples seulement | 9 |
| Difficulté dans les deux livres | 11 |
| Total | **132** |

Un dessin passe si A et B voient chacun au moins une feuille entière avec son implantation, ainsi qu’une racine, un bulbe ou un faisceau avec une terminaison lisible. Les deux parties doivent pouvoir être isolées. Il faut donc quatre avis favorables par paire. Parmi les mêmes 132 sujets, 112 dessins de Naples et 90 de Vienne passent ce filtre.

- **Désaccords.** A seul retiendrait 91 paires, B seul 89. Ils retiennent tous deux 81 paires et en écartent tous deux 33. A en garderait 10 de plus que leur sélection commune, B en garderait 8 autres. Leur accord sur la décision vaut 114/132. Même la lecture individuelle la plus permissive reste sous 96.
- **Pages.** Sur 66 pages de Naples, 12 ne fournissent aucune paire utilisable, 31 en fournissent une, 19 deux et 4 trois. Pour éviter de partager une page entre groupes, la meilleure répartition des 81 paires est 40 et 41. On peut donc faire au plus 40 essais dans chacun de deux groupes de même taille.
- **Galerie.** Sur 383 dessins de Vienne, 246 passent le filtre. Le nombre minimal de 179 pour pouvoir en garder 131 et en exclure 48 est atteint. Les requêtes appariées manquent. Aucun masque et aucune galerie d’évaluation n’ont été construits.

[515 images et sources](results/images.csv) · [132 paires et votes](results/pairs.csv) · [66 pages, zéros inclus](results/pages.csv) · [Résultat primaire](results/screen.json)

## Quel rôle joue le cadrage ?

Après avoir [figé le résultat](https://github.com/alxbouchard/voynich-research/commit/cf0160a0486375f6f70aa48e4ac98c8e09201e1e), nous avons fait une [vérification descriptive](CADRAGE.md). Deux autres lecteurs, C et D, ont vu les JPEG en pleine résolution sans les votes antérieurs. Pour 12 des 27 images écartées par A et B pour la racine seule, ils ont tous deux vu une interruption nette au bord. Ils n’en ont signalé conjointement aucune sur 27 images acceptées tirées au sort, avec le même nombre de dessins par livre. Ce choix des groupes ne permet pas d’estimer la fréquence des coupures dans les herbiers.

| Image de Purdue | Observations en pleine résolution |
| --- | --- |
| [Vienne 95r](https://tulip.hort.purdue.edu/herbalimages/data/images/jac_95r.jpg), sujet 59 | Deux branches s’interrompent au bord inférieur du fichier. |
| [Vienne 157v](https://tulip.hort.purdue.edu/herbalimages/data/images/jac_157v.jpg), sujet 184 | Les tiges sortent d’un ovale bleu. C et D ne distinguent aucune racine. |
| [Naples 9, à droite](https://tulip.hort.purdue.edu/herbalimages/data/images/nap_9r.jpg), sujet 606 | C et D voient une fine marge sous les pointes. A et B avaient refusé la racine sur les planches réduites. Le refus reste enregistré. |

Les 12 interruptions concernent 11 sujets, car les deux dessins du sujet 295 sont concernés. Pour les sujets 46, 110 et 607, l’autre dessin resterait inutilisable. **Si ces 12 images devenaient toutes utilisables et que rien d’autre ne changeait, on ajouterait au mieux 8 paires, pour un total de 89.** Personne n’a constaté qu’un cadrage plus large rétablirait effectivement les traits sur le feuillet.

[54 inspections](results/frames.csv) · [Accords et désaccords](results/frames.json) · [11 sujets concernés](results/frame_cases.csv) · [Calcul conditionnel](results/breakdown.json)

## Verdict et règle de reprise

Les cinq agents ont travaillé dans des sessions distinctes, sans l’historique de la discussion. Deux ont jugé la visibilité, deux ont revu les bords et un a écrit un [second décompte](audit22.py) avant de recevoir les votes. Les deux programmes concordent pour chaque dessin, paire et page. Les lecteurs partagent un même modèle et peuvent partager des erreurs. Ce travail ne constitue pas une réplication humaine.

**La reprise d’un modèle graphique reste une question ouverte.** Pour réexaminer cette méthode, il faudrait documenter au minimum 15 paires utilisables supplémentaires, préserver des pages réservées et démontrer qu’après masquage, deux groupes de 48 sont réalisables. Il faudrait encore valider la reconnaissance en présence et en absence de la cible, puis la capacité du test à distinguer les scénarios. La réunion des avis favorables de A ou de B changerait la règle après lecture. Aucun vote n’a été modifié.

Crédit des références iconographiques à Purdue University, *Herbal Images*, Jules Janick, Anna Whipkey et John Stolarczyk. Les fichiers du projet contiennent les décisions, les adresses et les empreintes. Les JPEG et planches d’inspection restent hors dépôt.
