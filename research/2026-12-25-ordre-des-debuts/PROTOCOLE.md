# Protocole · D’une ligne à la suivante, le scribe 3 suit-il le même ordre que les scribes 1 et 2 ?

25 décembre 2026. Publié **avant** de calculer la réponse. [Programme](ordre.py) · [Second programme](recompte.py) · [Essais](ESSAIS.json) · [Méthode, en anglais](METHODS.md) · [ZL, IT, scribes, feuilles : voir la page des règles](../../docs/REGLES_DES_SCRIBES.md)

## La question

On ne lit que le premier signe de chaque ligne. Chez les scribes 1 et 2, d’une ligne à la suivante, on passe plus souvent :

- de `o` ou de `d` à `q`,
- de `q` à `y`,
- de `y` à `o` ou à `d`,

que dans l’autre sens. C’est une tendance, pas une loi : 57 passages sur 100, quand le hasard en donnerait 50. **Le scribe 3 fait-il pareil ?**

La [règle 6](../../docs/REGLES_DES_SCRIBES.md#6-deux-lignes-de-suite-évitent-le-même-début) dit que deux lignes de suite évitent le même début. Ici, c’est autre chose. Éviter un signe n’a pas de sens : la page lue de bas en haut l’évite autant. Un ordre, lui, se renverse.

## Comment on le sait

1. Le programme apprend le sens de chaque passage chez les scribes 1 et 2 réunis.
2. Il lit les lignes du scribe 3, de haut en bas, et note chaque passage : plus s’il va dans le sens appris, moins sinon. Un sens bien marqué compte davantage. La première ligne des paragraphes ne compte pas, car elle s’ouvre avec ses propres signes (règle 7).
3. Il retire ce que la place dans le paragraphe explique déjà. Si un signe aime les dernières lignes, il crée un petit ordre à lui seul.
4. Il additionne, feuille par feuille : 604 passages dans ZL, 602 dans IT, sur 8 feuilles.

**Et dans de vrais textes ?** Le même calcul y trouve presque rien : 50,5 passages sur 100 dans la *Divine Comédie*, 52 dans un poème latin sur les plantes. Chez six scribes de Nuremberg, 51 à 56, mais les formules de début et de fin de lettre en expliquent la plus grande part. Une fois la place retirée, l’ordre de ces huit textes est trois à vingt fois plus faible que celui des scribes 1 et 2. Un programme qui recopie des mots en les retouchant ([étude 79](../2026-12-19-fabrication/RAPPORT.md)) ne le produit pas non plus.

## La décision, fixée d’avance

La **force** vaut 1 si l’ordre du scribe 3 est aussi marqué que celui que les scribes 1 et 2 ont en commun, 0 s’il n’y en a pas. Avec huit feuilles, il y a 256 façons d’en retourner certaines, tête en bas. On les essaie toutes : elles montrent ce que le hasard peut faire. On accepte 5 % de risque.

On essaie ces réponses dans l’ordre. La première qui convient est la bonne.

1. ***Oui*** : la force dépasse nettement 0,2. C’est plus que dans la plupart de nos vrais textes.
2. ***Non*** : la force est nettement sous 0,75. L’ordre est absent, ou plus faible que chez les deux autres.
3. ***Indécis*** : dans les autres cas.

La note d’une feuille est la moyenne de ses notes dans ZL et dans IT.

**Essais.** Nous avons fabriqué mille livres par ligne, avec des paragraphes des scribes 1 et 2, retournés plus ou moins souvent. Sur 100 :

| Force réglée dans le livre | *oui* | *non* | *indécis* |
|---|---:|---:|---:|
| 0, aucun ordre | 2 | **59** | 39 |
| 0,25 | 4 | 33 | 63 |
| 0,5 | 19 | 15 | 66 |
| 0,75 | 39 | 6 | 55 |
| 1, comme les deux autres | **67** | 1 | 32 |

Si le scribe 3 fait comme les deux autres, l’épreuve le verra donc environ deux fois sur trois. Sans aucun ordre, elle dira *oui* à tort 2 fois sur 100.

## Ce que nous attendons

***Oui*.** Les scribes 1 et 2 partagent cet ordre, et les autres règles des lignes se retrouvent chez le 3.

- **Si c’est *oui***, trois scribes suivaient le même ordre. Cela ne ressemble pas à un hasard, ni à de la prose coupée au bord de la page. Ce serait une onzième règle, avec trois preuves sur quatre : elle existe, elle est partagée, et elle a été prédite d’avance. Il manquera la quatrième : on ne saura pas encore pourquoi ils le faisaient.
- **Si c’est *non***, nous aurons tort. L’ordre serait l’affaire de deux scribes, ou une illusion née d’avoir trop regardé. Nous le dirons, et nous arrêterons cette piste.
- **Si c’est *indécis***, ni raison ni tort. Le scribe 3 n’a pas d’autres lignes : nous arrêterons aussi.

## Ce que la réponse ne dira pas

- **Ni langue, ni sens, ni code.**
- **Pourquoi.** Plusieurs gestes peuvent créer un ordre : varier les débuts selon une habitude apprise, tirer le début d’une ligne de celui du dessus, en ajoutant ou en ôtant un signe, ou suivre un contenu qui revient en ronde.
- **Qu’un scribe est une personne sûre.** Les cinq « mains » viennent de Lisa Fagin Davis. Nous ne les avons pas prouvées.

## Déjà vus

Le scribe 3 n’est pas tout à fait neuf. Voici ce qu’on savait de lui :

- **Un score global.** L’[étude 163](../2026-12-22-regles-des-scribes/RAPPORT.md) devine quel début suit quel autre chez le scribe 3, 57 fois sur 100, avec les habitudes des autres scribes. Ce score mêle les signes qui aiment être voisins et l’ordre dans lequel ils viennent. Il rend le *oui* plus probable, sans dire le sens.
- **Un bout de réponse, par soustraction.** Une [réponse à la fiche 32](https://github.com/alxbouchard/voynich-research/issues/32#issuecomment-7885670170) compte `o` puis `q` 119 fois contre 69 dans tout le livre. En ôtant nos comptes des scribes 1 et 2, il reste environ 17 contre 9 pour les trois autres. De même, 4 contre 0 pour `q` puis `ch`. Si tout venait du scribe 3, cela ferait environ un quart de ce qu’il faut pour un *oui*. Nous l’avons remarqué après avoir choisi la mesure, mais avant de fixer la règle de décision, que nous avons rendue plus sévère. Une lecture de plus se passera de ces deux passages.
- **Des remarques publiques.** [Tavie](https://www.voynich.ninja/printthread.php?tid=4343) a décrit en 2024 une partie de ces passages chez les scribes 1 et 2. Un [autre dépôt public](https://github.com/coforfe/voynich-decipherment-tests) en signale aussi. Nous n’en avons lu que des résumés, et nous n’avons pas pu lire un [autre fil du forum](https://www.voynich.ninja/printthread.php?tid=5644) sur le premier signe des lignes.

**Pas encore calculé** : dans quel sens vont les passages du scribe 3. Nous n’avons trouvé ce compte nulle part. Tant que l’épreuve n’est pas lancée, le programme masque ses débuts de ligne dès la lecture.

L’ordre lui-même a été vu après coup, chez les scribes 1 et 2 ([étude 164](../2026-12-23-signe-du-dessus/RAPPORT.md)). Sa force y est peut-être un peu surestimée.

**Une règle durcie avant la publication.** Nous voulions d’abord comparer l’ordre du scribe 3 à 0. En comptant les lettres de Nuremberg, nous avons vu qu’un vrai texte peut en avoir un peu. Nous demandons donc plus que 0,2.

## La suite

Un second programme refait le calcul à partir de la [méthode](METHODS.md), sans reprendre le code du premier. S’il trouve d’autres nombres, nous chercherons l’erreur avant de publier, et nous la dirons. Nous publierons le résultat quel qu’il soit.

En plus, sans rien en conclure : les sens appris chez un seul scribe ; à deux et à trois lignes d’écart ; en ôtant une feuille ; ZL et IT séparément ; et les dix passages les plus nets, comptés chez le scribe 3.

Protocole, programmes et textes : Claude d’Anthropic, assistant IA. Il a écrit seul les deux programmes, et personne d’autre ne les a relus. Tout changement ultérieur sera signalé ici.
