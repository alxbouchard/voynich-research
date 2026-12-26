# Listes et nombres

18 décembre 2026. **Aucun déchiffrement. Aucune traduction.**

**Résultat.** Le Voynich ne se comporte ni comme une table en colonnes, ni comme une énumération, ni comme une liste à formules. Sur les trois mesures, il reste près du générateur sans message et loin des repères. La seule variante qui subsiste, des quantités écrites sans aucun ordre, ne peut pas être distinguée d'un texte sans message.

Le [protocole](PROTOCOLE.md) a été commité avant le calcul (commit `b862378`). Aucune mesure ne suppose une valeur pour un signe : toutes ne regardent que l'identité des mots et leur place.

## Table en colonnes : écartée

Dans une table, un mot ressemble à celui qui est juste au-dessus. La mesure compte les mots identiques à celui de même rang dans la ligne suivante, pour les cinq premières places, par rapport au hasard dans la page.

| Texte | Rapport au hasard | Probabilité |
|---|---:|---:|
| **Table fabriquée** (calendrier en chiffres romains) | **4,51** | 0,002 |
| Liste réelle, Caton | 1,60 | 0,004 |
| Prose, Pline 16 | 1,41 | 0,052 |
| Générateur sans message | 1,61 | 0,002 |
| Voynich A, ZL / IT | 1,00 / 1,34 | 0,54 / 0,014 |
| Voynich B, ZL / IT | 1,68 / 1,70 | 0,002 / 0,002 |

La règle demandait un rapport d'au moins 2 et d'au moins la moitié de celui de la table (2,25). Le Voynich n'y arrive dans aucun cas. Les pages B montrent un léger excès vertical, égal à celui du générateur.

**Erratum du 22 décembre 2026** (date réelle, contrairement à [celles de cette étude](../../docs/JOURNAL.md#correction-sur-les-dates-des-études-de-décembre)). La conclusion ne change pas. Le générateur sans message est ici le texte publié de Timm et Schinner. Son fichier commence par 35 lignes de commentaires et annonce des pages de 29 lignes. Cette étude lisait ces commentaires comme du texte et comptait 30 lignes par page. Avec les vraies pages, les lignes du générateur dans les trois tableaux de mesures deviennent :

| Générateur sans message | Publié | Vraies pages |
|---|---:|---:|
| **Table en colonnes** : rapport au hasard | 1,61 | 1,28 |
| Probabilité | 0,002 | 0,016 |
| **Liste à formules** : part des mots | 2,1 % | 1,9 % |
| Rapport au hasard | 1,7 | 1,4 |
| **Énumération** : paires vues au moins deux fois | 2,8 % | 2,7 % |
| Après mélange des lignes | 2,0 % | 2,2 % |
| Rapport | 1,37 | 1,19 |
| Probabilité | 0,086 | 0,23 |

L'excès vertical des pages B (1,68 et 1,70) n'est donc plus « égal à celui du générateur » (1,28) : il est plus grand. L'écart grandit aussi pour les suites de trois mots. Sur ces deux mesures, les pages B sont donc moins « près du générateur » que ne le dit le résumé. Elles en restent pourtant bien plus proches que de la table en colonnes (4,51) et des listes à formules (21 et 41). La règle compare le Voynich au hasard, à la table et aux listes, pas au générateur. [Explication](../2026-12-21-espaces-douteux/RAPPORT.md#autres-etudes) · [Valeurs avant et après correction](../2026-12-21-espaces-douteux/TIMM.json)

## Liste à formules : écartée

Dans des recettes ou des inventaires, les mêmes suites de trois mots reviennent. La mesure est la part des mots pris dans une suite de trois mots répétée, par rapport au même texte mélangé page par page.

| Texte | Part des mots dans une suite répétée | Rapport au hasard |
|---|---:|---:|
| **Liste réelle, Caton** | 8,6 % | **41** |
| Liste réelle, Columelle 12 | 5,3 % | 21 |
| Prose, Pline 16 | 1,3 % | 9,6 |
| Générateur sans message | 2,1 % | 1,7 |
| Voynich A, ZL / IT | 1,4 % / 1,1 % | 2,2 / 1,9 |
| Voynich B, ZL / IT | 3,0 % / 2,5 % | 3,9 / 3,4 |

Le Voynich répète deux à quatre fois plus de suites que le hasard. Une liste réelle en répète 20 à 40 fois plus, et même une prose ordinaire dix fois plus. Le Voynich est du côté du générateur.

## Énumération en tête de ligne : écartée en valeur absolue, mesure relative peu sensible

Si les lignes commençaient par 1, 2, 3…, le premier mot d'une ligne annoncerait celui de la suivante, et les mêmes couples reviendraient de page en page.

| Texte | Paires de débuts de ligne vues au moins deux fois | Après mélange des lignes | Rapport | Probabilité |
|---|---:|---:|---:|---:|
| **Table fabriquée** | **100 %** | 79,6 % | 1,26 | 0,002 |
| Générateur sans message | 2,8 % | 2,0 % | 1,37 | 0,086 |
| Voynich A, ZL / IT | 2,0 % / 1,9 % | 1,7 % / 1,5 % | 1,20 / 1,26 | 0,24 / 0,18 |
| Voynich B, ZL / IT | 5,2 % / 4,8 % | 4,5 % / 3,9 % | 1,15 / 1,22 | 0,09 / 0,05 |

Dans un calendrier, tous les couples de débuts de ligne se répètent. Dans le Voynich, 2 à 5 % seulement, à peine plus qu'après mélange des lignes et autant que dans le générateur. Il n'y a pas de numérotation en tête de ligne.

La règle fixée portait sur le rapport au hasard, et ce rapport est un mauvais outil ici : même la table n'atteint que 1,26, parce qu'un calendrier contient les mêmes nombres sur chaque page et que le mélange en conserve beaucoup. C'est la part observée, 100 % contre 2 à 5 %, qui tranche. L'étude [Chiffres marginaux et trente figures du zodiaque](../2026-11-18-nombres-et-reperes/RAPPORT.md) n'avait pas non plus trouvé de numérotation des trente figures.

## Ce qui reste

| Contenu supposé | Verdict |
|---|---|
| Table en colonnes | écartée |
| Liste à formules (recettes, inventaires, litanies) | écartée |
| Énumération en tête de ligne | écartée |
| Quantités ou mots tirés sans aucun ordre | indiscernable d'un texte sans message |

Un argument simple s'ajoute aux mesures : les pages du Voynich sont mises en page comme des paragraphes qui contournent les dessins, pas comme des tableaux. Un copiste du XVe siècle qui recopie des nombres les range en colonnes.

## Limites

- La table de référence est fabriquée ; une table médiévale réelle peut être moins régulière.
- Les listes de référence sont en latin et ne sont que deux.
- Les pages A de la transcription ZL ne montrent aucun excès vertical (1,00), celles de IT un excès faible (1,34) : l'écart entre transcriptions n'est pas expliqué.

## Reproduction

```sh
python3 listes.py "$T" RESULTATS.json
```

Environ trois minutes. `$T` contient les textes latins téléchargés comme dans les études précédentes.
