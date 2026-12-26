# Quand on tourne la feuille, la ressemblance des mots passe-t-elle de l’autre côté ?

26 décembre 2026. [Protocole publié avant l’épreuve](PROTOCOLE.md) · [Méthode, en anglais](METHODS.md) · [Résultats](RESULTAT.json) · [Essais](ESSAIS.json) · [Calculs ajoutés après coup](APRES_COUP.json)

**Avec des plantes, elle baisse.** Une part passe de l’autre côté de la feuille, une autre s’arrête. Cela vient du scribe 1.

**Sans plante, elle passe.** Le verso ressemble presque autant au recto que la page à elle-même.

**Là où elle passe, le scribe n’avait donc pas besoin de voir ses mots pour en écrire de semblables.** Quand il tourne la feuille, il ne voit plus le recto, et la ressemblance continue. Reprendre les mots de la page posée devant lui ne peut pas en être la cause principale, sauf s’il retournait la feuille ou gardait sous les yeux une autre page semblable.

## La balance

On lit le recto, puis le verso. On prend une ligne, puis deux autres à la même distance. Une seule est sur la même face. Laquelle lui ressemble le plus ? Nous avons fait environ 21 000 pesées.

| Ressemblance en plus, par rapport aux autres feuilles | Avec plantes | Sans plante |
|---|---:|---:|
| Même face | 17 % | 11 % |
| Autre face | 11 % | 11 % |
| Part qui s’arrête en tournant la feuille | environ un tiers | presque rien |
| **Réponse** | ***elle baisse*** | ***elle passe*** |

Ces nombres viennent de la transcription ZL. L’autre, IT, donne les mêmes réponses. La part qui s’arrête est mal connue : entre 10 et 63 % avec des plantes, au plus 22 % sans plante.

| Scribe | Pages | Feuillets | Même face | Autre face | Réponse |
|---|---|---:|---:|---:|---|
| 1 | plantes | 45 | 19 % | 10 % | *elle baisse* |
| 2 | plantes | 10 | 12 % | 16 % | *indécis* |
| 3 | étoiles | 11 | 14 % | 14 % | *elle passe* |
| 2 | bains | 9 | 5 % | 3 % | *indécis* |

## La plante, ou le scribe 1 ?

**Nous ne savons pas.** Avec la règle du protocole, la part qui s’arrête est plus grande avec des plantes, dans les deux transcriptions. Nous avions écrit d’avance que ce serait un [indice de sujet](../../docs/PISTES.md). C’en est un, mais faible.

- **L’écart est fragile.** Quand on retire une seule feuille pliée, il ne reste sûr que 19 fois sur 41 (après coup).
- **Le scribe et la plante sont mêlés.** Le scribe 1 n’a ici que des plantes, et le scribe 3 que des étoiles. Seul le scribe 2 a les deux. Chez lui, l’herbier ne montre aucune baisse, sur 10 feuillets seulement. C’est donc peut-être une façon de travailler du scribe 1.
- **Dans nos livres connus, un sujet qui change touche surtout les mots.** Ici, ce sont plutôt les habitudes.

## Ce qui change quand la ressemblance baisse

**Plutôt de petites habitudes que des mots.** Le cadran des habitudes penche sûrement vers la même face, de peu. Celui des mots, non. Mais sa marge est large : un effet aussi fort que celui de *Macer* y tiendrait.

Nous avons comparé avec des textes simulés et de vrais livres, versés dans les mêmes pages de plantes (après coup).

| Texte | Baissent autant que le manuscrit | Et leurs mots changent aussi peu |
|---|---:|---:|
| Main qui change beaucoup d’habitudes à chaque face | 40 sur 40 | 0 |
| Main qui en change un peu moins | 40 sur 40 | 32 |
| Main qui change moitié à chaque face, moitié à chaque feuillet | 38 sur 40 | 20 |
| Mots repris plus haut sur la même face | 23 sur 40 | 0 |
| *Macer*, Pline ou recettes de Munich, un chapitre par face | 5 sur 120 | 1 |
| Main qui change à chaque feuillet seulement, ou peu à peu | 0 sur 80 | 0 |

La baisse ressemble donc à une main qui repart un peu autrement, après une pause par exemple. **C’est une piste, pas une preuve.** Un sujet qui change avec la plante n’est pas exclu.

## Ce que cela dit de la fabrication

- **Ce qui rend les mots semblables dure plus longtemps qu’une page.** Cela traverse le paragraphe ([étude 178](../2026-12-25-paragraphe/RAPPORT.md)) et, au moins en partie, la feuille tournée. Une main aux habitudes stables le ferait. Un même sujet qui continue aussi.
- **Une bonne explication devra donner les deux** : une ressemblance qui traverse presque entière chez le scribe 3, et une perte à chaque face chez le scribe 1.
- **La reprise mot pour mot sur la même face n’explique pas la baisse.** À la dose de nos essais, 15 mots sur 100, elle donnerait des mots bien plus propres à chaque face.

## Le point faible

Tourner la feuille, c’est aussi changer de paragraphe. Dans les pages de plantes, une page coupée en deux perd déjà un peu, de façon pas sûre. L’écart entre cette coupure et la feuille tournée n’est pas sûr non plus (après coup). **Une partie de la baisse pourrait donc venir du simple changement de paragraphe.**

## Ce que cela ne dit pas

- Aucun mot n’est traduit. Rien ne dit si le texte a un sens.
- Les mots peuvent encore parler de la plante. Avec *Macer*, un vrai livre de plantes, l’épreuve ne voit presque rien. Elle dit seulement que la forte ressemblance du manuscrit ne vient pas surtout de là.
- Nous ne savons pas dans quel ordre les pages ont été écrites.
- Les scribes sont ceux de Lisa Fagin Davis, une attribution.

## Contrôles

- Le protocole, les deux programmes et les essais ont été publiés au commit `8edcf736`, avant toute comparaison d’un recto et de son verso. Le calcul a été lancé une fois, et les programmes n’ont pas changé depuis.
- **Second programme** : 287 valeurs refaites, 0 différente. Il est du même auteur que le premier. Ce n’est donc pas une relecture indépendante.
- **Une feuille pliée retirée** (après coup) : « elle baisse » tient 29 fois sur 29, « elle passe » 12 fois sur 12. Pour les habitudes, la réponse est plus fragile : 16 fois sur 29.
- **La mise en page** (après coup) : quand on bat les vrais mots en gardant leur place exacte dans la ligne, la balance reste droite.
- **Le style du cahier** (après coup) : comparé aux seules feuilles de son cahier, le verso du scribe 1 ressemble encore au recto, 7 à 8 % de plus. Ce qui passe n’est donc pas seulement un style commun au cahier.
- **Autres réglages** (après coup) : de 1 à 16 hauteurs dans la page, signes faciles à confondre réunis. La baisse reste sûre avec des plantes, absente sans plante.
- **Feuillet par feuillet** (après coup) : chez le scribe 1, 30 feuillets sur 45 penchent vers la même face dans ZL, 32 dans IT.
- **Ce que nous attendions** : « elle baisse » dans les pages de plantes, et c’est arrivé.

Programmes, calcul et rédaction : Claude d’Anthropic, à la demande du responsable du dépôt. Aucun lecteur humain indépendant n’a relu cette étude.
