# Round 16 · La place des mots dans le zodiaque

**26 décembre 2026.** Sur une même couronne, deux têtes plus éloignées encadrent en moyenne une inscription plus longue. Le constat résiste aux deux transcriptions principales et à plusieurs contrôles. Il porte sur huit panneaux d'une seule main attribuée, répartis sur **deux bifeuillets**. Il ne donne le sens d'aucun mot.

[English summary](SUMMARY_EN.md) · [Méthodes, calculs et commandes](METHODS_EN.md) · [Sources et crédits](SOURCES.md) · [Table des 157 emplacements](results/space_measures.csv) · [Fiche GitHub 66](CARDS_EN.md)

## La question qui fait la différence

Une liste d'inscriptions pourrait varier en longueur entre couronnes simplement parce qu'une couronne a quinze personnages et l'autre trente. On peut éliminer cette explication en regardant les différences **à l'intérieur d'une même couronne**. J'ai pris pour repères les centres des têtes de deux personnages voisins. La mesure ne touche ni le début ni la fin des traits du mot.

Sur le [Sagittaire de Yale, f73v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006207), on peut voir ce qui est mesuré. Le zéro correspond au haut de l'image, les angles croissent dans le sens horaire.

| Emplacement | D'une tête à l'autre | Écart | ZL | IT | Longueur dans les deux lectures |
|---|---|---:|---|---|---:|
| f73v.9 | 7,56° à 25,56° | 18,00° | `ee[r:n]y` | `ecsy` | 4 |
| f73v.16 | 148,68° à 177,84° | 29,16° | `ofcheesy` | `ofcheesy` | 8 |

Ces deux exemples ont été choisis pour l'illustration après le calcul. Ils n'ont pas de boîte de premier mot dans le contrôle photographique. Un cas inverse apparaît dans le [Bélier clair](https://collections.library.yale.edu/iiif/2/1006202/full/1200,/0/default.jpg). En f71r.13, huit caractères occupent 63°. En f71r.17, sept caractères occupent 78,30°. Les cinq inscriptions de cet anneau donnent un score de −0,051. La place ne dicte donc pas une longueur obligatoire.

## Le résultat principal E

J'ai écarté les Poissons et les Gémeaux de mise au point, les rangées hors couronne et les cas déjà signalés comme incertains dans l'[étude 157](../2026-12-15-deux-couronnes/PROTOCOLE.md). Il restait 175 places. Un pli empêche d'isoler une tête sur la couronne extérieure du Lion. J'ai écarté ses 18 places avant le calcul. Sur les 157 restantes, quatre inscriptions sont douteuses dans au moins une édition. Elles gardent leur position dans l'ordre circulaire et ne contribuent pas par leur longueur.

Les [critères de décision](PROTOCOL_SPACE.md) ont été fixés dans l'historique local. J'ai repéré les têtes sur des bandes déroulées. Le texte était parfois visible. En guise de contrôle, sur 72 premiers mots pour lesquels le registre de Ryan Allen fournit une boîte, 69 centres tombent dans l'intervalle prévu. En se décalant d'une personne, on en trouve un dans un sens et zéro dans l'autre. Les trois ratés restent dans l'étude.

| Mesure | Zandbergen–Landini 3b | Takahashi 2a |
|---|---:|---:|
| Longueurs comparables | 153 | 153 |
| Score des rangs, centré dans chaque couronne | 0,480 | 0,490 |
| Couronnes de signe positif | 14 sur 15 | 14 sur 15 |
| Bifeuillet K1, 103 inscriptions | 0,414 | 0,423 |
| Bifeuillet L1, 50 inscriptions | 0,615 | 0,625 |
| Passage d'un intervalle au suivant, accords / désaccords hors égalités | 68 / 33 | 70 / 34 |
| Petits intervalles, 73 inscriptions | 6,03 caractères | 5,99 caractères |
| Grands intervalles, 73 inscriptions | 7,21 caractères | 7,21 caractères |

Pour les deux dernières lignes, j'ai pris autant d'intervalles de chaque côté dans chaque couronne. Les sept positions médianes restent dans l'analyse principale. Les moyennes servent à expliquer l'ordre de grandeur. Un caractère ASCII de transcription n'est pas nécessairement un signe physique, encore moins un son.

J'ai ensuite fait tourner l'ordre des inscriptions par rapport aux têtes. Les textes gardent leurs voisins, leur longueur et les positions manquantes voyagent avec eux. Dans chacun des deux relevés, aucun des 99 999 tirages indépendants par couronne n'atteint le score observé. Le test prévu donne 0,00001 avec la correction de simulation. [Un comptage ultérieur](results/space_exact.json) précise ce résultat pour la même hypothèse.

**Je retiens surtout la limite du test.** Plusieurs couronnes sont sur la même feuille. Quand on impose un même angle de rotation à toutes celles d'un bifeuillet, en arrondissant au nombre entier de places le plus proche, la part des couples d'angles qui font au moins aussi bien vaut **1/288**. Elle correspond exactement aux angles qui ne déplacent aucune inscription. C'est la meilleure résolution de ce témoin. Les deux tests supposent qu'on peut déplacer l'origine des inscriptions. Une règle commune de départ ou une contrainte locale de composition pourrait violer cette hypothèse. Ce nombre ne mesure ni la probabilité d'un texte porteur de sens ni celle d'une intention.

Le sens de la relation reste positif quand on retire un panneau à la fois, les bouts de série, ou quand on décale le centre des roues de 50 pixels. Les [deux anciens relevés à texte masqué](AUDIT_SPACE.md) couvrent seulement 45 de ces places. Ils vont dans le même sens. Aucun n'atteint à lui seul le seuil de 1 %. Même modèle d'IA, mêmes pages. Une confirmation indépendante manque.

## Pourquoi ce résultat ne donne pas l'ordre des gestes

Les [deux relevés](results/space_readings.csv) donnent la même longueur dans **148 cas sur 153**. Les chaînes sont identiques dans 90 cas avec les notes éditoriales, 92 sans ces notes et 105 si on ne conserve que les lettres de la première lecture. Le compte est plus stable que l'identification exacte des formes.

On peut même construire deux histoires qui rendent exactement le même tableau. Pour l'illustrer, je coupe les longueurs ZL après six caractères, après observation. Je garde les deux groupes de 73.

| | 6 caractères ou moins | 7 ou plus |
|---|---:|---:|
| Petit intervalle | 43 | 30 |
| Grand intervalle | 30 | 43 |

On peut dessiner un grand intervalle, puis y mettre une inscription longue avec une fréquence de 43/73. On peut tout aussi bien partir d'une inscription longue et prévoir un grand intervalle avec la même fréquence. Avec les marges du tableau et les autres cases, ces deux procédés donnent exactement la même distribution. Cette ambiguïté subsiste pour des distributions plus fines dès qu'on laisse les deux règles conditionnelles libres. Distinguer les gestes demanderait un indice chronologique ou une contrainte mesurable supplémentaire.

J'ai donc testé un modèle plus précis. Si on prévoit l'espace d'après la largeur habituelle des formes, deux inscriptions aussi longues mais de composition différente devraient disposer d'espaces différents. Sur 84 inscriptions comparables, le modèle de largeur appris ailleurs ne réussit pas. Cette version forte perd du crédit. Un simple décompte par le scribe reste une possibilité parmi d'autres.

## Les six autres décisions

| Expérience | Ce qui a été observé | Décision |
|---|---|---|
| [A · Une plante interrompt trois lignes](PROTOCOL.md) | Sur 69 triplets, la ligne centrale s'écarte du milieu dans le même sens de chaque côté 35 fois, dans le sens opposé 28 fois, avec 6 égalités. [Score 0,054, p = 0,241](results/test.json). | Indécis. Les lignes retenues et les guides communs ne permettent pas de reconstruire les gestes. |
| [B · Un dessin juste au-dessus du signe](PROTOCOL_DRAWINGS.md) | 927 sites examinés. [10 paires sur 7 bifeuillets](results/drawings.json), minimum requis de 20 sur 10. | Arrêt avant de comparer les hauteurs ou le choix des formes. |
| [C · Une famille de calendriers](PROTOCOL_SERIES.md) | Le Sagittaire à arbalète a servi à choisir [Heidelberg, Cod. Pal. germ. 148](https://doi.org/10.11588/diglit.71). Hors Sagittaire, [quatre attributs concordent et cinq diffèrent](results/series.json). Le Cancer montre deux animaux ici, un seul là-bas. | Incompatible avec la reprise définie au départ, au plus deux changements sur neuf et sans inversion. Un modèle plus éloigné reste possible. |
| [D · Un centre de compas commun aux deux faces](PROTOCOL_CENTRES.md) | Le recalage retrouve [deux ouvertures sur les six réservées](results/reg_check.json). Il en fallait cinq. Les 30 leurres sont rejetés. | Arrêt avant superposition des roues. Aucune conclusion sur le compas. |
| [F · La largeur à nombre égal](PROTOCOL_PITCH.md) | 84 inscriptions, 27 groupes. [51 paires dans le sens prévu contre 56 en ZL, 53 contre 53 en IT](results/pitch.json). | Les données affaiblissent le modèle fort simulé de largeur habituelle. Effet modeste ou adapté à ces légendes encore possible. |
| [G · Le bras et l'étoile, fiche 66](PROTOCOL_CARDS.md) | [51 fiches](CARDS_EN.md), dont 32 vignettes de qualité A ou B comparables pour les trois points. À dix pixels près, accord 32 fois pour le centre rayonnant, 14 pour la main et 14 pour l'épaule. | Aucun voisinage complet de qualité suffisante pour juger la règle sur `oky`. Abstention. Comparaison à trois encore attendue. |

## Correction et limites

- **Correction du relevé f72r1, couronne 4.** La note initiale du [pointage](heads.csv) suggérait qu'un trou coupait l'inscription. Le [détail Yale](https://collections.library.yale.edu/iiif/2/1006203/2560,750,830,940/full/0/default.jpg) laisse voir de l'encre de la feuille sous-jacente. Il n'établit aucune perte de lettres en f72r1.13. Voir aussi la [discussion sur l'ouverture](https://voynich.ninja/printthread.php?tid=4825). Les deux têtes et la longueur lue sont inchangées. J'ai conservé le fichier d'origine et son empreinte.
- Les transcriptions partagent les mêmes images et une part de leur histoire. Les deux bifeuillets portent l'attribution à la main 4 dans les métadonnées ZL. On ignore si ce rapport local se retrouverait chez une autre main ou dans une autre série. Les relevés IA ont été contrôlés par calcul et ne constituent pas des lectures humaines indépendantes.
- La littérature et les anciennes études donnent des comparaisons de longueur entre séries ou de largeur de l'encre. L'[historique des sources](SOURCES.md) précise la différence. Je ne revendique aucune priorité mondiale.
- Les sept volets répondent à des questions différentes. Chaque seuil est local. L'historique conserve les changements de piste et les examens après résultat. Il n'y a pas eu de test global de toutes les idées, ni de préenregistrement externe. Les données ont déjà servi.

## La décision pour la suite

Je m'arrête ici pour la lecture du texte. Le nouveau résultat permet d'exiger d'une imitation sérieuse qu'elle reproduise aussi cette relation locale, avec des contre-exemples. Un message rédigé sous contrainte et un remplissage organisé peuvent tous deux la produire.

Je reprendrais sur une source qui apporte de l'information indépendante. Par exemple, un deuxième témoin illustré avec plusieurs détails inhabituels **dans le même ordre** et des légendes identifiables. On utiliserait une partie des scènes pour proposer le rapprochement, puis on annoncerait les détails des scènes encore cachées et les correspondances attendues des légendes, en comparaison avec des calendriers concurrents. Au préalable, il faudrait réussir sur des manuscrits apparentés connus et écarter les faux rapprochements. Un arbalétrier isolé n'a pas suffi. Ce deuxième témoin reste à trouver.

## Refaire le calcul

Depuis ce dossier, avec Python 3.10 ou plus récent, sans réseau ni bibliothèques à installer pour ce premier contrôle.

```sh
python3 -B verify.py
python3 -B exact_space.py
```

[Le vérificateur](verify.py) repart des champs d'édition, des têtes et des heures. [Le compteur](exact_space.py) donne les deux nombres de décalages extrêmes, égalités comprises. Les [instructions complètes](METHODS_EN.md) distinguent le rejeu des mesures, la lecture des images originales et les tests de calcul. Le [manifeste](SHA256SUMS) exclut sa propre empreinte. [Crédits et références](SOURCES.md).
