# 146 · Là où la ligne du dessus s’arrête

**L’écriture s’adapte à la place disponible.** Au début d’un paragraphe du dernier cahier, on voit plus souvent une grande lettre à un seul montant là où le paragraphe précédent laisse du blanc. Même quand on retrouve la **même** lettre à deux montants sur les deux portions de la ligne, la barre qui les relie est en général plus haute du côté dégagé.

![Les deux formes à un montant représentent 13,7 % des formes étudiées sous le texte et 30,9 % après sa fin. Les hauteurs de traverse du k et du t sur la même ligne augmentent dans respectivement 61 des 72 comparaisons et 27 des 38.](resultats/blanc.svg)

[Quatre lignes et treize mesures fragiles sur les scans](PHOTOS.md) · [Protocole antérieur à la mesure](PROTOCOLE.md) · [Résultats principaux](resultats/summary.csv) · [Contrôles ajoutés ensuite](APRES.md) · [Méthode technique et reproduction](METHODS.md)

## Une observation à faire sur l’original

Sur [f104r, à hauteur de la seconde étoile du recadrage](https://collections.library.yale.edu/iiif/2/1006256/0,2307,2677,360/full/0/default.jpg), les deux transcriptions s’accordent sur la fin de la nouvelle ligne. On y lit en notation de travail `kaiin.okar.qopchar.opam`. La ligne précédente s’arrête au-dessus de la fin de `kaiin`. À droite, les deux dernières formes désignées par la lettre `p` montent dans le blanc. Plus à gauche, `chopar` contient aussi un `p` sous le texte de la ligne précédente. Le blanc ne commande donc pas une substitution obligatoire.

L’[article envoyé par Alex](https://library.yale.edu/news/alumna-joins-long-search-unlock-enigmatic-15th-century-manuscript) nous a ramenés aux travaux de Lisa Fagin Davis. Dans [sa communication de 2022, section 5.1](https://ceur-ws.org/Vol-3313/keynote2.pdf#page=7), elle compare ces formes aux ornements en tête de texte et propose des abréviations. La concentration de `p f` en première ligne est déjà décrite. [Nick Pelling et ses lecteurs](https://ciphermysteries.com/2020/08/29/the-mystery-of-the-single-leg-gallows) en discutent en 2020. Ger Hungerink y évoque explicitement la place disponible. Ici, on pose une question plus précise. **À première ligne identique, la différence suit-elle l’endroit mobile où la ligne du dessus s’achève ?**

## Ce qui a été comparé

J’ai travaillé sur les [21 pages retenues](resultats/pages.csv) du cahier 20, dans une partie attribuée à la main 3 par les métadonnées. [f115r a été exclu en entier](../2026-12-15-main-et-encre/RAPPORT.md). Sur 262 débuts de paragraphes intérieurs, 186 satisfont aux [exigences de géométrie et de lecture](resultats/inclusion.csv). Deux d’entre eux ne donnent aucune lettre éligible mais leur fin supérieure reste dans la distribution. En tout **949 signes sur 184 lignes**. Les premières lignes de page, le tout premier groupe de chaque ligne, les signes traversés et les groupes contenant plusieurs de ces formes sont hors du test.

- On mesure la distance horizontale entre le centre de la lettre et la fin de l’encre du dernier groupe au-dessus. Au moins 60 pixels avant cette fin, on dit « sous la ligne », y compris sous les blancs internes. Au moins 60 pixels après, on dit « dégagé ». Les 61 cas intermédiaires restent dans le calcul avec le code zéro. La définition ne mesure pas chaque contact entre deux traits.
- Le [contrôle visuel](controls.csv) donne [32 repérages corrects sur 32](resultats/review.csv), dont trois révisés en suivant la pente des lignes avant comparaison aux coordonnées de fin. Les groupes de seize par côté étaient connus. C’est une vérification interne du repérage.
- Le calcul conserve chaque signe à sa place. On lui retire la tendance de sa ligne, puis on tient compte de la fréquence à laquelle sa position serait dégagée si on lui attribuait l’une des autres fins de la **même page**, la sienne comprise. Cela réduit le risque de confondre une préférence générale pour la droite avec un effet de la limite réelle. Pour la hauteur, on retire aussi la tendance du même signe sur la même page.

| Emplacement | Formes `p f` parmi `k t p f` | Part | Hauteur médiane brute des quatre formes |
|---|---:|---:|---:|
| Sous la ligne | 71 sur 519 | 13,7 % | 62 px |
| Bande incertaine | 14 sur 61 | 23,0 % | 69 px |
| Après la fin | 114 sur 369 | 30,9 % | 72 px |

[Effectifs et hauteurs par signe](resultats/descriptive.csv) · [Mesures de chaque site](resultats/observations.csv)

Les écarts bruts mélangent des positions, des tailles et des fréquences différentes. Pour éprouver l’association ajustée, je redistribue les fins de ligne entières au sein de chaque page, sans déplacer ni les mots ni leurs signes. Chaque test doit franchir le seuil unilatéral de 0,005, aller dans le même sens sur au moins cinq des six bifeuillets et rester positif au retrait de chacun.

| Question fixée à l’avance | Score observé | Permutations au moins aussi élevées | Probabilité corrigée de un | Bifeuillets positifs |
|---|---:|---:|---:|---:|
| Plus de `p f` ? | 18,43 | 3 sur 19 999 | 0,00020 | 6 sur 6 |
| Hauteur supérieure à signe comparable ? | 11,33 | 0 sur 19 999 | 0,00005 | 6 sur 6 |

Les scores sont des sommes de produits centrés. Leurs unités diffèrent. La plus faible somme au retrait d’un bifeuillet est de [13,15 pour le choix et 8,23 pour la hauteur](resultats/sheets.csv). À l’échelle des [pages](resultats/sensitivity_pages.csv), on compte **14 sur 21** contributions positives pour le choix et **20 sur 21** pour la hauteur. Les pages f113r et f104r contribuent fortement au premier score. Six bifeuillets dans un même cahier ne représentent pas six copistes indépendants.

## Savait-on détecter l’effet recherché ?

[Avant de confronter les résultats aux lettres](https://github.com/alxbouchard/voynich-research/commit/7724a9e), le calcul a été vérifié sur [douze répartitions exhaustives](resultats/exact.csv), puis sur les mêmes positions que le test avec des réponses simulées. Les témoins sans effet gardent des variations par ligne, page et position horizontale.

| Mécanisme introduit | Détecté sur 1 000 | Fausses alertes sans effet | Fausses alertes avec effet inverse |
|---|---:|---:|---:|
| Rapport de cotes de 4 pour `p f` | 871 | 3 | 0 |
| Hauteur multipliée par 1,20 | 970 | 2 | 0 |

Les [deux contrôles](resultats/controls.csv) satisfont aux exigences. Respectivement 352 et 78 des 1 000 simulations positives donnent des scores au plus égaux aux observations. Ce sont des repères de sensibilité. **Ces facteurs injectés ne sont pas des estimations des effets du manuscrit.**

## Vérifications décidées après le résultat

1. En attribuant la fin du paragraphe voisin, l’association positive se perd. Pour le choix de forme, les [scores avec décalage](resultats/displacements.csv) sont −8,91 et −3,39, contre +18,43 à la bonne position. Pour la hauteur, −1,07 et +0,48 contre +11,33. La tendance persiste sans bouclage. Les 47 lignes basses intégralement lisibles et identiques dans ZL et IT donnent 277 signes, avec deux scores positifs. Les deux transcriptions partagent le même document.
2. Plusieurs [boîtes extrêmes](PHOTOS.md) prennent des éléments sur d’autres lignes. En retirant les treize hauteurs au-delà de 109 pixels, les sommes restent positives, à +17,83 et +11,00. Pour le choix, le [bifeuillet T3](resultats/sensitivity_sheets.csv) passe alors légèrement sous zéro. Les treize mesures restent dans le résultat principal.
3. Pour `k` et `t`, je repère directement sur les 21 scans la petite barre reliant les deux montants. Je n’utilise aucune limite **verticale** de la grande lettre fournie par la carte. Les petites lettres donnent le niveau de référence. Lors d’un étirement vertical artificiel de 20 %, la méthode retrouve une augmentation dans 400 dessins de contrôle sur 400 et à 688 des 750 positions photographiées. L’agrandissement médian retrouvé sur les photos est de 19,95 %. Les deux [contrôles de largeur](resultats/crossbar_checks.csv) restent proches de zéro changement vertical. J’ai aussi regardé [40 emplacements de contrôle](resultats/ink_examples.csv). Les repères suivent la traverse, avec des incertitudes sur la base et sur des tracés épais.

La [mesure directe](resultats/crossbar.csv) aboutit à **729 valeurs sur 750**. Pour chaque signe sur chaque ligne où il reste au moins une occurrence de chaque côté, on compare les deux médianes. Les 110 comparaisons couvrent 99 lignes distinctes.

| Signe | Traverse plus haute du côté dégagé, en pixels | Variation médiane | Variation médiane des petites lettres | Traverse rapportée à la petite lettre locale |
|---|---:|---:|---:|---:|
| `k` | 61 sur 72 | +22,3 % | +2,1 % | +19,8 % |
| `t` | 27 sur 38 | +19,3 % | 0,0 % | +18,8 % |

[Comparaisons individuelles](resultats/crossbar_pairs.csv) · [Résultats groupés](resultats/crossbar_contrasts.csv) · [Contributions avec ajustement de position](resultats/crossbar_shares.csv). À [f107r.4](https://collections.library.yale.edu/iiif/2/1006262/0,181,2641,360/full/0/default.jpg), la barre du `k` est à environ 33 pixels de la base à gauche et 46 à droite en médiane. La comparaison brute gauche-droite est sensible à la pente et à une variation de la taille générale. Le score ajusté dans les deux unités reste positif sur chacun des six bifeuillets. C’est une seconde mesure sur les mêmes pages.

## Ce qu’on peut retenir pour la lecture

Le modèle simple dans lequel seule la fonction « première ligne » compte et où la fin du paragraphe précédent serait échangeable sur une page rend mal compte des observations. Une autre organisation locale des paragraphes, une position ajustée des mots et un biais de segmentation restent envisageables. Le rapprochement avec la place disponible est particulièrement tangible pour la barre **du même signe**.

L’espace peut faire varier le dessin d’une lettre sans changer sa lecture. Il pourrait aussi rendre certaines graphies ou certains mots plus commodes à une position donnée. Un texte linguistique, un code et une imitation méthodique peuvent tous manifester ce comportement. L’étude n’identifie ni la valeur de `p` ou de `f`, ni une langue, ni le nombre de mains. Elle ne justifie pas de remplacer automatiquement une graphie par une autre. Les pages ont été beaucoup étudiées, les seuils ne corrigent pas toute l’histoire des recherches et les mesures de la carte sont très majoritairement automatiques.
