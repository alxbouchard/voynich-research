# Protocole · Quand on tourne la feuille, la ressemblance des mots passe-t-elle de l’autre côté ?

26 décembre 2026. Publié **avant** d’avoir comparé un seul recto à son verso. [Programme](page_tournee.py) · [Second programme](recompte.py) · [Essais](ESSAIS.json) · [Méthode, en anglais](METHODS.md) · [Étude 178, d’où vient la question](../2026-12-25-paragraphe/RAPPORT.md)

## La question

Dans le manuscrit, les mots proches se ressemblent. L’étude 178 a montré que cette ressemblance passe d’un paragraphe à l’autre. Passe-t-elle aussi du recto au verso, quand le scribe tourne la feuille ?

À ce moment-là, trois choses se séparent.

- **Ce qu’il a sous les yeux.** Il ne voit plus le recto. S’il inventait ses mots en reprenant ceux de la page posée devant lui, la ressemblance doit s’arrêter.
- **La plante.** Dans l’herbier, le verso montre en général une autre plante. Si les mots parlent d’elle, la ressemblance doit s’arrêter, surtout dans les pages de plantes.
- **Sa main.** Elle reste la même. Si la ressemblance vient de ses habitudes du moment, elle doit passer.

## La balance

C’est celle de l’étude 178, avec la face à la place du paragraphe. On lit le recto jusqu’en bas, puis le verso. On prend une ligne, puis deux autres à la même distance, l’une avant, l’autre après. On garde les cas où **une seule des deux est sur la même face**. Laquelle lui ressemble le plus ?

- **Les feuillets.** Les deux faces doivent être du même scribe et de la même sorte. Avec plantes : 45 feuillets du scribe 1 et 10 du scribe 2. Sans plante : 11 feuillets d’étoiles du scribe 3 et 9 de bains du scribe 2.
- **Ressembler**, c’est avoir en commun des paires de signes. Une paire rare compte un peu plus.
- **Le repère**, ce sont les lignes des autres feuilles pliées : même scribe, même sorte de page, même place dans le paragraphe, même hauteur dans la page. La valeur 1 veut dire « autant que ces lignes-là ».
- **Les mots** sont choisis comme dans l’étude 178 : lisibles, d’au moins trois signes, à l’intérieur des lignes et loin des dessins.

**Un piège évité.** Dans le dernier cahier, l’écriture change un peu en descendant la page, puis repart presque comme avant sur la page suivante ([fiche 14](https://github.com/alxbouchard/voynich-research/issues/14)). Ce glissement peut faire croire à un arrêt. Il trompait nos premiers essais. Nous comparons donc des lignes à la même hauteur, en huit tranches, et il ne les trompe plus.

## Les réponses possibles

| La balance penche vers la même face | Ce qui passe de l’autre côté | Réponse |
|---|---|---|
| sûrement | sûrement moins de la moitié | **elle s’arrête** |
| sûrement | plus de la moitié, ou on ne sait pas | **elle baisse** |
| pas sûrement | sûrement plus de la moitié | **elle passe** |
| pas sûrement | on ne sait pas | ***indécis*** |

« Sûrement » veut dire au-delà de la marge à 95 %, trouvée en retirant une feuille pliée à la fois, et dans les deux transcriptions, ZL et IT.

**La réponse principale est celle des pages de plantes**, scribes 1 et 2 réunis. On donne ensuite celle des pages sans plante, puis celle de chaque scribe, moins sûre.

Ces réponses viennent du cadran principal. Deux autres cadrans, ceux de l’étude 178, précisent ce qui change.

- **Les mots.** Des morceaux de trois signes, où les rares comptent beaucoup. S’ils penchent sûrement, chaque face a des mots à elle.
- **Les habitudes.** Des paires de signes, toutes comptées pareil. Si elles penchent sûrement, la main repart autrement sur chaque face.

**Avec ou sans plante ?** On compare la part de la ressemblance qui s’arrête. Elle est plus grande avec les plantes si l’écart est sûr dans les deux transcriptions.

## L’épreuve sait-elle répondre ?

Oui. D’abord sur le manuscrit lui-même, sans toucher aux vrais feuillets.

| Dans les pages de plantes, transcription ZL | Même face | Autre face | Réponse |
|---|---:|---:|---|
| Une page coupée en deux au milieu | 1,23 | 1,21 | elle passe |
| Une page coupée à un changement de paragraphe | 1,20 | 1,18 | elle passe |
| Faux feuillets : un recto, puis le verso d’une autre feuille | 1,19 | 1,00 | elle s’arrête, 40 fois sur 40 |

Ensuite sur des livres connus et des textes simulés, versés dans les mêmes pages, 40 fois chacun.

| Texte, dans les pages de plantes | S’arrête | Baisse | Passe | Indécis | Les mots changent |
|---|---:|---:|---:|---:|---:|
| Main qui change d’habitudes à chaque face | 40 | 0 | 0 | 0 | 40 |
| La même, un peu moins marquée | 33 | 7 | 0 | 0 | 32 |
| Main qui change moitié à chaque face, moitié à chaque feuillet | 1 | 39 | 0 | 0 | 35 |
| Main qui change à chaque feuillet seulement | 0 | 1 | 39 | 0 | 3 |
| Main qui change peu à peu | 0 | 0 | 35 | 5 | 2 |
| Mots repris plus haut sur la même face | 20 | 14 | 0 | 6 | 40 |
| Mots repris dans les huit lignes d’avant, même au recto | 0 | 2 | 8 | 30 | 3 |
| *Macer floridus*, une plante par face | 2 | 3 | 0 | 35 | 16 |
| Pline, un chapitre par face | 1 | 9 | 2 | 28 | 18 |
| Recettes de Munich, un début de recette par face | 0 | 7 | 17 | 16 | 8 |
| Recettes de Dresde, un début de recette par face | 0 | 0 | 17 | 23 | 0 |
| Les quatre mêmes livres, sans tenir compte des faces (160 livres) | 0 | 2 | 48 | 110 | 6 |

**Ce que l’épreuve voit bien.** La ressemblance du manuscrit est forte. Si elle s’arrête en tournant la feuille, ou si elle passe presque entière, nous le verrons.

**Ce qu’elle voit mal.** *Macer floridus* est un vrai livre de plantes. Avec une plante par face, le cadran principal reste presque toujours *indécis*, et celui des mots ne bouge que 16 fois sur 40. **« Elle passe » n’exclura donc pas que les mots parlent de la plante.** Cela dira seulement que la forte ressemblance du manuscrit ne vient pas d’elle.

## Deux témoins

- **Les mots battus.** Les vrais mots des scribes changent de page au hasard, mais gardent leur place dans la page et dans la ligne. La balance reste droite : 1,000 en moyenne avec les plantes, 1,000 sans plante. Elle se trompe 2 fois sur 80.
- **Le glissement du haut en bas**, le même sur chaque page. La balance reste droite aussi : 0,998 et 1,000. Elle se trompe 2 fois sur 80.

## Ce que chaque réponse voudra dire

- **Elle passe.** La ressemblance suit la main ou le moment, pas la page. Reprendre des mots sous ses yeux ne peut pas l’expliquer, sauf si le scribe retournait la feuille.
- **Elle s’arrête.** Chaque face recommence quelque chose. Trois causes sont possibles : le scribe reprenait les mots de la page, il changeait de sujet, ou il s’arrêtait longtemps entre les deux faces. Si elle s’arrête aussi sans plante, la plante n’est pas nécessaire.
- **Elle baisse.** Il y a un peu des deux.
- **Les mots changent, mais pas les habitudes.** Chaque face a ses mots. C’est ce que fait un sujet. C’est aussi ce que fait un scribe qui reprend des mots de la page.
- **Indécis.** Nous le dirons, sans pencher.

Aucune de ces réponses ne traduit un mot. Aucune ne prouve que le texte a un sens, ni qu’il n’en a pas.

## Ce que nous attendons

« Elle baisse », dans les pages de plantes. Une part de la ressemblance doit passer, car on sait déjà que les deux faces d’un feuillet partagent beaucoup de mots. Une autre part doit s’arrêter, car le scribe ne voit plus le recto. Chez le scribe 2 seul, l’épreuve restera souvent *indécise*.

## Déjà vus

- Toutes ces pages ont servi à d’autres questions. L’étude 178 a comparé les lignes d’une même page entre elles.
- La [proposition 41](https://github.com/alxbouchard/voynich-research/pull/41) a déjà compté les mots communs aux deux faces d’un feuillet. Elles en partagent plus que deux pages quelconques du même cahier. Elle ne dit pas si c’est autant que deux moitiés d’une même page.
- [Reddy et Knight](https://aclanthology.org/W11-1511.pdf#page=7) ont cherché en 2011 si la page la plus semblable est une page voisine. Notre [étude 124](../2026-12-15-lettres-repetees/DOSSIER.md) l’a recompté : 35 fois sur 225. [Un rapport de 2026](https://www.academia.edu/180128705) semble trouver des mots communs aux feuillets voisins. Nous n’en avons lu que des extraits.
- Les pages coupées et les faux feuillets viennent du manuscrit. Un faux feuillet peut réunir par hasard deux pages qui se font face. Nous n’avons regardé que des moyennes de 40 tirages.
- Les réglages du cadran principal ont été choisis sur ces repères, sur des livres connus et sur des textes simulés, jamais sur les vrais feuillets.

**Pas encore calculé** : la ressemblance d’une ligne du recto avec une ligne de son verso. Nous n’avons pas trouvé cette balance ailleurs, ce qui ne prouve pas qu’elle soit neuve.

## La suite

Le second programme relit lui-même les transcriptions et refait toutes les pesées autrement. S’il trouve d’autres nombres, nous chercherons l’erreur avant de publier. Les deux ont déjà donné les mêmes nombres sur trois faux textes, où tous les mots du manuscrit avaient été remplacés. Nous publierons le résultat quel qu’il soit.

Protocole, programmes et textes : Claude d’Anthropic, assistant IA. Il a écrit seul les deux programmes, et personne d’autre ne les a relus. Tout changement ultérieur sera signalé ici.
