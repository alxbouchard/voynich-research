# Comment sont faits les mots de début de ligne ?

26 décembre 2026. **Aucun mot traduit.** Les formes citées désignent des suites de signes.

**Résultat.** Les deux explications sont vraies à la fois, mais pas pour les mêmes mots. En début de **paragraphe**, le scribe met un signe orné (`p` ou `t`) devant un mot ordinaire : c'est net. En début de **ligne** ordinaire, il fait les deux : tantôt il ajoute un signe (`d`, `y`, `s`), tantôt il choisit un mot qui commence déjà ainsi. Aucune des deux règles seule ne prédit bien ces mots ; leur mélange gagne environ un bit par mot.

Le [protocole](PROTOCOLE.md) a été commité avant le calcul (commit `843d9ec`).

## Quels signes ouvrent les lignes ?

Pages B, transcription ZL. Part des mots commençant par chaque signe.

| Signe | Début de ligne | Début de paragraphe | Mot ordinaire |
|---|---:|---:|---:|
| `d` | 18,7 % | 1,7 % | 5,0 % |
| `y` | 17,5 % | — | 3,0 % |
| `s` | 15,4 % | 1,7 % | 1,5 % |
| `t` | 7,1 % | 22,9 % | 1,8 % |
| `p` | — | 54,7 % | 0,6 % |
| `o` | 12,6 % | 3,6 % | 23,4 % |
| `q` | 15,0 % | 3,6 % | 19,7 % |

Trois signes, `d`, `y` et `s`, ouvrent la moitié des lignes des pages B alors qu'ils ouvrent moins d'un mot ordinaire sur dix. Les paragraphes commencent par `p` ou `t` trois fois sur quatre. Dans les pages A, les mêmes signes dominent, avec `k` en plus pour les paragraphes (21 %).

## Le mot existe-t-il sans son premier signe ?

Part des mots dont la forme existe parmi les mots ordinaires de l'autre moitié des pages.

| Mot | Forme entière | Forme sans son premier signe |
|---|---:|---:|
| **Pages B** | | |
| Début de ligne (1 966 mots) | 69 % | **80 %** |
| Début de paragraphe (468 mots) | 25 % | **62 %** |
| Mot ordinaire, repère (18 159 mots) | 84 % | 68 % |
| **Pages A** | | |
| Début de ligne (1 298 mots) | 59 % | **78 %** |
| Début de paragraphe (217 mots) | 24 % | **54 %** |
| Mot ordinaire, repère (8 140 mots) | 76 % | 67 % |

Un mot ordinaire existe plus souvent entier que privé de son premier signe. Pour les débuts de ligne, c'est l'inverse : le mot est plus souvent connu **une fois son premier signe retiré**. Pour les débuts de paragraphe, l'écart est massif : un quart seulement existe tel quel, plus de la moitié sans le premier signe.

## Quelle règle prédit le mieux ces mots ?

Bits par mot, appris sur une moitié des pages et mesuré sur l'autre. Plus bas, mieux c'est.

| Règle | Début de ligne, B | Début de ligne, A | Début de paragraphe, B | Début de paragraphe, A |
|---|---:|---:|---:|---:|
| Comme un mot ordinaire | 13,7 | 14,7 | 21,7 | 22,9 |
| Mot choisi | 13,1 | 14,5 | 21,0 | 22,3 |
| Signe ajouté | 14,8 | 14,9 | **18,2** | **20,0** |
| Mélange à parts égales | **12,2** | **13,1** | 17,9 | 19,8 |

- **Débuts de paragraphe :** « signe ajouté » gagne de 2,3 à 2,7 bits sur « mot choisi ». La règle fixée d'avance est remplie pour A et B.
- **Débuts de ligne :** « mot choisi » prédit un peu mieux que « signe ajouté », alors que la mesure d'existence penche pour le signe ajouté. La règle fixée ne tranche donc pas, et le mélange des deux bat chacune d'environ un bit pour B et 1,4 bit pour A.

La transcription IT donne les mêmes résultats à quelques dixièmes près. [Détail](RESULTATS.json)

## Ce que cela dit du procédé de fabrication

Dans l'[étude du 19 décembre](../2026-12-19-fabrication/RAPPORT.md), la marque de début de ligne ajoutait un signe ou remplaçait le premier, sans distinguer les paragraphes. Trois corrections en découlent :

1. en début de paragraphe, mettre `p` ou `t` devant un mot ordinaire ;
2. en début de ligne, une fois sur deux choisir un mot qui commence par `d`, `y` ou `s`, une fois sur deux mettre l'un de ces signes devant un mot ordinaire ;
3. ne jamais remplacer le premier signe.

Le manuscrit lui-même a des débuts de ligne moins « connus » que ses autres mots (69 % contre 84 % pour B). Le procédé n'a donc pas à produire des débuts de ligne aussi réguliers que le reste.

## Limites

- Le mélange est fixé à parts égales ; la vraie proportion n'a pas été estimée.
- Retirer le premier signe d'un mot donne souvent un autre mot par simple hasard ; le repère des mots ordinaires (68 %) en tient compte, mais grossièrement.
- Les lignes et les marques de paragraphe sont celles du transcripteur.
- Ces régularités étaient connues dans leurs grandes lignes (les signes ornés en tête de paragraphe notamment). L'apport ici est la comparaison chiffrée des deux explications.

## Reproduction

```sh
python3 debuts.py RESULTATS.json
```

Quelques secondes.
