# 149 · Le trait d’encre qui dépasse du cahier

**Des deux raccords proposés en 1999, celui du 24v au 23v est le mieux soutenu.** On peut déplacer le numéro visible sur le 24v jusqu’au petit point du 23v et prédire où commence le deuxième trait. Le résultat dépend de quelques pixels. Il ne suffit pas pour rétablir la reliure d’origine.

![Raccord du 24v, leurre du 32v, et raccord du 8v après alignement du premier point. Erreurs de 3,6 puis 7,6 et 10 pixels.](resultats/jonction.svg)

[Protocole](PROTOCOLE.md) · [Pointages](points.csv) · [Chiffres](resultats/pairs.csv) · [Contrôle ajouté après mesure](APRES.md) · [Code et méthode](METHODS.md)

## La vérification à l’œil

1. Sur le [coin du 24v](https://collections.library.yale.edu/iiif/2/1006121/2396,3402,332,293/full/0/default.jpg), on voit une marque en deux parties, en forme de 3 puis de 9. Sous le bord oblique, on trouve un point et un trait court. Sur le [23v dégagé](https://collections.library.yale.edu/iiif/2/1006119/2407,3508,251,185/full/0/default.jpg), on retrouve les deux sur le parchemin. La partie basse n’est donc pas une simple ombre du 24v.
2. Sur le [8v](https://collections.library.yale.edu/iiif/2/1006091/2097,3397,381,301/full/0/default.jpg), le jambage de gauche est très marqué. À droite, la fin de la diagonale est presque effacée. Sur le [7v](https://collections.library.yale.edu/iiif/2/1006089/2092,3560,299,136/full/0/default.jpg), l’épaisseur respective des deux traits fait penser à la même paire.
3. Comparer au [32v](https://collections.library.yale.edu/iiif/2/1006137/2406,3274,361,427/full/0/default.jpg). Ses deux extrémités sont presque aussi bien espacées pour rejoindre les traits du 23v. Cet exemple mesure la spécificité d’une forme. Il n’implique aucune proposition de déplacer le 32v contre le 23v.

La priorité de l’observation revient à René Zandbergen. La [note de Jorge Stolfi sur le 8v](https://ic.unicamp.br/~stolfi/voynich/Notes/040/html/f8v.htm) et la [notice du 24v qui rapporte l’autre note](https://simoneresearch.com/research/voynich/explorer/f24v/?w=f24v.3.w3) la datent du 4 avril 1999. Le premier texte a été retrouvé dans la page indexée, le deuxième par une citation secondaire. Le [répertoire de Nick Pelling](https://ciphermysteries.com/the-voynich-manuscript/voynich-quire-numbers) présente la famille des ordinaux abrégés. Le « 9 » apparent fait partie du système d’abréviation.

## Un seul mouvement doit suffire

Dans chaque cliché commun, j’ai annoté quatre points. J’aligne les deux à gauche, sans rotation ni changement de taille. L’écart à droite est alors imposé. Le [protocole](PROTOCOLE.md) a été fixé après avoir vu les cas, avant les mesures définitives. Le pointage manuel est celui d’un seul lecteur IA.

| Raccord | Déplacement de gauche en pixels (x, y) | Erreur à droite | Seuil principal | Écart de pente à droite |
|---|---:|---:|---:|---:|
| 24v vers 23v, 2014 | −18, +16 | **3,61** | 6 | 7,1° |
| 24v vers 23v, 2004 | −26, +26 | **5,83** | 9 | 4,8° |
| 8v vers 7v, 2014 | +4, +28 | **10,00** | 6 | 3,6° |
| 8v vers 7v, 2004 | +1, +42 | **17,03** | 9 | 3,4° |

Les séries montrent deux fois les mêmes objets. Les deux directions de gauche du premier cahier diffèrent de 3,8° et 9,9° suivant la série. Le point du 23v est trop court pour avoir une pente. Les directions sont donc compatibles là où elles sont mesurables.

**Étalonnage.** Les [cinq comparaisons entre vues du même détail](resultats/controls.csv) passent. Aucune ne passe plus après avoir déplacé un seul point de 15 pixels vers la gauche ou la droite. Ce contrôle valide la capacité à reconnaître un emplacement conservé. Il ne montre pas que le numéro et la trace inférieure sont de la même encre.

**Concurrence.** Des [sept marques confrontées à la paire du 23v](resultats/pairs.csv), seule celle du 24v passe au seuil de 6. Celle du 32v arrive à 7,62 pixels. À 9 pixels, les deux passent. À 3, les deux échouent. En [déplaçant un seul point de deux pixels au plus sur chaque axe](resultats/sensitivity.csv), les intervalles deviennent 1,00–6,40 et 5,10–10,30. L’ordre peut donc perdre sa netteté. Les six autres marques manquent la paire du 7v de plus de 70 pixels. La première marque est de loin la plus proche et manque tout de même le seuil.

## Peut-on prolonger l’encre pâle ?

Une lacune de même hauteur sous les deux signes est permise dans le second modèle prévu. L’[erreur minimale](resultats/offsets.csv) du 8v tombe à 6,013 et 13,009 pixels. Le premier chiffre frôle la limite. Le second reste trop grand.

J’ai ensuite essayé de [situer le bord à partir des pixels voisins](APRES.md). En projetant les traits du 8v jusque-là, les [écarts tombent à 1,18 et 5,82](resultats/projected.csv). Il y a un piège. Sur le 24v, avec le même procédé, [la chute de luminosité à côté du 3](resultats/edge.csv) peut se produire au niveau du point sombre du feuillet inférieur. Le premier bord estimé sur la photo ancienne passe alors **16 pixels sous la fin visible**. Restreint en partant plus haut, le contrôle retrouve les quatre extrémités du 24v à moins de trois pixels. Le résultat dépend de la fenêtre. Le prolongement du 8v demeure une hypothèse.

## La portée historique

Le geste d’un numéroteur écrivant sur des feuilles superposées est compatible avec le 24v. Un décalage de l’empilement, la courbure, une reprise de plume ou une taille du parchemin changeraient les distances. Aucun des tests n’établit la date de la numérotation relativement à la copie du corps du livre. Même un raccord certain daterait un voisinage au moment du geste.

Un désaccord intéressant oppose [Pelling et Glen Claston](https://ciphermysteries.com/2009/03/23/glen-claston-on-binding) sur la marque du [46v](https://collections.library.yale.edu/iiif/2/1006165/2370,3370,568,355/full/0/default.jpg) et le numéro du [16v](https://collections.library.yale.edu/iiif/2/1006105/2300,3370,540,355/full/0/default.jpg). J’ai aussi regardé le [15v](https://collections.library.yale.edu/iiif/2/1006103/2300,3370,535,355/full/0/default.jpg) et le [48v](https://collections.library.yale.edu/iiif/2/1006169/2330,3370,620,355/full/0/default.jpg). Sur le 46v je ne distingue pas une seconde jonction solide. Si l’on peut déplacer librement une seule trace, tous les candidats peuvent la rejoindre. Ce cas ne tranche donc pas l’ordre des cahiers.

Une illustration qui traverserait directement le pli au cours de sa fabrication fournirait un autre type d’indice. Elle permettrait de séparer ce qui a été conçu sur une même feuille et la façon dont les lecteurs devaient tourner les pages.
