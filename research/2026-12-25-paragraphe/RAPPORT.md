# La ressemblance des mots voisins s’arrête-t-elle avec le paragraphe ?

25 décembre 2026. [Protocole publié avant l’épreuve](PROTOCOLE.md) · [Méthode, en anglais](METHODS.md) · [Résultats](RESULTAT.json) · [Essais](ESSAIS.json) · [Calculs ajoutés après coup](APRES_COUP.json)

**Non, elle passe.** Les mots d’un paragraphe ressemblent presque autant à ceux du paragraphe voisin qu’à ceux de leur propre paragraphe. Cette épreuve ne donne donc aucun indice sûr d’un sujet qui changerait avec le paragraphe.

**Le scribe ne repart pas à neuf non plus.** Ses habitudes les plus ordinaires restent presque les mêmes d’un paragraphe à l’autre.

**Cela ne prouve pas que le texte est vide.** Les recettes d’un vrai livre de cuisine, versées dans les mêmes pages, donnent la même réponse 36 fois sur 40. Les recettes voisines y emploient les mêmes mots.

## La balance

On prend une ligne, puis deux autres à la même distance, l’une au-dessus, l’autre au-dessous. Une seule est dans son paragraphe. Laquelle lui ressemble le plus ? Nous avons fait environ 5 900 pesées.

| Ressemblance en plus, par rapport aux autres feuilles | Les trois scribes | Scribe 1 | Scribe 2 | Scribe 3 |
|---|---:|---:|---:|---:|
| Même paragraphe | 63 % | 73 % | 50 % | 71 % |
| Paragraphe voisin | 53 % | 59 % | 46 % | 56 % |
| **Réponse** | ***elle passe*** | *indécis* | *elle passe* | *elle passe* |

Ces nombres viennent de la transcription ZL. L’autre, IT, donne les mêmes réponses. Chez le scribe 1, celui de la plupart des pages de plantes, les marges sont trop larges pour répondre.

**Une petite part s’arrête peut-être au paragraphe.** Dans ZL, c’est sûr. Dans IT, non. Il fallait que ce soit sûr dans les deux.

## Quelle part s’arrête ? (après coup)

Voici ce que donnent des textes connus, versés dans les mêmes pages. Pour chacun, c’est le livre du milieu sur 40.

| Texte | Part de la ressemblance qui s’arrête au paragraphe |
|---|---:|
| Main qui change d’habitudes à chaque paragraphe | tout |
| *Macer floridus*, une plante par paragraphe | 85 % |
| Pline, un chapitre par paragraphe | 45 % |
| Recettes de Munich, une par paragraphe | 33 % |
| **Le manuscrit** | **13 à 17 %** |
| Mots repris plus haut dans la page | 6 % |
| Recettes de Dresde, une par paragraphe | 3 % |
| Main qui change peu à peu | 1 % |

Pour le manuscrit, la part exacte est mal connue : entre 0 et 31 %. Aucun des 80 livres de Pline et de *Macer* ne descend aussi bas. Avec les recettes de Dresde, une trentaine de livres sur 40 y arrivent.

## Ce que cela dit de la fabrication

- **Le paragraphe marque la page, il change peu les mots.** Il a sa grande lettre et sa première ligne à part (règles [7 et 8](../../docs/REGLES_DES_SCRIBES.md)). Mais les mots continuent à peu près comme avant.
- **Commencer un paragraphe n’est pas un nouveau départ pour la main.** Ses paires de signes les plus ordinaires se ressemblent autant des deux côtés : 16 % de plus qu’entre feuilles différentes, dans le même paragraphe comme dans le voisin. Nous avons fait 120 faux livres où la main change d’habitudes à chaque paragraphe, plus ou moins fort. Dans tous, cela se voit plus que dans le manuscrit (après coup).
- **Le scribe ne puise pas seulement dans le paragraphe qu’il écrit.** Nous avons fait 40 faux livres ainsi. Tous penchent plus que le manuscrit (après coup).

Restent au moins trois explications, que cette épreuve ne sépare pas : une main qui change peu à peu, des morceaux repris dans toute la page, ou un livre dont les paragraphes voisins parlent de choses proches. Toute explication du manuscrit devra donner cette ressemblance qui traverse les paragraphes.

## Ce que cela ne dit pas

- Aucun mot n’est traduit. Rien ne dit si le texte a un sens.
- Dans l’herbier, tous les paragraphes d’une page peuvent parler de la même plante. La ressemblance passerait aussi.
- Les paragraphes sont ceux des transcriptions. Les scribes sont ceux de Lisa Fagin Davis, une attribution.
- Les livres de cuisine sont en allemand, et plus récents que le manuscrit. Ils montrent seulement comment se comporte un vrai recueil.

## Contrôles

- Le protocole, les deux programmes et les essais ont été publiés au commit `43c85aa3`, avant toute pesée. Le calcul a été lancé une fois, et les programmes n’ont pas changé depuis.
- **Fausses frontières** : quand on coupe un paragraphe en deux, la balance reste droite, comme il le faut.
- **Second programme** : 180 valeurs refaites, 0 différente. Il est du même auteur que le premier. Ce n’est donc pas une relecture indépendante.
- **Une feuille retirée, tout refait** : 46 fois sur 47, la réponse ne change pas. Sans la feuille S1, elle devient « elle s’arrête en partie ». Plus de la moitié passe toujours.
- **Autres réglages** (après coup) : mots entiers, morceaux plus longs ou plus courts, autres distances, sans les premières lignes. La plus grande part passe à chaque fois. Ce qui s’arrête semble venir des lignes toutes proches, à une ou deux lignes.
- **Ce que nous attendions** : « elle passe » pour les trois scribes réunis, et c’est arrivé. Mais nous pensions que le scribe 3 serait souvent *indécis*. C’est le 1 qui l’est.

Programmes, calcul et rédaction : Claude d’Anthropic, à la demande du responsable du dépôt. Aucun lecteur humain indépendant n’a relu cette étude.
