# Protocole · En bout de ligne, `m` et `g` : un mot à sa place, ou un mot tout prêt ?

24 décembre 2026. Publié **avant** le calcul. [Programme](fin.py) · [Second programme](recompte.py) · [Scribes simulés](ETALONNAGE.json) · [Méthode, en anglais](METHODS.md)

## La question

`m` et `g` nomment ici deux signes du manuscrit, pas deux sons. Selon le scribe, ils ferment 14 à 30 % des lignes, sans compter la dernière de chaque paragraphe. À l’intérieur des lignes, ils ferment moins de 2 % des mots ([règle 5](../../docs/REGLES_DES_SCRIBES.md#5-m-et-g-viennent-surtout-en-bout-de-ligne)). Que faisait le scribe en arrivant au bout ?

|Explication|Ce qu’il faisait|Exemple inventé|
|---|---|---|
|**fin changée**|il écrivait le mot qui devait venir, et n’en changeait que la fin|`okar` devient `okam`|
|**mot pris**|il finissait la ligne par un mot tout prêt en `m` ou `g`, sans regarder s’il allait bien là|`dam`, quel que soit le mot attendu|
|**mot voulu là**|il écrivait un mot en `m` ou `g` choisi pour cette place, ou demandé par le texte|`okam`, tel quel|

L’épreuve peut séparer *mot pris* des deux autres. Elle ne pourra pas prouver *fin changée* : un *mot voulu là* peut donner la même réponse.

## L’idée : regarder le premier signe

Dans ce manuscrit, deux choses orientent le premier signe d’un mot :

- **le mot d’avant.** Après un mot en `y`, par exemple, le suivant commence souvent par `q` (règle 2) ;
- **la page.** Chaque page a ses premiers signes préférés.

Si le scribe n’a touché qu’à la fin du mot, le premier signe doit suivre ces deux habitudes, comme à l’intérieur des lignes. S’il a pris un mot tout prêt, sans regarder, ce signe ne les suit plus.

## Deux questions

**1. Le mot est-il à sa place ?** C’est la question principale. On a deux **indices** : le mot d’avant et la page. Pour chacun, on calcule la **part du lien**, c’est-à-dire ce qui reste de l’habitude au bout de la ligne. À 100, le premier signe la suit aussi bien qu’à l’intérieur des lignes. À 0, il ne la suit pas du tout. Au-dessus de 100, il la suit mieux encore. Sous 0, il va à rebours.

**2. Si la fin a changé, qu’est-ce que `am` a remplacé ?** D’après des comptes déjà publiés, environ sept de ces mots sur dix finissent par `am`. Ôtons cette fin. Que reste-t-il ?

|Ce qui reste|Exemple inventé|Alors|
|---|---|---|
|***r, l ou n*** : le début d’un mot en `ar`, `al` ou `ain`|`ok`, comme dans `okar`|`m` remplace `r`, `l` ou `n`, ou le mot était déjà en `am`|
|***y*** : un mot en `y`, sans son `y`|`ched`, comme dans `chedy`|`am` remplace `y`|
|***mot entier***|`chol`|`am`, ou `dam`, a été ajouté|
|***autre*** : un mot sans sa fin, ou coupé en route|`qok`, comme dans `qokeedy`|`am` remplace autre chose|

Pour chaque scribe, on cherche quel mélange de ces quatre cas explique le mieux ce qui reste. On compare avec les mots de l’intérieur des lignes, sur ses autres feuilles. (Une feuille, pliée en deux, porte en général quatre pages.) Si la question 1 répond *mot pris*, la question 2 dira seulement à quoi ressemblent ces mots.

## Les lignes étudiées

Lisa Fagin Davis distingue cinq scribes d’après leur écriture. On réunit les scribes 1, 2 et 3, puis on les prend un par un. Les 4 et 5 n’ont que quelques dizaines de lignes.

|Scribe|1|2|3|
|---|---:|---:|---:|
|Lignes étudiées|966|788|607|
|Terminées par `m` ou `g`, environ|130|120|185|
|Feuilles pliées|27|12|8|

On laisse de côté la première et la dernière ligne de chaque paragraphe, et les lignes de moins de trois mots. De la dernière ligne, on garde seulement les mots de l’intérieur, comme mots ordinaires. Nous lisons deux transcriptions modernes du manuscrit, ZL et IT, faites signe par signe. Ces nombres viennent de ZL ; ceux de la deuxième ligne sont estimés d’après l’[étude 163](../2026-12-22-regles-des-scribes/RAPPORT.md).

## La décision, fixée d’avance

On refait le calcul en ôtant une feuille pliée à la fois. On en tire une **fourchette**, ou marge d’erreur : de combien le résultat pourrait bouger avec d’autres feuilles.

|Question|Réponse|Toute la fourchette est|
|---|---|---|
|1|*à sa place*|au-dessus de 50 : plus de la moitié du lien est gardée|
|1|*pas à sa place*|sous 50|
|2|*surtout*|au-dessus de la moitié de ces mots|
|2|*oui*|au-dessus du tiers|
|2|*non*|sous le tiers|
|1 et 2|*indécis*|autre cas : on ne peut pas dire|

- **Dans les deux transcriptions.** La condition doit être remplie dans ZL et dans IT.
- **Une vérification.** ZL signale des espaces douteux entre les mots ; IT, non. On refait le calcul dans ZL sans les mots qui en touchent un. S’il dit le contraire, la réponse devient *indécis*.
- **Un garde-fou.** On calcule aussi la part du lien des autres derniers mots de ligne, qui ne finissent ni par `m` ni par `g`. Si elle n’est pas au-dessus de 50, tout le bout de la ligne s’écarte des habitudes, pas seulement les mots en `m` ou `g`. Alors *pas à sa place* devient *indécis*, et nous dirons pourquoi.

Les deux indices de la question 1 se lisent ensemble. « Nettement » s’ajoute à la réponse et veut dire : toute la fourchette, dans ZL et dans IT.

|Mot d’avant|Page|Lecture|
|---|---|---|
|*à sa place*|*à sa place*|**mot à sa place** : fin changée, ou mot voulu là. Moins de la moitié de ces mots, environ, ont pu être pris sans regarder|
|nettement au-dessus de 100|nettement au-dessus de 100|**mot choisi pour sa place** : il y va mieux qu’un mot ordinaire. Plutôt un mot voulu là|
|*à sa place*|*pas à sa place*|**mot accordé à son voisin** : choisi pour aller avec lui|
|*pas à sa place*|*à sa place*|**mot de la page**, mis là sans égard au voisin (ou à rebours de lui, si sa part est nettement sous 0)|
|*pas à sa place*|*pas à sa place*|**mot pris** : un mot tout prêt devient l’explication la plus simple|
|nettement sous 0|*pas à sa place*|**mot à part** : ces mots suivent une règle à eux|

Une exception : si les autres derniers mots de ligne sont eux aussi nettement au-dessus de 100, avec les deux indices, c’est tout le bout de la ligne qui est mieux placé que le reste. *Mot choisi pour sa place* devient alors *mot à sa place*, et nous le dirons.

Si l’un des deux est *indécis*, plusieurs lignes de ce tableau restent possibles, et nous dirons lesquelles. Si un scribe pris seul reçoit la réponse contraire de celle des trois réunis, la réponse commune ne vaut pas pour lui. S’il reste *indécis*, elle ne dit rien de lui.

## Ce qu’on attend

- **Question 1 :** *mot à sa place*, pour les trois scribes réunis. Dès que l’un des deux indices dit *pas à sa place*, nous aurons eu tort, même si l’autre est *indécis*. *Mot choisi pour sa place* n’est pas ce que nous attendons : la fin changée deviendrait moins probable. *Indécis*, sans aucun *pas à sa place*, ne nous donnerait ni raison ni tort.
- **Question 2 :** *oui* ou *surtout* pour *r, l ou n*, chez chacun des trois. Un *non* chez l’un d’eux nous donnerait tort ; un *indécis*, ni raison ni tort. Un *oui* partout ne suffirait pas à prouver que la fin a changé : des mots tout prêts en `am` donneraient la même chose.

## Ce que la réponse ne dira pas

- **Que la fin a forcément changé.** *Mot à sa place* écarte, pour plus de la moitié de ces mots environ, un mot pris sans regarder. Restent une fin changée, un mot en `m` choisi avec soin parmi quelques-uns, un texte qui voulait là un tel mot ou, moins probable, une ligne coupée exprès après lui.
- **Qu’un mot *pris* l’était forcément.** On ne regarde que le premier signe. *Mot pris* veut dire qu’il n’est pas celui qu’on attend là. Un mot raccourci ou allongé par la fin est lu *à sa place* ; si c’est son début qui a changé, il est lu *pas à sa place*.
- **Ce qu’a fait le voisin.** Si la fin du mot d’avant changeait aussi, si un mot était sauté, ou si le dernier mot récrivait celui d’avant avec une autre fin, on pourrait lire *mot de la page* à tort. Si un espace coupait le dernier mot en deux, ce serait *mot accordé à son voisin*.
- **Si tous ces mots ont la même histoire.** *À sa place* veut dire « plus de la moitié du lien » : un quart de ces mots, ou tous ceux du scribe 1, ont pu être pris pour finir la ligne. À l’inverse, *pas à sa place* n’exclut pas des fins changées.
- **Qui l’a fait** (le scribe, ou l’auteur d’un modèle recopié ligne pour ligne) **et pourquoi**, ni si ces mots veulent dire quelque chose.

Quelle que soit la réponse, la règle 5 ne sera pas encore prouvée. Il lui manquera la quatrième [preuve](../../docs/REGLES_DES_SCRIBES.md) : avoir écarté toutes les autres explications. Et la troisième reste à confirmer.

## L’épreuve peut-elle trancher ?

Nous l’avons essayée sur de faux livres, écrits par un programme, où l’on sait ce que fait le scribe : 40 livres par geste. Pour chaque ligne, on tire au hasard un vrai mot de l’intérieur, et on fait comme s’il était le dernier. Il garde son vrai voisin et sa vraie page. Puis le faux scribe fait son geste. Voici ce que l’épreuve conclut pour les trois scribes réunis, en % de ces 40 livres. Le reste du temps, elle dit *indécis*, ou parfois *mot à part* (8 fois sur 100 au plus).

|Ce que fait le faux scribe|L’épreuve conclut, en %|
|---|---|
|seule la fin change (13 façons)|*mot à sa place* 92 à 100|
|mot tout prêt, ou inventé (5 façons)|*mot pris* 62 à 90|
|un autre mot de la page, dont la fin change|*mot de la page* 100|
|un autre mot qui va avec son voisin, dont la fin change|*mot accordé à son voisin* 85|
|¾ fin changée, ¼ mot pris|*mot à sa place* 52|
|moitié fin changée, moitié mot pris|*mot à sa place* 2|
|¼ fin changée, ¾ mot pris|*mot pris* 15|

- **Deux ruses la trompent.** Un scribe qui garde le mieux placé de trois mots tout prêts ne change aucune fin. Il se lit pourtant *mot à sa place* 30 fois sur 100, et *mot choisi pour sa place* 70 fois. Un scribe qui change la fin, mais ajoute aussi un signe devant, se lit *mot pris* 92 fois sur 100. Une troisième ruse est reconnue : `am` après un mot en `y`, `dam` ailleurs, se lit *mot à part* 98 fois sur 100.
- **Ces ruses mises à part, et si les trois scribes font le même geste**, une fin changée n’a jamais été lue *mot pris*, ni un mot tout prêt *mot à sa place*, en 40 essais par geste. Quand l’épreuve ne trouve pas, elle dit *indécis*. Un *mot à part* peut sortir par hasard, jusqu’à 8 fois sur 100.
- **Ses points faibles.** Elle trouve moins souvent la bonne réponse si le scribe ne changeait que les mots en `dy` (75 fois sur 100), ceux en `ol` et `or` (22) ou ceux en `edy` (5). De même s’il répétait un mot tout prêt sur toute la page (22), ou prenait ses mots tout prêts sur la même feuille (lu alors *mot de la page* 18 fois, jamais *mot pris*). Elle ne la trouve jamais si tous ces mots commencent par le même signe : il n’y a alors rien à comparer.
- **Un scribe à la fois, elle dit souvent *indécis*** : 48 à 100 fois sur 100 quand seule la fin change, ou quand le mot est tout prêt, car il faut deux indices nets. Mais celui qui garde le mieux placé de trois mots tout prêts s’y lit *mot à sa place* 70 à 85 fois sur 100.
- **Un scribe peut différer des autres.** Si un seul prenait des mots tout prêts, les trois réunis donneraient encore *mot à sa place* 32, 8 ou 2 fois sur 100, selon que c’est le 1, le 2 ou le 3.
- **Essayée sur d’autres vrais mots**, les quelque 200 mots en `m` ou `g` de l’intérieur des lignes, elle dit *à sa place* avec le mot d’avant et *indécis* avec la page. Ce n’est pas la réponse cherchée : ces mots ne sont pas au bout de la ligne. Mais on voit qu’un mot en `m` peut être à sa place sans qu’on ait changé sa fin.
- **Question 2 : elle reconnaît presque toujours les quatre cas du tableau, s’ils sont seuls.** À parts égales, ils restent souvent *indécis*. Et elle peut se tromper si `am` remplaçait `dy`, `ol` ou `or` : pour `dy`, elle dit *y* jusqu’à 28 fois sur 100.

## Ce qui change depuis l’annonce

La page des règles annonçait une autre épreuve : ôter la fin de ces mots, et voir à quels mots de l’intérieur ils ressemblent. Elle ne pouvait pas répondre. À l’intérieur des lignes, les mots en `am` sans leur fin ressemblent déjà aux mots en `ar`, `al` ou `ain` sans la leur. La question 1 regarde donc la place du mot, et non sa forme.

## Ce qu’on savait déjà

- **Toutes ces pages ont déjà été étudiées.** Seul le compte de la question 1 est nouveau : ce n’est pas une vérification sur des pages neuves.
- **La question 2 a déjà été essayée, sans réponse claire.** Un [travail proposé à ce projet](https://github.com/alxbouchard/voynich-research/pull/41), pas encore accepté, a comparé le début des mots en `am` du bout des lignes à celui des mots en `al`, `ar` et `ain`, sur une partie du livre et tous scribes mêlés. `al` venait en tête : 57 à 67 %. Mais alors, `al` devrait manquer au bout des lignes. Or ce sont plutôt `ain` et `ar` qui y manquent. L’auteur n’a donc pas conclu. Son mélange ne prévoyait ni les mots en `y`, ni les mots entiers, ni les mots coupés. (Un autre de ses comptes ne montre pas que `m` marque un mot coupé en deux.)
- **`m` seul n’a pas été ajouté derrière un mot entier.** Sans lui, la plupart de ces mots finiraient par `a`, comme un mot sur 800 seulement. Mais `am` a pu être ajouté.
- **Deux essais anciens n’ont pas tranché** : [deviner le mot d’avant](../2026-11-18-dam-en-fin-de-ligne/voisin/RAPPORT.md) à partir du mot en `m`, et [annoncer un `m`](../2026-11-18-dam-en-fin-de-ligne/photo/RAPPORT.md) au bout de la ligne.
- **D’autres y ont pensé avant nous.** Jorge Stolfi voyait dans `m` un `iin` abrégé. Claire Bowern et Luke Lindemann rapprochent `dam` de `daiin`. Les programmes de Torsten Timm changent `ol` en `om` et `ar` en `am` au bout de la ligne. Nous n’avons lu que des extraits de ces travaux. En cherchant vite, nous n’avons trouvé personne qui ait compté si ces mots sont à leur place.

**Ce que nous avons vu.** Pour préparer l’épreuve, nous n’avons rien compté ni regardé de ce qui précède `m` ou `g` dans les vrais bouts de ligne, ni de leur lien avec le mot d’avant ou la page. Nous n’en connaissons que des chiffres et des exemples déjà publiés, cités ici ou dans la [méthode](METHODS.md). Pendant ces mêmes heures, nous avons vérifié un article sur un autre sujet, qui donne sa propre lecture de quelques-uns de ces mots, en d’autres lettres. Rien n’en a servi ici. Les faux livres n’utilisent aucun vrai dernier mot : si on les remplace tous par d’autres, ces livres ne changent pas.

## Des comptes en plus

Nous publierons aussi des comptes qui ne décident rien, par exemple les derniers mots les plus fréquents, et les fins de mots selon leur place dans la ligne. La liste est fixée dans la [méthode](METHODS.md).

## La suite

1. Lancer les deux programmes. S’ils s’accordent, on garde la réponse. Sinon, on cherchera l’erreur et on publiera les deux.
2. Publier le résultat, quel qu’il soit, et mettre à jour la page des règles.

Ce texte fait foi, avec la [méthode en anglais](METHODS.md) pour les détails, les travaux antérieurs et les sources.

Protocole et programmes : Claude d’Anthropic, assistant IA. D’autres instances de Claude les ont critiqués, et la mesure a été corrigée trois fois avant d’être publiée. Une autre a écrit le second programme d’après la méthode seule, sans voir le premier ni un seul vrai dernier mot. Aucun humain n’a relu ces textes. Tout changement ultérieur sera signalé ici.
