# Étude 131 · Retrouver une répétition sans connaître l’alphabet

**Un programme qui ne reçoit que la photographie a trouvé des répétitions de groupes entiers sur 24 des 179 vues d’épreuve.** Une règle qui compare seulement largeur, hauteur et aire encrée en retrouve sur trois. La comparaison de forme apporte donc une information réelle. Le programme propose aussi une paire sur chacune des 20 pages témoins où il n’existe aucun doublon. Il ne sait pas dire tout seul quand il peut se fier à une ressemblance.

## Ce que l’on peut voir

![Troisième ligne de f38v, avec deux occurrences à gauche de la tige et une à droite. Beinecke Library, Yale University, MS 408.](https://collections.library.yale.edu/iiif/2/1006149/804,2396,1700,146/full/0/default.jpg)

Sur la [photographie entière de f38v](https://collections.library.yale.edu/iiif/2/1006149/full/860,/0/default.jpg), l’algorithme initial place aux premiers rangs une paire et un trio de formes. Les trois rectangles du trio tombent aux positions 3, 6 et 8 de la ligne 3 dans les éditions IT et ZL. Elles donnent toutes deux la transcription suivante, la barre marquant le passage de la tige.

```text
qokeey keor daiin okey keey daiin | dair daiin s
```

La forme `daiin` appartient à l’alphabet de transcription EVA. Le programme ne reçoit ni ce nom, ni les positions, ni le nombre de signes. Il travaille sur des écarts entre traits et la forme d’ensemble. **Cette page est un exemple choisi.** Une personne qui nous suivait a signalé les répétitions. Le coordinateur connaissait les lectures. Le contexte IA chargé de construire le détecteur recevait seulement le JPEG, sans affichage de la page ni transcription. Aucune des deux faces du feuillet 38 ne compte dans les 179.

La [ligne 6 autour de la tige](https://collections.library.yale.edu/iiif/2/1006149/827,2363,1670,535/full/0/default.jpg) donne notamment `daiin daiiin | dain dain`. Les petits traits se ressemblent sans être identiques. Quand on étend la paire initiale à des lignes voisines, trois des quatre ajouts ont la même transcription. L’autre est `dain`, position 8 de la ligne 6, affectée à la ligne visuelle 5. On ne peut donc pas annoncer une alternance régulière. [Nick Pelling](https://ciphermysteries.com/2023/05/29/thoughts-on-daiin-daiin) avait déjà illustré la série près de la tige et [J. K. Petersen](https://voynichportal.com/2019/04/19/maximizing-the-minims/) avait examiné les retours au-dessus des traits. Notre contribution est de mesurer le transfert du repérage sans alphabet, pas de découvrir ces dessins.

## L’épreuve sur 179 autres vues

Les photographies viennent du MS 408 à Yale. Sur les 204 vues du registre, 192 étaient disponibles avec la bonne empreinte. Nous avons retiré 11 vues larges et les deux faces du feuillet pilote. Les pages ont servi à d’autres recherches. Seul ce transfert du programme est nouveau. [Inventaire avec scans](inventory.csv) · [Protocole](PROTOCOLE.md) · [Paires enregistrées avant lecture des réponses](https://github.com/alxbouchard/voynich-research/blob/94a3400/research/2026-12-15-encre-seule/resultats/predictions.jsonl)

La version de transfert peut proposer au plus une paire sur une même ligne. Pour la vérifier, chaque rectangle doit recouvrir suffisamment une boîte du registre Allen. Les deux rangs doivent être distincts et les deux mots strictement identiques en prose P0 dans IT, ZL et le registre, avec au moins trois caractères. Le registre reprend ZL et ses emplacements sont souvent automatiques. Il ne s’agit pas de trois lectures indépendantes.

| Première proposition sur chaque vue | Vues |
|---|---:|
| Deux groupes identiques confirmés | 24 |
| Deux groupes confirmés différents | 37 |
| Forme trop courte, désaccord ou incertitude de lecture | 22 |
| Emplacements non distincts ou lignes différentes | 2 |
| Au moins un rectangle sans rattachement suffisant | 94 |
| **Total** | **179** |

Une paire satisfaisant tous les critères existe quelque part dans la référence sur 129 vues. Les 24 réussites portent sur 17 graphies, dont sept cas de `daiin`. Sur 21 des 24 vues, les éditions ont aussi le même nombre de champs sur la ligne. Le gain de 21 vues sur la règle de dimensions passe les seuils annoncés. En échangeant les scores par feuillet physique, la proportion de configurations au moins aussi favorables est 0,00000954. Par bifeuillet attribué elle vaut 0,0000172. Ces comparaisons évaluent deux méthodes précises, sous hypothèse de symétrie. Elles ne mesurent pas la proportion des mots que l’on saurait lire.

| Essai | Où vérifier sur l’image | Verdict des transcriptions |
|---|---|---|
| [f14r.13](https://collections.library.yale.edu/iiif/2/1006100/792,2773,482,195/full/0/default.jpg) | 3e et 4e groupes | `kchy`, `kchy` |
| [f107v.13](https://collections.library.yale.edu/iiif/2/1006263/1450,817,892,170/full/0/default.jpg) | 6e et 9e | `qokaiin`, `qokaiin` |
| [f9v.1](https://collections.library.yale.edu/iiif/2/1006093/1121,469,1380,177/full/0/default.jpg) | 5e et 10e | `daiin`, `daiin` |
| [f28r.2](https://collections.library.yale.edu/iiif/2/1006128/350,516,550,152/full/0/default.jpg) | 1er et 2e | `otchor`, `otchor`, repérés aussi par les dimensions |
| [f3r.15](https://collections.library.yale.edu/iiif/2/1006080/697,1959,545,117/full/0/default.jpg) | 2e et 4e | `shor` et `chor`, une erreur malgré la ressemblance |

## La limite du découpage

Sur [f47v.12](https://collections.library.yale.edu/iiif/2/1006167/1849,2753,418,187/full/0/default.jpg), les deux rectangles de droite peuvent correspondre à deux parties d’un seul `chochy` après la tige. Le registre ne donne pas de boîte permettant de l’attester à cet endroit. Nous avons donc conservé l’échec. Dans un [contrôle ajouté après observation](resultats/unmapped.csv), aucun des 94 cas non rattachés ne réunit les deux centres dans une même boîte avec un recouvrement suffisant de leur enveloppe. Sur les 145 rectangles sans équivalent suffisant, 89 ont néanmoins leur centre dans une boîte. Cette mesure aide à localiser la difficulté, sans rétablir les lectures manquantes.

## Contrôle avec des répétitions connues

Les vingt alphabets d’évaluation d’Omniglot fournissent des tracés manuscrits distincts d’une même forme. Nous en avons fait des pages synthétiques à intervalles réguliers avec dix lignes et huit groupes par ligne. Pour les répétitions réécrites, 19 premières propositions sur 20 sont justes, contre 2 avec les dimensions. Quand le même tracé est réutilisé, les scores passent à 20 et 18. Quand chacun des groupes est unique, **les deux règles proposent une paire sur les 20 pages**. Une vérification externe reste indispensable.

**Ce que l’essai change.** La récurrence de certaines formes peut se retrouver en partant de l’encre. Elle ne dépend donc pas entièrement des choix d’EVA. Nous ne disposons toujours ni d’un alphabet obtenu indépendamment des éditions, ni d’un système de lecture, ni d’une traduction. L’expérience ne distingue pas un mot, un nombre, une formule écrite par imitation ou un groupe chiffré.

[Résultats par page](resultats/cases.csv) · [Rectangles et lectures](resultats/alignment.csv) · [Contrôles](resultats/calibration.csv) · [Synthèse](resultats/transfer.json) · [Méthode et reproduction](METHODS.md) · [Empreintes](RESULTATS.csv)
