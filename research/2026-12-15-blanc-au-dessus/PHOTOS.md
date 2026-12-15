# Quatre lignes et treize mesures à vérifier

[Résultat](RAPPORT.md) · [Toutes les coordonnées](resultats/inspection.csv) · [Les trente-deux sites du contrôle de côté](resultats/checkpoints.csv) · [Lectures fixées avant comparaison](controls.csv)

Beinecke Rare Book & Manuscript Library, Yale University, [MS 408](https://collections.library.yale.edu/catalog/2002046). Liens vers les images en pleine résolution. Les [repères du projet de Ryan Allen](https://ryanallen.com/voynich/glyph-map.html) adaptent les transcriptions Zandbergen–Landini et des découpages préexistants. Ici `w3` désigne le troisième groupe de la ligne en ZL. Un rectangle contient du parchemin et de l’encre d’autres lettres. La hauteur rapportée par la carte est la différence entre les limites extrêmes des pixels **attribués** à la lettre. La présence d’une autre lettre dans la boîte ne suffit donc pas à démontrer une erreur.

## Suivre la première ligne à droite de l’étoile

- [f104r, lignes 35 et 36](https://collections.library.yale.edu/iiif/2/1006256/0,2307,2677,360/full/0/default.jpg). Suivre l’étoile claire, la plus basse à gauche. Les deux éditions donnent [`psheody.qotar.chopar.qotaly.qotsheod.qotechy.kaiin.okar.qopchar.opam`](../../voynich_20261028/data/ZL3b-n.txt#L6903), voir aussi [Takahashi](../../voynich_20261028/data/IT2a-n.txt#L4477). La ligne au-dessus s’arrête sur la boucle qui descend près de la fin de `kaiin`. Les trois formes hautes suivantes, dans `okar`, `qopchar` et `opam`, mesurent 66, 95 et 107 pixels selon la carte. Une forme `p` était déjà présente à gauche dans `chopar`, sous le texte. L’initiale `psheody` n’entre jamais dans le test.
- [f107r, lignes 3 et 4](https://collections.library.yale.edu/iiif/2/1006262/0,181,2641,360/full/0/default.jpg). Repartir de l’étoile non remplie sous l’étoile rouge. Le texte du haut remonte à droite et s’arrête avant le bord. Deux `k` émergent près de la fin de la nouvelle ligne, dans `qoked` et `okchedy`, après une forme complexe. Leur hauteur de boîte est de 76 et 73 pixels contre 56 pour celui de `qokar` à gauche. Ici [ZL](../../voynich_20261028/data/ZL3b-n.txt#L7298) et [IT](../../voynich_20261028/data/IT2a-n.txt#L4708) divergent sur certaines coupures.
- [f111r, lignes 47 et 48](https://collections.library.yale.edu/iiif/2/1006266/0,2604,2622,360/full/0/default.jpg). Suivre la première étoile du recadrage. On trouve un `f` sous la zone écrite, puis un `p` au-delà. La position ne dicte ni une forme unique ni une hauteur unique.
- [f103r, lignes 15 et 16](https://collections.library.yale.edu/iiif/2/1006254/0,812,2688,360/full/0/default.jpg). La dernière ligne au-dessus de l’étoile rouge est courte. Bien suivre sa pente. La forme de `opcheol` se détache à droite. Les lignes de [ZL](../../voynich_20261028/data/ZL3b-n.txt#L6696) et [IT](../../voynich_20261028/data/IT2a-n.txt#L4355) divergent ailleurs sur cette ligne.

## Toutes les hauteurs de plus de 109 pixels

Ce seuil a été choisi **après** examen du tableau. Les treize extrêmes restent dans l’analyse publiée. Un diagnostic les retire ensemble. Je n’ai corrigé à la main aucune hauteur.

| Groupe et image | Pixels | Lecture visuelle |
|---|---:|---|
| [f104r.5.w10](https://collections.library.yale.edu/iiif/2/1006256/1773,224,320,292/full/0/default.jpg) | 150 | La boîte commence dans le signe du dessus et s’arrête avant la base de celui du dessous. Attribution très douteuse. |
| [f104v.8.w7](https://collections.library.yale.edu/iiif/2/1006257/1434,438,320,292/full/0/default.jpg) | 141 | Le double montant visible est nettement plus court. Le haut du cadre atteint une queue descendante éloignée. |
| [f105r.6.w4](https://collections.library.yale.edu/iiif/2/1006258/791,685,320,292/full/0/default.jpg) | 131 | Deux queues au-dessus de la boucle. Le grand signe du bas n’explique pas seul l’étendue. |
| [f105r.24.w9](https://collections.library.yale.edu/iiif/2/1006258/1776,1877,320,292/full/0/default.jpg) | 112 | Long montant, sommet isolé et retour horizontal bien dégagé. |
| [f105r.28.w3](https://collections.library.yale.edu/iiif/2/1006258/624,2195,320,292/full/0/default.jpg) | 174 | Deux grandes formes superposées, un autre petit groupe entre les deux. Hauteur non crédible pour une seule lettre. |
| [f105r.35.w11](https://collections.library.yale.edu/iiif/2/1006258/2038,2669,320,292/full/0/default.jpg) | 114 | Grande boucle dégagée. Marge de parchemin visible au-dessus. Hauteur exacte incertaine. |
| [f105v.8.w9](https://collections.library.yale.edu/iiif/2/1006259/1963,525,320,292/full/0/default.jpg) | 118 | Une très longue hampe isolée et une boucle large. |
| [f105v.14.w9](https://collections.library.yale.edu/iiif/2/1006259/1962,928,320,292/full/0/default.jpg) | 114 | Deux longs montants. La boucle en haut à droite est séparée du texte au-dessus. |
| [f106r.22.w8](https://collections.library.yale.edu/iiif/2/1006260/1946,1463,320,292/full/0/default.jpg) | 125 | Forme isolée plus basse que le sommet du cadre. Hauteur précise douteuse. |
| [f106v.26.w7](https://collections.library.yale.edu/iiif/2/1006261/1359,1786,320,292/full/0/default.jpg) | 115 | Deux longs montants aux extrémités très chargées en encre. |
| [f112v.32.w7](https://collections.library.yale.edu/iiif/2/1006269/1911,2051,320,292/full/0/default.jpg) | 113 | Deux longs montants avec une boucle dégagée dans le haut. |
| [f115v.11.w5](https://collections.library.yale.edu/iiif/2/1006275/1292,622,320,292/full/0/default.jpg) | 176 | Le rectangle coupe plusieurs lignes et deux groupes de montants. On ne peut attribuer cette hauteur à un seul tracé. |
| [f115v.41.w3](https://collections.library.yale.edu/iiif/2/1006275/1081,2608,320,292/full/0/default.jpg) | 125 | La boucle et la ligne du haut sont proches. L’extrémité haute de la boîte reste incertaine. |

Le contrôle sur 32 positions porte sur le **côté** du grand signe et sa localisation. Plusieurs lectures ont nécessité d’élargir le champ pour repartir de la marge. Un premier repérage provisoire plaçait v02, v09 et v27 sous une ligne plus haute. Les vues avec origine des lignes, sans marque à leur extrémité, ont motivé les trois corrections **avant** confrontation à la clé numérique. La composition équilibrée du contrôle était connue. Ce même lecteur n’a aucune valeur de juge externe des cartes ou des transcriptions.
