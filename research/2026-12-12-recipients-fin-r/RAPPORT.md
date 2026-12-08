# L'absence de la fin `r` sur les étiquettes de récipients tient-elle ?

12 décembre 2026. **Aucun mot traduit.** Les formes citées désignent des suites de signes.

**Résultat.** L'observation résiste aux contrôles, mais elle n'est pas confirmée. Les récipients restent le seul type d'étiquette du manuscrit sans aucune fin `r`. La seule prédiction nouvelle, sur les tubes et bassins de la section des bains, échoue. Et pour environ la moitié des récipients, deux lecteurs indépendants jugent incertain que l'inscription appartienne au récipient plutôt qu'à la racine voisine. La piste reste une piste.

Le [protocole](PROTOCOLE.md) a été commité avant les calculs (commit `ac83bf7`). Il précisait que seul le point B pouvait confirmer quelque chose.

## A. L'observation est-elle solide ? Oui, à titre descriptif

Les 40 étiquettes de récipients du manuscrit sont toutes sur les 12 pages déjà étudiées ; 36 sont lisibles. Il n'existe donc aucune étiquette de récipient nouvelle sur laquelle refaire le test.

| Type d'étiquette (ZL) | Étiquettes lisibles | Premier mot finissant par `r` | Part |
|---|---:|---:|---:|
| **Récipient** | **36** | **0** | **0 %** |
| Fragment de plante | 189 | 31 | 16 % |
| Étoile | 74 | 21 | 28 % |
| Figure des bains | 62 | 8 | 13 % |
| Tube ou bassin | 46 | 4 | 9 % |
| Zodiaque | 291 | 33 | 11 % |
| Sans objet précis | 279 | 39 | 14 % |

- Le résultat est le même avec le dernier mot de l'étiquette : 0 sur 36.
- Takahashi, qui a lu les signes de son côté, donne aussi 0 sur 33.
- Le signe `r` n'est pas absent de ces étiquettes : `otorchety`, `otoram`, `daramdal`, `odory`, `korainy` le portent à l'intérieur. Seule la position finale manque.

Ces comptes décrivent les données qui ont fait naître l'observation. Ils ne la prouvent pas. [Détail](RESULTATS.json)

## B. Prédiction nouvelle : tubes et bassins — non confirmée

Si la fin `r` était évitée près d'un contenant, les étiquettes des tubes et bassins devraient la porter moins souvent que celles des figures des mêmes pages.

| Transcription | Tubes et bassins finissant par `r` | Figures finissant par `r` | Probabilité unilatérale |
|---|---:|---:|---:|
| ZL | 3 sur 36 (8 %) | 6 sur 52 (12 %) | 0,55 |
| IT | 2 sur 36 (6 %) | 6 sur 53 (11 %) | 0,17 |

L'écart va dans le sens prédit mais reste dans le hasard. Un tube n'est pas un pot : cet échec n'efface pas l'observation, il ne la renforce pas non plus.

## C. Les étiquettes appartiennent-elles bien aux récipients ? Pour la moitié, c'est incertain

Deux lecteurs IA séparés ont reçu les images des pages, sans transcription ni hypothèse, et ont compté les récipients et leurs inscriptions.

| Pages | Loci de récipient dans ZL | Lecteur 1 : inscriptions (douteuses) | Lecteur 2 : inscriptions (douteuses) | Place de l'inscription |
|---|---:|---:|---:|---|
| f88r | 3 | 3 (2) | 1 (3) | à côté |
| f88v, f89r1, f89r2 | 11 | 10 (7) | 10 (6) | à côté |
| f89v1, f89v2 | 5 | 5 (3) | 5 (2) | à côté |
| f99r | 4 | 4 (1) | 4 (1) | sur le récipient |
| f99v | 4 | 4 (0) | 4 (0) | sur le récipient |
| f102r1, f102r2 | 8 | 8 (2) | 7 (2) | sur le récipient |
| f102v1, f102v2 | 5 | 4 (2) | 3 (1) | sur le récipient |
| **Total** | **40** | **38** | **34** | |

Les comptes des lecteurs sont proches de ceux de la transcription. Mais les deux lecteurs signalent le même problème, chacun de son côté : sur les feuillets 88 et 89, l'inscription est un mot placé entre le récipient et la première racine de la rangée, et peut être l'étiquette de cette racine. Sur les feuillets 99 et 102, l'inscription est écrite sur le corps du récipient et l'attribution est sûre. [Relevés](lecteur_1.json) · [second relevé](lecteur_2.json) · [comparaison](ATTRIBUTION.json)

Compte refait selon cette distinction, ajouté après le relevé des lecteurs et donc purement descriptif :

| Place de l'inscription | Récipients finissant par `r` | Fragments finissant par `r` | Probabilité unilatérale |
|---|---:|---:|---:|
| Sur le récipient (f99, f102) | 0 sur 17 | 13 sur 78 | 0,039 |
| À côté (f88, f89) | 0 sur 19 | 9 sur 63 | 0,085 |

L'absence de `r` final se retrouve dans les deux groupes, y compris là où l'attribution est sûre. Mais il ne reste alors que 17 étiquettes, et ces probabilités portent sur les données qui ont suggéré l'observation.

## Bilan

- **Ce qui tient :** 0 fin `r` sur 36 étiquettes de récipients, dans deux transcriptions humaines, sur les deux mises en page, alors que tous les autres types en ont de 9 à 28 %.
- **Ce qui manque :** une confirmation sur des données neuves. Le manuscrit n'a pas d'autres récipients étiquetés, et la prédiction sur les tubes et bassins échoue.
- **Ce qui affaiblit :** l'observation a été trouvée parmi 54 unités essayées (probabilité corrigée 0,087 le 10 décembre), et 19 des 36 attributions sont incertaines.
- **Explication banale possible :** la fin `r` est liée à certaines familles de mots. Si les étiquettes de récipients sont d'une autre famille pour une raison de mise en page ou de longueur, la fin `r` y manquerait sans rien dire du contenu.

Cette observation ne peut pas être tranchée avec le seul manuscrit. Elle reste notée comme une régularité à garder en tête, pas comme un résultat.

## Reproduction

Python 3 avec NumPy et SciPy, depuis ce dossier :

```sh
python3 verifier.py RESULTATS.json
python3 attribution.py ATTRIBUTION.json
```

Les vues données aux lecteurs sont des découpes des images Yale 161 à 164, 175, 176 et 180 à 182 de `voynich_resources/yale/image_index.json` ; elles ne sont pas copiées ici.
