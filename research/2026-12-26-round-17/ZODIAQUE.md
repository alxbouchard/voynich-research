# Quatre signes de suite et des légendes

Sur les planches de Yale, les inscriptions manuscrites que l'on sait rapprocher de noms de mois ne sont pas les petits groupes de signes placés près des personnages. J'ai cherché un livre où les **mêmes scènes** portent un nom reconnaissable. Trouver un nom allemand du Sagittaire ne suffit pas pour lire la légende de l'un des personnages de la couronne.

[Critères fixés](PROTOCOLE.md) · [Ordre des 19 séries, Yale compris](cycles.csv) · [223 emplacements avec liens, empreintes et cadrages](images.csv) · [Lecture des neuf traits](lecture.csv) · [Notices des livres de santé](livres_sante.csv)

## Heidelberg, Cod. Pal. germ. 298

Le rapprochement de cette partie du calendrier avec le Voynich était connu. [Marco Ponzi](https://stephenbax.net/?p=1755) attribue son signalement à Darren Worley et l'inclut dans son enquête sur 131 cycles. Les mesures ici ne reprennent pas son pourcentage. Ce que l'on peut vérifier directement, c'est la succession suivante.

| Scène | Heidelberg, pages consécutives | Yale, panneaux successifs | Ce qui se retrouve |
|---|---|---|---|
| Vierge | [146r](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/146r.jpg) | [72v2](https://collections.library.yale.edu/iiif/2/1006204/3200,0,2776,3794/1000,/0/default.jpg) | Une personne sans balance. Détail peu spécifique. |
| Balance | [146v](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/146v.jpg) | [72v1](https://collections.library.yale.edu/iiif/2/1006205/full/1100,/0/default.jpg) | Deux plateaux, personne ne tient le fléau. |
| Scorpion | [147r](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/147r.jpg) | [73r](https://collections.library.yale.edu/iiif/2/1006206/full/1100,/0/default.jpg) | À la place du scorpion à pinces, un animal à quatre pattes et à queue recourbée. À Heidelberg, ventre tacheté et presque relevé, à Yale, quadrupède vert de profil. |
| Sagittaire | [147v](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/147v.jpg) | [73v](https://collections.library.yale.edu/iiif/2/1006207/full/1100,/0/default.jpg) | Un homme avec une arbalète. De face à Heidelberg, de profil à Yale. La pose et l'orientation de l'arme changent. |

Les rubriques rouges de 147r et 147v désignent le Scorpion et le tireur, respectivement. Ce sont des titres de signes. On retrouve donc une explication iconographique indépendante du quadrupède de 73r. Le livre de Heidelberg n'a pas les couronnes de personnages avec étoiles et inscriptions à ces endroits. Rien ne permet de localiser le mot correspondant en écriture inconnue à Yale.

### À quel dessin appartient chaque nom ?

Le [manifeste de la bibliothèque](https://digi.ub.uni-heidelberg.de/diglit/iiif/cpg298/manifest) sépare le calendrier, les tables astronomiques et la *Tierkreiszeichenlehre*, le chapitre des signes dont viennent ces images. Il réunit plusieurs lieux et dates pour l'ensemble du volume. [Ponzi](https://stephenbax.net/?p=1755) situe le cycle en Bavière dans la première moitié du XVᵉ siècle. Cette indication concerne la partie pertinente du recueil. Ces dessins ne suffisent pas à dater les autres parties du volume.

Une précision apparue à la relecture change la façon de chercher une légende. **Le nom lisible le plus proche au-dessus de la rubrique rouge peut encore désigner l'image précédente.** Le texte autour du médaillon aide à trancher. Les formes ci-dessous sont normalisées. Il s'agit d'un relevé de sens pour vérifier le rattachement, sans prétention d'édition diplomatique.

| Feuillet de Heidelberg | Signe dont la notice se termine en noir | Signe annoncé par le titre rouge | Détail à contrôler |
|---|---|---|---|
| [146v](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/146v.jpg) | Vierge, *Virgo* | Balance | À droite du dessin, le L rouge commence *Libra*. |
| [147r](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/147r.jpg) | Balance, *Libra* | Scorpion | À droite, une grande initiale rouge et les lettres noires réparties sur deux lignes donnent *Scorpio*. |
| [147v](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/147v.jpg) | Scorpion | Sagittaire, le tireur | Le nom allemand du tireur revient dans le début de la notice. |
| [148v](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/148v.jpg) | Sagittaire | Capricorne | Le titre annonce le bouquetin que l’on voit dans le cercle. |

Les [cadrages de relecture](relectures.csv) conservent le titre, la fin de la notice précédente et le début de la nouvelle. La Balance, le Scorpion et le Sagittaire se suivent dans les **dessins**. Les mêmes noms se répètent à la **fin des notices**. Cette mise en page permet de reconnaître les débuts et les fins dans le volume de Heidelberg. Elle ne donne aucune règle pour décider à quel personnage se rattache une inscription à Yale. Le constat est descriptif et postérieur au test des centres.

### Neuf critères pour départager les quatre arbalétriers

Le Sagittaire humain à l'arbalète sert à sélectionner les candidats. Il ne rapporte aucun point. Les deux paires homologues déjà connues de [l'essai précédent](https://github.com/alxbouchard/voynich-research/blob/f64a4e0ebd565946b754218a022b836db1aa60f2/research/2026-12-26-round-16/PROTOCOL_SERIES.md) donnent 9 et 8 accords, les deux contrastes internes 4 et 3 différences. Le [recomptage](controle.py) réutilise les [observations antérieures](temoins_R16.csv) sur Munich Cgm 595 et Vatican Pal.lat.1369. Pas de nouveau jugement en aveugle.

| Livre | Accords certains | Différences certaines | Indécis | Modèle à deux changements au plus |
|---|---:|---:|---:|---|
| [Heidelberg 298](https://digi.ub.uni-heidelberg.de/diglit/cpg298/0289) | 5 | 2 | 2 | Question ouverte |
| [Heidelberg 291, 16v](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg291/4/016v.jpg) | 3 | 6 | 0 | Incompatible |
| [Munich Cgm 7269, 11r](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00084539_00023/full/930,/0/default.jpg) | 4 | 4 | 1 | Incompatible |
| [Saint-Louis, second cycle, 18v](https://dl.atla.com/concern/works/0g354m89s?locale=en) | 4 | 5 | 0 | Incompatible |

À Heidelberg 298, [les Gémeaux](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/143v.jpg) ne montrent pas les deux contacts entre mains ou avant-bras de Yale. L'une des mains reste baissée à droite. Le [Cancer](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/144v.jpg) n'a qu'un corps, contre [deux à Yale](https://collections.library.yale.edu/iiif/2/1006203/6300,900,1420,1250/1000,/0/default.jpg). Deux jugements pourraient encore changer l'issue du petit test des centres.

* [143r](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/143r.jpg). Le motif coloré au mufle du Taureau est-il une plante distincte de la prairie ?
* [145r](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg298/4/145r.jpg). Une ligne descend et rejoint les pattes arrière du Lion. La queue remonte-t-elle réellement après le passage sous le ventre ?

Même en donnant les deux points, le score de 7 sur 9 ne ferait que retenir ce livre pour un examen ultérieur. Une seule réponse négative atteint les trois différences requises pour écarter la règle étroite. Dans les deux cas, les inscriptions individuelles à comparer manquent. L'identification de l'arme de 291 a été contrôlée à l'agrandissement (arbrier, corde et carreau) et dans la [notice de Heidelberg](https://digi.ub.uni-heidelberg.de/diglit/cpg291/0044). L'apparence d'un arc à petite échelle m'avait d'abord fait hésiter.

## Ce qui arrive quand on conserve l'ordre

Au sens strict, les douze panneaux conservés sont Poissons, Bélier, Bélier, Taureau, Taureau, Gémeaux, Cancer, Lion, Vierge, Balance, Scorpion, Sagittaire. Ce sont dix signes distincts. La paire de crustacés partage le même centre. Deux Béliers ou deux Taureaux occupent chacun deux panneaux. Il n'y a pas de supposition sur le premier feuillet de l'ouvrage d'origine.

Sur les **18 séries de 15 autres manuscrits**, aucune n'a cette suite de panneaux. Il y a 211 positions, dont deux évidements, soit 209 scènes visibles. Si l'on fusionne les deux Béliers et les deux Taureaux, cinq calendriers montrent les dix signes consécutifs dans cet ordre, sans rotation. Voir [Cgm 28](https://www.digitale-sammlungen.de/en/view/bsb00092991?page=7), [Cgm 7269](https://www.digitale-sammlungen.de/en/view/bsb00084539?page=5), [LJS 463](https://archive.org/details/ljs463/page/n7/mode/1up), [Graz 286](https://unipub.uni-graz.at/obvugrscript/content/thumbview/4661259) et [Saint-Louis, calendrier](https://dl.atla.com/concern/works/ww72bh774?locale=en). Tous cinq commencent au Verseau. La régularité du calendrier prédit déjà cette série. Heidelberg 298 commence au Bélier et finit aux Poissons. Pour y placer les Poissons avant le Bélier il faudrait boucler le cycle. Le tableau des neuf traits aligne les signes par nom, sans prétendre à cette continuité matérielle.

Dans [Morgan M.700, 7r](https://ica.themorgan.org/manuscript/page/9/133201), deux crabes occupent le même médaillon. Le [mois antérieur](https://ica.themorgan.org/manuscript/page/8/133201) montre les Gémeaux, mais pas de panneau inférieur autonome pour le Taureau entre le Bélier et les Gémeaux. Plus loin, [trois caprins](https://ica.themorgan.org/manuscript/page/13/133201) s'intercalent. Les descriptions du musée distinguent les motifs des travaux du mois en haut de ceux du zodiaque en bas. Les douze médaillons du bas sont seuls dans le relevé. Une deuxième apparition des poissons dans [la scène supérieure de mars](https://ica.themorgan.org/manuscript/page/7/133201) n'a donc pas été intercalée. La notice de chaque image appartient au musée, ce qui est différent d'une inscription médiévale.

## Deux Sagittaires dans le même livre de 1429

Le [Hausbuch de Saint-Louis](https://kdih.badw.de/datenbank/handschrift/87/1/13) est un cas instructif. La notice de Pia Rudolph situe le volume à Nuremberg en 1429. La piste de l’arbalète dans ce livre était déjà connue de [Ponzi et Worley](https://stephenbax.net/?p=1656). J'ai repris ses deux cycles sur les images de la Concordia Seminary Library, diffusées par Atla.

- Dans le calendrier, [12v](https://dl.atla.com/concern/works/pk02cg882?locale=en), c’est un hybride à corps animal qui bande un arc vers la gauche.
- Dans le chapitre des signes, [18v](https://dl.atla.com/concern/works/0g354m89s?locale=en), un homme en bottes assis vise à droite avec une arbalète. L'inscription rouge indique *Sagittarius*. Juste au-dessus figure un scorpion noir à deux pinces. Le même feuillet porte les deux signes. Le [Cancer de 16v](https://dl.atla.com/concern/works/c247dz57w?locale=en) comporte une seule écrevisse.

Un critère qui exclut un **modèle graphique presque identique** ne peut donc pas exclure deux images du même sujet ou même du même ouvrage. Le [14v](https://dl.atla.com/concern/works/6q182r649?locale=en) du second cycle a aussi une [autre notice photographique](https://dl.atla.com/concern/works/sx61ds342?locale=en). La première indique des annotations renforcées. C’est la version accessible retenue pour la position de la tête du Bélier. La seconde n’a pas fourni d’image exploitable. Ne pas compter deux Béliers. Le [15r](https://dl.atla.com/concern/works/tm70n186v?locale=en) n’a que du texte.

## Quand le titre survit à la perte du dessin

J'ai pu ajouter les deux bréviaires de Seckau après le premier relevé de 14 séries. Le [catalogue de Graz 286](https://unipub.uni-graz.at/obvugrscript/content/titleinfo/4661257) date le calendrier du XIIᵉ siècle. Au [6r](https://unipub.uni-graz.at/obvugrscript/content/pageview/4661273), l'animal a quatre pattes et une queue recourbée. Le [6v](https://unipub.uni-graz.at/obvugrscript/content/pageview/4661274) montre un homme à l'arc. La succession quadrupède puis archer humain existait donc déjà bien avant le parchemin de Yale. La forme de l'arme distingue ces dessins de ceux de Heidelberg 298 et du Voynich. [Ponzi](https://stephenbax.net/?p=1755) avait également repéré ce calendrier.

Dans le [Ms 287 de Graz](https://unipub.uni-graz.at/urn:nbn:at:at-ubg:2-25949), aux [Poissons, 2r](https://unipub.uni-graz.at/obvugrscript/content/pageview/5570572) et au [Taureau, 3r](https://unipub.uni-graz.at/obvugrscript/content/pageview/5570574), il reste le texte rouge à côté des trous, dont *Sol in pisces*. Les miniatures ont été découpées, comme le signale le [KdiH 65.2.2](https://kdih.badw.de/datenbank/handschrift/65/2/2). Les deux positions sont codées `?` dans le décompte des **dessins**. Si l'on rétablit les sujets d'après le texte, une sixième série suit les dix noms. On ne peut reconstituer la forme des animaux à partir de ces rubriques. La [Balance de 5v](https://unipub.uni-graz.at/obvugrscript/content/pageview/5570579) est suspendue à une main qui sort d'un nuage.

## Le livre qui fournit de vraies petites légendes

Le [Libro de astromagia, Reg.lat.1283.pt.A](https://digi.vatlib.it/view/MSS_Reg.lat.1283.pt.A) donne une comparaison plus exigeante. Des vignettes accompagnées de courtes descriptions castillanes se succèdent en trente secteurs par signe. Le [contexte des degrés et des images](https://www.cervantesvirtual.com/obra-visor/la-cultura-visual-de-la-magia-en-la-epoca-de-alfonso-x/html/681f5e0a-72e7-4704-9341-c1eebadb3681_14.html) est documenté indépendamment. L'[étude 90](../2026-12-14-manuscrits-apparentes/ASTRES.md) avait déjà comparé les roues du Taureau au Lion. Ici, j'ai examiné les huit roues de 1v à 8v, en particulier **la suite Vierge à Sagittaire**. Fragments normalisés pour faciliter la lecture, sans édition diplomatique. Des indications comme « en haut » se rapportent à la photographie, pas au premier degré.

| Vatican | Détail et voisinage visible | Même signe à Yale |
|---|---|---|
| [5v](https://digi.vatlib.it/view/MSS_Reg.lat.1283.pt.A/0020) | En haut, un rameau vert entre un oiseau et un objet courbe. | [72v2](https://collections.library.yale.edu/iiif/2/1006204/full/1800,/0/default.jpg), dans la partie droite. Je ne distingue pas cette juxtaposition. |
| [6v](https://digi.vatlib.it/view/MSS_Reg.lat.1283.pt.A/0022) | En haut à droite, un damier avec des personnages, puis un personnage monté. Le fragment « alegría » est normalisé. | [72v1](https://collections.library.yale.edu/iiif/2/1006205/full/1100,/0/default.jpg). Pas de damier identifiable parmi les porteurs d'étoiles. Lacune visible à droite. |
| [7v](https://digi.vatlib.it/view/MSS_Reg.lat.1283.pt.A/0024) | Vers neuf heures, « figura de una serpiente ». On voit de part et d'autre des hommes portant des armes d'hast. | [73r](https://collections.library.yale.edu/iiif/2/1006206/full/1100,/0/default.jpg). Aucun serpent entre deux porteurs de hampes identifiable dans les couronnes ou dans la rangée supérieure. |
| [8v](https://digi.vatlib.it/view/MSS_Reg.lat.1283.pt.A/0026) | En bas, une bande rouge en flammes à côté d'une figure armée. On lit « figura de fuego ». | [73v](https://collections.library.yale.edu/iiif/2/1006207/full/1100,/0/default.jpg). Je ne retrouve pas cet incendie à côté de la figure armée dans le pourtour. |

Ces quatre contrastes sont descriptifs, choisis après examen. Ils ne supposent pas de point de départ commun. Le [9v](https://digi.vatlib.it/view/MSS_Reg.lat.1283.pt.A/0028) appartient à une autre organisation. Aucune roue des degrés n'a servi à proposer la traduction d'un signe.

## L'Escurial et les pistes incomplètes

Le [Lapidario, h-I-15](https://rbme.patrimonionacional.es/s/rbme/item/13127) illustre le danger d'une analogie de forme. Le texte relie les degrés à des pierres. L'[édition espagnole, p. 362](https://www.boe.es/biblioteca_juridica/pdf/PUB-LH-2021-208.pdf#page=362) associe ainsi le premier degré du Cancer à la pierre appelée *adehenich*. C'est un lien précis dans le Lapidario. Il n'identifie aucune légende de Yale. Les onze roues relevées sont en 11r, 20v, 30v, [39v](https://imagenes.patrimonionacional.es/iiif/2/h-I-15%2FFOL-0039V.jpg/full/full/0/default.jpg), 40v, 49r, 57v, 66v, 75v, 84v, 93r. La suite des roues relevées saute du Capricorne aux Poissons. Aucune conclusion sur la cause ni sur la totalité du texte consacré au Verseau. Le projet a [déjà étudié les cinq premiers degrés du Cancer](../2026-12-12-unites-de-lecture/images/lapidaire/RAPPORT.md).

Les [18 notices KdiH 87.1](https://kdih.badw.de/datenbank/untergruppe/87/1) sont tracées séparément. Cinq manuscrits de cette liste ont livré des séries inventoriées ici, Heidelberg 291, Munich 28 et 349, Penn LJS 463 et le Hausbuch de Saint-Louis. Pour le [Munich 2º Cod. ms. 578](https://kdih.badw.de/datenbank/handschrift/87/1/9), j'ai vu les 42 premières vues du PDF. Le catalogue signale notamment une série lacunaire et des déplacements de médaillons. Une notice ou quelques vues ne valent pas une comparaison complète.

Des suites restent à obtenir. Par exemple [Berlin, Ms. germ. fol. 1191](https://content.staatsbibliothek-berlin.de/dc/620019956/manifest) décrit deux séries, dont une lacunaire. Les requêtes d'images ont reçu le code 429. [Paris, Latin 7352, vue 96](https://gallica.bnf.fr/ark:/12148/btv1b52000980p/f96.item), signalée par Ponzi d'après Ellie Velinska, n'a pas été contrôlée visuellement (403). Les accès tentés à Tübingen Md 2, à des manuscrits de Saint-Gall et à Zürich C 54 n'ont pas fourni de cycle exploitable. Il manque aussi une suite vérifiée pour Vienne 1842. Les descriptions du [Bodley 464, 170r à 199v](https://ptolemaeus.badw.de/ms/655) signalent des cases d'horoscope vides, comme le précisait déjà la [discussion 22](https://github.com/alxbouchard/voynich-research/issues/22). [Vienne 3085](https://kdih.badw.de/datenbank/handschrift/87/1/16) et [Zürich C 54](https://kdih.badw.de/datenbank/handschrift/87/1/18) décrivent des séries dignes d’une vérification sur les feuillets. À l’inverse, les descriptions de [Heidelberg 557](https://kdih.badw.de/datenbank/handschrift/87/1/2) et [Munich 730](https://kdih.badw.de/datenbank/handschrift/87/1/8) mentionnent des espaces prévus pour des dessins. Aucun de ces cas ne compte comme résultat négatif.

Voir aussi [les deux manuscrits où l'on retrouve six images aux mêmes degrés](DEGRES.md). Le relevé de Heidelberg 832 dans ce tableau porte uniquement sur le chapitre des signes en 92v–98r. Celui des trente degrés est une autre section du livre.
