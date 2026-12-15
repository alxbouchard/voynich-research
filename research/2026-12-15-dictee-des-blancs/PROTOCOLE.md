# 140 · La dictée des blancs

## Ce que cette idée engage

La cinquième proposition de l’[atelier](../2026-12-15-atelier-de-copie/RAPPORT.md) donne un rôle déterminant aux espaces. Une personne annonce la première voyelle écrite d'un mot, puis la présence éventuelle de la lettre finale `s`. Une autre transcrit la consigne en copiant un modèle comportant **un blanc intérieur**. Les modèles se touchent. L'atelier aurait par exemple pu se servir de cette table.

| Appel | Simple | Avec s |
|---|---|---|
| A | `kain ch` | `kain chckh` |
| E | `ol lk` | `ey d` |
| I | `aiin o` | `y ok` |
| O | `edy qo` | `eedy l` |
| U | `kar sh` | `tar s` |

À chaque ligne, écrire `qo`, accoler les modèles successifs, terminer par `y`. Ainsi `qo|kain ch|edy qo|kar sh|ey d|aiin o|kain chckh|y` devient `qokain chedy qokar shey daiin okain chckhy`. Les barres matérialisent les véritables limites des modèles. Des chaînes reconnaissables sortent du procédé alors que personne n'a demandé d'écrire `chedy`. Même si la table était la bonne, il ne resterait qu'une voyelle et un indicateur par mot, avec perte du reste. La question historique et le décodage d'une langue sont plus larges.

Dans l'[étude 86](../2026-12-13-signes-aux-espaces/RAPPORT.md) seuls les bords intervenaient dans la lecture. L'[étude 106](../2026-12-14-tables-inconnues/RAPPORT.md) utilisait des morceaux séparables à l'intérieur des groupes. L'[étude 88](../2026-12-13-coupures-obligatoires/RAPPORT.md) supposait que chaque espace tombe entre deux unités. Ici chaque unité contient un espace, et les deux côtés de chaque modèle forment **une paire indissociable**.

## Question plus permissive que la dictée particulière

Le nombre dix vient de cinq voyelles et de deux modalités. Laisser libres la langue, les appels, le choix et l'ordre des modèles, leurs deux graphies non vides, sans longueur maximale. Autoriser même une coupure différente du même groupe écrit à chaque apparition. Le premier morceau à gauche et le dernier à droite de chaque segment sont gratuitement choisis, de longueur quelconque non nulle. Aucune modification, aucun signe ajouté ou supprimé à l'intérieur. Une coupure commune doit expliquer les deux côtés de chaque groupe. Un répertoire par face est autorisé. Si un certificat oblige à dépasser dix modèles, cette dictée sur la face en question est impossible dans ces conditions. Ne pas prétendre connaître la vraie taille du répertoire à partir d’une borne inférieure. Fournir une construction quand c'est possible.

Les premières lignes échantillonnées de f2r, f38v, f75r et f108v ont servi à proposer le procédé. Dans l'extrait de f75r, `qokain` précède quatre fois `ch…`. On ne poursuit pas une traduction sur cette base. Les bifeuillets des quatre extraits restent écartés comme dans l'étude 139. A et B, mains 1 à 5, prose P0 du dépôt. Seules les lignes dont les deux transcriptions strictes ont exactement les mêmes groupes sans lacune, les mêmes interruptions pour dessin, la même variété et la même main alimentent le calcul principal. Rompre à chaque interruption. Les groupes d'une lettre contredisent déjà la règle intérieure stricte. Pour ne tirer aucun profit de cet obstacle, rompre de part et d'autre et les ignorer. Chaque tronçon de deux groupes ou plus donne un chemin indépendant. La géométrie de 937 lignes, 1 052 tronçons et 5 615 intervalles était connue avant ce calcul. Ces données ont déjà servi dans le projet.

Calcul principal sur chaque face. Donner le maximum de la borne et le nombre de faces qui dépassent dix, ventilées par variété. Diagnostics sur toutes les faces ensemble, chaque variété et les deux tranches déjà définies, puis sur les seuls groupes vus à l'identique dans ces lignes sur au moins deux feuillets physiques distincts. Dans ce dernier cas rompre avant et après chaque groupe rejeté. Le modèle en commun ne peut pas invoquer une nouvelle table à chaque ligne. Utiliser une borne sur les exceptions quand on limite la table à dix. Distinguer ces ruptures de modèle des fautes de plume. Décrire aussi la fréquence des deux attaches `kain → ch` et `chckh ← kain`, en admettant la prémisse que l'extrémité de surface correspond au morceau voulu. Ce diagnostic pourrait être trompeur pour des suffixes nés d'une jonction. Aucune conclusion générale ne dépendra de lui.

## Une preuve et des dictées de contrôle

Pour un espace donné, le scribe paie le tarif assigné à sa transition entre deux coupes. Répartir une pièce au plus sur toutes les utilisations possibles de chaque modèle dans le problème. Quelle que soit la série de coupures choisie, le coût ne dépassera pas le nombre de modèles différents. Additionner les coûts des chemins les moins chers donne donc une borne inférieure. Vérifier ces tarifs par des additions d'entiers, indépendamment de l'optimiseur. Si la table est limitée à dix, même avec les dix pièces librement attribuées, chaque usage exceptionnel supplémentaire ne peut payer plus d'une pièce. Les tarifs entiers et les parcours constructifs sont à publier. Sur les petits cas énumérer aussi toutes les coupures. Un calcul approximatif ou une limite de temps ne peut justifier un rejet.

Avant toute application au Voynich, exiger les conditions suivantes.

1. Énumération indépendante sur au moins 300 petits problèmes. Aucune borne inférieure supérieure à l'optimum, aucune solution annoncée plus petite que l'optimum.
2. Douze passages disjoints de 500 appels pris dans le texte de contrôle de Pline déjà dans le dépôt. Dix appels par ligne. Utiliser la table ci-dessus, puis une table différente par passage obtenue en mélangeant ses deux côtés et leurs attributions. Faire lire à l'algorithme seulement les 30 premières lignes sans leurs coupes ni leurs appels. La fin de chaque passage, 20 lignes, reste à lire avec la table reconstruite. Les morceaux d'entrée et sortie libres sont conservés dans le test. Chaque ligne réservée doit pouvoir être écrite intégralement avec la vraie table. Pour autoriser le rejet par impossibilité, aucune des dictées intactes ne doit être rejetée et au moins 22 des 24 contre-épreuves, où les groupes intérieurs sont permutés indépendamment par ligne, doivent exiger plus de dix modèles. Un témoin permuté peut en principe garder une construction.
3. Pour une prétention à identifier les unités et lire les appels, exiger séparément au moins 22 essais sur 24 où la table reconstruite égale l'inventaire actif, et au moins 95 % des 200 appels réservés ont leur modèle identifié sans alternative. Ces deux tests relèvent de la récupération, pas du seul rejet. Les attributions phonétiques sont cachées et non apprises. Les numéros des appels ne pourront être donnés qu'après comparaison à une clé connue. Rapporter toute ambiguïté. L'échec de récupération interdit la lecture. L'échec d'une borne sur les témoins interdit le rejet du procédé sur le manuscrit.

Aucun document extérieur n'entre dans le plan ou l'analyse. Le texte de contrôle est un instrument pour connaître la fabrication. On ne suppose aucune parenté entre lui et le manuscrit.
