# Protocole — les signes interchangeables cachent-ils une structure de langue ?

2 janvier 2027. Rédigé et commité avant le calcul.

## Ce qui est vérifié

Le dépôt `Tessio22/voynich-statistical-tests` (novembre 2026) rapporte qu'en fusionnant des signes qui s'échangent dans les mêmes contextes, la dépendance entre un mot et le suivant double (0,039 à 0,083) et atteint le niveau du latin en prose, alors que leur générateur ne montre pas cette hausse. Si c'est vrai, c'est une structure de type « langue » que les textes fabriqués n'ont pas.

Seule leur page d'accueil a été lue. La liste des fusions est reprise telle quelle ; leur code n'a pas été consulté, et la mesure est refaite ici à notre façon. C'est donc une vérification indépendante de l'idée, pas une reproduction de leurs chiffres.

## Fusions testées

- fins de mot `iin`, `in`, `ir`, `r`, `l` : une seule fin ;
- `ch`, `sh`, `cth`, `ckh` : un seul signe ;
- `k`, `t` : un seul signe ;
- `d`, `s` : un seul signe.

## Mesure

**Dépendance entre mots voisins** : information mutuelle entre un mot et le suivant dans la même ligne, moins la moyenne de la même mesure sur 20 mélanges des mots dans chaque page. En bits.

## Textes

Voynich A et B, transcription ZL puis IT. Deux textes fabriqués sans message : le texte publié de Timm et Schinner, et la version 6 du procédé de ce dépôt (mises en page A et B). Le latin de Pline, non fusionné, sert de niveau de référence.

## Contrôle indispensable : des fusions au hasard

Fusionner des signes réduit le nombre de formes, ce qui peut suffire à changer la mesure. Pour chaque texte du Voynich, 200 fusions au hasard de même forme sont appliquées : un groupe de quatre signes, deux groupes de deux signes, pris parmi les signes qui font au moins 1 % des occurrences, et cinq fins de mot prises parmi les douze plus fréquentes. On regarde où tombe la fusion testée parmi ces 200.

## Règle

L'observation est **confirmée** si, pour A et B dans les deux transcriptions :

1. la dépendance après fusion vaut au moins 1,5 fois la dépendance avant ;
2. elle dépasse celle de 95 % des fusions au hasard ;
3. aucun des deux textes fabriqués ne montre une hausse d'au moins 1,5 fois.

Si la condition 2 manque, la hausse tient à la simple réduction du vocabulaire. Si la condition 3 manque, elle ne distingue pas le Voynich d'un texte sans message.

## Limites connues avant calcul

- La mesure n'est pas forcément la leur.
- La version 6 du procédé de ce dépôt n'est pas leur générateur.
- Une hausse confirmée montrerait une régularité de plus, pas un sens.

## Addendum : la mesure fixée était défectueuse

Écrit après le premier calcul et avant le second.

**Constat.** La mesure fixée donne une dépendance négative pour tous les textes, y compris le latin de Pline (−0,10). Un texte latin où le mot précédent n'aiderait en rien à prévoir le suivant n'existe pas : c'est la mesure qui est fausse. Elle compte les couples de mots observés ; or dans un texte court, presque tous les couples sont uniques, et le mélange en produit encore plus, ce qui gonfle la valeur de référence. Ces résultats sont conservés dans `RESULTATS_mesure_defectueuse.json` et ne sont pas interprétés.

**Mesure de remplacement.** Les pages sont séparées en deux moitiés. Sur l'une, on apprend à prédire un mot à partir du précédent (fréquences des couples, complétées par la fréquence simple des mots selon la règle de Witten et Bell). Sur l'autre, on mesure le **gain** : combien de bits par mot on économise par rapport à une prédiction qui ignore le mot précédent. Les deux sens sont moyennés. On retranche le même gain calculé sur des mots mélangés dans chaque page (5 mélanges). Un gain nul veut dire que le mot précédent n'apprend rien.

**Règle.** Inchangée, appliquée à cette mesure : hausse d'au moins 1,5 fois, au-dessus de 95 % des 200 fusions au hasard, et pas de hausse équivalente dans les textes fabriqués.

Ce changement est fait après avoir vu un résultat. Il porte sur un défaut visible sur le texte latin de contrôle, pas sur le résultat du Voynich.
