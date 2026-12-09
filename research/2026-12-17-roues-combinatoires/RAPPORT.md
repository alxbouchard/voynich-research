# Le texte a-t-il été produit en tournant des roues ?

17 décembre 2026. **Aucun déchiffrement. Aucune traduction.**

**Résultat.** Non, pas sous la forme simple testée. Si l'auteur avait tourné une roue de fins de mots cran par cran, les mêmes passages d'une fin à la suivante reviendraient souvent et toujours dans le même sens. Sur 9 500 à 20 500 paires de mots voisins, on n'en trouve que 10 à 33 qui reviennent au moins cinq fois, sans sens privilégié. Le seul sens privilégié que l'on mesure concerne l'ordre des mots entiers, et le générateur sans message en montre presque autant.

Le [protocole](PROTOCOLE.md) a été commité avant le calcul (commit `e3d0fcc`).

## L'idée, vue depuis l'époque

Vers 1400–1440, les moyens de rendre un livre illisible sont peu nombreux : changer les lettres en signes, ajouter des signes nuls, abréger, écrire à l'envers, tenir un répertoire. Tous ont été testés et écartés du 8 au 16 décembre. Restent les roues combinatoires de Raymond Lulle et les volvelles, disques concentriques que l'on tourne pour former des combinaisons. Le manuscrit est plein de diagrammes circulaires. Une roue de débuts et une roue de fins donneraient des mots à la structure rigide et des voisins qui se ressemblent.

## Mesures

Chaque mot est coupé en début et fin par le découpage automatique du 8 décembre. Pour deux mots voisins sur une ligne :

| Texte | Un seul morceau change : rapport au hasard | Passages de fins répétés (même début) | Indice de sens des fins, écart au hasard | Probabilité |
|---|---:|---:|---:|---:|
| Voynich A, ZL | 1,20 | 32 | +0,16 | 0,13 |
| Voynich B, ZL | 1,11 | 10 | −0,17 | 1,00 |
| Voynich A, IT | 1,17 | 33 | −0,04 | 0,75 |
| Voynich B, IT | 1,13 | 12 | +0,02 | 0,61 |
| Générateur de Timm et Schinner | 1,05 | 49 | −0,15 | 0,99 |
| Latin, Pline 16 | 1,05 | 0 | — | — |

- **Un seul morceau change** un peu plus souvent que par hasard (11 à 20 %), davantage que dans le générateur ou le latin (5 %). C'est la ressemblance entre voisins, déjà connue.
- **Le sens de rotation** n'apparaît pas : les passages répétés sont rarissimes et ne vont pas dans un sens privilégié. La règle exigeait un écart d'au moins 0,10 avec une probabilité inférieure à 0,01, pour A et B dans les deux transcriptions. Elle n'est remplie nulle part.

## Un défaut de la mesure, corrigé après coup

La mesure « débuts » prévue au protocole donnait un écart de 0,18 à 0,25 avec une probabilité de 0,0005. En regardant les passages, presque tous concernaient des mots non coupés : c'était l'ordre des mots entiers, pas la rotation d'une roue. J'ai séparé les deux cas après avoir vu ce résultat.

| Texte | Ordre des mots entiers : passages | Écart au hasard | Débuts seuls (même fin) : passages |
|---|---:|---:|---:|
| Voynich A, ZL | 484 | +0,20 | 10 |
| Voynich B, ZL | 2 378 | +0,20 | 0 |
| Voynich A, IT | 320 | +0,24 | 23 |
| Voynich B, IT | 2 227 | +0,18 | 0 |
| Générateur de Timm et Schinner | 821 | +0,15 | 0 |
| Latin, Pline 16 | 109 | +0,67 | 0 |

Certains mots du Voynich se suivent plutôt dans un sens que dans l'autre : `aiin` vient après `or`, `s` ou `ar` bien plus souvent qu'avant (44 fois contre 2 pour `or` dans les pages B). C'est un fait d'ordre des mots. Il est trois fois plus faible qu'en latin et à peine plus fort que dans le générateur sans message. Il ne soutient pas l'idée des roues. [Détail](RESULTATS.json)

## Ce que cela dit, et ne dit pas

- Une fabrication par rotation régulière de deux roues, début et fin, est écartée.
- Un auteur qui tournerait ses roues au hasard, ou qui piocherait dans des tables sans ordre, ne laisserait pas cette trace : cette variante reste possible et ne se distingue pas d'un texte sans message.
- Le découpage en deux morceaux est automatique ; un autre découpage pourrait donner autre chose.

## Reproduction

```sh
python3 roues.py RESULTATS.json
```

Environ deux minutes.
