# Protocole · Où s’applique la règle 6 ?

23 décembre 2026. Écrit et publié **avant** le calcul. [Programme](dessus.py) · [Second programme, pour contrôler](recompte.py) · [Essais sur des scribes simulés](ETALONNAGE.json) · [Méthode, en anglais](METHODS.md)

## La question

Deux lignes qui se suivent commencent par le même signe moins souvent que par hasard. C’est la [règle 6](../../docs/REGLES_DES_SCRIBES.md#6-deux-lignes-de-suite-évitent-le-même-début). On ne sait pas encore pourquoi. Cette épreuve cherche d’abord **où** le scribe évitait le signe du dessus.

- **Partout ?** Le scribe évitait ce signe même au milieu des lignes.
- **À chaque départ ?** Le scribe évitait ce signe en commençant une ligne, et aussi en reprenant après un dessin. Par habitude, ou parce qu’il ne regardait au-dessus qu’à ces moments.
- **Au début de la ligne surtout ?** À cause d’un ordre entre les débuts de ligne, du contenu, ou d’un regard jeté surtout là.

Deux endroits peuvent départager ces réponses.

- **Après un dessin.** Le texte reprend à droite du dessin et forme un second bord gauche. Mais la ligne, elle, a déjà commencé.
- **Au milieu de la ligne.** Un mot commence parfois juste sous le début d’un autre, loin de tout bord.

| Après un dessin | Au milieu | Réponse |
|---|---|---|
| il évite | il évite | **partout** |
| il évite | il n’évite pas | **à chaque départ** |
| il n’évite pas | il n’évite pas | **au début de la ligne surtout** |
| il n’évite pas | il évite | **partout mais faiblement**, ou partout sauf après un dessin |

La page des règles annonçait une épreuve plus courte, après un dessin seulement. Elle disait qu’un oui parlerait pour l’œil. C’était trop dire. Le milieu de la ligne a été ajouté avant tout calcul.

## Comment on compte

On lit le manuscrit dans deux transcriptions, ZL et IT. Seul le scribe 1 a assez de lignes coupées par un dessin. La première ligne de chaque paragraphe est laissée de côté, comme pour la règle 6.

- **Après un dessin.** On compare le premier signe écrit après le dessin sur deux lignes qui se suivent, coupées chacune par un seul dessin.
- **Au milieu.** On compare le premier signe de deux mots qui commencent l’un sous l’autre, à une largeur de signe près. Aucun n’ouvre la ligne ni ne suit un dessin. Leur place vient de la [carte de Ryan Allen](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md).
- **Une répétition** : le même signe dessous et dessus. `ch`, `sh`, `cth`, `ckh`, `cph` et `cfh` comptent chacun pour un seul signe. Un signe illisible est écarté.
- **Le hasard** : la moyenne de tous les mélanges de ces signes dans leur page.
- **Le score** : les répétitions vues, divisées par celles du hasard. 1 : comme au hasard. 0,5 : deux fois moins.
- **La marge d’erreur** : on refait le score 20 000 fois, avec des feuilles pliées tirées au sort. La marge contient 95 résultats sur 100.

| Scribe 1 | ZL | IT |
|---|---:|---:|
| Paires après un dessin | 187 | 189 |
| Répétitions au hasard | 37 | 40 |
| Paires au milieu | 1 452 | 1 307 |
| Répétitions au hasard | 233 | 211 |

## La décision, fixée d’avance

| Verdict | Condition, dans ZL **et** dans IT |
|---|---|
| **Il évite** | toute la marge est sous 1 (par exemple 0,45 à 0,80) |
| **Il n’évite pas** | la marge atteint ou dépasse 1, et reste tout entière au-dessus de 0,65 (0,75 à 1,20) |
| **Indécis** | tout autre cas (0,55 à 1,10), ou désaccord entre ZL et IT |

- Un verdict indécis laisse plusieurs réponses possibles. On n’en choisira pas une, et la règle 6 ne changera pas.
- « Il n’évite pas » ne veut pas dire « jamais ». Un évitement bien plus faible qu’au début de la ligne reste possible.
- On ne changera ni les limites ni le tri des lignes. On ne choisira pas une transcription contre l’autre.
- Une précision s’ajoutera si elle vaut dans ZL **et** dans IT. Si toute la marge dépasse 1 : « le signe se répète plus que par hasard ». Si toute la marge est sous 1, mais au-dessus du score d’un scribe simulé qui évite aussi fort qu’au début de la ligne : « il évite, mais moins qu’au début de la ligne ».
- Ce score de repère vaut 0,54 (ZL) et 0,51 (IT) après un dessin, 0,19 et 0,21 au milieu. On ne comparera donc pas les scores des deux endroits.

## L’épreuve peut-elle trancher ?

Des programmes, les scribes simulés, réécrivent les pages avec les mêmes signes. Ils évitent celui du dessus aux endroits voulus, aussi fort qu’au début de la ligne. Voici les réponses, ramenées à 100 essais.

| Il évite… | Juste | Plusieurs | Fausse |
|---|---:|---:|---:|
| partout | 100 | 0 | 0 |
| à chaque départ | 95 | 4 | 1 |
| au début de la ligne seulement | 81 | 16 | 3 |

- **Son point faible.** Si le scribe n’évitait qu’une fois sur deux après un dessin, la réponse serait juste 32 fois sur 100 et fausse 27 fois. Les 41 autres fois, plusieurs réponses resteraient possibles.
- **Au milieu**, une ressemblance entre deux lignes voisines pourrait cacher un évitement faible.
- **Pourquoi 0,65 ?** Cette limite est plus haute que 0,54, pour ne pas conclure trop vite qu’il n’évite pas.
- **Le contrôle.** Au début des mêmes lignes, l’épreuve retrouve bien l’évitement connu : 5 répétitions au lieu de 22, dans ZL comme dans IT.

## Ce qu’on savait déjà

- Toutes ces pages ont déjà été étudiées. ZL et IT transcrivent le même manuscrit : leur accord protège d’une erreur de lecture, pas du hasard.
- On connaît l’évitement au début de la ligne, et les signes présents aux deux autres endroits. **Les répétitions n’y ont pas été comptées.** Quelques lignes ont été vues en ouvrant les fichiers. Une paire est déjà publiée : à f53r, deux reprises de suite après un dessin commencent par `y` ([étude 92](../2026-12-14-autour-des-tiges/RAPPORT.md)).
- Après un dessin, `d`, `y` ou `s` ouvrent 45 mots sur 100, contre 42 au début de la ligne et 24 au milieu. L’endroit ressemble donc à un départ.
- Au milieu, un mot ressemble un peu à celui du dessus ([étude 93](../2026-12-14-reperes-du-copiste/RAPPORT.md)). « Partout » paraît donc peu probable.
- Nous n’avons trouvé cette mesure ni dans ce dépôt, ni sur le web. Elle existe peut-être : le forum voynich.ninja et un article proche ([Steckley et Steckley, 2024](https://arxiv.org/abs/2404.13069)) n’ont pas pu être rouverts.

## Les autres mesures

Deux ont un rôle fixé d’avance.

- **Après un dessin, les paires bien alignées** : 120 sur 187 dans ZL. Si leur verdict est l’opposé du verdict principal, on l’écrira à côté de la réponse.
- **Au milieu, les mots décalés** de deux à quatre largeurs de signe. Ils servent seulement si la réponse est « partout », la première du tableau. On divise le score des mots bien placés l’un sous l’autre par celui des mots décalés. Si toute la marge de ce rapport est sous 1, dans ZL et dans IT, c’est surtout le signe juste au-dessus qui était évité. Sinon, on dira seulement que des signes de la ligne d’avant l’étaient.

Le reste sera décrit, sans conclusion : les scribes 2 et 3, l’ordre de lecture (du début de la ligne au dessin, puis au début de la ligne suivante), le hasard calculé comme sur la page des règles, les mélanges au hasard et le détail par signe.

## Ce que la réponse ne dira pas

- Elle dira **où**, pas pourquoi. Elle ne suffira pas à la quatrième preuve, qui demande d’écarter toutes les autres explications.
- « À chaque départ » aurait encore deux autres causes possibles. Le texte à droite du dessin a pu être écrit à part, avec ses propres débuts de ligne. Et au départ, le mot d’avant ne commande pas le premier signe (règle 3) : le scribe y était peut-être seulement plus libre.
- Elle vaudra pour le scribe 1. Après un dessin, elle repose sur 23 feuilles (24 dans IT). Elle ne dira rien du sens du texte.

## La suite

1. Lancer `python3 -B dessus.py mesurer`, puis `python3 -B recompte.py`.
2. Les deux programmes doivent donner les mêmes comptes, et les mêmes bornes à 0,03 près : les tirages au sort suffisent à expliquer un tel écart. On garde alors la marge du premier programme. Sinon, on cherchera l’erreur et on publiera les deux comptes. Ce texte fait foi, et la [méthode en anglais](METHODS.md) pour les détails : on corrigera le programme d’après eux, jamais l’inverse.
3. Publier le résultat, quel qu’il soit, puis l’ajouter à la page des règles.

Protocole et programmes : Claude d’Anthropic, assistant IA. D’autres instances les ont critiqués, sur des copies où ces signes étaient mélangés. L’une d’elles a toutefois entrevu l’effet d’une douzaine de vraies lignes sur une mesure secondaire, l’ordre de lecture. Aucun humain ne les a relus. Tout changement après la publication sera signalé ici.
