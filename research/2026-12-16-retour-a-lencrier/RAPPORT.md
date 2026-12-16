# Un trait plus sombre révèle-t-il un retour à l’encrier ?

**Étude 161 · 16 décembre 2026 UTC**

On peut repérer où **un calligraphe a choisi de créer un contraste**. Je ne sais toujours pas repérer de manière fiable où un scribe du Voynich a rechargé sa plume. La mesure à la plume a échoué à son contrôle préalable. **Aucune page du Voynich n’a reçu de score de recharge.**

[Graphique en anglais](resultats/control.png) · [Protocole initial](PROTOCOLE.md) · [Mesures et seuils](MESURE.md) · [Sources](SOURCES.md) · [English methods and reproduction](METHODS.md)

![À gauche, le lecteur de profil de plume atteint 75,8 % sur un saut artificiel fort, sous le seuil de 80 %. À droite, sept colonnes sur huit ont une reprise indiquée au premier rang des hausses de noirceur.](resultats/control.png)

## La proposition

Tom Bielecki a suggéré sur X de suivre les retours à l’encrier à l’échelle de la ligne. L’idée est séduisante. Quand l’encre s’épuise, le trait peut pâlir, puis redevenir sombre après un trempage. Si on pouvait situer ce geste dans la ligne, on pourrait ensuite étudier la façon dont la personne écrivait. La [Library of Congress](https://blogs.loc.gov/preservation/2026/01/clues-from-past/) montre un exemple de cette variation sur un autre manuscrit. La pression, la forme du bec, le support et l’encre changent aussi ce que l’on voit.

Le détail important se trouve dans [l’essai de Kimberly Lau](https://www.penaddict.com/blog/2022/12/2/dippity-doo-dah-dippity-yay). Elle explique avoir tourné sa pointe en verre pour amener de l’encre à son extrémité. Cette rotation pourrait rétablir un trait nourri sans retourner au pot. Le test s’est arrêté avant de compter d’éventuelles fausses alertes sur cet exemple.

## 1. À la plume, je m’arrête au contrôle

J’ai utilisé une [photo sur papier quadrillé](https://www.penaddict.com/blog/2022/12/2/dippity-doo-dah-dippity-yay) où l’autrice essaie une pointe métallique Kakimori. J’ai mesuré le contraste en tranches étroites le long des lignes. Dans les nombres ainsi obtenus, j’ai introduit un affaiblissement progressif sur huit tranches successives, puis un retour brusque à la valeur d’origine. Le programme devait placer sa meilleure alerte à deux tranches près de ce retour.

| Atténuation maximale introduite | Positions retrouvées sur 7 701 | Part |
|---|---:|---:|
| Aucune, position fictive | 1 585 | 20,6 % |
| 25 % | 3 670 | 47,7 % |
| 50 % | 4 674 | 60,7 % |
| 75 % | 5 835 | **75,8 %** |

Les 7 701 placements réutilisent **une seule photographie**, en fenêtres qui se recouvrent. On connaît la position de chaque saut artificiel. Le taux sans saut mesure combien de fois une alerte imposée tombe par hasard près d’une position fictive. Il ne donne pas un taux de faux trempages par page.

La barre fixée avant calcul était de 80 % au saut le plus fort, soit 6 161 réussites. Il en manque 326. Je n’ai donc pas ouvert le relevé réservé des deux recharges à la pointe métallique, ni évalué les témoins à charge unique, ni comparé les deux états de la plume d’oiseau. **La règle de détection reste insuffisante. La possibilité physique reste ouverte.**

**Défaut repéré après coup.** Sur la [photo utilisée](https://images.squarespace-cdn.com/content/v1/5005c8fc84ae929b37214ebd/c4120d60-a9c9-44bd-9af2-31412ac7d2a2/kakimori+steel+writing+2.jpg), à droite du dernier mot, on ne voit que le quadrillage. Sur les 25 tranches examinées à cet endroit, le filtre en accepte 25. Ces tranches touchent 102 placements. Même en ajoutant 102 réussites, on resterait sous le seuil. Ce calcul ne mesure pas l’effet du quadrillage ailleurs. Je conserve la mesure initiale.

## 2. Au pinceau, une association forte et très précise dans sa portée

Le calligraphe japonais [Suzuki Gyousyou](https://gyousyou.com/) a publié trois œuvres avec, pour chacune, un original sans repères et une copie où il indique ses reprises d’encre. Un agent a relevé les marques. Un autre a délimité les groupes graphiques sur les originaux seuls. J’ai enregistré les scores dans Git avant d’ouvrir le relevé des réponses. Ces lectures par IA ne remplacent pas une expertise humaine indépendante.

Pour chaque groupe après le premier de sa colonne, le programme mesure de combien son cœur d’encre est plus sombre que celui du groupe précédent. Si l’artiste a indiqué une reprise à cet endroit, on compare cette hausse à celle de chacun des emplacements non marqués de la même colonne.

| Œuvre | Colonnes | Reprises hors départ | Comparaisons favorables |
|---|---:|---:|---:|
| [2012, points rouges](https://ameblo.jp/gyou-syodouka/entry-11407000869.html) | 3 | 4 | 27 / 27 |
| [2013, points verts](https://ameblo.jp/gyou-syodouka/entry-11476928604.html) | 3 | 3 | 23 / 23 |
| [2014, points verts](https://ameblo.jp/gyou-syodouka/entry-11802647390.html) | 2 | 2 | 23 / 24 |
| **Total** | **8** | **9** | **73 / 74** |

**Ce que compte le 73.** Il y a neuf reprises signalées et 68 autres positions. Une même reprise intervient dans plusieurs comparaisons. On n’a pas détecté 73 trempages. On n’a pas non plus appris combien il y en a sur une page inconnue.

**Un exemple à regarder.** Sur [l’original de 2012](https://stat.ameba.jp/user_images/20121118/00/gyou-syodouka/e5/9b/j/o0264102412290843023.jpg), descendre la colonne du milieu. Les deux plus fortes hausses sont les groupes 5 et 8. [La copie annotée](https://stat.ameba.jp/user_images/20121118/00/gyou-syodouka/20/00/j/o0264102412290843021.jpg) porte deux points rouges à ces endroits. Sur [la colonne de droite en 2014](https://stat.ameba.jp/user_images/20140323/18/gyou-syodouka/9b/48/j/o0200068212884483571.jpg), la plus forte hausse tombe au groupe 8. Le point vert est sur le 11, classé deuxième. Cet écart constitue l’unique comparaison perdue.

### Ce qui résiste aux contrôles

- **Sens de l’écriture.** Sur les positions où les deux sens sont comparables, la hausse calculée depuis le groupe précédent gagne 64 fois sur 65. En prenant le suivant, elle gagne 32 fois sur 65.
- **Positions.** En déplaçant ensemble les marques de chaque colonne, indépendamment des autres colonnes, 8 dispositions sur 61 326 720 font au moins aussi bien. Quand on impose un déplacement commun en proportion à toutes les colonnes d’une œuvre, 960 combinaisons sur un million font aussi bien ou mieux. Ces deux calculs décrivent des modèles précis de déplacement. Ils ne donnent aucune probabilité que la recharge soit la cause.
- **Épaisseur.** La seule augmentation d’épaisseur apparente gagne **72 fois sur 74**. Une comparaison d’écart ne permet pas de séparer les effets de la noirceur et de la largeur.
- **Découpage.** Sur 85 groupes visuels, 26 ont un découpage signalé comme incertain. En 2013, le texte imprimé par l’auteur donne 28 caractères et nous avons découpé 29 groupes. En retirant les comparaisons dont un des deux groupes successifs est incertain, il reste 5 reprises et 19 comparaisons, toutes favorables. Les deux reprises de 2014 ont alors disparu. C’est un contrôle partiel.

Le point décisif est dans [l’explication de 2012](https://ameblo.jp/gyou-syodouka/entry-11407000869.html). L’artiste choisit ses reprises afin de jouer sur le contraste. Il décrit même la disposition des points qu’il préfère. Notre résultat retrouve cet effet dans des images sans marques. Une vidéo continue serait nécessaire pour connaître tous les gestes, y compris ceux qui n’ont pas laissé de trace.

## Ce que cela change pour le Voynich

[Les traits des lettres hautes](../2026-12-14-gestes-du-scribe/RAPPORT.md), [la variation de contraste sur f115r](../2026-12-15-main-et-encre/RAPPORT.md) et [l’effet du blanc au-dessus d’une ligne](../2026-12-15-blanc-au-dessus/RAPPORT.md) restent des observations distinctes. [Stolfi envisageait déjà en 2004](https://www.ic.unicamp.br/~stolfi/EXPORT/00-EXPORT/04-07-15-retouching/) des retouches pour expliquer certains traits très foncés. L’autre idée évoquée sur X, le resserrement près d’un dessin ou d’une marge, a un précédent dans [l’étude 93](../2026-12-14-reperes-du-copiste/RAPPORT.md). Le dernier blanc se réduisait sur 54 des 77 lignes du contrôle strict, avec p = 0,01238 pour un seuil de 0,01. Une modification de la tolérance changeait la décision.

Pour reprendre, il faudrait pouvoir comparer, sur feuilles réservées, une **recharge filmée** à une pause de même durée sans recharge, une rotation et une retouche. Il faudrait connaître le geste avant de voir sa trace, avec plume d’oiseau, encre et support comparables, puis disposer du scan final du même texte. Une règle devrait se montrer fiable chez d’autres personnes. Même alors, le lien entre les pauses et une copie, une dictée ou une invention demanderait son propre test.

**Je maintiens l’arrêt du déchiffrement.** Le résultat nouveau concerne la production de traces visibles dans des conditions précises. Il ne tranche ni la langue, ni l’existence d’un message, ni le but du manuscrit.

[Rejouer les calculs](verify.py) · [Profils et résultats](resultats/) · [Relevés et provenance](entrees/)
