# Entre deux mots voisins, quels bords se répondent ?

19 décembre 2026. **Aucun déchiffrement. Aucune traduction.** Les formes citées désignent des suites de signes.

**Résultat.** Dans une ligne, presque toute la dépendance entre deux mots voisins tient aux deux signes qui touchent l'espace : la fin du premier mot et le début du second. Ce lien se retrouve dans les deux transcriptions, chez les trois mains mesurables et entre mots longs, et il disparaît au saut de ligne. Deux affirmations que nous faisions en novembre ne tiennent pas telles quelles. « Un seul bord » est trop fort : il reste entre voisins une petite dépendance que la jonction n'explique pas. Et une jonction forte n'est pas étrangère aux langues : le poème latin du Macer, déjà présent dans ce dépôt, en a une aussi forte, avec le même effacement en fin de vers. Ses bords éloignés sont environ quatre fois plus élevés que ceux du manuscrit, et le critère fixé d'avance pour dire « même profil » n'y est atteint qu'entre mots longs.

Le [protocole](PROTOCOLE.md) et son addendum ont été déposés avant le programme (commits `671b0cb` et `da87ffe`). Une partie des mesures avait déjà été vue en novembre 2026 sur une seule transcription. La première section du protocole dit lesquelles. Ce travail n'est donc pas une étude à l'aveugle.

[Méthode, sources et crédits](METHODS.md) · [Ce qu'une session menée par une IA avait annoncé, et ce qui a résisté](AUDIT.md) · [Résultats](RESULTATS.json) · [Programme](bords.py)

## Ce qui est mesuré

Pour deux mots voisins `w1 w2`, on prend un bord de chacun, c'est-à-dire son premier ou son dernier caractère EVA. On mesure en bits ce que l'un apprend sur l'autre, puis on retranche ce qu'on obtient en mélangeant les partenaires. Il y a quatre couples de bords.

| Couple | Bords comparés |
|---|---|
| Jonction | fin de `w1` et début de `w2`, les deux signes qui touchent l'espace |
| Bords éloignés | début de `w1` et fin de `w2` |
| Débuts | début de `w1` et début de `w2` |
| Fins | fin de `w1` et fin de `w2` |

Dans `qokeedy.qokeedy`, la jonction est `y|q` et les bords éloignés sont `q…y`. Un mot illisible ou une interruption par un dessin coupe la suite : on ne forme aucun couple par-dessus.

## Dans le manuscrit

Pages B, lignes de paragraphes, en bits.

| Lecture | Jonction | Bords éloignés | Couples de mots |
|---|---:|---:|---:|
| IT | 0,230 | 0,008 | 20 097 |
| ZL | 0,247 | 0,009 | 20 039 |
| ZL, groupes réunis aux espaces douteux | 0,207 | 0,007 | 18 414 |
| IT, deux mots d'au moins cinq signes | 0,156 | 0,005 | 9 949 |
| ZL, deux mots d'au moins cinq signes | 0,153 | 0,004 | 9 476 |
| IT, d'une ligne à la suivante dans un paragraphe | 0,009 | 0,008 | 1 953 |
| ZL, d'une ligne à la suivante dans un paragraphe | 0,003 | 0,003 | 1 917 |

En tirant 200 fois la moitié des pages, la jonction reste entre 0,214 et 0,245 pour IT et entre 0,227 et 0,263 pour ZL. Les bords éloignés restent entre 0,005 et 0,013. Pour les pages A, la jonction vaut 0,111 (IT) et 0,141 (ZL), et les bords éloignés 0,008 et 0,009.

Par main, selon l'attribution de Lisa Fagin Davis portée par les fichiers.

| Main | Mots lisibles (IT) | Pages | Jonction IT | Éloignés IT | Jonction ZL | Éloignés ZL |
|---|---:|---|---:|---:|---:|---:|
| 1 | 10 349 | A | 0,111 | 0,006 | 0,142 | 0,007 |
| 2 | 10 824 | B | 0,242 | 0,012 | 0,262 | 0,012 |
| 3 | 11 875 | surtout B | 0,225 | 0,008 | 0,243 | 0,008 |
| 4 et 5 | 489 et 874 | | trop peu de mots, non mesurées | | | |

Les règles fixées d'avance pour la seconde transcription, les mains, les mots longs et le saut de ligne sont toutes remplies. L'effacement au saut de ligne et le lien dans la ligne étaient connus : [Tessio22](https://github.com/Tessio22/voynich-statistical-tests) les décrit, la [proposition 7](https://github.com/alxbouchard/voynich-research/pull/7) de ce dépôt les mesure aussi, pour les mains 1 et 2 notamment, et l'[étude 86](../2026-12-13-signes-aux-espaces/RAPPORT.md) cite Currier, puis Smith et Ponzi. Le [bilan du Round 7](../2026-12-20-round-7/README.md), publié dans ce dépôt après notre premier passage et avant cet envoi, relève un cas précis du même lien : un début en `o` ou `qo` est plus fréquent après un mot en `n` qu'après un mot en `l`, sur les treize bifeuillets comparables et dans les deux transcriptions. Notre mesure confirme ces observations avec un autre programme. Ce qu'elle ajoute est la comparaison avec les bords éloignés, la main 3 et le contrôle par la longueur.

## « Un seul bord » ? Non

On fabrique trente textes qui n'ont que la règle de jonction. Les mots sont ceux des pages B, tirés selon leur fréquence. Seul le premier signe de chaque mot est choisi d'après le dernier signe du mot précédent, avec la table observée dans le manuscrit. Les lignes ont les mêmes longueurs.

| | Jonction | Bords éloignés |
|---|---:|---:|
| Trente textes fabriqués, du plus bas au plus haut | 0,227 à 0,250 | −0,001 à 0,002 |
| Manuscrit, pages B, IT | 0,230 | 0,008 |
| Manuscrit sans les couples de deux mots identiques | 0,230 | 0,008 |

Le contrôle réussit : la mesure retrouve la jonction qu'on a mise. Mais une règle de jonction ne laisse presque rien aux bords éloignés, et le manuscrit est au-dessus des trente textes. La règle fixée d'avance tranche donc contre notre formule de novembre. Il existe entre mots voisins une dépendance que la jonction seule ne produit pas. Elle est petite : 0,008 bit, pour 0,23 à la jonction.

**Vérification ajoutée après coup, hors protocole.** Sur les mêmes trente textes, les débuts des deux mots valent 0,009 à 0,016 et leurs fins 0,002 à 0,006. Dans le manuscrit, ils valent 0,052 et 0,014. Ce qui échappe à la jonction se voit donc surtout entre les débuts de deux mots voisins. Cela rejoint la ressemblance entre voisins que mesure l'[étude 79](../2026-12-19-fabrication/RAPPORT.md).

## Les témoins déjà présents dans le dépôt

| Texte | Jonction | Bords éloignés | Jonction d'une ligne à la suivante |
|---|---:|---:|---:|
| [Macer](../2026-11-18-opcheor-paralleles/latin/SOURCE.md), 2 269 vers latins | 0,265 | 0,035 | 0,008 |
| Macer, deux mots d'au moins cinq lettres | 0,237 | 0,017 | |
| Austen, prose anglaise | 0,069 | 0,060 | 0,055 |
| Timm et Schinner, texte fabriqué par autocitation | 0,014 | 0,005 | −0,004 |
| Naibbe, texte chiffré de contrôle | 0,003 | 0,001 | 0,007 |

- **La prose** fait ce qu'on attendait. Les deux couples se valent et le retour à la ligne, qui n'y est qu'une coupe d'imprimeur, ne change presque rien.
- **Les vers latins** ne font pas ce que nous avions prédit. Nous attendions le comportement de la prose. Le Macer a au contraire une jonction aussi forte que celle du manuscrit, des bords éloignés sept à huit fois plus faibles, et le lien disparaît d'un vers au suivant. Le critère fixé d'avance pour dire « même profil que le manuscrit » demandait des bords éloignés d'au plus un dixième de la jonction. Il n'est pas atteint sur l'ensemble des mots (0,035 pour 0,026 permis) et il l'est entre mots longs (0,017 pour 0,024 permis). **Selon la règle fixée d'avance, le Macer n'a donc pas le profil du manuscrit sur l'ensemble des mots, et il l'a entre mots longs.** Le profil distingue le manuscrit de la prose testée. Face à ce poème, la jonction forte et sa disparition en fin de ligne sont partagées, et ce qui reste propre au manuscrit est un écart plus tranché : ses bords éloignés sont environ quatre fois plus bas (0,008 contre 0,035).
- **Le texte de Timm et Schinner et le texte Naibbe** n'ont pas de jonction. C'est ce que rapportent déjà la [veille](../../docs/VEILLE_2026-12.md) et la proposition 7 pour d'autres échantillons.

**Vérification ajoutée après coup, hors protocole.** Si l'on ne garde de chaque bord que « voyelle » ou « consonne », il reste 0,114 bit sur les 0,265 du Macer. Une part du lien tient donc à la rencontre de deux voyelles entre deux mots, que le mètre règle à l'intérieur du vers. Nous n'avons pas cherché plus loin, et un seul poème ne représente pas « les vers ».

## Deux témoins extérieurs

Ces fichiers ne sont pas joints. Le programme les lit si on lui en donne une copie, et il vérifie leur empreinte.

| Texte | Jonction | Bords éloignés |
|---|---:|---:|
| *Codex Seraphinianus*, transcription automatique de Marco Ponzi | 0,231 | 0,094 |
| *Codex Seraphinianus*, deux mots d'au moins cinq signes | 0,137 | 0,064 |

L'écriture inventée de Serafini a une jonction comparable, mais ses bords éloignés portent dix fois plus d'information que ceux du manuscrit.

Pour les textes inventés par des volontaires de [Gaskell et Bowern](https://ceur-ws.org/Vol-3313/paper4.pdf), 36 documents sur 38 ont assez de couples pour être mesurés. Leur jonction médiane est de 0,082. Deux documents sur 36 ont à la fois une jonction au-dessus de 0,15 et des bords éloignés sous 0,05. Les pages B découpées en blocs de 270 mots environ, de la taille de ces documents, ont une jonction médiane de 0,223, et 57 blocs sur 83 passent le même critère. Ce critère avait été choisi en novembre après avoir vu les chiffres. Ces décomptes décrivent, ils ne testent rien.

## Ce que cela change

| Ce que nous disions en novembre | Après ce passage |
|---|---|
| Un seul couple de bords porte de l'information | Trop fort. Surtout la jonction. Il reste 0,008 bit aux bords éloignés, que trente textes à jonction seule n'atteignent pas, et davantage entre les débuts. |
| Aucune langue naturelle ne fait cela | Trop fort. Les vers latins du Macer ont une jonction aussi forte et la même perte en fin de vers. Leurs bords éloignés sont environ quatre fois plus élevés que ceux du manuscrit et ne passent la limite fixée d'avance qu'entre mots longs. Vrai pour la prose anglaise testée. |
| 16 blocs sur 83 dépassent le plus fort des textes de volontaires | 5 sur 83. L'ancien décompte reprenait les chiffres d'une autre session. |
| Le lien disparaît au saut de ligne | Confirmé, et déjà connu. |
| Les trois mains mesurables portent le même lien | Confirmé sur deux transcriptions. |
| Le lien tient entre mots longs | Confirmé. |

Pour un procédé de fabrication comme celui de l'étude 79, la mesure donne des cibles simples : une jonction de 0,23 à 0,25 dans la ligne, presque rien d'une ligne à la suivante, 0,15 entre mots longs, et des débuts de mots voisins liés au-delà de ce que la jonction entraîne. Nous n'avons pas exécuté les générateurs de ce dépôt. Ces cibles ne remplacent pas ce que le Round 7 demande avant de comparer des procédés : savoir d'abord distinguer des procédés connus sur des exemples tenus à part.

## Limites

- Les seuils ont été choisis en connaissant les chiffres de novembre sur IT. Ils éprouvent la tenue du profil sur une autre transcription, une lecture plus stricte et de nouveaux témoins. Ils ne valident pas les chiffres de novembre.
- Les deux transcriptions décrivent le même manuscrit. Leur accord ne fait pas deux échantillons.
- Les pages d'un même bifeuillet, d'un même cahier ou d'une même main ne sont pas indépendantes. Les intervalles donnés sont un minimum.
- Les espaces, les lignes, les marques de paragraphe et l'attribution des mains sont ceux des transcripteurs.
- Un poème latin, un roman anglais, un échantillon de générateur et un texte chiffré. Aucun de ces témoins ne représente sa catégorie.
- La transcription du *Codex Seraphinianus* vient d'une reconnaissance automatique. Les textes de volontaires sont courts.
- Deux vérifications ont été ajoutées après le premier passage. Elles sont signalées comme telles et ne servent à aucune décision.
- Une règle de jonction est facile à imiter. L'étude 79 en a une, et d'autres travaux rapportent des générateurs sans message qui passent les mesures de jonction. Rien ici ne dit si le texte a un sens, s'il est chiffré, ni comment ou pourquoi il a été écrit.
- Nous n'avons pas trouvé dans ce dépôt la comparaison avec les bords éloignés. Nous n'avons pas fait le tour de la littérature.

## D'où vient ce travail

Les premières mesures datent de novembre 2026. Elles ont été faites par un assistant IA (Gemini, Google), puis reprises trois jours plus tard par un autre (Claude, Anthropic) avec un programme indépendant. Des sessions de juillet 2026, avec Grok (xAI) et Claude, avaient construit des générateurs et une batterie de mesures qui ne font pas partie de cet apport. Le protocole, le programme et ce rapport ont été écrits le 19 décembre par Claude Fable 5.2, à la demande et sous la direction du contributeur ([rrhoopes3](https://github.com/rrhoopes3)). Aucun lecteur indépendant n'a relu ce travail.

## Reproduction

Depuis la racine du dépôt, sans téléchargement, avec la bibliothèque standard de Python 3.9 ou plus récent. Une vingtaine de secondes.

```sh
python3 -B research/2026-12-19-bords-des-mots/bords.py --verify research/2026-12-19-bords-des-mots/RESULTATS.json
```

Sans les deux fichiers extérieurs, le programme recalcule tout le reste et signale ce qu'il n'a pas pu refaire.
