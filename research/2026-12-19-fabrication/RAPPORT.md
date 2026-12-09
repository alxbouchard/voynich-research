# Comment le texte a-t-il pu être fabriqué ?

19 décembre 2026. **Aucun déchiffrement. Aucune traduction.** Le texte fabriqué ici n'a aucun sens par construction.

**Résultat.** Un procédé de copiste en six gestes, sans aucun message, reproduit les onze propriétés mesurées des pages B : 32 valeurs sur 33 tombent dans l'intervalle fixé, sur trois textes fabriqués. Le critère strict, les trois textes à 11 sur 11, est manqué d'une valeur. Appliqué aux pages A sans rien retoucher, le même procédé n'en reproduit que 7 à 8 sur 11. Et il fabrique trop de formes de mots qui n'existent pas dans le manuscrit. Un tel procédé **suffit presque** à expliquer la structure du texte ; cela ne prouve pas que le manuscrit a été fait ainsi.

Le [protocole](PROTOCOLE.md), la batterie et les intervalles ont été commités avant la construction du procédé (commit `a2cd70f`), les réglages avant l'évaluation (commit `cef7114`).

## Le procédé

Le scribe part d'une réserve de 200 mots. Pour chaque mot à écrire :

1. **Recopier un mot déjà écrit sur la page**, ou à défaut un mot de la réserve. Près d'une fois sur deux tel quel, sinon avec une ou deux petites retouches (`e` devient `ee`, `ch` devient `sh`, `k` devient `t`, `ol` devient `or`…, 43 retouches en tout).
2. **Parfois écrire une variante du mot voisin** (4,5 % des mots) ou du mot du dessus (1 %).
3. **Parfois recopier deux ou trois mots d'affilée** (17 % de chances de continuer).
4. **Accorder le début du mot avec la fin du précédent** : après un mot en `y`, un `o` initial devient `qo` ; après `r`, `l`, `n`, `s`, il redevient `o`.
5. **Couper parfois un mot en deux** devant un groupe final (`aiin`, `ar`, `or`, `dy`…), 7,5 % des mots.
6. **Marquer le début de la ligne** par un signe ajouté (88 % des lignes) **et la fin** par une terminaison en `m` ou `g` (22 %).

Le texte fabriqué reprend la mise en page de la section : mêmes pages, mêmes lignes, même nombre de mots par ligne. Exemple de quatre lignes fabriquées :

```
sal checthy qos al otey chdy qor otey roin otey y
dokain otedy qotaiin ar roiny qokal cheedy qotey aly y
dqotey kor qol kor okain lqol al ody qoqor os ddy tolg
tchokaiin chedd y dotey qotey eckhy kor ote y qos
```

Le principe (recopier en variant) est celui publié par Timm et Schinner. Les gestes 3 à 6 ont été ajoutés ici, un par un, quand une mesure résistait.

## Pages B : 32 valeurs sur 33 dans l'intervalle

| Mesure | Voynich B (ZL / IT) | Intervalle accepté | Trois textes fabriqués |
|---|---:|---:|---:|
| Répétition immédiate, rapport au hasard | 1,35 / 1,35 | 1,08 – 1,62 | 1,58 · 1,53 · 1,50 |
| Ressemblance entre voisins, écart | 0,012 / 0,012 | 0,002 – 0,022 | 0,008 · 0,012 · 0,008 |
| Effet de début de ligne (bits) | 0,218 / 0,220 | 0,174 – 0,264 | 0,208 · 0,217 · 0,217 |
| Effet de fin de ligne (bits) | 0,096 / 0,100 | 0,077 – 0,120 | 0,088 · 0,087 · 0,088 |
| Alignement vertical, rapport | 1,67 / 1,65 | 1,32 – 2,00 | 1,45 · 1,36 · 1,45 |
| Suites de trois mots répétées, rapport | 3,85 / 3,57 | 2,86 – 4,62 | 3,04 · **2,31** · 3,58 |
| Sens dans l'ordre des mots, écart | 0,203 / 0,177 | 0,141 – 0,244 | 0,215 · 0,183 · 0,181 |
| Formes différentes par mot | 0,207 / 0,211 | 0,165 – 0,253 | 0,247 · 0,242 · 0,247 |
| Part de formes uniques | 0,678 / 0,671 | 0,537 – 0,814 | 0,599 · 0,595 · 0,594 |
| Longueur moyenne des mots | 5,09 / 5,16 | 4,07 – 6,19 | 4,96 · 4,90 · 4,94 |
| Prévisibilité du signe suivant (bits) | 2,18 / 2,19 | 1,74 – 2,62 | 2,40 · 2,40 · 2,41 |

Deux textes sur trois passent les onze mesures. Le troisième manque les suites répétées (2,31 pour un minimum de 2,86). Plusieurs valeurs sont près du bord de leur intervalle : formes par mot, prévisibilité du signe suivant, alignement vertical.

Repères sur la même grille : le texte publié de Timm et Schinner passe 6 mesures sur 11, le latin de Pline 3 sur 11.

## Pages A, sans rien retoucher : 7 à 8 sur 11

| Mesure manquée | Voynich A (ZL / IT) | Intervalle | Fabriqué |
|---|---:|---:|---:|
| Répétition immédiate | 1,22 / 1,26 | 0,97 – 1,51 | 1,88 · 1,68 · 1,90 |
| Effet de début de ligne | 0,129 / 0,129 | 0,103 – 0,155 | 0,220 · 0,206 · 0,228 |
| Suites de trois mots répétées | 2,37 / 1,63 | 1,31 – 2,84 | 4,54 · 5,03 · 6,00 |

Les huit autres mesures passent (une graine manque aussi de peu le sens dans l'ordre des mots). Les trois écarts vont dans le même sens : les pages A marquent moins le début des lignes et recopient moins de suites que les pages B. Un procédé réglé sur B ne décrit donc pas A. Cela rejoint une observation ancienne : les deux groupes de pages ne sont pas écrits de la même façon.

## Ce que le procédé ne reproduit pas : les formes des mots

Mesure ajoutée après l'évaluation, hors protocole ([détail](FORMES.json)).

| | Pages B | Pages A |
|---|---:|---:|
| Mots fabriqués dont la forme existe dans la section | 62 % | 60 % |
| Référence : mots d'une moitié du Voynich présents dans l'autre moitié | 83 % | 76 % |
| Formes fabriquées qui existent dans la section | 18 % | 21 % |
| Référence : formes d'une moitié présentes dans l'autre | 40 % | 39 % |

Le procédé invente environ deux fois trop de formes inconnues du manuscrit, par exemple `dqotey`, `lqol`, `qoqor`. Le vrai texte respecte des règles de construction des mots plus strictes que mes 43 retouches. La batterie ne mesurait pas ce point.

## Ce que cela dit, et ne dit pas

- Six gestes simples, sans message, suffisent à produire à la fois la répétition des mots, la ressemblance entre voisins, les effets de début et de fin de ligne, l'ordre privilégié de certains mots et les statistiques de vocabulaire des pages B.
- Cela rend l'hypothèse « texte fabriqué sans message » concrète et vérifiable. Cela ne la prouve pas : un procédé qui suffit n'est pas forcément celui qui a servi.
- Les réglages ont été ajustés sur les pages B au fil de 180 essais ; reproduire B est donc en partie attendu. La validation sur A, qui échappe à cet ajustement, n'est réussie qu'aux deux tiers.
- Les onze mesures ont été choisies par ce projet. Le défaut sur les formes des mots montre qu'un texte peut les satisfaire et rester différent du Voynich.
- La réserve de départ vient du manuscrit lui-même.

## Suites possibles

- Remplacer la liste de retouches par des règles de construction des mots, pour ne plus inventer de formes impossibles.
- Régler séparément les pages A et vérifier si trois réglages suffisent à passer de B à A.
- Ajouter à la batterie la mesure sur les formes, et une mesure de la répartition des mots d'une page à l'autre.

## Reproduction

```sh
python3 batterie.py REFERENCES.json
python3 fabriquer.py evaluer REGLAGES.json EVALUATION.json
```

Environ dix minutes. La recherche des réglages se relance avec `python3 fabriquer.py chercher 30 essais.json` ; ses journaux n'ont pas été conservés dans le dépôt.
