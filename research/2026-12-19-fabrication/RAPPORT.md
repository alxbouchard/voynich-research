# Comment le texte a-t-il pu être fabriqué ?

19 décembre 2026. **Aucun déchiffrement. Aucune traduction.** Le texte fabriqué ici n'a aucun sens par construction.

**Bilan au 29 décembre.** Un procédé de copiste en six gestes, sans message, reproduit l'ordre des mots du Voynich et, sur les pages B, ses effets de ligne et la ressemblance entre mots voisins. Jugée sur le bruit de 30 tirages, sa quatrième version reste distincte du manuscrit sur 7 mesures sur 13 pour les pages B et sur 9 à 10 pour les pages A, où elle fait moins bien que la version précédente. L'écart constant est le vocabulaire : trop peu de formes uniques, et des formes rares qui existent moins souvent dans le manuscrit. Une partie du progrès obtenu sur B tient à l'ajustement. Le détail des versions successives suit.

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

**Erratum du 22 décembre 2026** (date réelle, contrairement à [celles de cette étude](../../docs/JOURNAL.md#correction-sur-les-dates-des-études-de-décembre)). La conclusion ne change pas. Le fichier du texte de Timm et Schinner commence par 35 lignes de commentaires et annonce des pages de 29 lignes. Cette étude lisait ces commentaires comme du texte et comptait 30 lignes par page. Avec les vraies pages, ce texte passe toujours 6 mesures sur 11, mais pas les mêmes. La ressemblance entre voisins est maintenant dans son intervalle (0,020 pour un maximum de 0,022). L'alignement vertical n'est plus dans le sien (1,285 pour un minimum de 1,322). Cette valeur repose sur 500 mélanges des mots de chaque page, contre 30 dans cette étude. Avec 30, seuls 16 essais sur 200 atteignent le minimum, dont celui qui reprend exactement le tirage de cette étude (1,326, ce qui ferait 7 mesures). Ce texte ne sert ici que de repère. [Explication](../2026-12-21-espaces-douteux/RAPPORT.md#autres-etudes) · [Valeurs avant et après correction](../2026-12-21-espaces-douteux/TIMM.json)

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

## Le bruit mesuré : le procédé est proche, pas indiscernable

Ajout du 24 décembre. Addendum commité avant le calcul (commit `3ce956b`).

**Résultat.** Jugé sur son propre bruit, le procédé s'écarte du Voynich sur 9 mesures sur 13 pour les pages B et 7 sur 13 pour les pages A. La plupart des écarts sont petits, de 3 à 20 %, mais deux sont plus grands (la ressemblance entre voisins, plus de deux fois trop faible pour B, et la part de formes existantes, un tiers trop basse), et tous sont réels : la valeur du manuscrit tombe hors de l'étendue de 30 tirages. Les intervalles de 0,8 à 1,2 fois utilisés jusqu'ici étaient trop larges pour les mesures stables et masquaient ces écarts.

Trente textes ont été fabriqués pour chaque groupe de pages avec ses propres réglages. Une mesure est un vrai écart si la valeur du Voynich est hors de l'étendue des 30 tirages.

### Pages B

| Mesure | Voynich (ZL) | 30 tirages : min – médiane – max | Verdict |
|---|---:|---:|---|
| Répétition immédiate | 1,35 | 1,02 – 1,32 – 1,55 | dans le bruit |
| Ressemblance entre voisins | 0,012 | 0,003 – 0,005 – 0,008 | **écart** |
| Effet de début de ligne | 0,218 | 0,186 – 0,198 – 0,212 | **écart** |
| Effet de fin de ligne | 0,096 | 0,101 – 0,109 – 0,123 | **écart** |
| Alignement vertical | 1,67 | 1,17 – 1,52 – 1,96 | dans le bruit |
| Suites de trois mots répétées | 3,85 | 1,96 – 3,07 – 3,86 | dans le bruit |
| Sens dans l'ordre des mots | 0,203 | 0,177 – 0,213 – 0,278 | dans le bruit |
| Formes différentes par mot | 0,207 | 0,181 – 0,184 – 0,187 | **écart** |
| Part de formes uniques | 0,678 | 0,548 – 0,558 – 0,566 | **écart** |
| Longueur moyenne des mots | 5,09 | 4,92 – 4,95 – 4,99 | **écart** |
| Prévisibilité du signe suivant | 2,18 | 2,22 – 2,24 – 2,25 | **écart** |
| Mots existant dans la section | 0,827 | 0,778 – 0,784 – 0,788 | **écart** |
| Formes existant dans la section | 0,399 | 0,268 – 0,274 – 0,281 | **écart** |

### Pages A

| Mesure | Voynich (ZL) | 30 tirages : min – médiane – max | Verdict |
|---|---:|---:|---|
| Répétition immédiate | 1,22 | 1,15 – 1,44 – 1,64 | dans le bruit |
| Ressemblance entre voisins | 0,018 | 0,006 – 0,011 – 0,015 | **écart** |
| Effet de début de ligne | 0,129 | 0,096 – 0,107 – 0,121 | **écart** |
| Effet de fin de ligne | 0,086 | 0,064 – 0,072 – 0,081 | **écart** |
| Alignement vertical | 1,05 | 1,03 – 1,46 – 1,67 | dans le bruit |
| Suites de trois mots répétées | 2,37 | 1,67 – 4,83 – 15,00 | dans le bruit |
| Sens dans l'ordre des mots | 0,173 | -0,005 – 0,168 – 0,389 | dans le bruit |
| Formes différentes par mot | 0,286 | 0,249 – 0,260 – 0,266 | **écart** |
| Part de formes uniques | 0,688 | 0,568 – 0,587 – 0,598 | **écart** |
| Longueur moyenne des mots | 4,79 | 4,76 – 4,82 – 4,87 | dans le bruit |
| Prévisibilité du signe suivant | 2,32 | 2,33 – 2,35 – 2,36 | **écart** |
| Mots existant dans la section | 0,760 | 0,751 – 0,763 – 0,769 | dans le bruit |
| Formes existant dans la section | 0,393 | 0,327 – 0,333 – 0,353 | **écart** |

### Lecture

- **Les mesures d'ordre des mots passent** : répétition immédiate, alignement vertical, suites répétées, sens dans l'ordre des mots. Ce sont aussi les plus bruitées, donc les moins exigeantes. Sur les pages A, les suites répétées vont de 1,7 à 15 selon le tirage : cette mesure ne tranche rien sur une petite section.
- **Les mesures de vocabulaire ne passent pas.** Le Voynich a plus de formes différentes et plus de formes uniques que le texte fabriqué (0,68 de formes uniques contre 0,56 pour B), et ses formes rares existent plus souvent ailleurs dans le manuscrit (0,40 contre 0,27).
- **Les effets de ligne sont proches mais décalés** : le début de ligne est un peu trop faible dans le texte fabriqué, la fin un peu trop forte pour B et trop faible pour A.
- **La ressemblance entre voisins est trop faible** dans le texte fabriqué, dans les deux groupes.

Ces écarts ne sont pas forcément hors de portée du procédé : les réglages ont été cherchés pour entrer dans les anciens intervalles, pas pour coller aux valeurs du manuscrit. Mais en l'état, on ne peut pas dire que le procédé reproduit le Voynich. Il reproduit l'ordre de ses mots et s'approche du reste.

Les deux mesures de formes comparent le texte fabriqué au vocabulaire entier de la section, et le Voynich à lui-même par moitiés ; ces deux constructions ne sont pas strictement équivalentes. [Détail des 30 tirages](BRUIT.json)

## Réglage sur le bruit mesuré : les écarts ne se ferment pas ensemble

Ajout du 25 décembre. Addendum commité avant le calcul (commit `8901639`), réglages avant l'évaluation (commit `91c299e`).

**Résultat.** Après 80 essais notés sur le bruit mesuré, il reste 8 écarts sur 13 pour les pages B, contre 9 avant. Le réglage ferme certains écarts en en ouvrant d'autres. Les écarts ne tiennent donc pas seulement aux réglages : le procédé ne sait pas satisfaire toutes les mesures à la fois.

| Mesure | Voynich | Réglages précédents (30 tirages) | Réglages sur le bruit (30 tirages neufs) |
|---|---:|---:|---:|
| Formes existant dans la section | 0,40 | 0,27 – 0,28 | **0,38 – 0,40** |
| Mots existant dans la section | 0,83 | 0,78 – 0,79 | **0,82 – 0,84** |
| Effet de début de ligne | 0,218 | 0,186 – 0,212 | 0,053 – 0,066 |
| Part de formes uniques | 0,678 | 0,548 – 0,566 | 0,539 – 0,564 |
| Formes différentes par mot | 0,207 | 0,181 – 0,187 | 0,187 – 0,195 |
| Longueur moyenne des mots | 5,09 | 4,93 – 4,99 | 4,99 – 5,06 |
| Prévisibilité du signe suivant | 2,18 | 2,22 – 2,25 | 2,22 – 2,24 |
| Ressemblance entre voisins | 0,012 | 0,003 – 0,008 | 0,004 – 0,008 |
| Effet de fin de ligne | 0,096 | 0,101 – 0,123 | 0,071 – 0,084 |

Les quatre mesures d'ordre des mots restent dans le bruit. [Détail](EVALUATION3_bruit.json)

- **Les formes des mots sont maintenant justes** : 0,39 de formes existantes pour 0,40 dans le manuscrit. La recherche y est arrivée en recopiant plus souvent tel quel (81 % au lieu de 37 %) et en partant de 1 445 mots au lieu de 420.
- **Mais l'effet de début de ligne s'est effondré** : 0,06 pour 0,22. La recherche a réduit la marque de début de ligne de 95 % à 50 % des lignes, parce que cette marque fabrique des formes absentes du manuscrit. Dans le Voynich, les mots de début de ligne sont à la fois différents des autres et bien formés ; dans mon procédé, c'est l'un ou l'autre.
- **La part de formes uniques ne bouge pas** : 0,55 pour 0,68, quels que soient les réglages. C'est l'écart le plus constant depuis la première version.
- **La ressemblance entre voisins reste deux fois trop faible.**

**Ce que le procédé ne sait pas faire**, au terme de quatre séries de réglages :

1. produire autant de formes uniques que le manuscrit sans inventer de formes mal construites ;
2. marquer le début des lignes avec des mots qui existent ailleurs ;
3. rapprocher les mots voisins autant que le manuscrit sans les répéter davantage.

## Quatrième version : débuts de ligne et de paragraphe corrigés

Ajout des 27 et 28 décembre. Code et addendum commités avant la mise au point (commit `647d363`), réglages avant chaque évaluation (dernier : commit `c923d7c`).

**Résultat.** C'est la meilleure version : 7 écarts sur 13 pour les pages B, contre 9 pour la version 3. Les effets de début et de fin de ligne et la ressemblance entre voisins sont maintenant dans le bruit. Ce qui reste est presque entièrement du vocabulaire : le procédé produit toujours trop peu de formes uniques, et ses formes rares existent moins souvent dans le manuscrit.

**Ce qui a changé**, d'après l'[étude des débuts de ligne](../2026-12-26-debuts-de-ligne/RAPPORT.md) :

1. en début de paragraphe, un signe orné (`p`, `t`, `k`, `f`) est mis devant un mot ordinaire ;
2. en début de ligne, une fois sur deux le scribe choisit un mot commençant par `d`, `y`, `s` ou `t`, une fois sur deux il met ce signe devant un mot ordinaire ;
3. le premier signe n'est jamais remplacé.

Le texte fabriqué reprend la place des débuts de paragraphe du manuscrit.

**Deux évaluations**, chacune sur 30 tirages neufs :

| Mesure | Voynich | Version 3 | Version 4, première notation | Version 4, notation corrigée |
|---|---:|---:|---:|---:|
| Répétition immédiate | 1,35 | 1,02 – 1,55 | 0,62 – 1,12 ✗ | 0,77 – 1,15 ✗ |
| Ressemblance entre voisins | 0,012 | 0,003 – 0,008 ✗ | 0,002 – 0,007 ✗ | **0,010 – 0,016** |
| Effet de début de ligne | 0,218 | 0,186 – 0,212 ✗ | **0,217 – 0,245** | **0,194 – 0,223** |
| Effet de fin de ligne | 0,096 | 0,101 – 0,123 ✗ | 0,055 – 0,067 ✗ | **0,090 – 0,107** |
| Alignement vertical | 1,67 | 1,17 – 1,96 | 1,15 – 2,03 | 1,16 – 1,90 |
| Suites de trois mots répétées | 3,85 | 1,96 – 3,86 | 0,73 – 3,85 ✗ | 1,83 – 7,67 |
| Sens dans l'ordre des mots | 0,203 | 0,177 – 0,278 | 0,220 – 0,336 ✗ | 0,124 – 0,272 |
| Formes différentes par mot | 0,207 | 0,181 – 0,187 ✗ | 0,187 – 0,195 ✗ | 0,180 – 0,189 ✗ |
| Part de formes uniques | 0,678 | 0,548 – 0,566 ✗ | 0,573 – 0,597 ✗ | 0,539 – 0,575 ✗ |
| Longueur moyenne des mots | 5,09 | 4,93 – 4,99 ✗ | 5,07 – 5,15 | 5,12 – 5,18 ✗ |
| Prévisibilité du signe suivant | 2,18 | 2,22 – 2,25 ✗ | 2,19 – 2,21 ✗ | 2,19 – 2,22 ✗ |
| Mots existant dans la section | 0,83 | 0,78 – 0,79 ✗ | 0,80 – 0,81 ✗ | 0,79 – 0,80 ✗ |
| Formes existant dans la section | 0,40 | 0,27 – 0,28 ✗ | 0,30 – 0,31 ✗ | 0,29 – 0,30 ✗ |
| **Écarts sur 13** | | **9** | **10** | **7** |

✗ : la valeur du Voynich est hors de l'étendue des 30 tirages.

- **Première notation : 10 écarts.** L'effet de début de ligne était corrigé, mais la mise au point avait cassé trois mesures d'ordre des mots. La notation des essais divisait chaque écart par l'écart-type de la mesure, minuscule pour le vocabulaire, qui écrasait tout le reste.
- **Notation corrigée : 7 écarts.** L'écart-type est borné par 5 % de la valeur du Voynich. Cette correction a été décidée après avoir vu le résultat décevant ; les deux évaluations sont donc données.
- **Ce qui reste** se range en deux groupes. Des écarts très petits : longueur des mots (+1 %), prévisibilité du signe suivant (+1 %), mots existants (−4 %). Et trois écarts nets : formes uniques (0,56 pour 0,68), formes existantes (0,30 pour 0,40), répétition immédiate (0,96 pour 1,35).
- **La répétition immédiate est sortie du bruit** alors qu'elle y était dans la version 3. Avec ces réglages, le procédé ne recopie tel quel que 18 % du temps.

[Détail de la première évaluation](EVALUATION4.json) · [notation corrigée](EVALUATION4b.json)

## La quatrième version sur les pages A : la validation échoue

Ajout du 29 décembre. Addendum commité avant le calcul (commit `ee06b8a`), réglages avant la seconde évaluation (commit `a5c39ae`).

**Résultat.** La quatrième version décrit moins bien les pages A que la version 3 : 10 écarts sur 13 avec les réglages de B, 9 après un réglage à part, contre 7 pour la version 3. Le progrès obtenu sur les pages B ne se transporte pas aux pages A.

| Mesure | Voynich A | Version 3, réglée sur A | Version 4, réglages de B | Version 4, réglée sur A |
|---|---:|---:|---:|---:|
| Répétition immédiate | 1,22 | 1,15 – 1,64 | 0,667 – 1,12 ✗ | 0,634 – 1,18 ✗ |
| Ressemblance entre voisins | 0,018 | 0,006 – 0,015 ✗ | 0,009 – 0,017 ✗ | 0,010 – 0,017 ✗ |
| Effet de début de ligne | 0,129 | 0,096 – 0,121 ✗ | 0,088 – 0,122 ✗ | 0,117 – 0,148 |
| Effet de fin de ligne | 0,086 | 0,064 – 0,081 ✗ | 0,082 – 0,101 | 0,068 – 0,087 |
| Alignement vertical | 1,05 | 1,03 – 1,67 | 1,11 – 2,05 ✗ | 1,11 – 2,18 ✗ |
| Suites de trois mots répétées | 2,37 | 1,67 – 15,00 | 0,882 – 33,75 | 2,41 – 12,50 ✗ |
| Sens dans l'ordre des mots | 0,173 | -0,005 – 0,389 | -0,076 – 0,521 | 0,013 – 0,504 |
| Formes différentes par mot | 0,286 | 0,249 – 0,266 ✗ | 0,240 – 0,253 ✗ | 0,215 – 0,229 ✗ |
| Part de formes uniques | 0,688 | 0,568 – 0,598 ✗ | 0,554 – 0,591 ✗ | 0,534 – 0,568 ✗ |
| Longueur moyenne des mots | 4,79 | 4,76 – 4,87 | 4,89 – 4,98 ✗ | 4,75 – 4,86 |
| Prévisibilité du signe suivant | 2,32 | 2,33 – 2,36 ✗ | 2,29 – 2,32 ✗ | 2,28 – 2,30 ✗ |
| Mots existant dans la section | 0,760 | 0,751 – 0,769 | 0,762 – 0,776 ✗ | 0,773 – 0,799 ✗ |
| Formes existant dans la section | 0,393 | 0,327 – 0,353 ✗ | 0,325 – 0,347 ✗ | 0,333 – 0,354 ✗ |
| **Écarts sur 13** | | **7** | **10** | **9** |

✗ : la valeur du Voynich est hors de l'étendue des 30 tirages.

- **Ce qui marche pour A une fois réglé :** les effets de début et de fin de ligne, la longueur des mots, le sens dans l'ordre des mots.
- **Ce qui ne marche pas :** le vocabulaire, comme pour B, mais plus nettement. Les formes différentes par mot tombent à 0,22 pour 0,29 dans le manuscrit, et les formes uniques à 0,55 pour 0,69.
- **La répétition immédiate est trop faible** dans les deux essais, comme pour B avec cette version.
- **Deux écarts dépendent de la transcription ou du bruit.** L'alignement vertical vaut 1,05 dans ZL mais 1,34 dans IT, valeur qui tombe dans l'étendue des tirages. Les suites répétées varient de 0,9 à 34 d'un tirage à l'autre sans retouche : cette mesure reste inutilisable sur une section de cette taille.
- **Régler à part n'apporte presque rien** : 10 écarts sans retouche, 9 après. Ce qui sépare le procédé des pages A ne tient donc pas à ses réglages.

**Ce que cela veut dire.** Sur les pages B, la quatrième version passait de 9 à 7 écarts. Mais elle avait été mise au point sur ces pages, au fil de plusieurs séries d'essais. Sur les pages A, qui n'ont servi à aucune de ces mises au point, elle fait moins bien que la version précédente. Une partie du progrès sur B tient donc à l'ajustement et non au procédé. [Sans retouche](EVALUATION4_A_sans_retouche.json) · [réglée à part](EVALUATION4_A_reglee.json)

## Cinquième, sixième et septième versions

Un geste « mot neuf » a été ajouté et mis au point sur les pages A, puis vérifié une seule fois sur B. Il n'est pas retenu : voir l'[étude des formes uniques](../2026-12-30-formes-uniques/RAPPORT.md). Une sixième version, où les variantes ne sont plus recopiées, y est retenue : elle rapproche la part de formes uniques du manuscrit dans les deux groupes de pages, sans réduire le nombre total d'écarts. Une septième, avec un noyau de mots favoris, donne 8 écarts sur A mais 11 sur B et n'est pas retenue.

## Ce que cela dit, et ne dit pas

- Six gestes simples, sans message, suffisent à produire à la fois la répétition des mots, la ressemblance entre voisins, les effets de début et de fin de ligne, l'ordre privilégié de certains mots et les statistiques de vocabulaire des pages B.
- Cela rend l'hypothèse « texte fabriqué sans message » concrète et vérifiable. Cela ne la prouve pas : un procédé qui suffit n'est pas forcément celui qui a servi.
- Les réglages ont été ajustés sur les pages B au fil de 180 essais ; reproduire B est donc en partie attendu. La validation sur A, qui échappe à cet ajustement, n'est réussie qu'aux deux tiers.
- Les onze mesures ont été choisies par ce projet. Le défaut sur les formes des mots montre qu'un texte peut les satisfaire et rester différent du Voynich.
- La réserve de départ vient du manuscrit lui-même.

## Suites possibles

- Trouver des règles de formation plus fines que la grille en douze cases : elles doivent produire beaucoup de formes rares qui restent bien formées.
- Chercher une règle de vocabulaire sur les pages A d'abord, puis la vérifier sur B, pour ne plus ajuster et valider sur les mêmes pages.
- Chercher ce qui donne au manuscrit autant de formes uniques : une réserve de départ bien plus large, ou une règle de formation que le procédé n'a pas.
- Ajouter à la batterie la mesure sur les formes, et une mesure de la répartition des mots d'une page à l'autre.

## Reproduction

```sh
python3 batterie.py REFERENCES.json
python3 fabriquer.py evaluer REGLAGES.json EVALUATION.json
python3 fabriquer2.py evaluer REGLAGES2.json EVALUATION2.json REGLAGES2_A.json
python3 fabriquer3.py evaluer REGLAGES3.json EVALUATION3.json
python3 fabriquer3.py evaluer REGLAGES3_A.json EVALUATION3_reglagesA.json A
python3 fabriquer3.py evaluer REGLAGES3.json EVALUATION3_reglagesB.json B
python3 bruit.py BRUIT.json
python3 regler_bruit.py evaluer REGLAGES3_bruit.json EVALUATION3_bruit.json
python3 fabriquer4.py evaluer REGLAGES4.json EVALUATION4.json
GRAINE0=401 python3 fabriquer4.py evaluer REGLAGES4b.json EVALUATION4b.json
SECTION=A GRAINE0=501 python3 fabriquer4.py evaluer REGLAGES4b.json EVALUATION4_A_sans_retouche.json
SECTION=A GRAINE0=601 python3 fabriquer4.py evaluer REGLAGES4_A.json EVALUATION4_A_reglee.json
```

Environ dix minutes. La recherche des réglages se relance avec `python3 fabriquer.py chercher 30 essais.json` ; ses journaux n'ont pas été conservés dans le dépôt.
