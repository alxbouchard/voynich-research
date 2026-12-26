# Round 17 · Un autre livre avec les mêmes dessins dans le même ordre ?

**J'ai trouvé des séries partielles avec des titres lisibles. Aucun des livres examinés ne donne une suite de légendes que l'on puisse reporter sur les personnages ou sur les plantes du Voynich.** La différence se voit sur deux pages.

| Scène | Beinecke MS 408 | Heidelberg, Cod. Pal. germ. 298 |
|---|---|---|
| Le quadrupède à la place du Scorpion | [73r](https://collections.library.yale.edu/iiif/2/1006206/full/1100,/0/default.jpg) | [147r](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/147r.jpg), titre du Scorpion en rouge |
| L'homme à l'arbalète | [73v](https://collections.library.yale.edu/iiif/2/1006207/full/1100,/0/default.jpg) | [147v](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/147v.jpg), titre du Sagittaire en rouge |

Un détail du [feuillet 147r](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/147r.jpg) montre comment vérifier la lecture. La ligne noire au-dessus du titre rouge donne encore *Libra*, la Balance. À droite du quadrupède, l’initiale rouge et les petites lettres noires donnent *Scorpio*. On peut suivre la fin d’une notice et le début de la suivante.

La Vierge et la Balance les précèdent dans les deux livres. La suite des signes est prévisible dans un calendrier. L'animal sans pinces suivi d'un arbalétrier est plus instructif. À Heidelberg, on sait ce que désigne le titre. Les petites figures qui entourent ces motifs à Yale n'ont aucun équivalent individuel sur ces deux pages. [Ce rapprochement avait déjà été signalé](https://stephenbax.net/?p=1755).

## Ce qui a changé

- [Zodiaque](ZODIAQUE.md). **18 séries issues de 15 autres manuscrits**, 211 emplacements, 209 dessins visibles et deux découpes. Aucun ne rend les douze panneaux conservés de Yale, y compris les deux Béliers et les deux Taureaux. Cinq donnent les dix signes dans l'ordre si l'on fusionne les répétitions. Dans [un livre daté de 1429](https://kdih.badw.de/datenbank/handschrift/87/1/13), le Sagittaire est tour à tour un centaure et un arbalétrier humain. Un même thème peut changer de forme dans le même volume.
- [Six images que l'on peut prévoir](DEGRES.md). Dans deux manuscrits allemands apparentés, les mêmes deux séries de trois scènes réapparaissent aux six degrés prévus. Les légendes permettent de vérifier jusqu'au **morceau de bois qu'un ours tient dans sa gueule**. Aucun des deux triplets ne se retrouve au signe voisin. Les trente personnages des deux Béliers de Yale ne reproduisent pas ces scènes. Ce contrôle confirme qu'une véritable suite peut être distinguée d'une simple égalité du nombre de places.
- [Plantes](PLANTES.md). Cinq livres examinés dans six séries. Sur 384 premiers choix en partie redondants, 165 satisfont le critère sur les deux rectos. **Un seul** le satisfait ensuite sur les deux versos. Le cas de Munich se défait à l'examen des racines et du feuillage. Deux dessins à légendes concordantes entre Florence et Penn montrent cependant qu'une compilation peut inverser l'ordre. La méthode avec des lacunes échoue sur le second contrôle. Elle n'a pas été appliquée à Yale.

## Décision

Je retiens la circulation de **conventions iconographiques** comme explication plausible de la ressemblance des centres. L'existence d'une copie, la parenté précise des livres, le sens et même la fonction des annotations du Voynich restent indéterminés. Je m'arrête sur ces comparaisons. Un nouveau témoin décisif devrait permettre de désigner à l'avance plusieurs détails non imposés par le calendrier, puis de retrouver ces détails et leurs légendes ailleurs dans une partie laissée de côté. Par exemple, une suite de porteurs d'étoiles dans le même ordre avec des gestes, des contenants et des accessoires distinctifs. Sans ces correspondances, une proposition de traduction manquerait de contrôle.

## Refaire la vérification

Depuis ce dossier, avec Python 3.9 ou ultérieur et sa bibliothèque standard, sans réseau.

```sh
python3 -B verifier.py
```

Cette commande contrôle les empreintes du dossier et recompte les tableaux, les prévisions des versos, les chaînes et les décisions. Elle n'effectue ni nouvelle lecture des dessins ni inférence visuelle. Voir [les sources, les limites et la chronologie](SOURCES.md) et [la méthode complète en anglais](METHODS_EN.md) pour repartir des images.

Pour retrouver les fichiers de départ, ouvrir les [223 positions des cycles](images.csv), les [90 petites scènes](degres.csv) et leurs [vues originales](sources_degres.csv). La commande `python3 -B reperes.py` liste les adresses et les empreintes des 1 983 images du calcul botanique en utilisant aussi les catalogues de l'étude 90. Elle ne télécharge rien.

[Critères initiaux](PROTOCOLE.md) · [Suite par degrés](AVANT_DEGRES.md) · [Plantes](AVANT_PLANTES.md) · [Trois témoins supplémentaires](AVANT_FAMILLES.md) · [Suites à lacunes](AVANT_LACUNES.md)

Ce complément du 26 décembre 2026 prolonge [l'étude 90](../2026-12-14-manuscrits-apparentes/RAPPORT.md) et le [round 16](https://github.com/alxbouchard/voynich-research/pull/70). Ni l'examen de documents déjà publiés ni un second calcul par la même équipe ne sont une réplication indépendante.
