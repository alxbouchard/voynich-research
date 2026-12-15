# 140 · Une dictée où chaque modèle contient un blanc

**Dix modèles suffisent à imiter quelques groupes familiers. Il en faut exactement 87 pour les 148 espaces retenus sur f114v.** Sur les 167 faces de l'échantillon, 120 exigent plus de dix modèles, même en changeant toute la table à chaque face. Avec une seule table pour les 937 lignes retenues, il en faut au moins 1 137. Ce sont des limites de la recette que j'ai inventée. Le chiffre 1 137 ne mesure ni la taille d'un alphabet ni celle d'un vocabulaire caché.

[Hypothèse et seuils](PROTOCOLE.md) · [Paires vérifiables à la main](resultats/a_la_main.csv) · [Chiffres définitifs par face](resultats/faces_controlees.csv) · [Méthode et vérification](METHODS.md)

## Ce qu'un scribe pourrait faire

Quelqu'un lit des mots et ne retient que la première voyelle écrite et la présence éventuelle d'un `s` final. Pour chacun des dix appels possibles, le copiste possède un modèle à écrire d'un seul geste, espace compris. Il accole le début du modèle suivant à la fin du précédent. Voici six appels entre une entrée et une sortie de ligne. Les barres signalent les limites invisibles des modèles.

```text
qo|kain ch|edy qo|kar sh|ey d|aiin o|kain chckh|y
qokain chedy qokar shey daiin okain chckhy
```

Le mot apparent `chedy` naît à cheval sur deux appels. Même en connaissant la règle et la table, on ne retrouverait pas les mots originaux. La dictée a déjà perdu de l'information. Ce cinquième essai prolonge l'[atelier d'imitation](../2026-12-15-atelier-de-copie/RAPPORT.md).

J'accorde beaucoup de liberté au scribe. Il peut choisir **n'importe quelles chaînes non vides** de part et d'autre de chaque espace, dans n'importe quel ordre, sans contrainte de langue. Même un groupe identique peut se couper différemment à chaque occurrence. En revanche, chaque caractère intérieur doit servir exactement une fois. Le premier et le dernier groupe de chaque tronçon bénéficient d'une extrémité libre.

## Une ligne suffit

Voici le tronçon le plus contraignant sur ce critère élémentaire, repéré après calcul. Les douze groupes sont identiques dans [Takahashi, f107r.36](../../voynich_20261028/data/IT2a-n.txt#L4740) et dans [Zandbergen–Landini](../../voynich_20261028/data/ZL3b-n.txt#L7347).

```text
dar alchor kcheo rkeey chaiin al dal qokchey qokl chey lkaiin lkar
 r|a   r|k   o|r   y|c   n|a  l|d  l|q    y|q    l|c   y|l    n|l
```

Les onze couples bordant les espaces sont différents. Un modèle fixe n'en fournit qu'un. Même en renouvelant la table à chaque ligne, il faudrait ici au moins onze modèles. Les deux premières lignes de [f114v](../../voynich_20261028/data/IT2a-n.txt#L5261-L5262) imposent déjà quatorze couples distincts, également visibles dans [l'autre édition](../../voynich_20261028/data/ZL3b-n.txt#L8206-L8207).

## Jusqu'où la compatibilité des coupes oblige à aller

Sur f114v, les 148 espaces des segments conservés donnent 41 couples de bord. Dès que l'on exige une seule coupe à l'intérieur de chaque groupe, il faut **87** modèles. On peut vérifier la [construction à 87](resultats/f114v.csv). Pour prouver que 86 ne suffisent pas, j'ai séparé trois cas. La table contient `n q`. Ou elle l'omet et contient `y o`. Ou elle omet les deux. Chacun des trois [certificats](resultats/cas.csv) dépasse 86, même en choisissant toujours le chemin le moins coûteux. Le détail des pièces réparties entre les utilisations possibles est dans [l'arbre de f114v](resultats/arbres/full-f114v.json.gz).

| Échantillon | Faces | Espaces analysés | Faces où dix modèles échouent | Usages hors table au minimum avec dix modèles propres à chaque face |
|---|---:|---:|---:|---:|
| A | 99 | 1 868 | 66 | 514 |
| B | 68 | 3 747 | 54 | 1 629 |
| Ensemble | 167 | 5 615 | **120** | **2 143** |
| A, formes récurrentes | 98 | 1 111 | 30 | 147 |
| B, formes récurrentes | 67 | 2 535 | 51 | 915 |
| Récurrentes ensemble | 165 | 3 646 | **81** | **1 062** |

Les 5 615 espaces appartiennent à 1 052 tronçons de prose, issus de 937 lignes intégralement concordantes sur 84 feuillets et 44 bifeuillets. Les mains indiquées dans ce sous-ensemble sont 1, 2, 3 et 5. Les deux éditions portent sur le même livre. Les passages étudiés précédemment ne constituent pas un échantillon historique inédit. Un plus grand nombre d'espaces rend le dépassement plus facile. Il serait trompeur d'attribuer la différence entre A et B à une complexité intrinsèque sans égaliser la couverture.

Une forme récurrente apparaît sur au moins deux feuillets physiques de cette sélection. Le retrait de chaque autre forme coupe le tronçon et donne deux extrémités gratuites. Sur f114v ce filtre laisse 86 espaces qui nécessitent **52 modèles exactement**. La première passe donnait 150 minimums exacts sur 167 et 158 sur 165. La vérification supplémentaire par cas résout les 24 autres. La décision autour du seuil de dix était déjà la même avant cet ajout. Les 47 faces du premier échantillon qui acceptent dix modèles admettent réellement une construction, parfois sur très peu de texte.

Si l'on garde la segmentation et dix modèles par face, chaque modèle différent au-delà de dix impose au moins une utilisation hors table. Ces usages peuvent découler d'autres règles. Un signe inséré ou un changement du système pourrait en modifier plusieurs. On ne compte donc pas les fautes d'un copiste.

### Pour une table commune

| Portée | Tous les groupes retenus | Formes récurrentes |
|---|---:|---:|
| A | 527 à 657 | 265 à 330 |
| B | 816 à 1 118 | 437 à 623 |
| Ancienne tranche d'ajustement | 797 à 1 034 | 425 à 572 |
| Ancienne tranche d'épreuve | 655 à 865 | 353 à 471 |
| Toutes les faces | **1 137 à 1 556** | **566 à 797** |

Ces [intervalles](resultats/bornes.csv) associent une preuve d'impossibilité en dessous de la première valeur et une construction à la seconde. Le minimum global exact reste ouvert. La somme des minimums locaux compte plusieurs fois les mêmes modèles et ne fournit pas une borne inférieure sur la taille d'une table commune.

## Vérification de la lecture sur des secrets connus

Sur douze passages distincts de Pline, j'ai fabriqué 24 dictées avec 13 tables différentes au total. Le programme n'a reçu que 30 lignes par essai. Il retrouve à chaque fois l'inventaire actif de dix modèles, puis identifie sans autre possibilité **4 784 des 4 800 modèles** sur les lignes gardées à part. Il reste seize ambiguïtés. Les appels ne sont pas des mots latins décodés. Attribuer les voyelles aux modèles exige encore la clé de contrôle. Les 24 témoins dont les groupes intérieurs ont été mélangés dépassent dix modèles. Sur 320 petits cas énumérés entièrement, les bornes encadrent toujours la solution et coïncident 319 fois. [Dictées](resultats/dictees.csv) · [Petits cas](resultats/miniatures.csv)

L'idée de départ venait notamment de quatre occurrences de `qokain` suivies de `ch…` dans un extrait. Ailleurs, 37 des 146 fins `kain` précèdent `ch…`, et deux des 54 débuts `chckh…` suivent `…kain`. On peut vérifier [`qokain.ar` à f39v.10](../../voynich_20261028/data/IT2a-n.txt#L1023) et [`daiin.chckhy` à f6r.2](../../voynich_20261028/data/IT2a-n.txt#L150). Ces [attaches de surface](resultats/attaches.csv) peuvent tromper si une partie du motif vient d'une autre unité. Le calcul des minimums autorise justement toutes les coupures.

**Ce qui reste possible.** Une production combinatoire où les morceaux de gauche et de droite se choisissent séparément, où les espaces sont variables ou où le scribe transforme ses modèles échappe à cette démonstration. Le résultat élimine une famille précise de dictées économiques. Il n'établit ni un document chiffré ni un texte dépourvu de sens.
