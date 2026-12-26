# Sources, crédits et journal de l'enquête

Recherche comparative du 26 décembre 2026. La sélection suit des pistes publiées et des catalogues. Elle favorise les fonds numérisés et les ressemblances déjà remarquées. On ne peut pas estimer la fréquence de ces motifs dans l'ensemble des manuscrits médiévaux à partir de cet échantillon. Aucun code de dépôt tiers, aucune image originale, aucun poids de modèle ni aucun document personnel n'est redistribué dans cette contribution.

## Retrouver chaque pièce

Les noms des dépôts, la cote, le folio ou la vue et les adresses de consultation se trouvent dans les fichiers ci-dessous. Pour un cadrage, compter les pixels depuis le coin supérieur gauche de l'image indiquée, sans rotation, avec les bords droit et inférieur exclus. Les empreintes portent sur les octets reçus pour l'adresse `url` à la résolution indiquée. Un serveur d'images peut changer d'encodage. Une empreinte de page web dynamique n'est qu'une trace datée.

| Registre | Contenu et réserves |
|---|---|
| [images.csv](images.csv) et [cycles.csv](cycles.csv) | 223 positions dans 207 fichiers image dont 12 panneaux sur 8 vues de la Beinecke, Yale. La colonne `position` est interne au cycle. `?` indique une découpe. `X` désigne les trois caprins de M.700. Les 12 autres abréviations sont Ar Bélier, Ta Taureau, Ge Gémeaux, Ca Cancer, Le Lion, Vi Vierge, Li Balance, Sc Scorpion, Sg Sagittaire, Cp Capricorne, Aq Verseau et Pi Poissons. |
| [relectures.csv](relectures.csv) | Douze vues de contrôle sur des images déjà comptées. Quatre titres à Heidelberg et quatre détails du pourtour du Vatican face aux quatre panneaux entiers de Yale. Rattacher chaque ligne à la clé `series, item, sign` de [images.csv](images.csv) pour l'adresse et l'empreinte. |
| [lecture.csv](lecture.csv) et [temoins_R16.csv](temoins_R16.csv) | Un attribut par signe avant le Sagittaire. H horizontal, L gauche, R droite, Y oui, N non, ? incertain, 1 ou 2 crustacés. Les quatre colonnes de témoins et la référence de Yale sont reprises du [tableau de R16](https://github.com/alxbouchard/voynich-research/blob/f64a4e0ebd565946b754218a022b836db1aa60f2/research/2026-12-26-round-16/series_controls.csv). |
| [livres_sante.csv](livres_sante.csv) | Les 18 entrées du [KdiH 87.1](https://kdih.badw.de/datenbank/untergruppe/87/1) de la Bayerische Akademie der Wissenschaften. La couverture distingue une notice, des pages partielles et une série inventoriée. |
| [catalogues.csv](catalogues.csv) | 68 références techniques. Manifestes, notices, pages de la Morgan Library et compléments bibliographiques. Certaines ont servi uniquement à identifier un fonds. Les notices Atla sont séparées par page. |
| [sources_degres.csv](sources_degres.csv) et [degres.csv](degres.csv) | 24 pages de Heidelberg, 90 scènes et 9 vues d'un imprimé de Munich, dont 3 utiles à la comparaison des légendes. Les index informatiques des images commencent à 0. Les numéros de degré commencent à 1. |
| [temoin_degres.csv](temoin_degres.csv) et [belier.csv](belier.csv) | Six attributs dans deux copies et leurs candidats dans le signe voisin. Trente rectangles d'inspection de Yale centrés sur les personnages. Ces repères se recouvrent parfois. Ils n'attribuent aucun mot à une personne. |
| [penn419.csv](penn419.csv), [autres.csv](autres.csv), [details.csv](details.csv) | 197 images de Penn LJS 419, 184 autres vues pour l'extension, puis 8 agrandissements de vérification hors classement. Pour LJS 46 et LJS 419, n suivi d'un entier désigne la vue à partir de zéro sur Internet Archive. |
| [Catalogues de S90](../2026-12-14-manuscrits-apparentes/catalogues) | Tables de départ et empreintes pour Yale, Florence, Oxford et les trois collections de Purdue. Les [numéros lus](../2026-12-14-manuscrits-apparentes/lectures) distinguent la numérotation peinte et la vue numérique. |

**Inventaire botanique en une commande.** Depuis ce dossier dans le dépôt complet, `python3 -B reperes.py` produit sur la sortie standard un CSV des 1 983 fichiers du calcul avec leur nom, leur URL et leur empreinte. Enregistrer le CSV en dehors du dossier de l’étude. La [méthode](METHODS_EN.md) indique comment vérifier les images déjà obtenues.

## Institutions et recherches antérieures

- [Beinecke Rare Book and Manuscript Library, Yale University, MS 408](https://collections.library.yale.edu/catalog/2002046). Les lettres r et v indiquent le recto et le verso. Les subdivisions des dépliants sont celles employées dans le dépôt.
- [Universitätsbibliothek Heidelberg](https://digi.ub.uni-heidelberg.de/diglit/cpg298), Cod. Pal. germ. 291, 298, 832 et 833. Les manifestes de ces quatre documents portent la marque du domaine public. Les notices [11.4.21](https://kdih.badw.de/datenbank/handschrift/11/4/21) et [11.4.22](https://kdih.badw.de/datenbank/handschrift/11/4/22) du KdiH distinguent les parties du livre et les ensembles iconographiques.
- [Bayerische Staatsbibliothek, Munich](https://www.digitale-sammlungen.de/en/), Cgm 28, 312, 349 et 7269, Cod.ital. 149 et [imprimé de 1488](https://www.digitale-sammlungen.de/en/view/bsb00026866?page=99). `bengel2` est un autre catalogue de 1502 écarté de l'analyse.
- [Universitätsbibliothek Graz, 286](https://unipub.uni-graz.at/obvugrscript/content/titleinfo/4661257) et [287](https://unipub.uni-graz.at/urn:nbn:at:at-ubg:2-25949). Les deux notices indiquent [CC BY-NC-SA 3.0 AT](https://creativecommons.org/licenses/by-nc-sa/3.0/at/). Les descriptions de [la bibliothèque](https://www.uni-graz.at/en/news/vergessene-kuenstlerinnen-seckauer-nonnenhandschriften-gastieren-in-klosterneuburg/) et du [KdiH](https://kdih.badw.de/datenbank/handschrift/65/2/2) donnent les cotes séparément.
- [Concordia Seminary Library, St. Louis, via Atla Digital Library](https://dl.atla.com/collections/manuscript-medizinisch-astrologisches-hausbuch), Hausbuch de 1429. Les métadonnées d'Atla indiquent un statut de droits non évalué. Les deux notices 14v concernent le même feuillet.
- [Morgan Library & Museum, M.700](https://ica.themorgan.org/manuscript/page/9/133201), [Real Biblioteca del Monasterio de El Escorial, h-I-15](https://rbme.patrimonionacional.es/s/rbme/item/13127) et Biblioteca Apostolica Vaticana, [Reg.lat.1283.pt.A](https://digi.vatlib.it/view/MSS_Reg.lat.1283.pt.A) et [Pal.lat.1078](https://digi.vatlib.it/view/MSS_Pal.lat.1078). Consulter les conditions propres à ces institutions pour toute réutilisation d'images.
- Penn Libraries, Lawrence J. Schoenberg Collection, [LJS 449](https://archive.org/details/ljs449), [LJS 463](https://archive.org/details/ljs463), [LJS 419](https://digitalcollections.library.upenn.edu/items/daa6a37c-15f8-44ad-9ab9-5f9005107d7a), [LJS 46](https://archive.org/details/ljs46). [Biblioteca di Botanica, Università degli Studi di Firenze, MS 106](https://improntedigitali.unifi.it/handle/20.500.14381/8790), [Bodleian Libraries, Oxford, MS Canon. Misc. 408](https://digital.bodleian.ox.ac.uk/objects/db2fade4-61ee-4a11-a894-19361c551eed/) et [comparateur de Purdue](https://tulip.hort.purdue.edu/herbalimages/search.php) pour Naples, Vienne et New York (M.652).
- Marco Ponzi et Darren Worley sur [les arbalétriers](https://stephenbax.net/?p=1656), puis [les ensembles de signes](https://stephenbax.net/?p=1755). Voir aussi [les comparaisons de J. K. Petersen](https://voynichportal.com/2015/12/16/voynich-location-sagittarius-with-legs-and-crossbow/). Pour les herbiers, [compte rendu de Nick Pelling sur Bryce Beasley](https://ciphermysteries.com/2025/02/02/bryce-beasley-alchemical-herbals-and-voynich-herbal-a), source secondaire. Je n'ai pas consulté le PDF de Beasley. Ce sont les scans qui ont servi à vérifier les scènes.

## Chronologie contrôlable

La branche dérive du commit `718162ac949b85c81b750e18c725ccce730adf2b`. Les révisions ci-dessous consignent l'ordre du travail local. Elles ne constituent pas un préenregistrement public ni une évaluation par un tiers.

| Révisions de cette branche | Étape |
|---|---|
| `1de90f8` | Critères de la recherche de cycles |
| `eb43dd9`, `fcaa9d8`, `4e44210` | Règle des plantes, choix à partir des rectos puis résultats avec les versos |
| `253f451`, `75dc8d3`, `9035c55` | Nouvelles collections, premier classement puis vérification |
| `4ab6663`, `0ff364f`, `3520f15` | Premier inventaire des 14 séries extérieures, plan des lacunes, méthode, arrêt à l'étalonnage |
| `d7f17c0`, `5dda645` | Sélection des deux triplets de 832, contrôle dans 833, ajout des deux bréviaires de Graz |
| Compléments du même dossier | Inspection des deux Béliers de Yale, édition latine, deux séries du Hausbuch de Saint-Louis, relecture des rubriques et contrôle des totaux |

La liste des manuscrits inaccessibles ou partiellement couverts figure à la fin du [rapport zodiacal](ZODIAQUE.md). Les résultats de l'[étude 90 sur les bains](../2026-12-14-manuscrits-apparentes/BAINS.md) étaient limités par un contrôle positif manqué. Aucun nouveau résultat sur les bains n'est revendiqué.
