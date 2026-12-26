# Sources, repérage et conditions de consultation

Consultation le 26 décembre 2026. Les [886 références d’images](images.csv) donnent chacune la notice, le fichier effectivement consulté, sa largeur, sa hauteur et son empreinte SHA-256. Les [45 références de catalogues et de texte](metadonnees.csv) couvrent cinq manifestes, les 37 notices de la Morgan, une page de Somni et les deux formats de Textor. Aucune image de bibliothèque ni édition intégrale n’est recopiée dans cette contribution Git. Consulter les conditions de chaque établissement avant toute réutilisation.

## Comment trouver une scène

Pour la chute de Trituli, chercher `E20` dans [les vues](vues.csv). Les trois versions sont M20, V22 et R37. Les pointages sont dans [les lectures](lectures.csv), sous M20-1, V22-1 et R37-1. Leurs images de travail sont M20a, V22z et R37z. Dans la colonne `facsimile` du registre d’images on retrouve le fichier précis auquel rapporter les deux extrémités. La colonne `notice` mène au contexte. L’origine est l’angle supérieur gauche, x croît à droite, y vers le bas. Garder l’orientation de la bibliothèque. Les coordonnées approximatives sont en pixels de l’image identifiée, sans mise à l’échelle. Le suffixe `a` signale un détail fourni par la Morgan, `z` une vue plus grande et `t` le verso précédant le recto. V17t désigne donc 16v.

## Les manuscrits

| Code | Établissement et accès | Périmètre retenu |
|---|---|---|
| M | The Morgan Library & Museum, New York. [MS G.74, première notice](https://ica.themorgan.org/manuscript/page/1/77063), *De balneis Puteolanis*, Italie, vers 1400 | 37 notices et le premier détail de chacune. M31 montre une présentation. Les notices ne sont pas des numéros de folio. Se reporter aussi au [détail 33r](https://ica.themorgan.org/manuscript/page/33/77063). |
| V | Universitat de València, Biblioteca Històrica, Somni. [BH Ms. 838, f. 4v](https://weblioteca.uv.es/cgi/view.pl?source=uv_ms_0838&div=12) | 2r à 38r, 35 épisodes, versos correspondants et 13 vues plus grandes. L’interface indique [CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/). |
| R | Biblioteca Apostolica Vaticana, [Ross.379](https://digi.vatlib.it/view/MSS_Ross.379) et [manifeste](https://digi.vatlib.it/iiif/MSS_Ross.379/manifest.json) | 12r à 48r, dont 35 épisodes, leurs 35 versos en regard et leurs 35 rectos en grand. Texte vernaculaire. |
| O | Biblioteca Apostolica Vaticana, [Ott.lat.2110](https://digi.vatlib.it/view/MSS_Ott.lat.2110) et [manifeste](https://digi.vatlib.it/iiif/MSS_Ott.lat.2110/manifest.json) | 2r à 39r. Uniquement 10r à 25r pour les 16 épisodes. Leurs 16 versos en regard et les 16 rectos en grand. Le manuscrit composite se poursuit hors du lot. |
| W | Österreichische Nationalbibliothek, [Tacuinum sanitatis, Cod. Ser. n. 2644 HAN](https://viewer.onb.ac.at/131D8986/) et [manifeste](https://api.onb.ac.at/iiif/presentation/v3/manifest/131D8986), 1380–1399 | 224 vues et 72 agrandissements. Les 206 miniatures sont W012 à W217. Les numéros sont ceux des vues, départ à 1. Les liens directs des images distinguent les pages malgré une adresse de lecteur commune. |
| H | Trinity College, Cambridge, [MS O.4.9, Héron](https://cudl.lib.cam.ac.uk/view/MS-TRINITY-O-00004-00009/125) et [manifeste CUDL](https://cudl.lib.cam.ac.uk/iiif/MS-TRINITY-O-00004-00009) | 33 faces de 2:47r à 2:63r, dont 17 rectos à schémas aussi vus en grand. La notice donne pour la copie une fourchette entre décembre 1555 et 1573. |
| T | München, Bayerische Staatsbibliothek, [Taccola, *De machinis*, Clm 28800](https://www.digitale-sammlungen.de/en/view/bsb00110814?page=51) et [manifeste](https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00110814/manifest) | Les 177 canevas du manifeste, y compris les limites de la numérisation, et 27 vues plus grandes. [Public Domain Mark 1.0](https://creativecommons.org/publicdomain/mark/1.0/) dans le manifeste. |

Les deux manifestes du Vatican indiquent © Biblioteca Apostolica Vaticana. Le manifeste de Vienne renvoie à la bibliothèque pour les droits. Pour Cambridge, la fourniture est assurée par Cambridge University Library. Le manifeste distingue le zoom © The Master and Fellows of Trinity College, Cambridge, les images proposées au téléchargement sous CC BY-NC 4.0 et les métadonnées sous CC BY-NC-ND 4.0. Aucune licence générale n’est supposée pour les détails de la Morgan ou les autres images accessibles en ligne.

## Quelle surface a été regardée ?

Premier tri sur planches réduites, puis examen des propositions de contact et de certaines alternatives à plus grande échelle. Les tailles suivantes sont celles des cases des planches de travail, en pixels, hors titre. Les recadrages donnent gauche, haut, droite, bas en fractions de la vue. La proportion d’origine est conservée.

| Série | Case | Cadre du premier tri |
|---|---|---|
| M | 254 × 317 | 0,02 / 0,04 / 0,982 / 0,955 |
| V | 260 × 314 | 0,074 / 0,076 / 0,845 / 0,89 |
| R | 269 × 324 | 0,11 / 0,072 / 0,83 / 0,89 |
| O | 278 × 326 | 0,055 / 0,093 / 0,87 / 0,914 |
| W001 à W140 | 201 × 252 | 0,043 / 0,043 / 0,963 / 0,826 |
| W141 à W224 | 206 × 255 | 0,045 / 0,035 / 0,96 / 0,835 |
| H | 320 × 402 | 0,06 / 0,08 / 0,911 / 0,911 |
| T | 204 × 253 | 0,06 / 0,055 / 0,942 / 0,96 |

Les 206 miniatures de Vienne ont fait l’objet d’une [deuxième passe](ordre.csv) dans un ordre mélangé, en cases de 188 × 189, cadrage 0,06 / 0,09 / 0,935 / 0,751. Pour les détails signalés, consulter la colonne `image` des lectures. La [première liste](https://github.com/alxbouchard/voynich-research/commit/8f17f4d1e1c24cf282bcc03db97704fe0f92dec0) et [les ajouts après relecture](https://github.com/alxbouchard/voynich-research/commit/50d4e03490ec5c276d2349b38e453761d51c3647) sont séparés. Voir aussi [la mise à jour des deux rapprochements du Rossiano](https://github.com/alxbouchard/voynich-research/commit/44cd754bacf7e3814874468d06d242e139a29098). Les petites formes, les objets au bord d’une vue et les interruptions de quelques pixels peuvent avoir échappé au tri. Le registre des images permet de reprendre cette lecture. Il n’établit pas que chaque détail a été examiné au grossissement maximal.

## Texte et comparaisons

- [CESURA, Textor, Petrus de Ebulo, *De balneis puteolanis*](https://www.cesura.info/textor/alim-petrus-de-ebulo-de-balneis-puteolanis/en/edizione), [export TEI](https://www.cesura.info/textor/sito.php?e=alim-petrus-de-ebulo-de-balneis-puteolanis&data=tei), édition numérique de Fulvio Delle Donne. L’en-tête indique ALIM, Université de Sienne, fichier JC-00553, référence Michael Hanly, *Traditio*, 1996, p. 232–254. Export sous [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Les numéros de paragraphes et le relevé de la forme isolée sont donnés pour vérification. Le fichier exporté inclut le jour de génération.
- [Ugolino, constat préalable et trois liens vers l’imprimé de 1553](https://github.com/alxbouchard/voynich-research/issues/65#issuecomment-8101059701). La [question de Valery35](https://github.com/alxbouchard/voynich-research/issues/65#issuecomment-8102491032) sur les critères fait l’objet d’une [grille](GRILLE.md). Ces passages n’entrent pas comme dessins dans les contrôles.
- Yale, Beinecke Rare Book and Manuscript Library, MS 408. Les feuillets 75v et 78r ont servi à proposer la question. La [structure du cahier 13](https://voynich.nu/q13/index.html) explique l’exclusion de feuilles doubles entières. Aucune image du Voynich n’entre dans les 886 fichiers de cette étude.

Les relevés visuels, les notes et le code de calcul ont été produits pour ce dossier avec l’assistant IA d’OpenAI. L’étude ne reprend aucun logiciel externe de recherche. Les liens publics servent de repères documentaires, sans exécution de contenu distant. Les observations sont ouvertes à la correction. Pour signaler une divergence, donner le code de la vue, la version de l’image, les coordonnées, l’interprétation concurrente et son effet sur le comptage.
