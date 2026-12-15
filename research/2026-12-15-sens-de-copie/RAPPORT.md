# 133 · Le scribe assemblait-il les morceaux de deux voisins ?

**On aurait repéré une forme simple et fréquente de collage. Sa trace est beaucoup plus faible dans le manuscrit.** Le test échoue en revanche à reconnaître de façon fiable un programme publié qui copie, découpe et transforme des groupes sans message. On ne peut donc pas déduire du premier résultat que le Voynich contient nécessairement un texte à déchiffrer.

## Ce qu’on cherche

Imaginons `abx zcd ff gg` au-dessus de `abcd` et `abx gg zcd ff` au-dessous. Dans les deux lignes, on trouve le début `ab` et la fin `cd`. C’est seulement en haut que leurs deux porteurs se suivent dans le bon ordre. Si le scribe prend souvent le début d’un groupe et la fin de son voisin de droite, puis écrit le résultat plus bas, le voisinage d’origine devrait se reconnaître plus souvent au-dessus.

On compare les lignes situées à la même distance, jusqu’à trois lignes de part et d’autre. On retire, dans chaque ligne, ce qu’on obtiendrait en échangeant les partenaires de droite. Les fragments fréquents comme `ol` ne donnent donc pas automatiquement un avantage. Chaque coupure possible partage le poids du groupe. Les comparaisons se chevauchent. Le [protocole](PROTOCOLE.md) fixe la décision sur des blocs entiers.

## Deux contrôles qui changent le verdict

Dans une copie chiffrée de Pline, pour un emplacement admissible sur dix en moyenne, on tente ce collage avec deux fragments de deux à quatre caractères. Les lignes donneuses viennent des trois précédentes, sans recopier les ajouts à leur tour. On retrouve **50 fois sur 50** le sens de fabrication. Aucun signal positif dans les 50 essais avec partenaires décalés, les 50 avec fin prise loin, ni les 50 extraits chiffrés laissés intacts. Les extraits se recouvrent. [Détail des essais](resultats/controls.csv)

Puis nous avons recompilé le [générateur de Torsten Timm](https://github.com/TorstenTimm/SelfCitationTextgenerator/tree/a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7). Les 1 200 lignes archivées en phase 6 sont retrouvées, hors commentaires et lignes blanches. Sur **50 nouvelles générations**, le test reconnaît l’orientation **seulement deux fois**, pour 40 requises. Aucune détection positive en décalant le choix du second donneur local, ni en mettant le réglage de combinaison et de scission à zéro. Le programme utilise aussi d’autres provenances, rejette des propositions, raccourcit des groupes et travaille sur des unités qui ne sont pas toujours des caractères isolés. La faible sensibilité interdit de rejeter le procédé par ce test. [Décisions](resultats/gates.json) · [Interventions](java133.py)

## Sur les vraies pages

Après cette calibration, on a [fixé le transfert](TRANSFERT.md) de la seule recette simple. Sur chaque face, on permute les formes lisibles au sein de leur rang de début, milieu ou fin de ligne. On respecte les interruptions par les dessins, les lacunes, la main et la mise en pages. On y implante la même règle avec une probabilité d’essai de 10 %. On recommence aussi sans rien permuter au départ. La différence nette entre le haut et le bas est rapportée à mille comparaisons, après correction des fréquences. Ce nombre n’est pas le nombre de collages vrais.

| Transcription et variété | Comparaisons | Excès net observé | Plus petit excès sur 50 fonds permutés avec collage | Détections sur 50 sans collage | Détections sur 50 avec collage |
|---|---:|---:|---:|---:|---:|
| IT B | 40 402 | +0,62 | +11,07 | 1 | 50 |
| ZL B | 32 605 | +0,37 | +9,97 | 0 | 50 |
| IT A | 14 517 | +1,79 | +11,59 | 0 | 50 |
| ZL A | 9 772 | +0,19 | +11,53 | 0 | 50 |

Aucune des quatre mesures observées ne franchit le seuil. L’ajout sur le texte non permuté est détecté dans les 50 essais de chaque série. Dans la variété principale B, le signe de l’écart peut s’inverser au retrait d’un seul bifeuillet. L’écart B moins A vaut −1,17 dans IT et +0,18 dans ZL. Les deux éditions décrivent le même objet. [Observations](resultats/observed.csv) · [Par face](resultats/pages.csv) · [Retraits](resultats/drops.csv) · [Simulations](resultats/sensitivity.csv)

## Qu’en est-il des humains qui inventent un faux texte ?

[Gaskell et Bowern](https://ceur-ws.org/Vol-3313/paper4.pdf) décrivent 42 volontaires et trois textes d’auteurs. La [version archivée consultée](https://github.com/danielgaskell/voynich/tree/d076a7d081f35098fa405928239595afd2e75927) nous donne 38 transcriptions, dont 35 hors auteurs, et 71 textes de comparaison sur les 75 décrits. Au plus 200 groupes par document, en gardant le découpage disponible, la médiane du contraste est nulle dans chaque ensemble. En remettant neuf mots par ligne, l’excès global des textes inventés passe de −0,45 à +0,15 pour mille. L’exercice ne prescrivait pas de recette. Ces courts documents ne fondent aucun diagnostic sur l’intention de l’auteur. [Couverture](resultats/samples.json) · [Par document](resultats/humans.csv)

**Précision sur la [veille antérieure](../../docs/VEILLE_2026-12.md).** Dans la section 3, les auteurs indiquent que le classement penche vers les textes inventés avec peu de confiance. Sur 42 mesures, 38 restent compatibles avec leurs textes porteurs de sens et 41 avec les textes inventés. Les cinq lectures du Voynich ne sont pas cinq manuscrits indépendants. Ici, nous avons utilisé les données pour une nouvelle question. Nous n’avons pas réentraîné le classificateur de l’article.

**Portée exacte.** La combinaison littérale, locale, orientée et fréquente du contrôle donnerait d’ordinaire un contraste bien plus grand. Une copie plus rare, plus distante, récursive, assortie de changements ou guidée par d’autres unités peut échapper à la mesure. Un copiste peut aussi copier des mots qui ont du sens. Le test ne choisit pas entre langue, chiffre et fabrication.

[Sources, implémentation et limites](METHODS.md) · [Empreintes](RESULTATS.csv)
