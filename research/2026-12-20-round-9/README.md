# Round 9 · La mémoire du paragraphe

**Une règle arbitraire suffit à tromper ce test.** Sur les mêmes 80 ouvrages, seuls **2** franchissent le seuil avec leurs paragraphes d’origine. Les imitations à formules le franchissent **66** fois. Le protocole impose donc l’arrêt avant tout calcul de ce score sur le Voynich. Le sens de ses répétitions reste indéterminé.

[Rapport illustré, 2 pages](Voynich-Round-9-2026-12-20.pdf) · [English summary and chart](SUMMARY_EN.md) · [Méthode détaillée en anglais](METHODS_EN.md) · [Résultats par livre](results/paired.csv) · [Rejouer hors ligne](#vérifier-le-résultat)

## Pourquoi cette question

Au [Round 8 bis](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-20-round-8b/README.md), la retouche du premier mot d’un bloc copié décrivait mal les répétitions observées au réglage testé. Restait une difficulté. Un scribe peut répéter une formule utile ou suivre une recette de fabrication. Il peut aussi faire les deux.

On aimerait vérifier si **le début d’un paragraphe renseigne sur sa fin**. Imaginez deux recettes de longueur comparable dont on a retiré le milieu. Après lecture du reste du livre, sauriez-vous rendre à chacune sa propre fin, même si aucun mot répété ne peut vous aider directement ?

Le [relevé de faisabilité](planning/PROPOSITION.md) retrouve 175 paragraphes du groupe B dans les deux transcriptions. Parmi eux, 84 forment [42 paires](planning/paires.csv) sur 25 panneaux et 12 bifeuillets. Le cahier T fournit 34 choix. Une seule des 33 suites du Round 8 a une paire d’occurrences entièrement comprise dans ces 84 paragraphes, toutes lignes confondues. Même pour celle-là, rien ne garantit qu’elle tombe dans nos fenêtres. **Ce pilote vérifie une méthode à l’échelle du paragraphe. Il ne décide du sens d’aucune de ces suites.**

## L’épreuve sur des livres lisibles

J’ai retenu huit ouvrages pour choisir entre deux calculs, puis 80 autres pour l’évaluation à l’aveugle. Ce dernier lot réunit 65 livres de cuisine et 15 ouvrages de santé ou de botanique en anglais. Le [registre des 107 candidats](sources.csv) garde les références, les empreintes et les exclusions. Ces ouvrages accessibles via Project Gutenberg servent de témoins lisibles. Leur langue, leur époque et la disposition de leur texte diffèrent de celles qu’on pourrait rencontrer dans le manuscrit.

Pour chaque ouvrage, le programme répartit 175 paragraphes sur des bifeuillets virtuels. Il reçoit trois mots de la première ligne et trois de la dernière, remplacés par des numéros. Il apprend sur les autres bifeuillets quels mots du début accompagnent quels mots de la fin. Au moment de choisir, il retire tout mot commun aux deux côtés et compare les deux appariements possibles. En cas d’égalité, il s’abstient.

Les six conditions et les deux graphies donnent 960 cas pour 80 titres. Chaque succès vaut un point, une erreur zéro et une abstention un demi-point. On donne le même poids à chaque bifeuillet évalué, puis à chaque titre. Pour franchir le seuil, un titre doit obtenir une association assez forte dans **deux** versions, la version de base et une version où environ une occurrence sur dix reçoit une graphie différente. Ces deux lectures simulées ne constituent ni deux livres indépendants ni une estimation des écarts réels entre les transcriptions du Voynich.

## Les six résultats

| Condition appliquée aux mêmes 80 titres | Score de base | Graphie modifiée | Titres au seuil dans les deux versions | Objectif brut |
|---|---:|---:|---:|---:|
| **Paragraphes d’origine** | **52,10 %** | **51,03 %** | **2** | ≥ 64 |
| Fins réattribuées à pile ou face | 52,09 % | 51,97 % | 4 | ≤ 4 |
| Blocs recopiés localement | 49,10 % | 50,64 % | 2 | ≤ 4 |
| Mots mélangés dans chaque paragraphe | 49,91 % | 50,77 % | 3 | ≤ 4 |
| **Blocs avec formules imposées** | **76,24 %** | **74,07 %** | **66** | ≤ 4 |
| Règle artificielle systématique | 100 % | 100 % | 80 | ≥ 76 |

[Scores, erreurs et abstentions](results/totals.csv) · [Intervalles par condition](results/joint.csv) · [Détail des deux lectures](results/per_reading.csv) · [Résultats par genre](results/genres.csv) · [Décision](results/decision.json)

Le seuil par titre repose sur la proportion des tirages à pile ou face qui égalent ou dépassent le score observé quand on garde les abstentions aux mêmes places. Cette proportion doit être au plus de 5 % dans chacune des deux lectures. Le protocole exige aussi des bornes d’incertitude à l’échelle des livres. Avec 80 titres, cela demande au moins 71 détections sur les originaux et aucune fausse alerte dans chaque famille concurrente. Même les objectifs bruts échouent largement sur les deux lignes principales.

Sur les 3 360 choix des véritables paragraphes en graphie de base, on compte **1 190 bonnes réponses, 1 076 erreurs et 1 094 abstentions**. Le score de 52,10 % est une moyenne pondérée par bifeuillet. Le simple comptage des mots communs obtient 52,60 %. Sur les deux lectures réunies, le nouveau calcul gagne sur 39 titres et perd sur 41. La différence moyenne est de −0,89 point, avec une erreur type de 1,18 point calculée sur les 80 titres.

## Comment tromper le test

Dans les blocs copiés, on choisit huit mots fréquents de début et huit autres mots de fin. On les associe au hasard une fois par livre. Dans environ la moitié des paragraphes simulés, on impose l’une de ces associations. Par exemple, si le mot A est tiré au début, son partenaire B est placé à la fin. La règle construit une véritable dépendance à distance sans avoir à comprendre le texte. Le programme la retrouve facilement.

Les deux titres qui passent avec le texte d’origine passent aussi avec cette règle. Voici leurs scores, relevés **après** ouverture des réponses.

| Ouvrage et notice | Original | Original modifié | Formules | Formules modifiées |
|---|---:|---:|---:|---:|
| [Mrs. Wilson’s Cook Book](https://www.gutenberg.org/ebooks/17438) | 86,43 % | 83,37 % | 74,75 % | 73,10 % |
| [Practical Vegetarian Cookery](https://www.gutenberg.org/ebooks/69812) | 71,49 % | 71,29 % | 76,62 % | 76,58 % |

Sur les 78 autres titres, 64 passent uniquement avec les formules et 14 ne passent dans aucune des deux conditions. Les intervalles binomiaux descriptifs à 95 % sont de 0,3 à 8,7 % pour les originaux et de 72,4 à 90,1 % pour les formules, sous l’hypothèse d’indépendance des titres.

**Une limite tient à ce que le programme peut voir.** Inverser l’ordre des mots des lignes intérieures change les 14 000 paragraphes d’origine, tout en laissant les 320 entrées comparées identiques. C’était attendu par construction. Aucune décision fondée uniquement sur ces entrées ne peut distinguer les deux versions du milieu. Ce constat explique pourquoi même un score élevé ne suffirait pas à établir la cohérence du passage entier.

## Un autre seuil sauverait-il la méthode ?

**Aucun déplacement du seuil commun ne peut atteindre les deux objectifs sur ces données.** Si on l’assouplit, les 66 imitations déjà acceptées restent acceptées, pour un maximum prévu de quatre. Si on le durcit, il reste au mieux deux originaux sur les 64 requis. Ce raisonnement découle des deux effectifs. Aucun nouveau seuil n’a été essayé.

## Décision du 20 décembre 2026

J’abandonne ce test pour départager les deux explications. Les formules donnent le signal recherché et les textes lisibles le donnent rarement. Modifier le seuil sur ces mêmes livres ne fournirait aucune validation nouvelle. L’expérience n’attribue aucun procédé aux scribes. La possibilité d’un texte porteur de sens, celle d’une fabrication réglée et celle d’un mélange demeurent ouvertes.

Le seul travail effectué ici sur les sources historiques concerne la faisabilité, la disposition des paragraphes et le recouvrement avec l’inventaire antérieur. Le calcul d’association s’est arrêté aux témoins. Le cahier T, la mise en lignes artificielle et les variations d’écriture limiteraient de toute façon la portée d’une comparaison.

## Vérifier le résultat

Les quatre étapes sont consultables dans l’ordre où le dépôt les a enregistrées le 20 décembre, en temps universel.

1. [10 h 13 · Protocole, corpus et règle d’arrêt](https://github.com/alxbouchard/voynich-research/commit/f04a3642d1a1065c69d893d47b9a891a1bc5752f)
2. [10 h 20 · Calcul retenu et fichiers figés](https://github.com/alxbouchard/voynich-research/commit/917040a6a7fbe969d4c6cec1973661f99dc07d94)
3. [10 h 22 · Prédictions anonymes avant ouverture](https://github.com/alxbouchard/voynich-research/commit/7c2763a69927dd21a9644b047313c42037cd552e)
4. [10 h 26 · Réponses et contrôles croisés](https://github.com/alxbouchard/voynich-research/commit/14e36be519e76eb06e8255052baab2ce5743495f)

Depuis le répertoire de ce rapport, Python 3.13 et sa bibliothèque standard suffisent pour rejouer les 960 cas hors ligne.

```sh
python3 -I -B replay.py --folds
```

Les deux programmes de vérification concordent sur les 40 320 choix principaux et les 7 680 choix du calcul sans le cahier T, ainsi que sur le comptage littéral. Ils partagent les données et le générateur. La séparation des rôles a eu lieu en interne sur le même ordinateur. Une réplication externe reste à faire.

[Protocole](PROTOCOL.md) · [Méthode figée](FREEZE.md) · [Audit interne](results/audit.json) · [Repartir des originaux](METHODS_EN.md#replay) · [Empreintes du dossier](MANIFEST.sha256)
