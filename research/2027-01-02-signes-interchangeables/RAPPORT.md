# Les signes interchangeables cachent-ils une structure de langue ?

2 janvier 2027. **Aucun déchiffrement. Aucune traduction.**

**Résultat.** Non confirmé. Fusionner les signes interchangeables augmente bien la dépendance entre mots voisins du Voynich, et nettement plus que des fusions prises au hasard. Mais la hausse est de 1,2 à 1,4 fois, sous le seuil de 1,5 fixé d'avance, et le texte fabriqué sans message de ce dépôt montre une hausse égale ou supérieure. Cette régularité ne distingue donc pas le Voynich d'un texte sans message.

Le [protocole](PROTOCOLE.md) a été commité avant le calcul (commit `89c7b25`). La première mesure s'est révélée défectueuse et a été remplacée avant le second calcul (commit `bc16159`) ; voir plus bas.

## Ce qui était vérifié

Le dépôt [Tessio22/voynich-statistical-tests](https://github.com/Tessio22/voynich-statistical-tests) rapporte qu'en fusionnant des signes qui s'échangent dans les mêmes contextes, la dépendance entre un mot et le suivant double et atteint le niveau du latin, alors que leur générateur ne montre pas cette hausse. Seule leur page d'accueil a été lue. Les fusions sont les leurs : fins de mot `iin`/`in`/`ir`/`r`/`l` ; `ch`/`sh`/`cth`/`ckh` ; `k`/`t` ; `d`/`s`. La mesure est refaite ici à notre façon.

## Mesure

Ce qu'on gagne, en bits par mot, à prédire un mot en connaissant le précédent, sur des pages qui n'ont pas servi à apprendre, une fois retranché le même gain sur des mots mélangés dans chaque page.

## Résultats

| Texte | Formes avant → après | Dépendance avant | Dépendance après | Hausse | Rang parmi 200 fusions au hasard |
|---|---:|---:|---:|---:|---:|
| Voynich A, ZL | 3 198 → 2 163 | 0,128 | 0,169 | 1,32 | 100 % |
| Voynich B, ZL | 4 762 → 3 188 | 0,216 | 0,252 | 1,16 | 98,5 % |
| Voynich A, IT | 3 243 → 2 192 | 0,100 | 0,143 | 1,43 | 100 % |
| Voynich B, IT | 4 813 → 3 222 | 0,186 | 0,256 | 1,38 | 100 % |
| Texte fabriqué, version 6, mise en page A | 3 234 → 2 119 | 0,108 | 0,154 | 1,44 | — |
| Texte fabriqué, version 6, mise en page B | 5 165 → 3 445 | 0,106 | 0,174 | 1,64 | — |
| Texte de Timm et Schinner | 2 278 → 1 484 | 0,143 | 0,107 | 0,75 | — |
| Latin de Pline, sans fusion | — | 0,163 | — | — | — |

Les trois conditions fixées d'avance :

1. **Hausse d'au moins 1,5 fois : non.** Elle va de 1,16 à 1,43.
2. **Au-dessus de 95 % des fusions au hasard : oui**, dans les quatre cas. Les fusions au hasard ne changent presque rien (médiane égale à la valeur d'avant). Les signes désignés par Tessio22 ne sont donc pas quelconques : les fusionner révèle réellement plus de régularité qu'une fusion arbitraire.
3. **Pas de hausse équivalente dans les textes fabriqués : non.** Le texte de Timm et Schinner baisse, ce qui rejoint ce que Tessio22 dit de son générateur. Mais le procédé de ce dépôt monte autant ou plus que le Voynich.

[Détail](RESULTATS.json)

**Erratum du 22 décembre 2026** (date réelle, contrairement à [celles de cette étude](../../docs/JOURNAL.md#correction-sur-les-dates-des-études-de-décembre)). La conclusion ne change pas. Le fichier du texte de Timm et Schinner commence par 35 lignes de commentaires et annonce des pages de 29 lignes. Cette étude lisait ces commentaires comme du texte et comptait 30 lignes par page. Or ce texte recopie ses mots à l'intérieur d'une page, et la mesure apprend sur une page sur deux pour prédire les autres. Deux morceaux d'une même page pouvaient donc servir l'un à apprendre, l'autre à tester, ce qui contribuait à gonfler la dépendance. Avec les vraies pages et le même tirage au hasard, la ligne de ce texte dans le tableau devient : 2 228 → 1 448 formes, dépendance 0,079 avant et 0,059 après, rapport 0,74. En moyenne sur vingt tirages, la dépendance passe de 0,134 à 0,083 avant la fusion et de 0,115 à 0,059 après, et le rapport de 0,86 à 0,72. La dépendance de ce texte baisse encore après la fusion, donc la troisième condition donne le même résultat. [Explication](../2026-12-21-espaces-douteux/RAPPORT.md#autres-etudes) · [Valeurs avant et après correction](../2026-12-21-espaces-douteux/TIMM.json)

## Lecture

- **Les signes interchangeables existent bien.** Les traiter comme un seul signe rend le mot suivant plus prévisible, ce que ne fait pas une fusion au hasard.
- **Cela ne prouve pas une langue.** Un procédé de copie sans message, où un mot est souvent une variante du voisin et où le début d'un mot s'accorde avec la fin du précédent, donne la même hausse. Si deux mots voisins sont des variantes l'un de l'autre, effacer ce qui les distingue les rend identiques, donc prévisibles.
- **Le niveau du latin n'est pas un repère sûr.** Avant toute fusion, les pages B du Voynich ont déjà une dépendance supérieure à celle du latin de Pline (0,19 à 0,22 contre 0,16). Atteindre « le niveau du latin » ne distingue donc rien avec cette mesure.
- **Leur chiffre n'est pas reproduit, et ce n'est pas une contradiction.** Ils annoncent un doublement avec une mesure que je n'ai pas vue. Avec la mienne, la hausse est plus faible. Leur observation sur leur propre générateur est cohérente avec celle faite ici sur le texte de Timm et Schinner.

## Une mesure défectueuse, remplacée en cours d'étude

La mesure fixée au départ comptait les couples de mots observés et retranchait la même quantité sur un texte mélangé. Elle a donné une dépendance négative pour tous les textes, y compris le latin (−0,10), ce qui est absurde. Dans un texte court, presque tous les couples de mots sont uniques, et le mélange en crée encore plus, ce qui gonfle la référence. Ces chiffres sont gardés dans [RESULTATS_mesure_defectueuse.json](RESULTATS_mesure_defectueuse.json) et ne sont pas interprétés.

Ce défaut concerne aussi la mesure « information d'ordre » de l'[étude du 8 décembre](../2026-12-08-message-ou-generateur/RAPPORT.md), construite de la même façon. Ses valeurs étaient positives mais sont à prendre avec réserve.

## Limites

- La mesure n'est pas celle de Tessio22 ; leur code n'a pas été consulté.
- Le remplacement de la mesure a été décidé après un premier résultat, sur la foi du contrôle latin.
- Un seul tirage du texte fabriqué par mise en page.
- Le seuil de 1,5 était arbitraire.

## Reproduction

```sh
python3 fusion.py RESULTATS.json
```

Environ dix minutes.
