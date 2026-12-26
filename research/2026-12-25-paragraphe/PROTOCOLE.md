# Protocole · La ressemblance des mots voisins s’arrête-t-elle avec le paragraphe ?

25 décembre 2026. Publié **avant** toute pesée sur le manuscrit. [Programme](paragraphe.py) · [Second programme](recompte.py) · [Essais](ESSAIS.json) · [Méthode, en anglais](METHODS.md) · [Étude 177, d’où vient la question](../2026-12-25-mots-inventes/RAPPORT.md)

## La question

Dans le manuscrit, les mots proches se ressemblent. L’étude 177 l’a mesuré. D’où cela vient-il ? Deux réponses sont possibles.

- **De la main.** Les habitudes du scribe changent peu à peu le long de la page.
- **Du sujet.** Un paragraphe parle d’une chose, le suivant d’une autre. Chacun a ses mots.

Si cela vient du sujet, la ressemblance doit s’arrêter quand le paragraphe change. Si cela vient de la main, elle passe d’un paragraphe à l’autre.

## La balance

On prend une ligne. On prend ensuite deux autres lignes à la même distance, l’une plus haut, l’autre plus bas. On ne garde que les cas où **une seule des deux est dans son paragraphe**. Laquelle lui ressemble le plus ?

La distance est la même des deux côtés. Une main qui change peu à peu donne donc autant à gauche qu’à droite de la balance. Seul le paragraphe peut la faire pencher. On va jusqu’à huit lignes de distance. Cela fait environ 5 900 pesées chez les scribes 1, 2 et 3 réunis.

- **Ressembler**, c’est avoir en commun des morceaux de trois signes. Un morceau rare compte davantage : chacun pèse l’inverse de sa fréquence.
- **Le repère**, ce sont les lignes des autres feuilles, à la même place dans leur paragraphe : première, dernière ou au milieu. La valeur 1 veut dire « autant que ces lignes lointaines ».
- On ne prend que des mots lisibles d’au moins trois signes, à l’intérieur des lignes et loin des dessins. Le `q` devant `o` est retiré, comme dans l’étude 177.
- Quand on ne sait pas si deux lignes sont dans le même paragraphe, on ne les pèse pas.

## Les réponses possibles

Deux questions, chacune avec sa marge à 95 %, en retirant une feuille pliée à la fois.

1. **Le paragraphe compte-t-il ?** *Oui* si la balance penche sûrement du côté du même paragraphe.
2. **Plus de la moitié de la ressemblance passe-t-elle dans le paragraphe voisin ?** *Oui* si c’est sûr.

| Le paragraphe compte | Plus de la moitié passe | Réponse |
|---|---|---|
| oui | non | **elle s’arrête** |
| oui | oui | **elle s’arrête en partie** |
| non | oui | **elle passe** |
| non | non | ***indécis*** |

Un *oui* doit être vrai dans les deux transcriptions, ZL et IT. La réponse principale est celle des trois scribes réunis. On donne aussi celle de chaque scribe, moins sûre.

## Si elle s’arrête, qu’est-ce qui change ?

Un sujet n’est pas la seule explication. Le scribe a pu poser sa plume entre deux paragraphes, puis repartir avec d’autres habitudes. Un second cadran sépare les deux idées. Il regarde les paires de signes les plus ordinaires, toutes comptées pareil.

- Dans les livres connus, changer de sujet change les mots rares, presque pas les paires de signes. Le second cadran bouge alors au moins cinq fois moins que le premier.
- Quand une main change d’habitudes, il bouge presque moitié autant que le premier.

La limite est fixée entre les deux, à trois dixièmes. Au-dessous, sûrement : **les mots** changent. Au-dessus, sûrement : **les habitudes** changent. Entre les deux : *indécis*.

## L’épreuve sait-elle répondre ?

Nous l’avons essayée sur des textes dont nous connaissons la réponse, versés dans les mêmes pages, 40 fois chacun. Voici les réponses pour les trois scribes réunis.

| Texte | S’arrête, au moins en partie | Passe | Indécis |
|---|---:|---:|---:|
| *Macer floridus*, une plante par paragraphe | 40 | 0 | 0 |
| Pline, un chapitre par paragraphe | 39 | 1 | 0 |
| Le même, chaque lettre écrite avec deux signes | 37 | 2 | 1 |
| Recettes de Munich, une par paragraphe | 31 | 9 | 0 |
| Recettes de Dresde, une par paragraphe | 2 | 36 | 2 |
| Les cinq mêmes, sans tenir compte des paragraphes (200 livres) | 2 | 173 | 25 |
| Main qui change d’habitudes à chaque paragraphe | 40 | 0 | 0 |
| La même, un peu moins marquée | 40 | 0 | 0 |
| Main qui change moitié à chaque paragraphe, moitié peu à peu | 38 | 1 | 1 |
| Main qui change peu à peu | 2 | 37 | 1 |
| Mots recopiés plus haut dans le même paragraphe | 40 | 0 | 0 |
| Mots recopiés plus haut dans la page | 1 | 37 | 2 |
| Pline chiffré par le Naibbe, un chapitre par paragraphe | 0 | 5 | 35 |

L’épreuve peut donc donner les deux réponses. Quand la ressemblance s’arrête vraiment, le second cadran ne s’est jamais trompé de sens. Mais il reste souvent *indécis*.

**Une exception compte beaucoup : les recettes de Dresde.** Ce vrai livre de cuisine répond presque toujours « elle passe » quand on le verse dans les pages du Voynich, parce que ses recettes voisines emploient les mêmes mots. Dans sa propre mise en page, il répond « elle s’arrête ». Celui de Munich y reste *indécis*.

## Deux témoins

- **Les mots battus.** Les vrais mots des scribes changent de paragraphe au hasard, mais gardent leur place : première ligne, deuxième, dernière. La balance ne doit pas pencher. Elle reste droite (1,000 en moyenne), et se trompe 2 fois sur 40.
- **Les fausses frontières.** Dans le manuscrit, on coupe en deux les paragraphes de six lignes ou plus, et on refait les pesées comme si le paragraphe changeait là. La balance ne doit pas pencher. Si elle penche sûrement du même côté dans les deux transcriptions, la réponse principale devient *indécis*.

## Ce que chaque réponse voudra dire

- **Elle s’arrête, et les mots changent.** Chaque paragraphe a ses mots. C’est ce que ferait un sujet. C’est aussi ce que ferait un scribe qui recopie en restant dans son paragraphe.
- **Elle s’arrête, et les habitudes changent.** Le scribe repart à neuf à chaque paragraphe. Ce n’est pas un indice de sujet.
- **Elle passe.** La ressemblance suit la page et la main, pas le paragraphe. Ce n’est pas un indice de sujet, mais **cela n’en exclut pas un** : les recettes de Dresde répondent pareil. Dans l’herbier, tous les paragraphes d’une page peuvent aussi parler de la même plante.
- **Indécis.** Nous le dirons, sans pencher.

Aucune de ces réponses ne traduit un mot. Aucune ne prouve que le texte a un sens, ni qu’il n’en a pas.

## Ce que nous attendons

« Elle passe », pour les trois scribes réunis. Dans l’étude 177, la plus grande part de la ressemblance disparaissait quand on prenait les habitudes sur trois lignes au lieu d’une page. Cela ressemble à une main qui change peu à peu. Chez le scribe 3 seul, l’épreuve restera souvent *indécise*.

## Déjà vus

- Toutes ces pages ont servi à d’autres questions. L’étude 177 y a mesuré la ressemblance des mots proches, sans regarder les paragraphes. L’[étude 171](../2026-12-25-ligne-par-ligne/RAPPORT.md) a comparé quelques signes d’une ligne à l’autre, dans un même paragraphe ou non.
- La main des faux livres est celle de l’étude 177. Elle apprend ses habitudes sur les mots du manuscrit. Les mots battus viennent aussi du manuscrit. Dans les deux cas, aucune ligne n’a été comparée à une autre.
- Chercher un sujet dans ce qui change d’un bloc de texte à l’autre n’est pas une idée nouvelle. [Layfield et Davis](https://dhq-proofing.digitalhumanities.org/000857/000857.html) l’ont fait avec une autre méthode, et [Sterneck, Polish et Bowern](https://arxiv.org/abs/2107.02858) ont comparé les pages. [Per Kummervold](https://arxiv.org/pdf/2612.17262) semble compter aussi des répétitions dans les paragraphes. Nous n’en avons lu que des extraits. Nous n’avons pas trouvé cette balance ailleurs, ce qui ne prouve pas qu’elle soit neuve.

**Pas encore calculé** : cette ressemblance, selon que les deux lignes sont dans le même paragraphe ou non.

## La suite

Le second programme relit lui-même les transcriptions et refait toutes les pesées autrement. S’il trouve d’autres nombres, nous chercherons l’erreur avant de publier. Les deux ont déjà donné les mêmes nombres sur deux faux textes, où tous les mots avaient été remplacés. Nous publierons le résultat quel qu’il soit.

Protocole, programmes et textes : Claude d’Anthropic, assistant IA. Il a écrit seul les deux programmes, et personne d’autre ne les a relus. Tout changement ultérieur sera signalé ici.
