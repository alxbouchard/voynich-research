# Protocole · La recette : quelques gestes simples suffisent-ils pour écrire comme les scribes ?

25 décembre 2026. Publié **avant** d’ouvrir les feuilles fermées. [Programme](recette.py) · [Second programme](recompte.py) · [Essais](ESSAIS.json) · [Méthode, en anglais](METHODS.md) · [Les onze règles](../../docs/REGLES_DES_SCRIBES.md)

## La question

Le dépôt connaît onze règles d’écriture. Mais onze règles, c’est une liste, pas une explication. Nous avons donc écrit un **scribe imaginaire**. Il ne connaît que quelques gestes. Combien des onze règles retrouve-t-il, et lesquelles sans qu’on les lui dicte ?

## La recette

Il a devant lui une page vide, avec ses lignes, ses dessins et ses paragraphes. Il prend ses mots parmi ceux de la même feuille. Puis :

1. **Sa main enchaîne.** Il choisit chaque mot pour que son premier signe suive bien le dernier signe écrit, comme à l’intérieur d’un mot. Devant un mot en `o`, il glisse souvent un `q`, surtout après `y`. S’il n’y a rien juste à gauche, il choisit librement.
2. **Il habille la marge.** Au début d’une ligne, il ajoute plus d’une fois sur deux un petit signe : `q`, `d`, `y` ou `s`. Deux fois sur trois, il regarde le signe du dessus : il ne le répète pas, et ne met pas `q` sous un **signe long** (`q`, `y`, `t`, `k`, `p`, `f`), seulement sous un **signe court** (`o`, `d`, `s`, `ch`, `sh`).
3. **Il marque le bout.** Quand la ligne est pleine, il finit parfois par `m`.
4. **Il annonce le paragraphe.** Il met une grande lettre devant le premier mot. Sur la première ligne, `k` et `t` deviennent parfois `p` ou `f`.

Sept nombres règlent ces gestes. Ce sont **les mêmes pour tous les scribes** : la moyenne de ce qu’on compte chez les scribes 1 et 2, sur la moitié de leurs feuilles.

**Ce qu’on lui dicte** : la forme des mots (règle 1), les petits signes (4), `m` (5), ne pas répéter le signe du dessus (6), la grande lettre (7), `p` et `f` (8). **Ce qu’on ne lui dicte pas** : l’accord entre deux mots (2), sauf le `q` après `y` ; son arrêt au bout de la ligne (3) ; les fins de paragraphe (9) ; les mots seuls près des dessins (10) ; l’ordre des débuts (11), sauf la place de `q`.

## Feuilles d’étude, feuilles fermées

Tout a été réglé sur 13 feuilles du scribe 1 et 6 du scribe 2. **Restent fermées** : leurs 14 et 6 autres feuilles, et les 8 du scribe 3. Les scribes 4 et 5 ne servent qu’à l’épreuve B.

En cherchant la recette, nous avons vu deux choses nouvelles. Ce sont elles qu’il faut éprouver.

## Épreuve A · L’accord entre deux mots vient-il des habitudes du mot ?

Deux couples de mots voisins, on cache qui suit qui (règle 2). Pour les retrouver, on n’utilise que les habitudes **à l’intérieur** des mots : après `r` vient volontiers `a`, après `l` vient volontiers `sh`. Sur les feuilles d’étude, cela suffit à faire **64 %** du chemin que font les vrais raccords.

- ***Oui*** : au moins la moitié du chemin, et sûrement plus d’un quart. L’accord n’est pas une règle à part : la même habitude passe par-dessus le blanc.
- ***Non*** : sûrement moins de la moitié. L’accord entre les mots a ses propres habitudes.
- ***Indécis*** : dans les autres cas, ou si ZL et IT ne disent pas la même chose.

Sur 100 livres écrits par la recette, l’épreuve répond *oui* 100 fois. Si l’on change les habitudes, sans affaiblir l’accord, elle répond *non* 100 fois. La même mesure donne 52 % dans une prose latine, 46 % dans un poème latin et 9 % chez Dante : un *oui* ne dirait donc rien sur la langue.

## Épreuve B · `q` ouvre-t-il une ligne surtout sous un signe court ?

Sur les feuilles d’étude des scribes 1 et 2, `q` ouvre 29 et 43 lignes sur 100 sous un signe court, 4 et 16 sous un signe long. On ne compte pas les lignes placées sous un `q` : on savait déjà qu’il y revient peu (règle 6).

On compare avec le hasard, en redistribuant les débuts de ligne dans chaque page.

- ***Oui*** : l’écart est rare par hasard (au plus 5 fois sur 100), et `q` est au moins deux fois plus rare sous un signe long.
- ***Non*** : `q` y est sûrement plus fréquent que cela.
- ***Indécis*** : dans les autres cas, ou si ZL et IT ne disent pas la même chose.

**Deux réponses séparées.**

- **Scribes 4 et 5 ensemble.** C’est la vraie prédiction : nous n’avons trouvé aucun compte de leurs débuts de ligne, sauf mêlés à ceux des autres. Ils n’ont que 98 couples de lignes, en comptant la grande lettre du paragraphe comme signe du dessus. Nous donnerons aussi le compte sans elle, car la deuxième ligne pourrait éviter `q` pour une autre raison. Avec si peu, l’épreuve répond *oui* 67 fois sur 100 si la règle existe, et 1 à 3 fois sur 100 si elle n’existe pas. *Indécis* reste donc possible.
- **Scribe 3**, sur ses lignes ordinaires. L’épreuve y est solide (97 *oui* sur 100 si la règle existe, 2 à 3 sinon), mais **pas neuve** : l’étude 174 a publié une partie de ces nombres, dont les passages entre `q` et `y`. Nous ne les avons pas rouverts.

## La note de la recette

Pour chaque règle et chaque scribe, on divise la force obtenue par celle du manuscrit. Entre une moitié et le double, la règle est **retrouvée**. Sinon elle est *trop faible*, *trop forte* ou *ratée*. La règle 3 est retrouvée si l’accord existe dans la ligne et disparaît à la suivante. *Contredite* veut dire que la recette suit une règle que ce scribe ne suit pas.

**Cette note n’est pas une prédiction** : les onze règles étaient connues. Elle dit seulement ce que ces gestes suffisent à produire.

Sur les feuilles d’étude, la recette retrouve toutes les règles mesurées, sauf deux. L’ordre des débuts (11) est quatre à cinq fois trop faible. Et le scribe 1 met `m` à la fin des paragraphes autant qu’ailleurs, ce que la recette ne sait pas faire (9).

## Ce que nous attendons

- **A** : *oui*.
- **B** : *oui* chez le scribe 3 ; *oui* ou *indécis* chez les scribes 4 et 5.
- **La note** : le scribe 3 demandera d’autres dosages. Il met `m` et `g` au moins deux fois plus souvent que les deux autres, et évite moins le signe du dessus. Les règles 5 et 9 devraient donc sortir trop faibles, et la 6 trop forte.

**Si A est *non***, le premier geste de la recette tombe : l’accord entre les mots est une règle à part. **Si B est *non***, ce geste avec `q` n’appartient qu’aux scribes 1 et 2.

## Ce que la réponse ne dira pas

- **Ni langue, ni sens, ni code.** Un texte qui a un sens peut suivre ces gestes, un texte sans aucun sens aussi.
- **Pas d’où viennent les mots.** La recette les prend dans le manuscrit.
- **Pas pourquoi `q` évite les signes longs.** Nous avons fait ces deux groupes **après** avoir vu les nombres, puis remarqué que les uns ont une queue ou une grande jambe, et pas les autres. Une gêne pour l’œil ou pour la plume est possible, rien ne la prouve.
- **Qu’une recette qui marche est celle des scribes.** D’autres gestes pourraient faire pareil.

## Déjà vus

- Les onze règles, chez les scribes 1, 2 et 3, sur toutes leurs feuilles. Les premiers signes de toutes les lignes des scribes 1 et 2, feuilles fermées comprises.
- Chez le scribe 3, la deuxième ligne des paragraphes ouverts par une grande lettre : 4 seulement sur 268 commencent par `q`. Nous l’avons vu en préparant une autre épreuve, abandonnée depuis. L’épreuve B ne compte pas ces lignes chez lui.
- [Une fiche publique](https://github.com/alxbouchard/voynich-research/issues/32#issuecomment-7885670170) donne les passages de `o` à `q` dans tout le livre. En ôtant ceux des scribes 1, 2 et 3, on devinerait une partie de la réponse pour les scribes 4 et 5. Nous ne l’avons pas fait.

**Pas encore calculé** : l’épreuve A sur les feuilles fermées ; l’épreuve B chez les scribes 3, 4 et 5 ; la note de la recette sur les feuilles fermées et sur les légendes des dessins.

## La suite

Le second programme relit lui-même les transcriptions et refait les épreuves A et B. S’il trouve d’autres nombres, nous chercherons l’erreur avant de publier. Il ne refait pas la note de la recette. Nous publierons le résultat quel qu’il soit.

Les deux programmes ont déjà tourné en entier sur deux faux manuscrits, où des lignes d’étude remplacent les lignes fermées. Tirées au hasard, elles donnent *non* pour les scribes 4 et 5 et *indécis* pour le 3. Prises à la suite, avec leur vraie ligne du dessus, elles donnent *oui* partout.

Protocole, programmes et textes : Claude d’Anthropic, assistant IA. Il a écrit seul les deux programmes, et personne d’autre ne les a relus. Tout changement ultérieur sera signalé ici.
