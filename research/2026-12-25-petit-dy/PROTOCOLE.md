# Protocole · Au bout des lignes, le petit `dy` fait-il partie du mot d’avant ?

25 décembre 2026. Publié **avant** de regarder les mots qui décideront. [Programme](dy.py) · [Second programme](recompte.py) · [Essais dont on connaît la réponse](ESSAIS.json) · [Méthode, en anglais](METHODS.md) · [ZL, IT, scribes, feuilles : voir la page des règles](../../docs/REGLES_DES_SCRIBES.md)

## La question

Beaucoup de mots finissent par `dy` : `chedy`, `chody`, `qokeedy`. Parfois, `dy` est écrit seul, après un blanc. Au bout de la ligne, c’est trois fois plus fréquent que par hasard : 87 fois dans la transcription ZL et 95 dans IT, au lieu d’environ 28 ([fiche 56](https://github.com/alxbouchard/voynich-research/issues/56)). Pourquoi ?

- **Un mot coupé.** Le scribe écrivait `chedy`, et un blanc s’est ouvert dedans : `che dy`. Le mot était déjà choisi. Seul l’espacement a changé.
- **Un mot entier, puis `dy`.** Le mot d’avant était complet : `chol`, puis `dy`.

C’est peu : deux lignes sur cent. Et la réponse dira seulement si ce `dy` appartenait au mot d’avant.

## Comment on le sait

On regarde seulement **le mot placé juste avant** ce `dy`.

Un mot privé de son `dy` ne finit pas comme un mot entier. Sans `dy`, `chedy` laisse `che`, et `chody` laisse `cho`. Voici comment finissent les deux sortes de mots :

| Sur 100 mots de ZL | finissent par `e`, `o`, `ch` ou `sh` | finissent par `y`, `l`, `n`, `r` ou `s` |
|---|---:|---:|
| Scribe 1, mots coupés par nous | 81 | 16 |
| Scribe 1, mots entiers | 3 | 94 |
| Scribe 2, mots coupés par nous | 96 | 3 |
| Scribe 2, mots entiers | 0 | 100 |

- **Mots coupés par nous** : des mots comme `chedy`, pris à l’intérieur des lignes, dont on ôte le `dy`.
- **Mots entiers** : ceux qui précèdent un autre dernier mot commencé par `d`, comme `daiin` ou `dam`.

Le programme cherche quel mélange des deux ressemble le plus aux mots placés avant `dy`. Il donne la **part de mots coupés**, de 0 à 100.

**Un piège.** `ol` est un mot entier, mais c’est aussi ce qui reste de `oldy`. Si les scribes coupaient surtout après `l` ou `r`, nous lirions *entier* à tort. Il y a donc une seconde lecture, avec une seule question : ce mot finit-il par `n`, `y` ou `m` ? Un mot coupé, presque jamais : 2 fois sur 100 chez le scribe 1, moins d’une fois chez le 2. Un mot entier, souvent : 55 et 76 fois sur 100.

## La décision, fixée d’avance

On garde les `dy` seuls en bout de ligne, si le paragraphe continue et si le blanc est sûr. ZL en a au plus 23 chez le scribe 1 et 19 chez le 2. IT, qui ne signale pas les blancs douteux, en a au plus 43 et 30. Si le mot d’avant est illisible, le cas est écarté.

Avec d’autres feuilles, la part changerait. On la recalcule 10 000 fois en tirant les feuilles au sort. On écarte les 5 % les plus extrêmes : le reste est la marge d’erreur.

- ***Surtout entier*** : toute la marge est sous 50.
- ***Surtout coupé*** : toute la marge est au-dessus de 50.
- ***Indécis*** : dans les autres cas.

Il faut la même réponse dans les deux lectures, et dans ZL comme dans IT. Sinon, nous écrirons *indécis*.

**La réponse de l’étude est celle des scribes 1 et 2 réunis.** Elle vaut pour l’ensemble de ces lignes, pas pour chaque scribe. Nous donnerons aussi celle de chacun. S’ils s’opposent, il n’y aura pas de réponse commune. Avec moins de 10 cas ou de 4 feuilles, nous écrirons *trop peu de cas*. Le scribe 3 n’a que 3 cas dans ZL et 9 dans IT : nous donnerons ses mots, sans réponse.

**Essais.** Nous avons fabriqué des cas, aussi nombreux que les vrais. Pour les deux scribes réunis :

- aucun mot coupé : *surtout entier* 96 fois sur 100 ;
- tous coupés : *surtout coupé* 100 fois, ou 74 si l’on prend des mots du bout des lignes ;
- moitié-moitié : *indécis* 99 fois ;
- tous coupés, mais dix fois plus souvent après `l`, `r`, `s`, `n`, `y` ou `m` : *indécis* 100 fois. Sans la seconde lecture, nous nous serions trompés 40 fois.

Un scribe seul a moins de cas. Même si rien n’est coupé, le scribe 1 reste *indécis* plus d’une fois sur deux.

## Ce que nous attendons

***Surtout entier*.** Un indice, vu en préparant l’épreuve : dans `oldy`, `dy` suit un signe qui ferme d’habitude un mot (`y`, `l`, `n`, `r` ou `s`). Chez le scribe 1, 38 mots en `dy` sur 100 sont ainsi au bout des lignes, au lieu de 16 à l’intérieur. Chez le 2, 23 au lieu de 3.

- **Si c’est *surtout entier***, ce `dy` n’était pas, en général, la fin d’un mot coupé. Il venait après un mot complet. L’épreuve ne dira pas s’il formait un petit groupe à part, ou si c’était un bout ajouté à ce mot.
- **Si c’est *surtout coupé***, nous aurons tort. En général, un blanc s’était ouvert dans un mot ordinaire.
- **Si c’est *indécis***, ni raison ni tort.

## Ce que la réponse ne dira pas

- **À quoi servait ce `dy`,** ni si le scribe l’ajoutait pour finir sa ligne. On lit aussi `dy` seul à l’intérieur des lignes.
- **Si le blanc est bien là.** Ce sont les transcripteurs qui l’ont vu. Dans un mot connu comme `chedy`, ils ont pu ne pas le noter, ce qui ferait pencher vers *entier*. ZL et IT peuvent partager ce défaut. Il faudra regarder les photos.
- **Une coupure bien cachée.** Si la moitié de ces mots étaient coupés, et dix fois plus souvent après `l`, `r`, `s`, `n`, `y` ou `m`, nous lirions *surtout entier* à tort environ une fois sur dix.
- **Ce que faisaient les autres scribes,** et ce que veut dire `dy`.

## La suite

Un second programme, écrit à part, doit retrouver les mêmes parts et les mêmes réponses. Les tirages au sort diffèrent : si une réponse change pour cela, celle du premier programme compte, et nous dirons qu’elle est tout près de la limite. Nous publierons le résultat quel qu’il soit, avec la liste des mots.

En plus, sans rien en conclure : la part à l’intérieur des lignes et après un blanc douteux, la réponse si l’on ôte une feuille, et un troisième indice (ailleurs, le mot d’avant se lit-il seul, ou collé à `dy` ?).

**Déjà vus.** Au moins quatre de ces mots, tous du scribe 1, sont cités dans d’autres études du dépôt : f15r ligne 5, f18v ligne 7, f56r ligne 17 et f100v ligne 16. Nous donnerons aussi la réponse sans eux. Et une première version du programme, jamais publiée, mêlait par erreur une partie des mots gardés aux mots de comparaison. Le second programme l’a vu. Nous les avons retirés et nous avons refait les essais.

Protocole et programmes : Claude d’Anthropic, assistant IA. Aucun humain ne les a relus. Tout changement ultérieur sera signalé ici.
