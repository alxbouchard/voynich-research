# Comment le texte a-t-il pu être fabriqué ?

19 décembre 2026. **Aucun déchiffrement. Aucune traduction.** Le texte fabriqué ici n'a aucun sens par construction.

**Résultat de la première version.** Un procédé de copiste en six gestes, sans aucun message, reproduit les onze propriétés mesurées des pages B : 32 valeurs sur 33 tombent dans l'intervalle fixé, sur trois textes fabriqués. Le critère strict, les trois textes à 11 sur 11, est manqué d'une valeur. Appliqué aux pages A sans rien retoucher, le même procédé n'en reproduit que 7 à 8 sur 11. Et il fabrique trop de formes de mots qui n'existent pas dans le manuscrit. Un tel procédé **suffit presque** à expliquer la structure du texte ; cela ne prouve pas que le manuscrit a été fait ainsi. Une seconde version, avec une grille de formation des mots, ne corrige pas le défaut des formes ; une troisième, fondée sur l'enchaînement habituel des signes, atteint 12 mesures sur 13 (voir plus bas).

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

## Seconde version : une grille de formation des mots

Ajout du 20 décembre. Addendum commité avant la construction (commit `25845b3`), réglages avant l'évaluation (commit `d048c2f`).

**Résultat.** La grille ne règle pas le défaut. Elle rapproche un peu les formes fabriquées de celles du manuscrit, mais pas assez, et l'ensemble est moins bon que la première version : 8 mesures sur 13 pour les pages B, contre 11 sur 11 auparavant sur la batterie d'origine.

**Ce qui a changé.** Les 43 retouches sont remplacées par une grille en douze cases tirée de la littérature : un mot est une suite de cases dans un ordre fixe (`q s d`, `o y`, `l r`, `t k p f`, `ch sh`, `cth ckh cph cfh`, `e ee eee`, `s d`, `o a`, `i ii iii`, `d l r m n`, `y`). Une retouche change, vide ou remplit une case. La grille lit 78 % des mots des pages B en un passage et 12 % en deux ; 11 % lui échappent.

Trois étapes de mise au point, 96 essais :

| Étape | Mots fabriqués existant dans les pages B | Formes existantes | Part de formes uniques |
|---|---:|---:|---:|
| Cible | 0,66 – 0,99 | 0,32 – 0,48 | 0,54 – 0,81 |
| Première version (43 retouches) | 0,62 | 0,18 | 0,60 |
| Grille seule | 0,52 | 0,15 | 0,57 |
| Grille + enchaînements déjà présents dans 200 mots de départ | 0,79 – 0,82 | 0,34 – 0,38 | 0,33 – 0,39 |
| Grille + enchaînements, 800 mots de départ (version figée) | 0,64 | 0,27 | 0,53 |

- La grille seule fait pire que les retouches : des cases remplies au hasard donnent des combinaisons que le manuscrit n'emploie pas.
- En n'autorisant que les enchaînements de signes déjà présents dans les mots de départ, les formes deviennent réalistes, mais le procédé n'invente plus assez : trop peu de formes uniques.
- Aucun réglage n'a donné les deux à la fois. Le Voynich a beaucoup de formes rares **et** ces formes rares respectent des règles : c'est ce que ce procédé ne sait pas faire.

**Évaluation de la version figée**, trois textes par ligne :

| Texte | Mesures dans l'intervalle, sur 13 | Mesures manquées chaque fois |
|---|---:|---|
| Pages B | 8 · 8 · 8 | suites répétées, formes uniques, mots existants, formes existantes |
| Pages A, sans rien retoucher | 5 · 6 · 4 | répétition, début et fin de ligne, alignement vertical, suites répétées, mots et formes existants |
| Pages A, trois réglages repris | 7 · 9 · 7 | début de ligne, suites répétées, formes existantes |

Reprendre trois réglages pour les pages A (marque de début de ligne, copie de suites, copie telle quelle) ne suffit pas : 7 à 9 mesures sur 13. Les suites répétées restent 6 à 15 fois au-dessus du hasard, pour une cible de 1,3 à 2,8. [Détail](EVALUATION2.json)

**Bilan de ces deux premières versions.** La première reproduit la structure du texte (ordre, lignes, répétitions) mais invente des mots mal formés. La seconde forme mieux les mots mais perd une partie de la structure.

## Troisième version : finir le mot « à son habitude »

Ajout du 22 décembre, après l'[étude de la formation des mots](../2026-12-21-formation-des-mots/RAPPORT.md). Réglages commités avant l'évaluation (commit `b33f663`).

**Résultat.** C'est la meilleure des trois versions : 12 mesures sur 13 pour les pages B, sur chacun des trois textes. La seule manquée est la part de formes existantes, 0,27 pour un minimum de 0,32.

**Ce qui a changé.** L'étude de la formation des mots a montré que les formes nouvelles du Voynich suivent un enchaînement où chaque signe dépend des deux précédents. La retouche devient donc : garder le début du mot recopié jusqu'à un point pris au hasard, puis le terminer selon cet enchaînement, appris sur 420 mots de départ. Les cinq autres gestes sont ceux de la première version. Mise au point : 44 essais.

| Mesure | Cible, pages B | Trois textes fabriqués |
|---|---:|---:|
| Mots fabriqués existant dans la section | 0,66 – 0,99 | 0,78 · 0,79 · 0,78 |
| Formes fabriquées existant dans la section | 0,32 – 0,48 | **0,27 · 0,28 · 0,26** |
| Part de formes uniques | 0,54 – 0,81 | 0,55 · 0,56 · 0,56 |
| Suites de trois mots répétées | 2,86 – 4,62 | 2,92 · 3,11 · 3,46 |
| Effet de début de ligne | 0,174 – 0,264 | 0,191 · 0,204 · 0,192 |
| Répétition immédiate | 1,08 – 1,62 | 1,19 · 1,47 · 1,40 |

Les sept autres mesures sont dans leur intervalle pour les trois textes. [Détail](EVALUATION3.json)

**Pages A, sans rien retoucher :** 7, 10 et 8 mesures sur 13. Les effets de début et de fin de ligne sont manqués chaque fois : les pages A marquent moins leurs lignes que les pages B.

| Version | Pages B | Pages A sans retouche |
|---|---:|---:|
| 1. Liste de 43 retouches (11 mesures) | 11 · 10 · 11 sur 11 | 8 · 7 · 8 sur 11 |
| 2. Grille en douze cases (13 mesures) | 8 · 8 · 8 sur 13 | 5 · 6 · 4 sur 13 |
| 3. Enchaînement habituel des signes (13 mesures) | 12 · 12 · 12 sur 13 | 7 · 10 · 8 sur 13 |

La première version n'avait pas été notée sur les deux mesures de formes ; elle y échouait (0,62 et 0,18).

## Les pages A réglées à part

Ajout du 23 décembre. Addendum commité avant le calcul (commit `a47a70e`), réglages avant l'évaluation (commit `6b25c4f`).

**Résultat.** Avec ses propres réglages, le procédé atteint 10, 10 et 11 mesures sur 13 pour les pages A. C'est mieux qu'avec les réglages de B (7 sur 13), mais en dessous du seuil de 12 fixé d'avance. Le même procédé décrit donc les deux groupes de pages avec des habitudes différentes, et il décrit moins bien les pages A.

Aucune règle n'a été changée. Les onze réglages ont été cherchés à nouveau sur les pages A, en 56 essais, puis les deux jeux de réglages ont été évalués sur les deux groupes avec trois graines neuves.

| Réglages | Sur les pages A | Sur les pages B |
|---|---:|---:|
| Ceux de A | **10 · 10 · 11** | 10 · 8 · 11 |
| Ceux de B | 7 · 7 · 7 | **10 · 12 · 12** |

Chaque jeu de réglages convient mieux à son groupe qu'à l'autre. L'écart est net pour A (10–11 contre 7), plus faible pour B.

**En quoi les habitudes diffèrent**, d'après les deux jeux de réglages :

| Geste | Pages B | Pages A |
|---|---:|---:|
| Marquer le début de la ligne | 95 % des lignes | 78 % |
| Marquer la fin de la ligne | 27 % | 19 % |
| Accorder le début du mot avec la fin du précédent | 53 % | 40 % |
| Couper un mot en deux | 6 % | 4,5 % |
| Écrire une variante du mot voisin | 6 % | 8 % |
| Mots de départ | 420 | 570 |

Le scribe des pages A marque moins ses lignes, accorde moins ses mots et part d'une réserve plus large. Ces chiffres viennent d'un ajustement et non d'une mesure directe ; ils donnent un sens de variation, pas des valeurs sûres.

**Ce qui résiste pour A.**

| Mesure | Cible, pages A | Trois textes fabriqués |
|---|---:|---:|
| Suites de trois mots répétées | 1,31 – 2,84 | 3,81 · 7,00 · 7,20 |
| Effet de début de ligne | 0,103 – 0,155 | 0,106 · 0,100 · 0,101 |
| Sens dans l'ordre des mots | 0,139 – 0,217 | 0,001 · 0,250 · 0,193 |

- Les **suites répétées** sont trop nombreuses dans les trois textes. Pendant la recherche, avec une autre graine, les mêmes réglages donnaient 1,7 : cette mesure varie beaucoup d'un tirage à l'autre sur une section de 11 000 mots.
- Le **sens dans l'ordre des mots** varie de 0,00 à 0,25 selon la graine, pour la même raison.
- L'**effet de début de ligne** est juste au bord de l'intervalle.

Deux des trois écarts tiennent donc en partie au bruit des mesures sur une petite section, pas seulement au procédé.

**Une réserve sur les pages B.** Avec trois graines neuves, les réglages de B donnent 10, 12 et 12 mesures sur 13, et non plus 12 partout comme à la première évaluation. Le procédé n'atteint pas 12 sur 13 à tout coup. [Détail](EVALUATION3_reglagesA.json) · [réglages de B](EVALUATION3_reglagesB.json)

## Ce que cela dit, et ne dit pas

- Six gestes simples, sans message, suffisent à produire à la fois la répétition des mots, la ressemblance entre voisins, les effets de début et de fin de ligne, l'ordre privilégié de certains mots et les statistiques de vocabulaire des pages B.
- Cela rend l'hypothèse « texte fabriqué sans message » concrète et vérifiable. Cela ne la prouve pas : un procédé qui suffit n'est pas forcément celui qui a servi.
- Les réglages ont été ajustés sur les pages B au fil de 180 essais ; reproduire B est donc en partie attendu. La validation sur A, qui échappe à cet ajustement, n'est réussie qu'aux deux tiers.
- Les onze mesures ont été choisies par ce projet. Le défaut sur les formes des mots montre qu'un texte peut les satisfaire et rester différent du Voynich.
- La réserve de départ vient du manuscrit lui-même.

## Suites possibles

- Trouver des règles de formation plus fines que la grille en douze cases : elles doivent produire beaucoup de formes rares qui restent bien formées.
- Mesurer le bruit de chaque mesure d'un tirage à l'autre, et l'intégrer aux intervalles, surtout pour les pages A.
- Ajouter à la batterie la mesure sur les formes, et une mesure de la répartition des mots d'une page à l'autre.

## Reproduction

```sh
python3 batterie.py REFERENCES.json
python3 fabriquer.py evaluer REGLAGES.json EVALUATION.json
python3 fabriquer2.py evaluer REGLAGES2.json EVALUATION2.json REGLAGES2_A.json
python3 fabriquer3.py evaluer REGLAGES3.json EVALUATION3.json
python3 fabriquer3.py evaluer REGLAGES3_A.json EVALUATION3_reglagesA.json A
python3 fabriquer3.py evaluer REGLAGES3.json EVALUATION3_reglagesB.json B
```

Environ dix minutes. La recherche des réglages se relance avec `python3 fabriquer.py chercher 30 essais.json` ; ses journaux n'ont pas été conservés dans le dépôt.
