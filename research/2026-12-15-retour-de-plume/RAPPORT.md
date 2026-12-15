# 134 · Le retour de plume porte-t-il une distinction oubliée ?

**Le test de lecture s’arrête avant d’attribuer une valeur au trait.** Les mots voisins échouent à distinguer les finales écrites en toutes lettres. En parallèle, le lecteur d’image mesure assez précisément une partie des retours, mais il laisse trop de cas sans réponse. Un succès apparent provient même de l’autre extrémité d’une inscription.

## Ce que montre f38v

Sur la [troisième ligne de f38v à Yale](https://collections.library.yale.edu/iiif/2/1006149/804,2396,1700,146/full/0/default.jpg), trois groupes sont transcrits `daiin`. Sur la [sixième ligne autour de la tige](https://collections.library.yale.edu/iiif/2/1006149/1510,2600,962,163/full/0/default.jpg), les deux derniers groupes à gauche se lisent `daiin daiiin` en EVA, puis deux `dain` à droite. Le retour courbe au-dessus des petits traits varie. Dans le premier `daiin` de la troisième ligne, la carte automatique attribue même un seul pixel à un `i`. Les lectures ne doivent pas être confondues avec les contours automatiques.

[![Les quatre groupes de part et d’autre de la tige, f38v.6, Beinecke MS 408, Yale](https://collections.library.yale.edu/iiif/2/1006149/1510,2600,962,163/full/0/default.jpg)](https://collections.library.yale.edu/catalog/2002046?child_oid=1006149)

Une suggestion sur X rejoint une [question formulée en 2019](https://voynichportal.com/2019/04/19/maximizing-the-minims/). Et si un retour plus long tenait quelquefois lieu d’un trait de plus ? À début identique, la forme courte avec grand retour devrait tendre vers les contextes de la forme longue. On a [fixé les deux conditions](PROTOCOLE.md) avant de mesurer les performances. Les deux faces de f38 sont hors comparaison.

## 1. Le voisinage permet-il de distinguer les variantes explicites ?

Entre un `dain` et un `daiin` de même page et de même main, ou encore entre `qokain` et `qokaiin`, on cache les deux groupes. On demande d’indiquer lequel est le long d’après ses deux voisins, en apprenant sur d’autres bifeuillets. Chacun des 160 couples compte pour une réponse, un demi-point en cas d’égalité. Les contrôles utilisent des couples de mots connus.

| Épreuve | Bonnes réponses | Égalités | Erreurs | Score | Avec les seuls mots voisins entiers |
|---|---:|---:|---:|---:|---:|
| Français, `le/la` | 132 | 0 | 28 | 82,5 % | 82,2 % |
| Espagnol, `el/la` | 143 | 2 | 15 | 90,0 % | 86,9 % |
| Italien, `il/la` | 147 | 1 | 12 | 92,2 % | 87,8 % |
| Voynich, `Xain/Xaiin` | 59 | 5 | 96 | **38,4 %** | 46,9 % |

Avec un indice artificiel fort, le test le détecte dans 100 jeux sur 100. Il donne aussi 5 alertes sur 100 sans indice, à la limite fixée. Les textes lisibles sont trois versions du Nouveau Testament. Ils vérifient qu’on peut trouver une opposition franche. Ils ne garantissent aucune puissance pour une nuance rare dans le Voynich.

L’épreuve réelle porte sur 28 bifeuillets. La réussite va dans le sens opposé à la prédiction. Les probabilités pour la direction prévue valent 0,9865 et 0,9799. Inverser la règle après avoir vu le résultat serait une autre hypothèse. Aucune valeur linguistique ne découle de cet échec. [160 paires](resultats/paired.csv) · [Couverture et résultat](resultats/context.json) · [Contrôles](resultats/text_checks.csv)

## 2. Peut-on mesurer le retour à l’aveugle de la transcription ?

Sur 500 dessins synthétiques le programme mesure la portée à huit pixels près dans tous les cas. Sur les **51 groupes délimités manuellement** par les contributeurs de la [carte de Ryan Allen](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md), 34 réponses sur 51, dont 29 à huit pixels près. La corrélation de rang vaut 0,743 parmi les réponses. Il fallait couvrir au moins 75 % des exemples. Le lecteur reste à 66,7 %.

Trois détails sur les [32 photographies sources](resultats/photographs.csv) expliquent pourquoi les dessins simples sont un contrôle insuffisant. Les exemples sont choisis après calcul.

- Sur [f1r.1, `ataiin`](https://collections.library.yale.edu/iiif/2/1006076/1080,414,289,163/full/0/default.jpg), le retour est pâle et se prolonge nettement vers la gauche. Mesure sur le masque humain de 38 pixels, contre 13,5 sur la photo.
- Sur [f111v.21, `lkain`](https://collections.library.yale.edu/iiif/2/1006267/1210,1190,630,303/full/0/default.jpg), un grand trait descend de la ligne supérieure près du groupe. Le programme propose 33,4 pixels contre 2,5 sur le masque. Sur [f114r.44](https://collections.library.yale.edu/iiif/2/1006272/1425,2780,566,290/full/0/default.jpg), un autre tracé descend au voisinage de la finale.
- [L’étiquette de f72r1.9](https://collections.library.yale.edu/iiif/2/1006203/2930,1680,890,752/650,/0/default.jpg) est retournée sur le dépliant. [IT](../../voynich_20261028/data/IT2a-n.txt#L2277) et [ZL](../../voynich_20261028/data/ZL3b-n.txt#L3631) donnent `otaiin.otain`. Dans le [premier groupe](https://collections.library.yale.edu/iiif/2/1006203/3230,2089,229,121/full/0/default.jpg), le dernier signe est à gauche. Le bord droit du signe se trouve 102 pixels avant celui du mot. Le lecteur qui cherche à droite annonce 6 pixels, à seulement 2,5 pixels de la référence, sur le mauvais bout. En retirant ce cas après constat, il reste [28 mesures dans la tolérance sur 50 exemples](resultats/without_right_edge_mismatch.json). Le verdict ne change pas.

**Décision.** Aucun rapprochement statistique des longueurs et du contexte. Nous n’avons établi ni éliminé la possibilité que certaines transcriptions réunissent des formes porteuses de valeurs différentes. Les raccourcissements supposés ne fournissent aucune lecture vérifiée.

[Définition de la portée](ENCRE.md) · [Méthode et données](METHODS.md) · [Empreintes](RESULTATS.csv)
