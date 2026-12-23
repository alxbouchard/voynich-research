# Protocole · `m` et `g` viennent-ils faute de place ?

23 décembre 2026. Publié **avant** le calcul. [Programme](place.py) · [Second programme](recompte.py) · [Scribes simulés](ETALONNAGE.json) · [Méthode, en anglais](METHODS.md)

## La question

`m` et `g` nomment deux signes du manuscrit, pas des sons. Hors fins de paragraphe, ils terminent 14 à 30 % des lignes selon le scribe. À l’intérieur des lignes, ils terminent moins de 2 % des mots ([règle 5](../../docs/REGLES_DES_SCRIBES.md#5-m-et-g-viennent-surtout-en-bout-de-ligne)). Pourquoi ?

L’explication la plus simple est la **faute de place** : le mot ne tenait pas, le scribe l’a raccourci. Jorge Stolfi y pensait vers 2000. Dans cette idée, `m` abrège `iin`, une fin plus large. Est-ce la cause principale ?

## Trois questions

On étudie les scribes 1, 2 et 3 dans deux transcriptions, ZL et IT, sans la dernière ligne des paragraphes. La [carte de Ryan Allen](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md) situe les mots sur les photos, où un signe fait en moyenne 31 à 37 pixels de large.

Chaque ligne est comparée aux deux plus proches, ses **voisines**. Le **bord** est l’endroit où elles s’arrêtent en moyenne.

**1. Loin du bord, `m` et `g` se font-ils rares ?** Certaines lignes s’arrêtent 50 à 150 pixels avant leurs deux voisines. Le mot entier, plus long d’environ un signe, y aurait en général tenu. Si la place était en cause, `m` et `g` y seraient donc rares. Le **taux** dit combien il y en a, pour 100 attendus d’après les autres lignes de la page.

**2. Au bord, avaient-ils moins de place que les autres ?** La **place** laissée au dernier mot va de la fin du mot précédent au bord.

**3. Leurs lignes s’arrêtent-elles plus tôt que les autres ?** Un mot raccourci d’un signe perd souvent plus que ce qui dépassait. Sa ligne s’arrête alors avant les autres.

Aux questions 2 et 3, un **score** dit combien de fois sur 100 une ligne finie par `m` ou `g` avait moins de place, ou s’arrêtait plus tôt, qu’une ligne de la page finie autrement. À 50, aucune différence.

|Scribe|1|2|3|
|---|---:|---:|---:|
|**Question 1** : lignes|42|29|24|
|Fins attendues|5,5|4,7|6,9|
|Feuilles pliées, au plus|23|9|7|
|**Question 2** : lignes|623|491|735|
|Fins attendues|85|72|222|
|Feuilles pliées, au plus|27|12|8|
|**Question 3** : lignes|722|527|832|
|Fins attendues|100|78|250|
|Feuilles pliées, au plus|27|12|8|

« Fins attendues » : en `m` ou `g`, d’après ZL, si la place ne compte pas. Une feuille pliée fait en général quatre pages. On écarte les lignes dont le bord, les derniers mots ou le blanc entre eux sont mal connus. À la question 2, c’est près de la moitié chez les scribes 1 et 2, un cinquième chez le 3.

## La décision, fixée d’avance

Le taux réunit les trois scribes, chaque score en fait la moyenne. On refait le calcul 20 000 fois, avec des feuilles tirées au sort chez chaque scribe. La **fourchette**, ou marge d’erreur, contient 95 de ces résultats sur 100, ceux du milieu.

|Question|Réponse|Fourchette (exemple)|
|---|---|---|
|**1.** Rares loin du bord ? (taux)|*non* (pas deux fois plus rares)|toute au-dessus de 50, la moitié de l’attendu|
||*oui*|descend à 50 ou moins, reste sous 100|
|**2.** Quelle place au bord ? (score)|*autant*|entre 42 et 58, sans les atteindre (45 à 54)|
||*moins*|toute au-dessus de 50, atteint 58 (54 à 63)|
||*plus*|toute sous 50, atteint 42 (37 à 46)|
|**3.** Où finissent leurs lignes ? (score)|*plus tôt*|toute au-dessus de 50|
||*plus loin*|toute sous 50|
||*pareil* (aucun écart net)|ni l’un ni l’autre, ou *plus loin* dans ZL ou IT seulement|

ZL et IT doivent donner la même réponse. Sinon, comme dans tout autre cas, c’est *indécis*.

|1|2|3|La faute de place est…|
|---|---|---|---|
|*non*|*autant*|*pareil* ou *plus loin*|**écartée comme cause principale**|
|toute réponse|*moins*|*plus tôt*|**appuyée**|
|autres cas|||**toujours possible**|

*Écartée comme cause principale* : la place n’explique sans doute pas la plupart de ces fins, mais peut-être une partie. *Appuyée* : elle a sans doute joué un rôle, sans être forcément la cause principale. *Toujours possible* : l’épreuve n’a pas tranché. Ce n’est pas un indice pour la faute de place.

- ***Plus* de place ne l’écarte pas.** Un scribe qui raccourcit seulement les mots longs donnerait ce résultat : même trop étroite, la place d’un mot long dépasse celle d’un mot court.
- ***Moins* de place ne suffit pas à l’appuyer.** Un scribe qui allonge des mots courts pour remplir la ligne le donnerait aussi. S’il ajoute un signe entier, ses lignes ne s’arrêtent pas plus tôt. S’il ajoute moins, elles le peuvent.
- ***Oui* à la question 1 ne l’appuie pas non plus.** Un dessin a pu arrêter les lignes loin du bord, et `m` et `g` sont rares devant un dessin, même quand la place manque.
- **Un scribe seul a trop peu de feuilles pour dire *autant*.** Mais s’il dit *moins* ou *plus* à la question 2, avec 64 et 36 au lieu de 58 et 42, l’*autant* des trois réunis devient *indécis*.
- Pas de réponse si un scribe a moins de quatre feuilles pour une question. Les trois contrôles exigés sont déjà réussis (voir plus bas).
- Limites, choix des lignes et transcriptions ne changeront plus.

## L’épreuve peut-elle trancher ?

Des programmes imitent les scribes, avec à peu près autant de `m` et `g` sur chaque page. Faute de place, ils ôtent 20 à 66 pixels à des mots de toute longueur, ou seulement aux plus longs : au moins trois, quatre ou cinq signes. Loin du bord, la place ne leur manque jamais, ou une fois sur deux. Voici combien de fois sur 100 l’épreuve écarte la faute de place, ou l’appuie. Le reste du temps, elle répond *toujours possible*.

|Si la place…|Écartée|Appuyée|
|---|---:|---:|
|ne compte pas|29 à 51|0|
|ne compte pas, mais `m` et `g` évitent les dessins ou sont plus étroits par habitude|0 à 12|0 à 8|
|explique tout, mots de toute longueur|0|1 à 97|
|explique tout, mots longs seulement|0 à 7|0 à 15|
|explique une fin sur deux, mots de toute longueur|0 à 8|1 à 38|
|explique une fin sur deux, mots longs seulement|0 à 19|0 à 6|

- **Même si la place ne compte pas, l’épreuve n’écartera la faute de place qu’une fois sur deux, au mieux.** Plutôt trois fois sur dix, vu ce qu’on sait déjà de `m` et `g`. Et presque jamais s’ils évitent les lignes arrêtées par un dessin. *Toujours possible* est donc la réponse la plus probable.
- **Elle l’écartera parfois à tort**, jusqu’à 19 fois sur 100 dans ces essais. Ce serait 27 si, loin du bord, la place manquait deux fois sur trois.
- **Elle aura du mal à l’appuyer.** Il faudrait que les scribes aient ôté environ un signe même aux mots d’un ou deux signes. Mais leurs mots en `m` ou `g` seraient alors plus courts que les autres, et ils ne le sont pas (voir plus bas). S’ils ne raccourcissaient que les mots de quatre signes et plus, ce que ces longueurs permettent, elle ne l’appuierait pas.
- **Elle l’appuiera rarement à tort**, 8 fois sur 100 au plus dans ces essais, sauf dans un cas. Un scribe qui remplirait la ligne en allongeant un peu, de 10 à 20 pixels, des mots de trois signes au plus passerait pour un scribe à l’étroit 13 à 67 fois sur 100. Mais ses mots en `m` ou `g` seraient, eux aussi, plus courts que les autres.
- **Le point faible : loin du bord, y avait-il vraiment de la place ?** Un dessin ou un trou, absent de la carte, a pu arrêter la ligne. Six de ces lignes se voient sur des photos de ce dépôt : cinq ont un dessin à droite. Un premier contrôle, réussi, rassure en partie. Un scribe à l’étroit serre le blanc devant le dernier mot, et ce blanc est moins serré ici qu’ailleurs. La place y manquait quand même 0 à 45 fois sur 100, selon la façon de choisir ces lignes, et jusqu’à 82 avec la marge d’erreur.
- **Deux autres contrôles sont réussis, sans regarder `m` ni `g` non plus.** Les derniers mots très courts vont là où la mesure voit peu de place. Le dernier blanc est plus serré au bout des lignes qu’à la fin des paragraphes, où la place abonde.

## Ce qu’on savait déjà

Toutes ces pages ont déjà été étudiées. ZL et IT transcrivent le même manuscrit : leur accord protège d’une erreur de lecture, pas du hasard.

|`m` ou `g`, sur 100 mots|Scribe 1|2|3|
|---|---:|---:|---:|
|au bout des lignes|14|16|30|
|à la fin des paragraphes|13|6|8|
|devant un dessin|2|4|trop peu de cas|

**Contre la faute de place**

- **Devant un dessin, la place manquait aussi, mais `m` et `g` y sont rares** ([étude 163](../2026-12-22-regles-des-scribes/METHODS.md)). Les scribes 1 et 2 y serraient de 5 et 8 pixels le blanc avant le mot, contre 10 et 9 au bout de la ligne.
- **Les derniers mots en `m` ou `g` sont aussi longs que les autres** : moins d’un dixième de signe d’écart, connu à un tiers de signe près environ (même étude). Cela va contre un scribe qui raccourcit tous les mots, pas contre un scribe qui ne raccourcit que ceux de quatre signes et plus. Un relevé publié ailleurs, lu en extrait, trouve le même blanc après les lignes avec et sans `m` ([méthode](METHODS.md#known-beforehand)).

**Pour la faute de place**

- **À la fin des paragraphes, presque toujours loin du bord, `m` et `g` se font rares chez les scribes 2 et 3, pas chez le 1** ([règle 9](../../docs/REGLES_DES_SCRIBES.md#9-m-et-g-se-font-rares-à-la-fin-du-paragraphe)). Mais la fin du paragraphe pourrait suffire à l’expliquer. On donnera ce taux, sans qu’il décide.
- **Le scribe 2 en met plus devant un dessin qu’à l’intérieur des lignes** : 3,6 % des mots contre 0,5 %. Mais ce sont cinq mots, sur deux feuilles.
- **Les lignes qui ont le plus de mots finissent plus souvent par `m` ou `g`.** Compté en signes, ce n’est vrai que chez le scribe 1.
- **Un premier essai, trop petit pour conclure**, en trouvait au bout de 21 % des lignes avec peu de place, de 17 % avec beaucoup ([fiche 21](https://github.com/alxbouchard/voynich-research/issues/21#issuecomment-7869645306)).

**Ce qu’on attend.** *Autant* à la question 2. *Pareil* ou *plus loin* à la 3, car `m` et `g` sont un peu plus larges que les autres fins. La question 1 décidera alors seule, sur 95 lignes et 17 fins attendues : *non* écarte la faute de place, toute autre réponse la laisse possible.

**À part cet essai et les relevés déjà publiés, nous n’avons ni calculé ni regardé le lien entre la place et les vrais `m` et `g`.** Sur GitHub, elenuvarova a publié un essai sur la même question, que nous ouvrirons une fois ce protocole publié.

## Ce que la réponse ne dira pas

- **Comment.** Le scribe changeait-il la fin du mot, ou choisissait-il un mot déjà fini ainsi ?
- **Comment l’habitude est née.** Un scribe a pu commencer faute de place, puis finir ses lignes ainsi par habitude. L’épreuve le confondrait avec un scribe pour qui la place n’a jamais compté.
- **Pourquoi**, si la faute de place est écartée. Une forme réservée au bout de la ligne, un signe qui annonce la suite comme notre trait d’union, ou un mot allongé pour remplir la ligne resteraient possibles. En 1976, Prescott Currier pensait que certains groupes de signes remplissaient la ligne. L’épreuve ne peut pas l’exclure : un scribe simulé qui allonge ainsi des mots courts, d’où viennent la moitié de ses `m` et `g`, obtient *écartée* 43 fois sur 100.
- **Ce que faisait chaque scribe.** Si un seul manquait de place, l’épreuve pourrait écarter la faute de place quand même, jusqu’à 39 fois sur 100.
- **La cause de la règle 9**, ni le sens du texte.

## La suite

1. Lancer les deux programmes. S’ils s’accordent, on garde la réponse du premier. Sinon, on cherchera l’erreur et on publiera les deux.
2. Publier le résultat, quel qu’il soit, et mettre à jour la page des règles. La règle 5 gardera trois preuves sur quatre, dont une à confirmer. La quatrième demande d’écarter toutes les autres explications.

Ce texte fait foi, avec la [méthode en anglais](METHODS.md) pour les détails, les autres indices et les sources. Les pages du web n’ont été lues qu’en extraits de moteur de recherche.

Protocole et programmes : Claude d’Anthropic, assistant IA. D’autres instances de Claude ont critiqué cinq versions, sur des copies aux fins de ligne mélangées ([ce qui a changé](METHODS.md#what-criticism-changed)). Aucun humain n’a relu ces textes. Tout changement ultérieur sera signalé ici.
