# Protocole · Suffit-il de remplir des lignes de prose pour faire apparaître nos règles ?

25 décembre 2026. Publié **avant** d’ouvrir les livres qui décideront. [Programme](epreuve.py) · [Lecture des registres](nuremberg.py) · [Second programme](recompte.py) · [Essais dont on connaît la réponse](etalonnage.py) · [Méthode, en anglais](METHODS.md)

## La question

Nous étudions [dix règles](../../docs/REGLES_DES_SCRIBES.md) des scribes du Voynich. Plusieurs touchent la ligne : certains signes l’ouvrent, d’autres la ferment. Suffit-il de remplir des lignes de prose pour que cela arrive ?

Pour le savoir, nous comptons huit de ces règles chez des scribes de Nuremberg, à l’époque du parchemin du Voynich (1404-1438, d’après le carbone 14). Eux écrivaient du courrier, et on sait le lire.

- **Une règle *retrouvée* chez eux** : un scribe ordinaire peut la suivre. On ne saura pas si la cause est la même.
- **Une règle *non retrouvée*** : chez ces scribes, remplir des lignes de prose n’a pas suffi à la produire.

On a déjà comparé les lignes du Voynich à celles d’autres manuscrits, surtout latins et français ([crédits](METHODS.md#earlier-comparisons-with-real-scribes)). En prose, la fin d’un mot oriente encore le début du suivant quand on change de ligne : ce **lien** passe d’une ligne à l’autre. Et les bords de ligne sont bien moins marqués que dans le Voynich. Nous n’avons pas trouvé d’essai qui compte ces règles ensemble chez les scribes d’un même bureau.

## Les scribes de Nuremberg

Entre 1408 et 1423, le conseil de la ville garde dans des registres le texte, en allemand, des lettres qu’il envoie. Ce sont des brouillons : dans le livre 2, 83 textes sur 100 ont une rature. Des chercheurs ont [transcrit quatre registres](https://doi.org/10.5281/zenodo.13881575), les livres 2 à 5, ligne par ligne. Nous appelons leurs scribes N1, N2, etc., pour ne pas les confondre avec les scribes 1, 2 et 3 du Voynich.

- **Le livre 2 est ouvert.** Nous l’avons lu pour écrire le programme et choisir les mesures. Nos prédictions viennent de lui. D’autres proses, déjà ouvertes dans ce dépôt, allaient dans le même sens pour les règles 4 et 5.
- **Les livres 3, 4 et 5 sont fermés.** Nous n’y avons compté que les lignes, les pages et les textes de chaque scribe, sans les lire. Cela fait près de 40 000 lignes, de six scribes. N9 en a écrit 42 sur 100 et n’est pas dans le livre 2. Sa réponse est la plus neuve. Nous la donnerons en premier.

## Comment on compte

On ne dit pas au programme quels signes chercher. Pour juger un scribe, il apprend les habitudes des **autres**, sur des pages où ce scribe n’a écrit aucune des lignes que nous comptons. Puis il regarde si ce scribe les suit. Il fait de même pour le Voynich. À Nuremberg, chaque courrier, sans son adresse, joue le rôle d’un paragraphe.

Un **signe favori** vient au moins deux fois plus souvent à une place qu’ailleurs, chez les autres scribes. Pour le scribe 2 du Voynich, en tête de ligne, ce sont `d`, `p`, `s`, `t` et `y`.

| Règle | Voynich | Livre 2 | Limite |
|---|---:|---:|---:|
| 1. Place des signes dans le mot | 33 à 39 | **24** | 17 |
| 2. Lien entre deux mots | 10 à 15 | **10** | 5 |
| 3. Lien d’une ligne à l’autre | −1 à 1 | 8 | 5 |
| 4. Favoris au début de la ligne | 23 à 43 | 0 | 12 |
| 5. Favoris au bout de la ligne | 12 à 30 | 1 | 6 |
| 6. Même début de ligne évité | 22 à 59 | −4 | 11 |
| 7. Favoris au début du paragraphe | 78 à 81 | **88** | 39 |
| 8. Favoris en première ligne | 15 à 20 | 17 | – |

Pour le Voynich, le tableau va du scribe le moins marqué au plus marqué. Pour le livre 2, il réunit quatre scribes. Zéro ou moins : pas de règle, sauf pour la 3.

- **Règles 1 à 3** : sur 100 choix entre deux possibilités, les réponses justes en plus des 50 du hasard. 33 veut donc dire 83, comme sur la page des règles.
- **Règle 6** : sur 100 répétitions attendues au hasard, celles qui manquent.
- **Règles 4, 5, 7 et 8** : l’écart entre cette place et les autres. Chez le scribe 3 du Voynich, un favori ouvre 89 paragraphes sur 100, mais 8 autres lignes sur 100. C’est 81 en plus.

**La limite** est la moitié du plus petit nombre du Voynich. La règle 3 prend celle de la 2. La 8 n’en a pas : on ne la juge pas. En gras : *retrouvée* au livre 2.

**La règle 3 se lit à l’envers.** Elle dit que le lien entre deux mots s’arrête au bout de la ligne. Elle est donc *retrouvée* quand ce qui passe à la ligne suivante est sous la limite. Au livre 2, il en passe 8, pour une limite de 5 : *non retrouvée*.

Les règles 9 et 10 sont laissées de côté. La 9 dépend de la 5, et la 10 demande des dessins.

## La décision, fixée d’avance

Avec d’autres pages, chaque nombre bougerait un peu. On le recalcule donc 10 000 fois, avec des doubles pages tirées au sort. **La marge d’erreur** contient 95 de ces résultats sur 100, ceux du milieu.

- ***Retrouvée*** : toute la marge est du même côté de la limite que le Voynich.
- ***Non retrouvée*** : toute la marge est de l’autre côté. Cela veut dire « nettement moins marquée que dans le Voynich », pas « jamais ».
- ***Indécise*** : la marge est à cheval sur la limite. L’épreuve ne tranche pas.
- ***Sans objet*** : la règle 2 n’est pas *retrouvée*. La 3 ne se juge pas, car il n’y a pas de lien à suivre.
- ***Non mesurable*** : le scribe a trop peu de pages.

Nous jugeons les six scribes un par un, puis réunis. Réunis, ils donnent la réponse du bureau. Mais si l’une de ces réponses est *retrouvée* et une autre *non retrouvée*, nous écrirons *selon le scribe*. Pour les règles 4 et 5, nous compterons d’abord les mêmes signes chez tous : la différence peut venir des signes appris, pas du scribe.

**Nous avons essayé cette décision là où nous connaissions la réponse.**

- Sur le Voynich, elle retrouve les règles 1 à 7 chez les scribes 1, 2 et 3. Une seule exception : la 6 est *indécise* chez le 3.
- Un programme a écrit cent faux bureaux. Sans aucune règle, elle n’en voit aucune. Quand on y ajoute les règles, une par une ou par groupes, elle les voit toutes chez les six scribes réunis, 100 fois sur 100.
- Pris un par un, N8, N2 et N6 ont trop peu de lignes pour la règle 6, et souvent pour la 3. Pour eux, *indécise* est attendue.

Nous comptons de trois façons : les signes seuls, les signes avec la ponctuation, puis les mots écrits en entier, sans majuscules. Au livre 2, les trois donnent les mêmes sept réponses. La première décide. Nous publierons les deux autres, même si elles la contredisent.

## Ce qu’on attend

**Règles 1, 2 et 7 *retrouvées*. Règles 3, 4, 5 et 6 *non retrouvées*.** Comme au livre 2. Cela écarterait une explication simple : que remplir des lignes de prose suffise à produire ces quatre règles.

Nous l’écrirons règle par règle, et seulement si ces cinq conditions sont remplies.

1. N9 et les six scribes réunis répondent *non retrouvée*, et aucun scribe ne répond *retrouvée*.
2. Aucun scribe n’a cette habitude à lui seul (règles 4 et 5). Pour le voir, le programme apprend sur la moitié de ses pages et regarde l’autre moitié.
3. L’habitude ne se cache pas dans des signes déjà fréquents (règle 4). Une seconde mesure, qui lit tous les signes, doit rester sous sa limite.
4. Les deux autres façons de compter ne répondent *retrouvée* ni pour N9, ni pour les six réunis. Sinon, nous dirons quel signe fait apparaître la règle.
5. Les règles 1, 2 et 7 sont *retrouvées* chez les six réunis. Sinon, le programme n’a pas vu ce qu’il devait voir.

S’il manque une condition, nous dirons laquelle. Les quatre scribes du livre 2, réunis, les remplissent toutes. Puis nous y avons ajouté cinq habitudes cachées, une à la fois. Chaque fois, une condition a empêché la conclusion.

Cela ne vaudra pas pour tout texte. Avec le même programme, un poème latin (Macer) montre déjà les règles 3 et 4, et la *Divine Comédie* de Dante les règles 3 et 6. Si l’on coupe leurs lignes trois mots après la fin du vers, ces règles disparaissent.

Trois réponses demandent une précaution.

- **Règle 5.** *Non retrouvée* ne vaudra que pour les signes que les transcripteurs distinguent. Nous écrirons donc seulement : « aucun signe noté n’est réservé au bout de la ligne ». Au livre 2, la longue queue de certains *n* finaux n’est pas notée. Or, sur six pages, 9 *n* finaux sur 10 l’ont au bout de la ligne, contre 1 sur 2 ailleurs. C’est une seule lecture de photos, à vérifier. Les abréviations, elles, sont notées : 18 lignes sur 100 finissent ainsi, contre 13 mots sur 100 à l’intérieur. Nous redonnerons ce nombre. La seconde mesure dira sans doute *retrouvée*, car peu de petits mots finissent ces lignes. Nous la publierons, mais elle ne décide pas.
- **Règle 7.** Elle viendra d’une formule. Au livre 2, 84 courriers sur 100 s’ouvrent par une forme de *lieber* (cher) ou de *gnediger* (gracieux). Dans le Voynich, les cinq mots d’ouverture les plus fréquents n’ouvrent que 8 à 13 paragraphes sur 100.
- **Règle 8.** Des nombres, mais pas de réponse en un mot, car elle dépend de la mesure. Au livre 2, l’écart (17 points) vaut celui du Voynich. Mais les favoris y sont seulement 2 fois plus fréquents en première ligne qu’ailleurs, contre 12 à 16 fois dans le Voynich. Sans majuscules ni abréviations, l’écart tombe à 1.

## Ce qui nous donnerait tort

- **Une des règles 3 à 6 est *retrouvée*, même chez un seul scribe, ou un scribe l’a à lui seul.** Elle ne distinguera plus le Voynich de cette prose.
- **La règle 1, 2 ou 7 n’est pas *retrouvée*.** Ce bureau ressemble moins au Voynich que nous le croyons, ou le programme lit mal ces livres. Nous ne conclurons rien sur les règles 3 à 6.

*Indécise* ne nous donnera ni raison ni tort.

## Ce que la réponse ne dira pas

- **Ce que faisaient tous les scribes.** C’est un seul bureau, une seule langue et des brouillons de courrier. Les listes, les recettes, les livres mis au propre et d’autres poèmes restent à faire, avec leurs vraies lignes.
- **Pourquoi le Voynich suit ces règles.** Aucune n’aura encore sa quatrième [preuve](../../docs/REGLES_DES_SCRIBES.md) : avoir écarté toutes les autres explications.
- **S’il porte un message**, dans une langue ou dans un code.

## La suite

1. **Ouvrir les livres 3, 4 et 5.** Le programme compte d’abord ce qu’il a su lire, livre par livre, et s’arrête là, sans montrer aucun résultat. S’il manque trop de lignes ou de destinataires ([seuils](METHODS.md#ordinary-body-lines)), nous corrigerons la lecture. Si elle est bonne et que ces livres ont seulement plus de listes, nous continuerons. Dans les deux cas, nous le dirons.
2. **Lancer les deux programmes.** Leurs nombres calculés sans tirage au sort doivent être les mêmes. Sinon, nous chercherons l’erreur et nous publierons les deux. Tout près d’une limite, une réponse peut encore changer par le seul hasard des tirages. Celle du premier programme comptera, et nous donnerons les deux.
3. **Publier le résultat, quel qu’il soit**, et mettre à jour la page des règles.

[Un autre programme](complements.py) comptera aussi, sans rien décider, ce que fait la plume au bout des lignes : mots coupés, abréviations, ponctuation, longueur des mots, bord droit.

Ce texte fait foi, avec la [méthode en anglais](METHODS.md) pour les détails. Transcription : Martin Mayr et ses collègues, [licence CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Elle n’est pas recopiée ici.

Protocole et programmes : Claude d’Anthropic, assistant IA. D’autres instances de Claude les ont critiqués. Aucun humain n’a relu ces textes. Tout changement ultérieur sera signalé ici.
