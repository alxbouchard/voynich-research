# 144 · Une page, deux limites et une question de main

**Les six lignes du milieu ressemblent aux douze premières par leur contraste. Leur auteur reste indéterminé.** Sur [f115r du Voynich](https://collections.library.yale.edu/catalog/2002046?child_oid=1006274), la différence entre les traits les plus sombres et les zones claires reste forte jusqu’à la ligne 16. Puis elle diminue sur plusieurs lignes. Le procédé que j’ai essayé pour attribuer ces lignes d’après la forme des signes a échoué à son contrôle préalable. Je ne l’ai donc pas utilisé pour donner un nom de main à cette zone.

![Tracé des contrastes des 45 lignes de f115r et des 44 lignes de f104v. Le contraste de f115r baisse après la 16e ligne tandis que celui de f104v augmente vers la 15e.](resultats/contraste.svg)

[Les 89 valeurs tracées et les autres faces du bifeuillet](resultats/line.csv) · [Les sept détails photographiques](PHOTOS.md) · [Protocole initial](PROTOCOLE.md) · [Méthode et reproduction](METHODS.md)

## D’où vient la question ?

L’[article de Yale](https://library.yale.edu/news/alumna-joins-long-search-unlock-enigmatic-15th-century-manuscript) présente les cinq mains proposées par Lisa Fagin Davis. Dans sa [communication de 2022](https://ceur-ws.org/Vol-3313/keynote2.pdf), elle attribue les douze premières lignes de f115r à la main 2 et les suivantes à la main 3. Dans un [commentaire de 2021](https://ciphermysteries.com/2021/06/19/what-mistakes-did-scribe-2-never-make), Torsten Timm signale une couleur plus soutenue sur les dix-huit premières lignes. C’est une observation de couleur. Il ne propose pas là un second changement de main.

Ces deux indications laissent un paragraphe entier entre elles, aux lignes 13 à 18. Les marques de changement de main des transcriptions [ZL](../../voynich_20261028/data/ZL3b-n.txt#L8297) et [IT](../../voynich_20261028/data/IT2a-n.txt#L5315) reprennent la limite à 12. Les relire ne constitue pas un contrôle indépendant. Il fallait mesurer d’autres signes sur la photo et distinguer forme et contraste.

## Ce que montre l’image

Les moyennes ci-dessous donnent le même poids à chacune de neuf classes de signes. Les valeurs de gris s’étendent de 0, noir, à 255, blanc. Le contraste est calculé dans chaque rectangle avant la médiane. Il peut donc différer de la soustraction des deux dernières lignes du tableau.

| Mesure sur f115r | 1 à 12 | 13 à 18 | 19 à 30 |
|---|---:|---:|---:|
| Signes mesurés | 350 | 155 | 320 |
| Contraste | 131,2 | **132,2** | 91,7 |
| Contraste, en gardant les mêmes voisins dans le groupe | 131,2 | 129,6 | 91,0 |
| Tons clairs | 207,9 | 208,7 | 205,2 |
| Tons sombres | 76,1 | 77,3 | 111,8 |

Dans **chacune des neuf classes**, la médiane des six lignes est plus proche de celle du début. C’est surtout la partie sombre des rectangles qui s’éclaircit. À l’échelle d’un même groupe, on peut comparer `chedy` aux [lignes 15](https://collections.library.yale.edu/iiif/2/1006274/1078,1072,205,125/full/0/default.jpg) et [20](https://collections.library.yale.edu/iiif/2/1006274/834,1348,432,139/full/0/default.jpg). Aux lignes 16, 17, 18, 19 et 20 les médianes brutes de tous les signes retenus sont 133, 119, 108, 103,5 et 96. La ligne 21 remonte à 107. Choisir 18 parmi deux repères ne localise donc pas une coupure soudaine.

Sur les 45 lignes, 1 106 rectangles ont des dimensions admissibles sur 1 117. Leur localisation dépend fortement de la [carte de Ryan Allen](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md). Seuls huit des 1 117 correspondent à des groupes avec une intervention indiquée par la carte.

Sur les 39 pages d’au moins 30 lignes examinées par cette mesure, 38 permettent la comparaison. La baisse de 39,5 niveaux entre début et troisième zone est la plus forte. Et la plus forte hausse, 18,6, est sur [f104v](https://collections.library.yale.edu/iiif/2/1006257/full/950,/0/default.jpg), autre moitié du même bifeuillet. Cette page porte une seule attribution et la hausse commence vers son paragraphe de ligne 15. Ce classement a été constaté après mesure. Cette opposition ne permet d’établir ni l’ordre des opérations ni la nature de l’encre.

[Mesures par signe](resultats/by_sign.csv) · [Toutes les pages comparables](resultats/density.csv) · [Suite par six lignes](resultats/six_lines.csv) · [Contrôle de contraste](CONTRASTE.md) · [Résultats du contrôle](resultats/contrast_total.csv)

## Pourquoi l’attribution s’arrête ici

Sur les chiffres écrits par 14 personnes distinctes de celles du premier lot moderne, le détecteur retrouve 181 changements simulés sur 182 pour chacune des deux positions possibles. Aucun changement de personne signalé à tort quand seul le contraste est artificiellement modifié. Les mêmes exemples servent à plusieurs comparaisons.

Sur les pages médiévales, j’ai fabriqué des séquences dont le début et la fin viennent de deux cahiers différents. J’ai demandé au programme de reconnaître le cahier d’origine du milieu en imposant aussi un début et une fin cohérents, sans le bifeuillet testé dans ses références. L’épreuve est plus modeste qu’une identification de personne. Elle confond entre autres sujet, conditions de prise de vue et attribution. **Il fallait 44 réponses correctes sur 62 à chaque position.** Les abstentions comptent dans les échecs.

| Contrôle sur assemblages de cahiers M puis T | Après 12 | Après 18 | Alertes sur pages intactes |
|---|---:|---:|---:|
| Image dans le rectangle | 42/62 | 42/62 | 1/34 |
| Pixels isolés par la carte | 43/62 | 39/62 | 3/34 |

La moyenne cache de gros écarts. Sur les cinq paires de bifeuillets successivement retirées, le premier procédé donne 0/6, 4/12, 16/16, 6/12 et 16/16 pour chaque position. Les comparaisons réutilisent les mêmes pages. Retirer un groupe défavorable ou déplacer le seuil après coup changerait la question. **Aucun score de main n’a été calculé sur les quatre faces de f104 et f115.** Ce contrôle manqué ne réfute pas l’attribution de Davis.

[Chiffres](resultats/chiffres.csv) · [Précisions avant les assemblages](CALIBRATION.md) · [Résultats par bifeuillet](resultats/cross_totals.csv) · [Toutes les décisions](resultats/cross_cases.csv)

## Une limite géométrique vérifiable

Après avoir vu la baisse, j’ai demandé si elle pouvait distinguer une transition dans le déroulement de l’écriture d’une transition horizontale sur la photographie. Les deux ordres ne concordent pas tout à fait. Mais à la fin de la ligne 18, **les mêmes 155 rectangles sur les 273 des lignes 13 à 22** se trouvent avant la limite dans les deux cas. Leurs deux partages sont identiques. Aucun choix fondé sur ce seul partage n’est possible, même sans bruit. D’autres endroits séparent quelques rectangles. Le contrôle sur des baisses graduelles y manque le seuil dans 6 cas sur 18. Je n’ai ajusté aucun des deux modèles à la baisse réelle.

[Plan ajouté après observation](POSITION.md) · [Toutes les coupures](resultats/cuts.csv) · [Calibration](resultats/separation_total.csv)

**Conclusion.** On peut vérifier une propriété locale de la photo. La répartition des mains, le contexte de production, le destinataire et le sens des mots restent des questions distinctes. Même cinq personnes partageant une convention pourraient travailler pour des lecteurs très différents. Le [dossier des livres de santé](../2026-12-15-astres-et-humeurs/HISTOIRE.md) fournit des exemples de cette diversité.
