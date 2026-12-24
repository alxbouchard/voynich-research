# Protocole · `p` et `f` vont-ils là où il y a de la place au-dessus ?

24 décembre 2026. Publié **avant** le calcul. [Programme](dessus.py) · [Second programme](recompte.py) · [Scribes simulés](ETALONNAGE.json) · [Méthode, en anglais](METHODS.md)

## La question

`p` et `f` nomment deux grandes lettres du manuscrit, pas des sons. Elles se pressent dans la première ligne des paragraphes : 17 à 21 % des mots en ont une, contre 1 % dans les autres lignes ([règle 8](../../docs/REGLES_DES_SCRIBES.md#8-p-et-f-se-concentrent-dans-la-première-ligne)). Pourquoi là ?

L'explication la plus simple est **la place**. Au-dessus d'un paragraphe il reste souvent du blanc, et le scribe peut y faire monter de hautes lettres. L'idée n'est pas neuve : dès 1951, John Tiltman voyait ces lettres dans les lignes du haut des paragraphes, là où il y a un peu plus de place. Chez le scribe 3, dans le dernier cahier, elles sont en effet deux fois plus fréquentes là où rien n'est écrit juste au-dessus ([étude 146](../2026-12-15-blanc-au-dessus/RAPPORT.md)). Nous n'avons trouvé aucune mesure chez les scribes 1 et 2.

## La mesure

La **place** au-dessus d'une lettre est l'écart entre sa ligne et celle du dessus, moins la queue de `y`, de `q` ou de `m` qui descend là. On la compte en interlignes ordinaires de la page. Elle s'arrête à 2, et vaut 2 quand rien n'est écrit au-dessus : au-delà, chez le scribe 3, plus de place ne change rien.

`p` et `f` ont-ils plus de place au-dessus d'eux que `k` et `t`, les deux autres grandes lettres ? Ils montent déjà plus haut : de 11 % chez le scribe 3, à place égale. On compare toujours des lettres de la **même ligne**. Un paragraphe commencé plus bas ou une page aérée ne créent donc pas d'écart.

Reste un piège : `p` et `f` pourraient préférer la droite de la ligne, là où la ligne du dessus est souvent déjà finie. On refait donc le calcul en plaçant la même ligne **sous le texte d'un autre paragraphe** (à la question 2, sous une autre ligne de la page). On retire ce qu'il donne. Ce qui reste est le **surplus**. Une simple habitude de position ne devrait pas en laisser.

*Exemple.* Chez le scribe 3, `p` et `f` ont 31 centièmes d'interligne de plus que `k` et `t`. Sous le texte d'un autre paragraphe, ils en ont encore 15. Le surplus est de 16.

Une ligne ne peut répondre que si la place y change d'une grande lettre à l'autre. Les autres ne comptent pas.

## Cinq questions

- **1. Dans la première ligne**, `p` et `f` vont-ils là où il y a de la place ? Scribes 1 et 2. C'est la question principale.
- **1 bis.** Et si l'on ne garde que les lettres écrites sous du texte ? Cela peut aider à savoir si c'est la place qui compte, ou seulement le fait de n'avoir rien au-dessus. Scribe 2.
- **2. Dans les autres lignes**, sous du texte, y vont-ils aussi ? Scribes 2 et 3.
- **3. La place au-dessus de la lettre suffit-elle** à expliquer que `p` et `f` soient si rares dans les autres lignes ? On compare, à place égale, la première ligne et les autres. Scribe 3.
- **4. Le mot change-t-il, ou seulement la forme de la lettre ?** Scribes 1 et 2 réunis.
- **4 a.** Les mots en `k`, `t`, `p` ou `f` devant `ch` ou `sh` vont-ils là où il y a de la place, quelle que soit la lettre ?
- **4 b.** Là où il y a de la place, les mots en `kch` et `tch` manquent-ils ? Ce serait le cas si `p` n'était qu'un `k` écrit plus haut quand la place le permet.
- **5. La même lettre monte-t-elle plus haut** là où il y a de la place ? Scribes 1 et 2.

D'après nos essais, une réponse serait trop rare, ou trop souvent fausse, pour le scribe 1 à la question 2 et pour les scribes 1 et 2 à la question 3. Nous donnerons ces chiffres sans en tirer de réponse.

|Scribe|1|2|3|
|---|---:|---:|---:|
|Premières lignes|102|95|259|
|où la place change|29|77|254|
|Autres lignes|1 197|931|896|
|où la place change|572|762|754|
|Feuilles pliées, au plus|27|12|8|

On laisse de côté le premier mot de chaque ligne, la première ligne des pages, qui n'a rien au-dessus, et les lignes dont on ne sait pas si elles ouvrent un paragraphe. La [carte de Ryan Allen](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md) situe les mots sur les photos.

## La décision, fixée d'avance

On refait le calcul 10 000 fois avec des feuilles pliées (quatre pages en général) tirées au sort. La **fourchette**, ou marge d'erreur, contient 95 de ces résultats sur 100, ceux du milieu.

|Réponse|Condition, sauf à la question 3|
|---|---|
|*oui*|la fourchette est toute au-dessus de 0, et des lignes du dessus prises au hasard donnent autant d'écart moins de 25 fois sur 1 000|
|*non*|la fourchette est toute sous la moitié de ce qu'on attend d'un scribe qui suit la place comme le 3 dans ses premières lignes|
|*indécis*|tous les autres cas|

|Réponse à la question 3|Condition|
|---|---|
|*la place de la lettre ne suffit pas*|à place égale, `p` et `f` sont plus de 4 fois aussi fréquents dans la première ligne que dans les autres, sur toute la fourchette|
|*la place de la lettre pourrait suffire*|ils sont moins de 5 fois aussi fréquents, sur toute la fourchette|
|*indécis*|tous les autres cas|

Les conditions se lisent de haut en bas : la première remplie l'emporte. Pourquoi 4 et 5, et non 1 ? Notre mesure de la place est un peu grossière. Même à place égale, un scribe qui ne suivrait que la place paraîtrait donc mettre 2,2 à 3,2 fois plus de `p` et `f` dans la première ligne.

- **Question 1 :** pour un *oui*, la condition des 25 fois sur 1 000 doit tenir aussi quand on ne prend que les lignes du dessus de la même feuille pliée. Sinon, une habitude propre à quelques feuilles pourrait tromper.
- **Question 4 b :** la moitié se compte par rapport à un scribe chez qui seule la forme de la lettre suit la place.
- **Deux transcriptions, ZL et IT, recopient le manuscrit signe par signe. Elles doivent donner la même réponse.** Sinon, c'est *indécis*. IT reprend ici les lignes et les positions de ZL : leur accord protège contre une lettre mal lue, pas contre une ligne mal placée. La question 5 n'utilise que ZL, car la hauteur vient de la carte.
- ***Non* ne veut pas dire que la place ne joue pas.** D'une lettre à l'autre, elle joue au moins deux fois moins que dans les premières lignes du scribe 3. Le scribe peut se contenter de moins de place, ou juger celle de toute la ligne. À la question 4 b, *non* dit seulement que changer la forme de la lettre ne suffit pas.
- **Le contrôle.** Sur les pages du scribe 3 déjà étudiées, l'épreuve doit répondre *oui*. Sinon, rien d'autre n'est calculé.
- Limites, choix des lignes et transcriptions ne changeront plus.

Les phrases sont fixées aussi :

|Question 1|Question 1 bis|Ce qu'on écrira|
|---|---|---|
|*oui*|*oui*|la place compte, même sous du texte|
|*oui*|*non*|`p` et `f` vont là où rien n'est écrit juste au-dessus ; rien ne montre que la quantité de place compte|
|*oui*|*indécis*|c'est la place, ou le fait de n'avoir rien au-dessus : on ne sait pas lequel|

Le scribe 1 a trop peu de lignes pour la question 1 bis : chez lui, un *oui* se lira comme à la dernière ligne de ce tableau. Sans *oui* à la question 1, la question 1 bis ne compte pas.

## L'épreuve peut-elle trancher ?

Des programmes imitent les scribes, aux vraies places de leurs grandes lettres. Voici combien de fois sur 100 l'épreuve répond *oui* quand la place ne compte pas, compte deux fois moins que chez le scribe 3, ou compte autant.

|Question et scribe|Nulle|Moitié|Égale|
|---|---:|---:|---:|
|1. Première ligne, scribe 1|0 à 5|15|32|
|1. Première ligne, scribe 2|0 à 2|49|97|
|1 bis. Sous le texte seulement, scribe 2|1 à 5|19|46|
|2. Autres lignes, scribe 2|1 à 3|14|42|
|2. Autres lignes, scribe 3|0 à 2|18|52|
|4 a. Les mots, scribes 1 et 2|0 à 3|30|78|
|5. La hauteur, scribe 1|1|18|51|
|5. La hauteur, scribe 2|2|22|74|

- **C'est le scribe 2 qui peut répondre.** Chez le scribe 1, la place ne change que dans 29 premières lignes : même s'il fait comme le 3, l'épreuve restera le plus souvent *indécise*. *Indécis* n'est donc pas un indice contre la place. Et chez lui, un *oui* serait moins sûr : dans les pires habitudes essayées, il sortirait à tort 9 à 15 fois sur 100, contre 4 chez le scribe 2.
- **Pourquoi une question 1 bis ?** Un scribe qui regarderait seulement s'il y a du texte au-dessus, sans regarder combien de place il reste, obtiendrait souvent *oui* à la question 1 : 19 fois sur 100 chez le scribe 1, 52 chez le 2. Sous le texte seulement, il ne l'obtiendrait que 2 fois.
- **Question 3.** Si la place de la lettre suffit, l'épreuve le dira 64 à 84 fois sur 100, et dira à tort le contraire au plus 5 fois. Si elle ne suffit pas, l'épreuve ne le verra que 34 fois sur 100. Et si notre mesure se trompe d'un quart de plus que nous le pensons, *ne suffit pas* ne prouvera plus rien.
- **Question 4 b.** Si changer la forme de la lettre suffit, l'épreuve le verra 37 fois sur 100. Si cela ne suffit pas, comme chez le scribe 3, elle répondra *non* 49 fois sur 100.
- **Dix réponses, donc un *oui* de trop est possible.** Un *oui* isolé aux questions 2, 4 ou 5 serait un indice faible.

## Ce qu'on savait déjà

- **Nous avons déjà regardé les premières lignes du scribe 3 dans le dernier cahier.** Elles ont servi à régler la mesure. Son *oui* contrôle le programme, il ne prouve rien de plus.
- **Ces mêmes pages donnent un indice pour la question 3.** Si chaque place amenait autant de `p` et `f` que dans les premières lignes de ces pages, les autres lignes du scribe 3 en auraient environ 190 (de 93 à 332). Elles en ont environ 75. L'erreur de notre mesure pourrait suffire à expliquer cet écart.
- **L'écart entre deux paragraphes est plus grand qu'entre deux lignes ordinaires** : 2,20, 1,55 et 1,20 fois, chez les scribes 1, 2 et 3. Nous l'avons mesuré en préparant l'épreuve.
- **Deux fuites.** Nos premières copies d'essai, aux mots mélangés, étaient mal faites.
  - Les hauteurs n'étaient pas mélangées. Nous avons vu que les grandes lettres, toutes ensemble, montent plus haut là où il y a de la place, chez les scribes 1 et 2. **La question 5 n'est donc plus une prédiction.**
  - Des mots rares étaient restés à leur place. Ces copies gardaient un petit surplus chez le scribe 1, 1,7 centième en moyenne. Cela laisse deviner un surplus au-dessus de 0. Depuis, des critiques nous ont fait durcir la règle deux fois : un *oui* est devenu plus rare, vrai ou faux.
- **Où commence un paragraphe ? Ce sont les transcripteurs qui en décident**, parfois d'après l'espace ou la présence de `p` et `f`. Cela peut gonfler la règle 8, mais guère créer un surplus à l'intérieur d'une ligne.

À part cela, nous n'avons ni calculé ni regardé où vont `p` et `f` selon la place, ni chez les scribes 1 et 2, ni dans les autres lignes du 3.

## Ce qu'on attend

*Oui* à la question 1 chez le scribe 2, avec à peu près le même surplus devant `ch` et ailleurs, comme chez le scribe 3 (12 et 13). Mais il y aura trop peu de lignes pour vérifier ce dernier point. Chez le scribe 1, un surplus au-dessus de 0, mais sans doute *indécis*. À la question 3, *la place de la lettre pourrait suffire*, ou *indécis*. À la question 4, *oui* pour a et *non* pour b, comme chez le scribe 3. *Oui* à la question 5. Aux questions 1 bis et 2, nous ne savons pas.

## Ce que la réponse ne dira pas

- **Pourquoi le scribe profite de la place** : par commodité, pour orner, ou par usage. Au Moyen Âge, des copistes allongeaient aussi les lettres de la première ligne de la page.
- **S'il y a au-dessus un blanc ou un dessin.** La carte ne montre pas les dessins.
- **Si le scribe regarde la place de la lettre ou celle de toute la ligne.**
- **Que `p` n'est pas un `k` plus haut.** La question 4 dit seulement si changer la forme de la lettre suffit. Si elle ne suffit pas, le scribe a choisi un autre mot, ou seulement ajouté un `p` devant `ch` : on ne saura pas lequel.
- **Le sens du texte.** Que le mot change avec la place ne dit pas s'il en a un.
- **La règle 8 gardera trois preuves sur quatre**, quelle que soit la réponse. La quatrième demande d'écarter toutes les autres explications.

## La suite

1. Lancer les deux programmes. S'ils s'accordent, on garde la réponse du premier. Sinon, on cherchera l'erreur et on publiera les deux. Si une réponse ne change que parce que le tirage au sort fait passer un chiffre d'un côté à l'autre d'une limite, celle du premier compte, et nous le dirons.
2. Publier le résultat, quel qu'il soit, et mettre à jour la page des règles. Elle nommera les scribes chez qui la réponse est *oui*. Sans *oui*, elle ne parlera de la place que pour le scribe 3.

Ce texte fait foi, avec la [méthode en anglais](METHODS.md) pour les détails, les travaux antérieurs et les sources.

Protocole et programmes : Claude d'Anthropic, assistant IA. D'autres instances de Claude ont écrit le second programme d'après la méthode seule, et critiqué le plan et le premier programme. Aucun humain n'a relu ces textes. Tout changement ultérieur sera signalé ici.
