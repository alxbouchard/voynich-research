# Protocole · Le lien entre deux mots passe-t-il par-dessus un dessin ?

25 décembre 2026 UTC. Écrit avant le calcul. **Aucun mot traduit.** Cette épreuve compare deux façons de produire le texte. Elle ne dit pas si le Voynich porte un message.

Statut : brouillon dans une copie de travail, **pas encore déposé**. Il ne vaut comme protocole « publié avant le calcul » qu'une fois commité, avec `dessin.py` et `ETALONNAGE.json`, avant de lancer `mesurer`. Le numéro d'étude sera le premier libre à l'intégration.

## La question

Dans une ligne, la fin d'un mot oriente le début du suivant (règle 2). Ce lien s'arrête au bout de la ligne (règle 3). Parfois un dessin coupe la ligne en deux, et l'écriture reprend de l'autre côté. Entre le mot d'avant le dessin et le mot d'après, le lien passe-t-il ?

Deux explications de la règle 3 prédisent des réponses opposées :

- **Un texte composé ligne par ligne**, comme des vers ou une liste. Le lien s'arrête au bout de la ligne parce qu'une unité du texte finit là. Un dessin au milieu de la ligne n'est pas une fin d'unité : le lien devrait **passer**.
- **Un geste d'écriture.** Le scribe accorde deux mots qu'il écrit côte à côte, et traite tout bord gauche comme un début. Après un dessin, il repart : le lien devrait **s'arrêter**.

## Ce qu'on sait déjà

Toutes les pages sont connues. La réponse l'est en partie. Cette épreuve n'est donc pas à l'aveugle : elle refait, avec une mesure étalonnée et une limite fixée, une question déjà comptée.

- **Étude 163** (`REGLES.json`, branche `claude/serene-wozniak-hmaye7`, commit `b21f59c`). Par le jeu des deux couples, le lien au dessin vaut 0,505 [0,447 à 0,557] chez le scribe 1, sur 220 essais, et 0,527 [0,474 à 0,567] chez le 2, sur 73. Dans la ligne : 0,601 et 0,647. Le hasard donne 0,5. Verdict d'alors : abstention.
- **Même étude, autre mesure.** En bits, le scribe 2 garde un petit lien par-dessus les dessins : 0,12 bit sur 166 couples dans ZL (hasard 1 sur 100), 0,10 dans IT. Le scribe 1 : 0,02 bit sur 520 couples (hasard 13 sur 100). Les deux mesures ne disent donc pas la même chose du scribe 2.
- **Le mot d'après un dessin commence autrement** : par `d`, `y` ou `s` 47 et 40 fois sur 100, par `q` 2 et 9 fois, jamais par une grande lettre (étude 163).
- **Vu par l'auteur de ce protocole, avant de l'écrire** (ZL, lignes hors début de paragraphe). Après un mot en `y`, le mot d'après le dessin commence par `q` 4 fois sur 175 chez le scribe 1, 7 sur 76 chez le 2, 0 sur 8 chez le 3. Après une autre fin : 4 sur 252, 6 sur 65, 0 sur 10.
- **Étude 92.** Rien ne montre qu'un dessin coupe un mot, mais un dessin sur quatre pourrait le faire.

**Ce que j'attends.** *Il s'arrête* ou *indécis* pour les scribes 1 et 2 réunis. *Il passe* me surprendrait. Chez le scribe 2 seul, je n'attends rien de net.

## Ce qu'on compte

**Les couples.** Dans les lignes de paragraphe, chaque endroit où la transcription note un dessin (`<->` ou `<~>`) entre deux mots : le dernier signe du mot d'avant, le premier signe du mot d'après. Signes douteux écartés. Lecture des transcriptions : programme de l'étude 163, sans changement. Scribes 1 et 2. Le scribe 3 n'a que 23 couples, les 4 et 5 moins de 40 : ils ne sont pas jugés.

**La note d'un couple.** Comme dans l'étude 163 : la table des fins et des débuts est apprise dans les lignes des *autres* scribes, sur d'autres feuilles. La note dit si ce début suit cette fin plus souvent que par hasard.

**Le lien.** Pour chaque couple, la note du vrai début, moins la note moyenne des débuts des autres couples au dessin de la même page. On compare donc un mot d'après dessin à d'autres mots d'après dessin, et sa place à part ne fausse pas la mesure. Une page qui n'a qu'un couple ne compte pas.

**La part du lien.** Le lien moyen au dessin, divisé par le lien moyen dans la ligne, calculé de la même façon. 0 : rien ne passe. 1 : autant que dans la ligne.

**La marge d'erreur.** 2 000 tirages de feuilles pliées entières, numérateur et dénominateur ensemble, à 95 %.

## La règle de décision

Fixée avant le calcul, pour les scribes 1 et 2 réunis :

| Réponse | Condition, dans ZL **et** dans IT |
|---|---|
| *Il passe* | toute la marge est au-dessus de 0,30 |
| *Il s'arrête* | toute la marge est au-dessous de 0,30 |
| *Indécis* | sinon, ou si ZL et IT ne s'accordent pas |

**Pourquoi 0,30 et pas 0,50.** Après un dessin, `q` est rare. Or `q` porte une grande partie du lien. Un scribe simulé qui garde tout le lien, mais avec les débuts d'après dessin, ne montre qu'une part de 0,6. Celui qui en garde la moitié montre 0,30 : c'est la limite. Un premier étalonnage avait essayé 0,50. Il ne reconnaissait presque jamais un lien entier, et la limite a été déplacée. Ce choix a été fait sur des scribes simulés seulement.

**On s'abstient** si, dans l'une des deux transcriptions, moins de 400 couples ou moins de 20 feuilles entrent dans le compte, ou si le lien dans la ligne n'est pas positif.

## L'épreuve peut-elle trancher ?

Oui pour les deux scribes réunis, d'après `ETALONNAGE.json` : 300 scribes simulés par cas, qui gardent les vraies fins et les vraies pages. Le programme n'y lit jamais quel début suit quelle fin autour d'un dessin.

| Scribe simulé | Part médiane | *S'arrête* | *Indécis* | *Passe* |
|---|---:|---:|---:|---:|
| Rien ne passe (débuts mêlés dans la page) | 0,00 | 263 · 286 | 37 · 14 | 0 · 0 |
| Un quart du lien | 0,16 · 0,15 | 100 · 119 | 200 · 181 | 0 · 0 |
| La moitié | 0,30 | 4 · 8 | 284 · 286 | 12 · 6 |
| Tout le lien, débuts d'après dessin | 0,62 · 0,60 | 0 · 0 | 27 · 17 | 273 · 283 |
| Tout le lien, débuts ordinaires | 0,84 · 0,83 | 0 · 0 | 2 · 0 | 298 · 300 |

Premier nombre : ZL. Second : IT. Les deux transcriptions ne sont pas simulées ensemble : la réponse commune sera un peu plus souvent *indécis*.

- Un lien nul et un lien entier reçoivent la bonne réponse près de neuf fois sur dix, et jamais la mauvaise.
- **L'épreuve ne sépare pas « rien » d'« un quart ».** *Il s'arrête* veut dire « moins de la moitié », pas « nul ».
- **Un scribe à la fois, elle est trop faible.** Scribe 1, rien ne passe : *s'arrête* 161 et 198 fois sur 300. Scribe 2, tout le lien : *passe* 157 et 179 fois. Leurs réponses seront données, sans compter pour la conclusion.

## Comptes ajoutés, sans réponse en un mot

Prévus ici, mais sans effet sur la conclusion :

1. Chaque scribe à part.
2. **Le signe ôté.** Quand le mot d'après le dessin commence par `d`, `y` ou `s` devant `ch` ou `sh`, on prend ce `ch` ou ce `sh` pour début. C'est le cas que l'étude 167 lit le plus souvent comme un signe ajouté. Si la part monte nettement, le lien était caché par le signe, pas arrêté. Aucun étalonnage n'a été fait pour ce compte.
3. Le résultat sans une feuille, n'importe laquelle.

Tout autre compte fait ensuite sera dit « après coup ».

## Ce que chaque réponse voudra dire

- ***Il s'arrête.*** Le lien de la règle 2 ne franchit pas un dessin, ou en garde moins de la moitié. C'est ce que prédit un geste d'écriture. Un texte composé ligne par ligne ne l'explique que si le texte était aussi composé autour des dessins, morceau par morceau. La règle 3 gagne une précision, aucune règle ne gagne sa quatrième preuve.
- ***Il passe.*** Le lien suit le texte par-dessus le dessin. L'idée d'un accord entre deux mots écrits côte à côte perd son meilleur appui, et la page des règles devra le dire.
- ***Indécis.*** On ne conclut rien, et on ne recompte pas autrement pour obtenir une réponse.

## Ce que l'épreuve ne dira pas

- Si le dessin était là avant le texte. Les marques de dessin sont celles des transcripteurs, pas une mesure sur photo.
- Si la largeur du dessin compte. La carte de Ryan Allen permettrait de la mesurer, mais elle ne situe pas tous les mots. Ce n'est pas prévu ici.
- Rien des scribes 3, 4 et 5.
- Si le texte a un sens. Un geste d'écriture peut s'ajouter à un texte comme à une suite sans message.
- La mesure ne voit que le lien tel qu'il existe dans les lignes des autres scribes. Un lien d'une autre sorte, propre aux mots d'après dessin, lui échappe : la mesure en bits de l'étude 163 en a peut-être vu un chez le scribe 2.

## Pour refaire

```sh
python3 -B dessin.py etalonner   # ETALONNAGE.json, déjà fait
python3 -B dessin.py essai       # la mesure entière sur des débuts mêlés : vérifie le programme, ne dit rien
python3 -B dessin.py mesurer     # la réponse. À lancer une seule fois, après le dépôt de ce protocole
```

Bibliothèque standard seule. Le programme lit `research/2026-12-22-regles-des-scribes/regles.py`, qui n'existe que sur la branche `claude/serene-wozniak-hmaye7`. Depuis `main`, donner dans la variable `DEPOT` le chemin d'une copie de cette branche. Les deux transcriptions sont les mêmes sur `main` (`718162a`) et sur cette branche.

**Déjà lancé :** `etalonner` et `essai`. **Pas lancé :** `mesurer`. Un second programme, écrit sans voir le premier, reste à faire avant le calcul, comme pour les études 164 à 175.

Rédaction : Claude d'Anthropic, à la demande du responsable du dépôt. Aucune relecture, ni par une autre instance, ni par un lecteur humain.
