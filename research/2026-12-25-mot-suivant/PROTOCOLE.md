# Protocole · En allant à la ligne, le scribe tenait-il déjà le mot suivant ?

25 décembre 2026. Publié **avant** de calculer la réponse. [Programme](suivant.py) · [Second programme](recompte.py) · [Essais](ESSAIS.json) · [Registres du Moyen Âge](REGISTRES.json) · [Méthode, en anglais](METHODS.md) · [ZL, IT, scribes, feuilles : voir la page des règles](../../docs/REGLES_DES_SCRIBES.md)

## La question

Quand on écrit un texte suivi, on va à la ligne parce que le mot suivant ne tient plus. Un mot long tient moins souvent qu’un mot court, et il laisse un blanc plus grand. **Le blanc au bout d’une ligne annonce donc un peu le mot qui ouvre la suivante.** Et dans le Voynich ?

- **Oui.** Le scribe tenait déjà ce mot quand il est allé à la ligne. Il était dans un modèle, ou dans sa tête.
- **Non.** Le blanc annonce ce mot moins bien que dans la moyenne de nos registres du Moyen Âge.

La [règle 3](../../docs/REGLES_DES_SCRIBES.md#3-ce-lien-sarrête-au-bout-de-la-ligne) dit déjà que le lien entre deux mots voisins s’arrête au bout de la ligne. L’[étude 171](../2026-12-25-ligne-par-ligne/RAPPORT.md) a cherché si d’autres habitudes passent à la ligne suivante : *indécis*. Mais toutes deux regardent les signes. Ici, nous regardons la place.

## Comment on le sait

On mesure deux choses :

- **Le blanc.** Six lignes proches montrent où est le bord. Combien manque-t-il à cette ligne pour l’atteindre ?
- **La largeur du premier mot de la ligne suivante**, d’après ses signes : `qokeedy` est plus large que `chol`, où qu’il soit écrit.

Puis on compare, dans chaque page. Après un grand blanc, ce mot est-il plus large que d’habitude ? Le **lien** vaut 0 si le blanc n’en dit rien.

Même dans un texte suivi, ce lien est faible. Un scribe serre, étire ou coupe ses mots pour finir au bord. Nous l’avons donc mesuré d’abord dans 23 registres du Moyen Âge. Nous en gardons 18, assez gros pour servir de repère : 15 recueils de chartes, du XIIᵉ au XIVᵉ siècle, et les brouillons de trois scribes de Nuremberg.

| Blanc au bout de la ligne | Le mot suivant, dans ces registres |
|---|---|
| Presque rien | 2 % plus étroit que la moyenne |
| D’un dixième à un tiers de mot | 5 % plus large |
| Davantage | 9 % plus large |

Avec des mots aussi peu variés que ceux du Voynich, leur lien irait de 0,03 à 0,10. La moyenne est de 0,065. Parmi les cinq petits, trois ont un lien plus faible. Avec eux, un *non* à tort viendrait plutôt 10 fois sur 100.

## La décision, fixée d’avance

On réunit les scribes 1, 2 et 3 : 1 963 lignes, 47 feuilles. Avec d’autres feuilles, le lien changerait. On le recalcule 10 000 fois en tirant les feuilles au sort, et on écarte les 5 % les plus extrêmes : le reste est la marge d’erreur.

On essaie ces réponses dans l’ordre. La première qui convient est la bonne.

1. ***Oui*** : toute la marge est au-dessus de 0.
2. ***Non, et même l’inverse*** : toute la marge est sous 0.
3. ***Non*** : toute la marge est sous 0,055. Avec aussi peu de lignes, nos 18 registres seraient dits *non* à tort 4 ou 5 fois sur 100.
4. ***Indécis*** : dans les autres cas.

Seule la transcription ZL décide, car la carte des mots suit son découpage.

**Essais.** Nous avons fabriqué des livres avec les blancs du Voynich et des premiers mots tirés au sort dans la même page. Mille livres par ligne. Sur 100 :

| Lien réglé dans le livre | *oui* | *non* | *même l’inverse* | *indécis* |
|---|---:|---:|---:|---:|
| Aucun | 3 | **58** | 3 | 36 |
| Tiré au sort entre −0,03 et 0,06 | 21 | 37 | 4 | 38 |
| Faible (0,04) | 39 | 9 | 0 | 52 |
| Comme la moyenne des registres (0,065) | **72** | 2 | 0 | 26 |
| Fort (0,09) | **94** | 0 | 0 | 6 |

Sans lien, ou avec un lien ordinaire, nous avons donc six ou sept chances sur dix d’obtenir une réponse claire et juste. Si un seul scribe avait un lien fort, la réponse serait *indécis* environ six fois sur dix.

Dans le Voynich, nous avons aussi comparé chaque blanc au premier mot d’autres lignes, au-dessus ou plus bas. Aucun lien n’est attendu, et nous n’en trouvons pas : de −0,02 à 0,04, et les sept marges contiennent 0.

## Ce que nous attendons

***Non*.** Notre idée est que le texte est né sur la page, ligne par ligne, sans modèle continu. Le lien entre voisins s’arrête déjà au bout de la ligne, et beaucoup de lignes s’ouvrent ou se ferment sur des signes à elles (règles 4 et 5).

- **Si c’est *non***, le mot suivant comptait moins, au bout des lignes, que dans ces registres en moyenne. Plusieurs raisons sont possibles : des lignes composées une par une, des lignes recopiées telles quelles, des mots choisis en écrivant, ou un scribe qui tenait le mot mais égalisait bien ses lignes. L’épreuve ne dira pas laquelle.
- **Si c’est *oui***, nous aurons tort. Le texte passait d’une ligne à l’autre. La règle 3 demanderait alors une autre explication : au bord, la main changeait peut-être la forme des mots, mais pas leur suite.
- **Si c’est *non, et même l’inverse***, un grand blanc serait suivi d’un mot plutôt étroit. Aucune de nos explications ne l’annonce. Nous le dirons sans l’expliquer.
- **Si c’est *indécis***, ni raison ni tort.

Deux résultats passés vont plutôt vers *oui* : le premier mot des lignes est un peu long, comme dans la prose de Pline (étude 163), et un copiste peut reporter le mot suivant (étude 93).

## Ce que la réponse ne dira pas

- **Ni langue, ni sens, ni code.** Un texte inventé peut donner *oui* comme *non*.
- **Qu’il n’y a aucun lien.** *Non* voudra dire : un lien plus faible que la moyenne de ces registres. Sept des 18 sont eux aussi sous 0,055.
- **Si nos scribes coupaient leurs mots au bout des lignes.** Dans les recueils de chartes, 9 à 39 lignes sur 100 finissent au milieu d’un mot, et cela crée une partie du lien. Sans ces lignes, un *non* à tort viendrait 22 fois sur 100, et 27 fois dans les seuls recueils de chartes. Mais à Nuremberg, où l’on coupait rarement, le lien est fort.
- **Ce qui se passe ailleurs.** Plus d’un tiers des lignes ne peut pas être lu, surtout chez le scribe 1 : la carte s’arrête avant leur dernier mot, ou l’on ne sait pas où est le bord.

## La suite

Un second programme, écrit à part, doit retrouver les mêmes nombres. S’il en trouve d’autres, nous chercherons l’erreur avant de publier, et nous la dirons. Nous publierons le résultat quel qu’il soit.

En plus, sans rien en conclure : le lien chez chaque scribe ; avec les mots lus par la transcription IT, qui donne une autre largeur au mot suivant dans 12 lignes sur 100. Si elle répond autrement, nous le dirons à côté de la réponse ; sans le `d`, le `y` ou le `s` qui ouvre le mot ; avec la largeur de l’encre ; sans les lignes en `m` ou `g` ; sans les premières ni les avant-dernières lignes des paragraphes ; et si l’on ôte une feuille.

**Déjà vus** : les blancs d’un côté, les premiers mots de l’autre, et leur lien pour des lignes qui ne se suivent pas. Le 18 décembre, un [essai du projet](https://github.com/alxbouchard/voynich-research/issues/17#issuecomment-7855630646) avait vérifié, chez le scribe 3, qu’un bord droit laisse trop peu de place pour le mot suivant. C’était vrai pour les 232 lignes gardées, mais avec une tolérance trop large pour en conclure. Il avait aussi pensé à notre question, puis renoncé : sur ces pages seules, elle n’aurait eu qu’une chance sur deux d’aboutir. **Pas encore calculé** : le lien entre un blanc et le mot de la ligne suivante. Nous n’avons trouvé ce compte nulle part, mais nous n’avons lu que des extraits de plusieurs travaux cités dans la méthode.

**Une règle d’arrêt.** Après l’étude 165, nous avions [décidé](../../docs/PISTES.md) de ne plus mesurer la place au bout des lignes avec cette carte. Cela visait `m` et `g` loin du bord, où il ne restait que 95 lignes. Ici la question est autre, et 1 963 lignes servent.

**Un indice vu trop tôt.** Dans notre première série de livres fabriqués, le vrai mot suivant n’était jamais tiré. L’assistant qui écrivait le second programme s’en est aperçu : cette absence faisait pencher un peu les moyennes, et laissait deviner la réponse. Nous avions vu ces moyennes. Elles annoncent un lien faible, entre −0,03 et 0,06 environ. Le même défaut était dans deux programmes d’exploration, dont nous avions vu les sorties avant de fixer la limite de 0,055, sans remarquer ce qu’elles disaient. Cette limite se retrouve pourtant à partir des registres seuls. Nous ne l’avons pas changée, et nous avons refait les livres. Le sens donné au *non* a été précisé ensuite, après une critique.

Protocole et programmes : Claude d’Anthropic, assistant IA. D’autres assistants IA ont critiqué le protocole et écrit le second programme. Aucun humain ne les a relus. Tout changement ultérieur sera signalé ici.
