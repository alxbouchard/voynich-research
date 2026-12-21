# Quel papier reste collé à la lettre ?

**Il y a une différence mesurable entre la zone du coin et le corps de la lettre. Je n’ai pas pu rattacher le coin à la couverture actuelle du manuscrit.** L’obstacle principal se trouve exactement là où il faudrait réussir la comparaison, sur les minces bandes à l’intérieur du premier plat.

## Les objets à comparer

Sur la [lettre de Marci, MS 408A](https://collections.library.yale.edu/catalog/2041454), Andrew Steckley signale un [fragment au coin supérieur de la languette](https://quantumlynxresearch.com/static/marci-letter-map/articles/fragment.md), sous un [filet de maintien](https://quantumlynxresearch.com/static/marci-letter-map/articles/mesh.md). Il propose de le comparer aux papiers du livre. Il donne environ 9 lignes par centimètre pour le fragment et 11,8 pour la feuille. Je reprends cette observation et sa question. Je n’ai pas identifié la matière à partir d’une couleur.

Le livre fait l’objet d’une [numérisation distincte, MS 408](https://collections.library.yale.edu/catalog/2002046). On distingue deux objets couramment confondus.

* Une **garde volante** que l’on peut tourner. On en voit une à l’arrière, [recto](https://collections.library.yale.edu/iiif/2/1037113/full/1100,/0/default.jpg) et [verso, à gauche de l’ouverture](https://collections.library.yale.edu/iiif/2/1006278/full/1450,/0/default.jpg).
* Une **contre-garde** collée à l’intérieur de la couverture. Des bandes subsistent à l’arrière et [à l’avant](https://collections.library.yale.edu/iiif/2/1006075/full/1200,/0/default.jpg). Il manque une grande partie des surfaces recherchées. Une étiquette masque une partie du premier plat.

Même si les papiers de l’avant et de l’arrière ont servi dans la même reliure, ils ne proviennent pas nécessairement de la même feuille. Il faut donc distinguer chaque élément. Pour la terminologie, voir [Roberts et Etherington, *Endpapers*](https://cool.culturalheritage.org/don/dt/dt1192.html) et [*Pastedown*](https://cool.culturalheritage.org/don/dt/dt2502.html).

## Premier essai — Mesurer l’intervalle entre les lignes fines

Une feuille de papier vergé peut conserver des lignes rapprochées, les vergeures. Un espacement répété produit un pic de fréquence quand on parcourt l’image perpendiculairement aux lignes. D’autres surfaces, l’éclairage et la superposition de plusieurs papiers peuvent aussi donner un pic. Le résultat décrit ce que voit l’appareil.

La méthode locale, exposée dans [METHODS.md](METHODS.md), s’inspire des questions de [Gorske et coll., ` 8 et annexe](https://people.ece.cornell.edu/johnson/Gorske_et_al.pdf) et tient compte des difficultés en lumière réfléchie discutées par [Grossmann et coll., notamment fig. 12](https://doi.org/10.1186/s40494-023-01013-3). Le programme a été écrit pour cet essai. Aucun résultat de laboratoire sur ces objets n’est supposé acquis.

[Le plan conservé](papier-avant.md) précise les trois conditions d’une mesure exploitable. Le pic doit dépasser d’un facteur 3,5 le niveau médian dans la bande de recherche et d’un facteur 2 la puissance dans l’autre direction à la même fréquence. La majorité stricte des zones doit retrouver le même sens et le même pic à 0,75 ligne/cm près. Quand deux faces sont visibles, leurs mesures doivent également être compatibles à cette tolérance. Les images et les valeurs publiées étaient connues. Les fenêtres qui se chevauchent ne comptent pas comme des objets indépendants.

| Objet | Vue et lumière | Lignes/cm | Conclusion |
|---|---|---:|---|
| Coin de la lettre | 0047 et 0051, transmise, ensemble | 8,75 et 8,95 | Pic sur les deux faces |
| Corps de la lettre | mêmes clichés | 11,40 et 11,50 | Pic sur les deux faces |
| Coin de la lettre | 0078 et 0081, transmise, détail | 8,85 et 9,00 | Pic sur les deux faces |
| Corps de la lettre | mêmes détails | 10,90 et 10,90 | Pic sur les deux faces |
| Garde arrière | Yale 1037113 et 1006278, réfléchie | 7,85 et 7,75 | 19/20 et 20/20 fenêtres concordent |
| Contre-garde arrière, côté | Yale 1006278 | 7,75 | 11/11 sur une seule face |
| Contre-garde arrière, haut et bas | même cliché | 8,50 et 8,65 | Pics trop faibles |
| Contre-garde avant, côté | Yale 1006075 | 8,75 | 6/10 mais pic de 2,84 |
| Contre-garde avant, haut | même cliché | 8,70 | 2/9 et pic de 1,41 |
| Contre-garde avant, bas | même cliché | 9,70 | 7/8 mais pic de 2,84 |

Le résultat le plus tentant est **8,75 à l’avant et 8,75 au coin**. Il échoue sur la première condition de qualité à l’avant. Il serait très facile de faire croire à un rapprochement en ne publiant que les deux valeurs. Les bandes témoins proches de la charnière échouent elles aussi. Le [tableau complet](papier.csv) conserve les contrôles et chaque fenêtre.

Les six séries synthétiques présentant un signal directionnel à 9 ou 11,8 lignes/cm sur fond de bruit et de trame fine donnent bien un pic. Les six séries sans ligne privilégiée, avec bruit ou grille dans les deux sens, échouent comme prévu. Ces contrôles ne modélisent pas tous les problèmes de la photographie d’un objet restauré.

## Ce qui résiste à l’incertitude

Les détails portant une règle donnent environ 42,5 pixels/mm, soit 1 080 points par pouce environ. J’ai utilisé les graduations visibles. L’inventaire de prise de vue donne une estimation différente. L’échelle de la garde provient de la hauteur approximative de la couverture et reste moins sûre.

En élargissant les extrêmes de chaque groupe de ±2 % sur les vues avec règle, de ±3 % sur les vues de Yale et de ±0,75 ligne/cm, puis en tenant compte du demi-pas de lecture numérique de 0,025, on obtient ces fourchettes indicatives.

| Zone | Fourchette approximative, lignes/cm |
|---|---:|
| Coin, plusieurs couches possibles | 7,8 à 10,0 |
| Corps de la lettre | 9,9 à 12,5 |
| Garde arrière | 6,7 à 8,9 |

Il s’agit d’un test de sensibilité. La séparation nette entre les pics dominants du coin et du corps se répète sur chaque vue. Elle devient limite si l’on accumule toutes les marges défavorables. La mesure du corps varie selon l’emplacement et n’atteint pas exactement les 11,8 publiés. Les fourchettes du **corps** et de la **garde arrière** restent distinctes. Celles du **coin** et de la **garde arrière** se chevauchent. Un espacement moyen ne suffit pas à attribuer la feuille à une forme papetière déterminée.

## Second essai — Peut-on même reconnaître les deux bords d’une feuille connue ?

Après la mesure de fréquence j’ai consigné un [critère de faisabilité](continuity-plan.md). L’idée est de comparer les petites irrégularités dans l’espacement des lignes sur des bandes éloignées. Le premier travail du programme est de **retrouver la même hauteur sur la même feuille**, face par face. Une garde intacte photographiée en entier offre ce contrôle. Je compare le bon niveau à 26 décalages de 20 à 50 mm en haut et en bas, en conservant chaque fois le détail du signal.

Sur papier simulé avec une variation commune, le bon alignement dépasse le meilleur décalage de 0,54 en corrélation absolue. Les deux simulations concurrentes, rythme indépendant ou parfaitement régulier, ne valident pas de raccord. Sur les photographies réelles, la marge minimale demandée était de 0,10.

| Garde arrière | Bandes voisines à 13,6 mm d’écart | Bandes distantes à 109 mm d’écart | Marges sur les deux comparaisons distantes |
|---|---:|---:|---:|
| Recto | 1/9 | 0/2 | −0,26 et −0,24 |
| Verso | 4/9 | 0/2 | −0,15 et −0,38 |

Même un décalage artificiel bat le bon niveau sur chacune des quatre comparaisons à distance. Faire varier la fréquence entre 7,6 et 8,0 ne résout pas le problème. Les comparaisons entre les deux faces sont indicatives seulement, car leur échelle et la déformation du papier diffèrent légèrement. [Données complètes du contrôle](continuite.csv).

**Arrêt avant toute tentative de raccord.** La méthode ne retrouve pas la correspondance connue. Des lignes qui ondulent, des plis, la déformation à la prise de vue ou un signal de surface peuvent expliquer cet échec. Il ne permet de conclure ni à la différence ni à l’identité physique des papiers. Pour aller plus loin, il faudrait un détail mesurable à l’avant et un témoin réel réussi sous un éclairage comparable. Un bord qui s’ajuste, plusieurs irrégularités particulières ou une portion commune d’un filigrane seraient bien plus instructifs qu’une moyenne.

[Revenir au dossier](README.md) · [Plis](YALE.md) · [Sources et reproduction](METHODS.md)
