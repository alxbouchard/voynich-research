# Protocole · Le premier mot d’une ligne est-il tiré de celui du dessus ?

25 décembre 2026. Publié **avant** de calculer la réponse. [Programme](dessus.py) · [Second programme](recompte.py) · [Essais](ESSAIS.json) · [Méthode, en anglais](METHODS.md) · [ZL, IT, scribes, feuilles : voir la page des règles](../../docs/REGLES_DES_SCRIBES.md)

## La question

D’une ligne à la suivante, les débuts suivent un ordre : on passe de `o` à `q` plus souvent que de `q` à `o` ([règle 11](../../docs/REGLES_DES_SCRIBES.md#11-les-débuts-de-ligne-se-suivent-dans-un-ordre)). On ne sait pas d’où vient cet ordre. Un geste simple le donnerait : **le scribe reprend le premier mot de la ligne du dessus et n’en change que le début.** `okeey` devient `qokeey`.

Alors le reste du mot, `keey`, passerait d’une ligne à l’autre. C’est ce que nous cherchons.

## Comment on le sait

1. On prend, chez les scribes 1, 2 et 3, les passages d’une ligne à la suivante qui vont dans le sens habituel de la règle 11.
2. On compare les deux premiers mots sans leur début. Ce début a pu être remplacé, ajouté ou ôté : on garde le cas le plus favorable au geste. `qo` compte pour un seul début.
3. On fait pareil avec des mots de la même page qui s’ouvrent de la même façon, mais à deux lignes ou plus. C’est ce que donne le hasard.
4. La différence donne la **part** des passages où le reste vient du dessus : 0 pour jamais, 100 pour toujours.

**Combien en faut-il ?** Dans ZL, 1 063 passages vont dans le sens habituel et 831 dans l’autre. Si le geste crée tout l’ordre, il a fait au moins la différence : 232 passages, soit 22 sur 100. Dans IT, 23 sur 100.

**Une partie était déjà comptée.** L’[étude 167](../2026-12-24-signe-ajoute/METHODS.md#not-copied-from-the-line-starts-just-above) a cherché le reste des mots en `d`, `y` ou `s` devant `ch` ou `sh` dans les trois débuts de ligne du dessus. Dans ZL, il y est 16 fois sur 476, pas plus qu’avec des lignes plus éloignées. L’épreuve laisse donc ces mots de côté. Il lui reste 925 passages dans ZL et 924 dans IT, dont le reste n’a jamais été compté.

## La décision, fixée d’avance

**La limite est de 8 passages sur 100.** C’est à peu près ce que l’on mesure quand le geste fait la moitié de l’ordre et que le scribe retouche encore le reste une fois sur deux.

Pour savoir ce que peut le hasard, on garde ou on ôte chaque feuille à pile ou face, 20 000 fois. La mesure d’une feuille est la moyenne de ZL et d’IT.

- ***Oui*** : la part dépasse 8 dans au moins 95 tirages sur 100. Le reste passe bien d’une ligne à l’autre, assez pour expliquer une bonne partie de l’ordre.
- ***Non*** : la part est sous 8 dans au moins 95 tirages sur 100. Ce geste n’explique pas l’ordre, ou seulement une petite partie.
- ***Indécis*** : dans les autres cas.

**Essais.** Nous avons fabriqué 400 livres par case : les vraies lignes, premiers mots mélangés, puis le geste ajouté plus ou moins souvent. Sur 100 livres :

| Part de l’ordre due au geste | Reste intact : *oui* / *non* / *indécis* | Reste retouché une fois sur deux : *oui* / *non* / *indécis* |
|---|---:|---:|
| rien | 0 / **100** / 0 | 0 / **100** / 0 |
| un quart | 0 / 78 / 22 | 0 / 92 / 8 |
| la moitié | 48 / 0 / 52 | 11 / 1 / 88 |
| trois quarts | **100** / 0 / 0 | 97 / 0 / 3 |
| tout | **100** / 0 / 0 | **100** / 0 / 0 |

L’épreuve peut donc répondre dans les deux sens. Pour donner une idée : sans le geste, le reste est identique dans 17 passages. Si le geste fait tout l’ordre, il l’est dans 230.

**Et dans de vrais textes ?** La même mesure donne 0 dans la *Divine Comédie* et dans un poème latin sur les plantes, et de 0 à 1 chez six scribes de Nuremberg. Un programme qui recopie des mots en les retouchant ([étude 79](../2026-12-19-fabrication/RAPPORT.md)) donne 0 ou 1.

## Ce que nous attendons

***Non***, sans en être sûrs.

- L’étude 167 n’a rien vu dans les passages qu’elle a comptés, chez les trois scribes.
- L’[étude 174](../2026-12-25-ordre-des-debuts/METHODS.md#added-after-seeing-the-answer) a mesuré, chez les scribes 1 et 2, la ressemblance des deux premiers mots entiers. Chez le scribe 1, elle trouve −1,1 à −1,2. Nos livres fabriqués donnent −2,1 sans le geste et +0,7 quand il fait la moitié de l’ordre. Chez le scribe 2, elle trouve +0,1 à +0,3, pour −2,6 et +0,7. Il reste donc un vrai doute, surtout chez le 2.

**Si c’est *oui***, nous tenons un geste précis à confirmer, et une cause possible pour la règle 11. **Si c’est *non***, ce geste sort de la liste des explications. **Si c’est *indécis***, nous le dirons, et nous arrêterons : il n’y a pas d’autres lignes à compter.

## Ce que la réponse ne dira pas

- **Ni langue, ni sens, ni code.**
- **Un *oui* ne prouverait pas le geste à lui seul.** Une liste dont les mots de tête se ressemblent donnerait la même chose.
- **Un *non* n’écarte que ce geste-là.** Le scribe a pu partir d’un autre mot, ou retoucher beaucoup le reste.
- **Qu’un scribe est une personne sûre.** Les cinq « mains » viennent de Lisa Fagin Davis. Nous ne les avons pas prouvées.

## Déjà vus

- Les premiers signes de toutes ces lignes, donc les règles 6 et 11.
- Les deux mesures citées plus haut (études 167 et 174). La seconde n’a pas été faite chez le scribe 3.
- Les mots d’une ligne ressemblent un peu plus à ceux de la ligne du dessus qu’à ceux des autres lignes de la page ([étude 174](../2026-12-25-ordre-des-debuts/METHODS.md#added-after-seeing-the-answer)), et dans les pages B un mot revient sous lui-même plus souvent que par hasard ([étude 78](../2026-12-18-listes-et-nombres/RAPPORT.md)). Ces deux habitudes pousseraient un peu vers le *oui*.

**Pas encore calculé** : si le reste du premier mot passe d’une ligne à l’autre, dans les passages de l’épreuve. Tant qu’elle n’est pas lancée, le programme mélange les premiers mots dès la lecture.

**Une phrase à corriger.** La page des règles et la page des pistes disaient que ce reste n’avait pas encore été compté. C’était faux pour les mots de l’étude 167. La page des règles est corrigée avec ce protocole, celle des pistes le sera avec le résultat.

## La suite

Un second programme refait le calcul à partir de la [méthode](METHODS.md), sans reprendre le code du premier. S’il trouve d’autres nombres, nous chercherons l’erreur avant de publier, et nous la dirons. Nous publierons le résultat quel qu’il soit.

Les deux programmes ont déjà été essayés en entier sur deux faux manuscrits. Quand les premiers mots sont mélangés, ils répondent *non* ; quand le geste y est ajouté, *oui*. Cette répétition a montré un défaut dans une lecture secondaire, corrigé avant la publication ([méthode](METHODS.md#further-readings)).

En plus, sans rien en conclure : chaque scribe à part ; ZL et IT séparément ; avec les passages déjà comptés ; les passages dans l’autre sens ; tous ceux où le début change ; n’importe quel mot de la ligne du dessus, au lieu du premier ; et quatre passages précis, comme `o` puis `q`.

Protocole, programmes et textes : Claude d’Anthropic, assistant IA. Il a écrit seul les deux programmes, et personne d’autre ne les a relus. Tout changement ultérieur sera signalé ici.
