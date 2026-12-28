# Round 21 · Une adresse donne-t-elle la bonne notice ?

**La répétition d'une adresse aide à retrouver la bonne page. Elle ne suffit pas à reconnaître ce qui y est écrit.** Dans un livre dont on peut lire chaque titre, nous avons volontairement attribué le mauvais chapitre à 68 des 80 entrées vérifiables. Le score de regroupement des pages est resté à **98,08 %**. Le détail de cette expérience explique pourquoi un très bon résultat peut laisser une question essentielle entière.

[Discussion 77](https://github.com/alxbouchard/voynich-research/issues/77#issuecomment-8132174146) · [English summary](SUMMARY_EN.md) · [Règles initiales](PROTOCOLE.md) · [Manuscrits et photographies](DOCUMENTS.md) · [Oxford, 89 et 95](OXFORD.md) · [Reproduction](REPRODUCTION.md)

**Décision des 27 et 28 décembre 2026. Arrêt avant le Voynich.** Trois tables connues franchissent les critères. Pour éprouver un renvoi qui part d'un dessin de plante, il manque encore une série satisfaisante de cette nature hors de la famille de Florence et d'Oxford. À Cambridge, un autre contrôle n'atteint pas non plus le minimum en lecture stricte. Aucun examen du manuscrit de Yale dans ce round. Aucune conclusion nouvelle sur l'existence d'un index dans ce livre ou sur le sens de ses signes.

## Un contre-exemple que chacun peut vérifier

Dans la [table du Wellcome MS.7022](https://iiif.wellcomecollection.org/image/b19552920_MS_7022_0015.JP2/full/1600,/0/default.jpg), les chapitres 154, 155, 156 et 157 portent tous le renvoi 58. Leurs quatre titres commencent bien sur [la même face](https://iiif.wellcomecollection.org/image/b19552920_MS_7022_0094.JP2/full/1220,/0/default.jpg). Si on attribue aux quatre lignes les chapitres 155, 156, 157 et 154, **les quatre identifications sont fausses et la page reste bonne**.

Nous avons effectué cet échange circulaire après les mesures, sur toutes les faces ayant plusieurs débuts identifiés dans l'échantillon. Treize faces en ont deux, dix en ont trois, trois en ont quatre. Sur les douze faces restantes, une seule entrée est rattachée. Une ligne sans destinataire certain demeure inconnue. Chacune des 68 identités échangeables est fausse. Les 61 paires d'entrées partageant une face restent pourtant toutes exactes et le score principal ne varie pas.

C'est une démonstration de la limite du critère. La construction utilise les pages connues. Elle ne mesure aucune capacité de reconnaissance visuelle. Voir [les 81 lignes](identity.csv), [le calcul](identity.py) et [le résultat](identity.json). Pour une future comparaison d'images, il faut compter séparément les bonnes pages et les bonnes notices parmi plusieurs candidates sur une même page.

## Ce que l'essai demandait aux marques

La question venait de Valery35 et de la [comparaison entre Florence et Oxford](https://github.com/alxbouchard/voynich-research/issues/77#issuecomment-8131742770). Le mot « adresse » désigne ici le champ de renvoi repéré dans un livre lisible. On cache au calcul les noms, les numéros d'articles et les destinations. Deux marques identiques annoncent un même lieu de départ. Deux marques différentes annoncent un changement. Le calcul ne sait même pas si une valeur est plus grande que l'autre. Les titres et identifiants sont utilisés séparément pour vérifier les destinations.

**Une page avec un seul début de notice ne donne jamais deux points.** On garde les deux limites dans les données. Les changements de page consécutifs forment une seule épreuve et doivent tous être justes. Même traitement pour chaque suite sans changement. Le score est la moyenne des taux de réussite de ces deux catégories. Un article peut se prolonger sur trois pages, seul son titre crée un départ. Une cible inconnue coupe la suite. Quand la cible est connue, l'abstention ne rapporte rien.

Exemple réel dans [la table vétérinaire](https://iiif.wellcomecollection.org/image/b19552920_MS_7022_0017.JP2/full/1600,/0/default.jpg). Les chapitres 194, 195, 196 et 197 commencent sur quatre faces successives. Le renvoi de 196 est surchargé. Une lecture incertaine empêche deux comparaisons, ce qui fait perdre **un seul groupe** de trois changements. L'erreur reste visible dans les deux intervalles de [T043 et T044](predictions.csv).

## Trois essais sur des feuillets réservés

| Manuscrit | Lignes | Cibles connues | Renvois simples | Groupes sans changement | Groupes avec changement | Score | Meilleur témoin d'ordre |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Wellcome 7022](https://wellcomecollection.org/works/r7g8c74v) · soins aux chevaux | 81 | 80 | 80 | 26/26 | 25/26 | **98,08 %** | 50,00 % |
| [Wellcome 213](https://wellcomecollection.org/works/agyjn2sf) · recettes de Mrs Corlyon | 91 | 91 | 85 | 27/32 | 25/32 | **81,25 %** | 50,00 % |
| [Wellcome 1825](https://wellcomecollection.org/works/yqvrpnep) · cuisine | 73 | 72 | 73 | 25/25 | 26/26 | **100 %** | 56,77 % |

Le meilleur témoin est le plus élevé entre une répartition régulière qui connaît le nombre de faces occupées et un changement à chaque ligne. Les trois scores dépassent les 80 % demandés, avec au moins 15 points d'avance. Pour 213, **un seul groupe réussi de moins** aurait ramené le score de 52/64 à 51/64, soit 79,69 %. La différence de verdict aurait tenu à un cas. La valeur observée reste informative et fragile.

Sur toutes les paires, y compris éloignées, combien de regroupements proposés sont justes et combien de regroupements réels retrouve-t-on ?

| Série | Précision | Rappel | Coupures trouvées | Inventées / manquées | Abstentions sur coupure / continuité |
|---|---:|---:|---:|---:|---:|
| 7022 | 61/61 | 61/61 | 34/36 | 0 / 0 | 2 / 0 |
| 213 | 49/50 | 49/55 | 39/47 | 1 / 1 | 7 / 4 |
| 1825 | 33/33 | 33/33 | 43/43 | 0 / 0 | 0 / 0 |
| 7022, seule colonne des chapitres | indéfinie | **0/61** | 36/36 | 42 / 0 | 0 / 0 |

La colonne des numéros de chapitre du même livre change à chaque ligne. Elle trouve toutes les coupures en en inventant 42. Elle échoue au test, à 50 %. Les valeurs, les deux témoins d'ordre, les décalages et les mélanges sont dans [results.json](results.json). Aucun décalage non nul n'égale le résultat de l'adresse dans les trois recueils, respectivement 0/37, 0/51 et 0/44. Aucun des 9 999 mélanges par livre n'y parvient non plus. La proportion corrigée de 1/10 000 décrit ces mélanges précis. Elle ne donne pas la probabilité qu'un ouvrage inconnu comporte un index.

## Un herbier français, un renvoi qui remonte neuf feuillets

Dans le [Livre des simples médecines, Wellcome MS.626](https://wellcomecollection.org/works/s3rkhn4x), la [table P](https://iiif.wellcomecollection.org/image/b32892366_0386.JP2/full/2500,/0/default.jpg) donne 204, **195**, 204 verso. L'article sur le [persil commence bien au 195 recto](https://iiif.wellcomecollection.org/image/b32892366_0393.JP2/full/1340,/0/default.jpg). Corriger la série pour la rendre croissante aurait effacé un bon renvoi. Cet exemple donne plus de prise sur la fonction de la marque qu'une simple répétition.

Sur 40 lignes, la règle numérique stricte n'a que **23 adresses explicites**. Elle manque le minimum prévu. Après lecture de la table, avant tout appariement, nous avons publié une [règle exploratoire pour les 16 reprises](SIMPLES-TABLE.md). En répétant le dernier renvoi selon cette règle, les 37 articles identifiés se trouvent sur **37 bons feuillets et 35 bonnes faces**. L'exclusion du rapprochement contextuel le plus fragile laisse 36/36 bons feuillets. Ce succès concerne une table distincte des illustrations. Deux dessins seulement franchissent une limite de feuillet avant leur texte, en dessous des six cas exigés. [Les quatre versions restent publiées](simples.json).

## Deux copies peuvent avoir la même coupure

À Florence et à Pavie, deux notices commencent au recto puis trois au verso pour les numéros 22 à 26. À Oxford, les cinq commencent sur une même face. Pour savoir si les adresses de Florence permettent de choisir entre Florence et Pavie, les endroits où les deux livres sont d'accord apprennent peu.

Sur les divergences touchant les exemples de préparation, **4 groupes sur 4** suivent Florence. Sur les passages de Pavie réservés, **3 sur 6** suivent Florence, un suit Pavie et deux restent sans réponse. Il fallait au moins 5 sur 6. La comparaison ne tranche pas. Aucun des trois livres ne constitue une confirmation indépendante de ses proches parents. [Détail des divergences](discordant.csv) · [Résultats](pavia.json)

Après ces essais, de nouvelles lectures des mêmes photographies à Oxford rapprochent les renvois des planches 89 et 95. Deux des neuf faces portent aussi des renvois multiples. [Contre-lecture et proposition à Valery](OXFORD.md). Aucune de ces observations ne modifie les scores.

## Pour reprendre le travail

- [Dossier des manuscrits](DOCUMENTS.md) avec les essais insuffisants, les photos et les désaccords.
- [Reproduction hors ligne](REPRODUCTION.md) en une commande, avec les relevés, les contrôles et les limites de l'aveugle.
- [Protocole](PROTOCOLE.md), [sélection de Wellcome](SERIES.md), [décisions de lecture](LECTURES.md), [contraste de Pavie](PAVIE-AVANT.md) et [complément français](SIMPLES-AVANT.md).

La prochaine donnée qui changerait la décision serait un herbier d'une autre tradition qui porte, sur les dessins, des adresses vers des articles séparés dont les débuts et l'identité se vérifient sans l'adresse. Il faudrait aussi résoudre le contrôle strict manqué. Modifier le seuil sur les livres déjà lus ne fournit ni l'un ni l'autre.
