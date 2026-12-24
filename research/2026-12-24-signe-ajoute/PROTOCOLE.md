# Protocole · En tête de ligne, `d`, `y` et `s` étaient-ils ajoutés ?

24 décembre 2026. Publié **avant** le calcul. [Programme](ajoute.py) · [Second programme](recompte.py) · [Scribes simulés](ETALONNAGE.json) · [Méthode, en anglais](METHODS.md)

## La question

`d`, `y`, `s`, `ch` et `sh` nomment chacun un seul signe du manuscrit, pas un son : `sh` n'est pas un `s` suivi d'un `h`. Selon le scribe, les trois premiers ouvrent 42 à 57 % des lignes, sans compter la première de chaque paragraphe. À l'intérieur des lignes, ils n'ouvrent que 7 à 22 % des mots ([règle 4](../../docs/REGLES_DES_SCRIBES.md#4-la-ligne-souvre-souvent-par-d-y-ou-s)). Les lignes en trop forment le **surplus** : celles qu'on n'aurait pas si le premier mot d'une ligne était un mot comme les autres. D'où vient-il ?

|Explication|Ce signe…|Exemple|
|---|---|---|
|**ajouté**|a été mis devant un mot ordinaire|`chedy` devient `dchedy`|
|**changé**|a été mis à la place du premier signe|`chedy` devient `dedy`|
|**déjà ainsi**|ouvrait déjà le mot, choisi par le scribe ou voulu par le texte|`daiin`|

L'[étude 81](../2026-12-26-debuts-de-ligne/RAPPORT.md) (publiée le 9 décembre, malgré la date de son dossier) concluait que les scribes faisaient les deux, *ajouté* et *déjà ainsi*. Mais elle mêlait tous les débuts de ligne, quel que soit leur premier signe. Elle n'a pas non plus estimé la part de chacun, ni séparé les scribes, ni essayé *changé*. C'est l'objet de cette épreuve.

## La mesure

On ôte le premier signe, et on regarde **le reste**.

- Si le signe a été ajouté, le reste est un mot entier, comme on en trouve ailleurs : `chedy`.
- S'il a été changé, c'est un mot qui a perdu son début : `edy`.
- Si le mot était déjà ainsi, c'est une fin habituelle des mots qui commencent par ce signe : `aiin`, après `d`.

Un même reste convient souvent à plusieurs explications : `aiin` est aussi un mot entier. On ne juge donc pas mot par mot. On cherche quel **mélange** des trois explique le mieux l'ensemble de ces débuts de ligne. On les compare aux mots de l'intérieur des lignes du même scribe, pris sur d'autres feuilles pliées que la leur. Une feuille pliée porte en général quatre pages.

Le résultat est la part du surplus qui revient à chaque explication : trois nombres qui font 100.

## Trois questions

1. **Chez chacun des scribes 1, 2 et 3.** C'est la question principale. Les deux autres, 4 et 5, n'ont que 97 lignes à eux deux.
2. **Pour chaque signe**, `d`, `y` et `s`, les trois scribes réunis.
3. **Après un dessin**, chez le scribe 1. Le texte reprend à droite du dessin, et ces signes y sont fréquents aussi. Les scribes 2 et 3 ont trop peu de ces mots : nous donnerons les chiffres du 2, sans réponse.

|Scribe|1|2|3|
|---|---:|---:|---:|
|Lignes|1 168|945|906|
|En `d`, `y` ou `s`, environ|500|430|520|
|Dont surplus, environ|243|314|462|
|Mots après un dessin|342|139|17|
|Surplus parmi eux, environ|88|40|5|
|Feuilles pliées|27|12|8|

Ces nombres viennent de ZL. C'est l'une des deux transcriptions que lit l'épreuve, c'est-à-dire des copies du manuscrit signe par signe ; l'autre s'appelle IT. Les surplus sont tirés de pourcentages déjà publiés. L'épreuve refera le compte page par page. Elle laisse de côté les mots d'un seul signe ou mal lisibles, la première ligne des paragraphes et les lignes de moins de trois mots. À l'intérieur des lignes, elle ne compare pas avec les mots qui touchent un dessin : ceux qui le suivent font l'objet de la question 3.

## La décision, fixée d'avance

On refait le calcul en ôtant une feuille pliée à la fois. On en tire une **fourchette**, ou marge d'erreur : de combien le résultat pourrait bouger avec d'autres feuilles. Elle ne compte pas les erreurs de la mesure elle-même, qui penche par exemple vers *ajouté* (voir plus bas). Nous avons essayé l'épreuve sur de faux livres, écrits par un programme, où la vraie part est connue. Cette part sort de la fourchette environ une fois sur six, le plus souvent de moins de 10 points. Elle en sort bien plus souvent, et de plus loin, quand le scribe inventé choisit ses mots exprès pour tromper l'épreuve. Chaque explication reçoit une réponse :

|Réponse|Condition|
|---|---|
|*surtout*|toute la fourchette est au-dessus de la moitié du surplus|
|*oui*|toute la fourchette est au-dessus du tiers|
|*non*|toute la fourchette est sous le tiers|
|*indécis*|tous les autres cas : on ne peut pas dire|

- **Pourquoi un tiers ?** C'est ce qu'aurait chaque explication si les trois comptaient autant. *Non* veut donc dire « moins d'un tiers du surplus », pas « jamais ».
- **Le surplus n'est qu'une partie de ces lignes.** Chez le scribe 1, il en fait à peu près la moitié. *Surtout ajouté* voudrait donc dire chez lui : au moins une ligne en `d`, `y` ou `s` sur quatre, environ, a reçu un signe ajouté.
- **Dans les deux transcriptions.** La condition doit être remplie dans ZL et dans IT.
- **Première alerte : trop de restes inconnus.** Certains restes ne se retrouvent nulle part ailleurs. S'il y en a bien plus que prévu, le scribe faisait peut-être autre chose, comme ajouter deux signes. On élargit alors les trois fourchettes, des deux côtés, de tout cet excès.
- **Seconde alerte : trop de mots tout faits.** Dans la part lue *ajouté* ou *changé*, quelques mots s'écrivent aussi ailleurs, déjà avec leur signe : c'est le hasard. S'il y en a bien plus que prévu, ils étaient sans doute *déjà ainsi*. On abaisse alors de tout cet excès le bas des fourchettes *ajouté* et *changé*, et on relève d'autant le haut de *déjà ainsi*.
- **Quand une alerte sonne-t-elle ?** Quand l'excès, par rapport à ce que prévoit le mélange trouvé, dépasse 10 % du surplus. En dessous, rien ne change. À 15 %, par exemple, les bouts de fourchette concernés bougent de 15 points. Au-delà de 20 %, dans ZL ou dans IT, elle bloque aussi la réponse. La première met alors tout à *indécis*. La seconde change en *indécis* tout *oui* ou *surtout* donné à *ajouté* ou à *changé*, et tout *non* donné à *déjà ainsi*.
- **Une vérification.** ZL signale des espaces douteuses entre les mots ; IT, non. On refait le calcul dans ZL sans les mots qui touchent une telle espace. S'il dit *non* là où nous lisions *oui* ou *surtout*, ou l'inverse, la réponse devient *indécis*.

Deux façons de faire, ou **gestes**, peuvent donner le même mot. L'épreuve ne les sépare pas. Toutes les réponses nettes, sauf *non* à *déjà ainsi*, garderont donc une **réserve**, écrite à côté (*surtout* garde celle de *oui*) :

|Geste possible|Ce que l'épreuve lit|Réponses avec réserve|
|---|---|---|
|un signe ajouté, mais seulement devant des mots en `a`, `k`, `t` ou `o` : `aiin` devient `daiin`, un mot courant|*déjà ainsi* ou *changé*|*non* à *ajouté* ; *oui* à *déjà ainsi* ou à *changé*|
|`y` mis à la place de `o` ou de `qo` : `okeey` et `qokeey` deviennent `ykeey`, un mot courant|*déjà ainsi*|*non* à *changé* ; *oui* à *déjà ainsi*|
|un signe changé, mais seulement devant `ch` ou `sh`, ou dans des mots en `l` : `tchedy` et `lchedy` deviennent `dchedy`|*ajouté*, comme si `d` était mis devant `chedy`|*non* à *changé* ; *oui* à *ajouté*|

Le tiers, la moitié, ces 10 et 20 %, le choix des lignes et les transcriptions ne changeront plus.

## L'épreuve peut-elle trancher ?

Dans les faux livres, nous connaissons le geste du scribe. Le programme en écrit 40 par geste et par scribe, avec les vrais mots de l'intérieur et les lignes à leur vraie place. Voici ce que lit l'épreuve, en % du surplus. Chaque case donne la valeur du milieu des trois scribes : une ligne ne fait donc pas toujours 100. Sous zéro, lire « rien ».

|Geste simulé|Ajouté|Changé|Déjà ainsi|
|---|---:|---:|---:|
|ajouter|93|6|1|
|changer|5|97|−4|
|mot déjà ainsi|10|6|85|
|ajouter ½, déjà ainsi ½|55|6|40|
|ajouter ¼, déjà ainsi ¾|33|6|62|

- **Un seul geste : elle le trouve le plus souvent.** Par scribe (question 1), sur 1 800 livres écrits de 15 façons, ses trois réponses sont justes 75 fois sur 100. Les autres fois, une réponse au moins reste *indécis* ; aucune n'est fausse. Par signe (question 2), sur ces mêmes livres, elle ne se trompe que pour `y`, quand le scribe l'a mis à la place de `o`.
- **Deux gestes à parts égales : elle hésite.** *Ajouté* et *déjà ainsi* ne reçoivent *oui* tous les deux que 18 fois sur 100. Le plus souvent, *déjà ainsi* reste *indécis*.
- **Son point faible :** des mots déjà ainsi dont le deuxième signe est `ch`, `sh` ou `a`. Si `dchedy` était un mot tout fait, son reste, `chedy`, qui est aussi un mot, ferait croire à un ajout. *Ajouté* reste alors *indécis* 88 à 100 fois sur 100.
- **Quand rien n'avait été ajouté, elle dit rarement *oui* à *ajouté* :** 23 fois sur 2 760 livres, **pièges** compris, c'est-à-dire des scribes inventés pour la tromper. Les 23 erreurs viennent toutes de deux pièges, absents des 1 800 livres ci-dessus. Dans l'un, le scribe ne change un signe que devant `ch` ou `sh`, comme dans `tchedy` : 17 erreurs. Dans l'autre, il ne change que des mots en `l` : 6. Ces deux cas forment la dernière ligne du tableau des réserves. Un vrai scribe aurait dû choisir ces mots exprès. S'il prenait les mots comme ils venaient, ceux du premier piège ne feraient que 19, 11 et 6 % du surplus chez les scribes 1, 2 et 3.
- **Elle penche vers *ajouté*, la réponse que nous attendons.** Quand rien n'est ajouté, elle lit de 1 à 25 % chez un scribe, et jusqu'à 45 % pour `y` seul. Certains pièges la trompent bien plus. Si le scribe ne change que des mots comme `lchedy`, elle lit 99 à 102 %. S'il ne prend que des mots tout faits où `ch` ou `sh` suit le signe, elle lit jusqu'à 90 % ; là, seule la seconde alerte l'empêche de dire *oui*. Quand un quart du surplus est ajouté, elle lit 33 %. *Oui* serait alors une erreur, car un quart est moins qu'un tiers. Elle ne la commet que si le scribe changeait aussi, exprès, des mots en `l`, `k` ou `t`, comme `lchedy` : jusqu'à 38 fois sur 40 dans le pire de ces pièges.
- **Elle a un angle mort : les mots en `a`, `k` ou `t`**, et ceux en `o` chez le scribe 1. Un signe ajouté seulement devant eux donne souvent un mot courant. L'épreuve lit alors *déjà ainsi* ou *changé*, et peut dire *non* à *ajouté* à tort. Si le scribe prenait les mots comme ils venaient, ces ajouts feraient au plus 48, 30 et 28 % du surplus chez les scribes 1, 2 et 3, sans compter ceux en `o`. S'il choisissait ces mots exprès, ils pourraient former presque tout le surplus. S'il ajoutait devant toutes sortes de mots, l'épreuve le verrait : c'est la première ligne du tableau.
- **Après un dessin**, elle est moins fine. Pour un seul geste, ses trois réponses sont justes 52 fois sur 100. Les autres fois, une réponse au moins reste *indécis*. C'est presque toujours le cas pour deux gestes mêlés.

## Ce qu'on savait déjà

- **Toutes ces pages ont déjà été étudiées.** Seul ce compte est nouveau : ce n'est pas une vérification sur des pages neuves.
- **L'[étude 81](../2026-12-26-debuts-de-ligne/RAPPORT.md) laisse deviner une partie de la réponse.** Ôter le premier signe d'un début de ligne, quel que soit ce signe, donne un mot connu ailleurs 78 à 80 fois sur 100. Avec ce signe, 59 à 69 fois seulement. Pour un mot ordinaire, c'est l'inverse. Cela fait penser à un ajout. Mais *déjà ainsi* prédisait ces débuts mieux qu'*ajouté*, de peu dans une partie du livre, nettement dans l'autre.
- **`dshedy` ouvre la ligne 19 fois sur 20, `shedy` 6 fois sur 299**, dans trois groupes de pages ([note de novembre](../2026-11-18-etoile-ou-figure/DEBUTS.md)). C'est l'indice le plus direct d'un `d` ajouté. Mais ce peuvent être deux mots différents.
- **`aiin` n'ouvre jamais une ligne**, sur 459 fois dans les paragraphes ([fiche 54](https://github.com/alxbouchard/voynich-research/issues/54)). Un signe ajouté devant lui l'expliquerait. Mais `daiin` devrait alors ouvrir plus de lignes ; dans l'herbier, il n'en ouvre pas plus qu'un autre mot.
- **Après un dessin, une partie de la réponse est connue, et elle va dans deux sens.** Elle vient d'un [travail proposé à ce projet](https://github.com/alxbouchard/voynich-research/pull/36), pas encore accepté. Un mot en `ch` ou `sh` porte à cet endroit un `d`, un `y` ou un `s` devant lui 34 fois sur 100, contre 2 à 5 fois ailleurs sur la même feuille : on dirait un ajout. Mais là où `ykol` et `okol` sont possibles, la forme en `y` revient 44 à 47 fois sur 100 après un dessin, contre 20 à 26 fois ailleurs : on dirait un `o` changé en `y`.
- **Au moins cinq autres essais de ce projet ont déjà ôté ou remplacé un premier signe**, sans réponse nette. L'[étude 84](../2026-12-12-initiales-masquees/RAPPORT.md) avait même un programme qui devait choisir entre *ajouté*, *changé* selon une règle fixe, et ni l'un ni l'autre. Il trouvait le bon geste dans des livres artificiels où ce geste était régulier ; sur le manuscrit, il s'est abstenu. Les autres sont l'[étude 163](../2026-12-22-regles-des-scribes/RAPPORT.md), un [essai de novembre](../2026-11-18-d-initial-et-formules/RAPPORT.md) et, sur d'autres textes, les phases [36](../../voynich_phase36/RAPPORT.md) et [37](../../voynich_phase37/RAPPORT.md). La méthode les résume.
- **D'autres y ont pensé avant nous.** Prescott Currier avait noté que `ch` et `sh` sont rares en tête de ligne, et qu'un signe en plus pourrait l'expliquer. Torsten Timm (2016) et des membres du forum Voynich.ninja parlent aussi de signes en plus à cet endroit ; nous n'avons lu d'eux que des extraits. En cherchant vite, nous n'avons trouvé nulle part la part de chaque explication, scribe par scribe.

Pour préparer l'épreuve, le programme n'a utilisé aucun vrai premier mot de ligne. La preuve : si on remplace ces mots par d'autres, ses faux livres ne changent pas. Nous n'avons ni compté ni regardé nous-mêmes ce qui suit ces trois signes en tête de ligne. Nous n'en connaissons que les chiffres et les exemples cités dans ces travaux. Les fichiers de l'étude 84 contiennent un compte voisin du nôtre : nous ne nous en sommes pas servis.

## Ce qu'on attend

*Oui* ou *surtout* à *ajouté*, et *non* à *changé*, chez les trois scribes. Pour *déjà ainsi*, *oui* ou *indécis*.

Si *ajouté* reçoit *non* chez un scribe, nous aurons eu tort : l'ajout y fait moins d'un tiers du surplus, sans compter de possibles ajouts devant `a`, `k`, `t` ou `o`. S'il reste *indécis*, l'épreuve n'aura pas tranché.

## Un tableau en plus, sans réponse

**Devant quels mots ?** Combien de mots en `ch`, en `a` ou en `o` manquent en tête de ligne, et combien se retrouvent dans la part lue *ajouté* ? Si le scribe a ajouté ces signes, les deux comptes devraient se ressembler.

Si *ajouté* reçoit *non*, nous donnerons à côté ce compte pour les mots en `a`, `k` et `t` réunis. S'il en manque sans qu'on les retrouve, trois causes sont possibles : l'épreuve a pris ces ajouts pour autre chose, le premier signe de ces mots a été changé, ou le scribe les évitait à cet endroit.

## Ce que la réponse ne dira pas

- **Qui a ajouté le signe, et comment.** Une marque du scribe, un ornement, un mot d'un seul signe collé au suivant, comme « et » en hébreu, ou le dernier signe d'un mot coupé au bout de la ligne d'avant donneraient la même chose.
- **Si le signe a été ajouté en tête, ou omis ailleurs.** L'épreuve compare deux endroits, sans savoir lequel a changé.
- **Si le scribe ajoutait le signe en écrivant**, ou prenait ces mots dans une liste réservée au début des lignes.
- **Pourquoi ces trois signes**, et pourquoi à cet endroit.
- **Ce que veulent dire ces mots.**

La règle 4 gardera trois preuves sur quatre, quelle que soit la réponse, et la troisième reste à confirmer. La quatrième demande d'écarter toutes les autres explications.

## La suite

1. Lancer les deux programmes. S'ils s'accordent, on garde la réponse. Sinon, on cherchera l'erreur et on publiera les deux.
2. Publier le résultat, quel qu'il soit, et mettre à jour la page des règles. Elle donnera, pour chaque scribe, les trois réponses telles quelles, *indécis* compris, la part lue dans chaque transcription et les réserves du tableau plus haut. Les questions 2 et 3 resteront dans le rapport.

Ce texte fait foi, avec la [méthode en anglais](METHODS.md) pour les détails, les travaux antérieurs et les sources.

Protocole et programmes : Claude d'Anthropic, assistant IA. D'autres instances de Claude ont critiqué le plan, le premier programme et ces textes. D'autres encore ont écrit le second programme sans voir le premier. Elles n'avaient que la méthode et une copie du manuscrit où les premiers mots des lignes étaient remplacés. Aucun humain n'a relu ces textes. Tout changement ultérieur sera signalé ici.
