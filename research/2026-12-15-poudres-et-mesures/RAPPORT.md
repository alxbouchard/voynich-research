# 142 · Peut-on reconnaître une unité de poids sans lire le nom des ingrédients ?

**Dans les deux éditions du Voynich, aucune des 261 notices à étoiles marginales ne présente le motif recherché en paires de groupes lisibles.** Si on efface les espaces, les mêmes treize paragraphes des deux éditions semblent particulièrement intéressants. Leur nombre redevient ordinaire quand on conserve la première et la dernière lettre des groupes à chaque emplacement. Ces lettres sont des conventions de transcription. Je n’ai identifié ni poids, ni nombre, ni mot traduit.

## Une mesure visible dans deux manuscrits du XVe siècle

J’ai examiné [Penn, LJS 463, f71v, en 1443](https://iiif-images.library.upenn.edu/iiif/3/1b3910cd-58e9-4a3f-9f14-6178c4cbaf5d/full/1350,/0/default.jpg) et [Heidelberg, Cpg 291, f59r, après 1477 et avant 1496](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg291/4/059r.jpg). Les notices du catalogue de [Penn](https://kdih.badw.de/datenbank/handschrift/87/1/11) et d’[Heidelberg](https://kdih.badw.de/datenbank/handschrift/87/1/1) donnent ces recettes comme parallèles. Il s’agit d’un exemple transmis deux fois, sans validation indépendante. La comparaison ne suppose aucun lien de copie avec le Voynich.

Dans la première préparation, le groupe `lot` revient huit fois. Si on prend pour ligne 1 la première ligne portant cette unité, ses occurrences se distribuent sur quatre lignes. Le [relevé des poids](poids.csv) normalise les tracés numériques en `j`, `ij` et `iij`. Des points, des couleurs et des différences de formes ont été laissés de côté. Cette lecture de travail n’a pas fait l’objet d’un arbitrage paléographique.

| Manuscrit | Quantités proposées devant le même groupe | Nombre de mentions de l’unité par ligne |
|---|---|---|
| LJS 463 | 3 3 1 1 1 **2** 1 1 | 1 · 3 · 2 · 2 |
| Cpg 291 | 3 3 1 1 1 1 1 **2** | 2 · 3 · 2 · 1 |

**Le déplacement du 2 est utile.** Il incite à conserver seulement cinq fois une quantité, deux fois une autre et une fois la troisième. La recherche peut sauter autant de texte qu’elle veut et retenir les huit doses dans n’importe quel ordre. Elle ne peut jamais compter un même signe deux fois. Une quantité et une unité doivent rester stables et adjacentes dans chaque dose. Le [protocole](PROTOCOLE.md) a précédé cette recherche, après les travaux antérieurs sur les mêmes données. Il n’y a aucun feuillet vierge d’examen dans cet essai.

## La prédiction la plus simple échoue

| Condition dans un paragraphe | IT | ZL |
|---|---:|---:|
| N’importe quel groupe lisible au moins huit fois | 3 | 3 |
| Avec trois quantités adjacentes répétées aux fréquences demandées | 0 | 0 |
| Même test, un remplacement libre par groupe incertain | 0 | 3 |
| Si chaque dose fusionnée est un groupe, sans partie commune exigée | 9 | 9 |
| Même test de fusion, avec les remplacements libres | 9 | 118 |

[Décompte par paragraphe](resultats/paragraphes.csv) · [Découpage reproduit dans l’étude 141](../2026-12-15-fin-des-recettes/RAPPORT.md)

Les trois exceptions autorisées par les remplacements dans ZL commencent en f111r.6, f111v.1 et f116r.31. La lecture stricte invalide aussi les groupes qui contiennent une virgule d’espacement incertain. Cela explique en partie les **847** champs écartés en ZL et les **7** en IT. Le remplacement arbitraire d’un champ ne permet ni de créer deux groupes ni de déplacer un blanc. Les deux éditions observent le même manuscrit.

Cette exclusion précise tient même avec une liberté considérable sur l’ordre. Une formule moins longue, plusieurs unités, une seule indication pour plusieurs ingrédients, une autre segmentation ou l’absence de poids y échappent. La séquence est aussi absente des 199 mélanges par ligne de chaque édition. On ne peut donc pas en déduire une rareté des recettes.

## Quand on efface toutes les séparations

Une simple suite de caractères représentant une unité de trois caractères ou davantage admet des quantités adjacentes compatibles dans **116** paragraphes IT et **114** ZL. Il en reste 113 si on exige la même chaîne dans le même sens au sein du même paragraphe, sans imposer l’identité des quantités ni des positions. Des mots partiellement illisibles peuvent avoir caché d’autres exemples. [Solutions](resultats/solutions.csv) · [Intersection](resultats/commun.csv)

Exigeons maintenant que les trois doses prennent des formes emboîtées, comme `jlot`, `ijlot`, `iijlot`. Un bloc R se rencontre seul, précédé d’un trait X ou de deux X. R comprend la finale du nombre avec l’unité. On essaie tous les X, dans les deux sens. En gardant R d’au moins quatre caractères, on trouve **les mêmes 13 paragraphes** dans les deux éditions. Tous sont attribués à la main 3, qui couvre déjà 257 des 261 paragraphes. Aucun des 199 mélanges de groupes à l’intérieur des lignes n’en donne autant dans chaque édition. Les moyennes sont 6,78 et 7,72. Ce seuil fait partie de plusieurs comparaisons. [Tous les seuils](resultats/distribution.csv)

**Le piège se voit à la main.** À [f103r.27–29](../../voynich_20261028/data/IT2a-n.txt#L4366-L4368), la série `y·qok`, `ey·qok`, `eey·qok` prend la fin d’un groupe et le début du suivant. Le point marque un espace. En IT, dans dix des treize paragraphes, *chaque* choix des huit doses impose de traverser un espace pour *chacune* des huit. L’[étude 86](../2026-12-13-signes-aux-espaces/RAPPORT.md) avait déjà repéré le contact `y·q` ailleurs dans le manuscrit.

### Le contrôle qui change la conclusion

Le [nouveau contrôle](DIAGNOSTIC.md) a été décidé en voyant ces correspondances. Je redistribue les groupes de chaque paragraphe. J’impose progressivement que les mots de remplacement conservent certaines lettres à leur emplacement initial. Le nombre de paragraphes qui satisfont le critère a été comparé à 499 tirages pour chaque règle.

| Lettres conservées à chaque emplacement | Médiane IT | Tirages avec au moins 13, IT | Médiane ZL | Tirages avec au moins 13, ZL |
|---|---:|---:|---:|---:|
| Aucune | 6 | 0 | 7 | 0 |
| Première | 8 | 0 | 8 | 1 |
| Dernière | 7 | 0 | 8 | 0 |
| Première et dernière | 14 | **444** | 14 | **420** |
| Deux premières et dernière | 14 | 461 | 14 | 453 |

Les deux extrémités conservées suffisent à rendre le total fréquent, alors qu’en moyenne **3 619** emplacements changent encore de mot en IT et **3 385** en ZL. Ce témoin conserve aussi les fréquences et d’autres propriétés des mots. Il montre une ambiguïté de l’indicateur. Une vraie notation pourrait elle-même utiliser les extrémités. [Décompte](resultats/bords_resume.csv) · [Coût minimal par solution](resultats/bords.csv)

### Le cas qui subsiste à l’intérieur des groupes

Je demande aussi que le lecteur compte tous les traits X contigus devant R. Deux paragraphes acceptent alors la même solution dans les deux éditions sans couper d’espace. En sens inverse, le candidat R est `akoq` et le trait `i`. En regardant le texte dans l’ordre habituel, ce sont des **débuts** `qoka`, `qokai` et `qokaii`.

- [f107v.11–15, IT](../../voynich_20261028/data/IT2a-n.txt#L4767-L4771) · [ZL](../../voynich_20261028/data/ZL3b-n.txt#L7395-L7399) · [détail Yale, lignes et contexte](https://collections.library.yale.edu/iiif/2/1006263/485,677,2050,395/full/0/default.jpg). On lit notamment `qokal` deux fois de suite à la ligne 14. Onze groupes contiennent `qoka` dans le passage. Le scan montre les reprises et la variation à droite. L’identification par caractères provient des éditions.
- [f111v.1–25, IT](../../voynich_20261028/data/IT2a-n.txt#L4967-L4991) · [ZL](../../voynich_20261028/data/ZL3b-n.txt#L7716-L7749). Vingt-six groupes contiennent cette même suite. Aucune collation visuelle indépendante de ces 25 lignes ici.

**Sur les 37 occurrences, zéro groupe se termine juste après le bloc supposé.** Restent entre autres `l`, `n`, `r` et `ly`. Une lecture chiffrée devrait prédire le rôle de ces fins et rendre compte des autres occurrences. Je ne donne aucune valeur à `qoka`. [Les formes complètes](resultats/cas_interieurs.csv)

## Quel crédit accorder au test ?

Sur 200 nouveaux recodages de la signature historique, l’unité isolée est retrouvée seule avec son sens de lecture dans les 200 cas où les groupes sont préservés. Sans les espaces, elle reste toujours dans les choix, mais ne reste seule que **8 fois sur 200** si les deux sens sont permis, **18 fois** si l’on fournit l’orientation. Dans les cent recodages à traits, aucune solution complète R et X n’est unique, même dans le bon sens. Les recodages gardent les quantités, les séparateurs sont artificiels. [Étalonnage](resultats/codes.csv) · [Tests exhaustifs sur petits cas](resultats/petits_cas.csv) · [Méthodes en anglais](METHODS.md)

Je rejette donc le gabarit à deux groupes stables pour cette distribution précise de huit mentions dans les paragraphes IT, avec le traitement indiqué des incertitudes. Je m’arrête sur cette piste. Il faudrait une indication indépendante de l’unité ou de l’endroit où commence une dose, ou des prédictions nouvelles sur une autre préparation. Chercher un seuil plus commode dans la même série compromettrait le test.
