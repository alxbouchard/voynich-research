# 141 · Les recettes se reconnaîtraient-elles à leur dernière expression ?

**Le nombre sept se reproduit pour le mot entier `chedy`. Le zéro des paires répétées est banal dans un témoin qui conserve les mots de chaque page.** Aucun des deux résultats ne permet de dire que ces paragraphes contiennent ou excluent des recettes. Je n'ai pas identifié de traduction pour `chedy`.

Une proposition évoquait une marque signifiant « éprouvé » dans un recueil médical d'Oxford. La cote et les feuillets de cet exemple précis manquent. On trouve bien des attestations d'une formule latine de ce genre. Ainsi le [catalogue de Durham, Cosin V.iii.10](https://reed.dur.ac.uk/xtf/view?docId=ark%2F32150_s1t435gd05v.xml) signale une recette en moyen anglais ajoutée au XVe ou au XVIe siècle qui s'achève sur *Probatum* (f40v, notice 21). Une [présentation du projet de Cambridge](https://www.herbalhistory.org/home/curious_cures-in_cambridge_libraries/) en relève aussi en marge. Une remarque de lecteur en marge peut ne jamais occuper la fin d'un paragraphe. La fréquence supposée dans le volume d'Oxford n'est pas un étalon ici.

## Les sept occurrences

Les 261 paragraphes de 23 faces à étoiles marginales ont les mêmes 972 identifiants de ligne dans les deux éditions. Le [relevé antérieur](../2026-11-18-paires-ingredients/notices/NOTE.md) définit les limites. L'accord sur les bornes laisse des divergences de texte. La lecture stricte écarte un groupe comportant une incertitude sans remonter au mot lisible précédent. Les chiffres ci-dessous proviennent de ce [décompte](resultats/decomptes.csv).

| À la fin du paragraphe | Takahashi (IT) | Zandbergen–Landini (ZL) | Lecture identique au même endroit |
|---|---:|---:|---:|
| Derniers mots utilisables | 261 | 230 | 215 |
| Derniers mots différents | 212 | 192 | 178 |
| Mot `chedy` | 7 | 7 | 7 |
| Terminaison `-edy` | 36 | 34 | 32 |
| Terminaison `-y` | 117 | 106 | 99 |
| Paires finales utilisables | 261 | 212 | 182 |
| Paires finales répétées | 0 | 0 | 0 |

En IT, `-iin` revient aussi 36 fois. Les tirages de deux groupes franchissent un changement de ligne dans une seule des 261 unités. Les 260 paires IT contiguës sur une seule ligne restent toutes différentes. Joindre ou séparer les virgules indiquant un espacement douteux dans ZL donne 249 paires lisibles dans les deux cas, toutes différentes.

| Fin | Deux groupes | IT | ZL |
|---|---|---|---|
| f103r.29 | `chal chedy` | [4368](../../voynich_20261028/data/IT2a-n.txt#L4368) | [6717](../../voynich_20261028/data/ZL3b-n.txt#L6717) |
| f108r.36 | `chedal chedy` | [4842](../../voynich_20261028/data/IT2a-n.txt#L4842) | [7517](../../voynich_20261028/data/ZL3b-n.txt#L7517) |
| f108v.14 | `olaiin chedy` | [4871](../../voynich_20261028/data/IT2a-n.txt#L4871) | [7568](../../voynich_20261028/data/ZL3b-n.txt#L7568) |
| f111r.43 | `okeedy chedy` | [4954](../../voynich_20261028/data/IT2a-n.txt#L4954) | [7690](../../voynich_20261028/data/ZL3b-n.txt#L7690) |
| f111r.47 | `okeey chedy` | [4958](../../voynich_20261028/data/IT2a-n.txt#L4958) | [7696](../../voynich_20261028/data/ZL3b-n.txt#L7696) |
| f115v.10 | `oteeo chedy` | [5358](../../voynich_20261028/data/IT2a-n.txt#L5358) | [8367](../../voynich_20261028/data/ZL3b-n.txt#L8367) |
| f116r.17 | `qol chedy` | [5411](../../voynich_20261028/data/IT2a-n.txt#L5411) | [8456](../../voynich_20261028/data/ZL3b-n.txt#L8456) |

Quatre des sept fins appartiennent au bifeuillet T6. Deux d'entre elles sont très proches sur f111r. Cela réduit encore la diversité des contextes. Dans le relevé de mains des fichiers, 257 paragraphes sont attribués à la main 3 et quatre à la main 2. Le cahier n'offre pas une comparaison équilibrée entre scribes. [Toutes les positions](resultats/positions.csv)

## Pourquoi le zéro dit peu

J'ai laissé tous les avant-derniers mots en place et redistribué les derniers mots entre eux à l'intérieur de chaque face. Ainsi le nombre de `chedy` et sa répartition par page restent exactement les mêmes. En IT, l'espérance calculée directement est de **0,476 couple de paragraphes** ayant la même paire finale. Sur 20 000 redistributions, **12 182**, soit 60,91 %, n'en donnent aucun. Le zéro se produit aussi dans 76,50 % des redistributions ZL et 77,52 % en lecture commune. Ce procédé isole l'effet de la diversité des mots. Il ne simule ni la grammaire ni la pensée d'un médecin. [Distributions complètes](resultats/redistributions.csv)

Un modèle imposant littéralement les mêmes deux groupes finaux à plusieurs de ces 261 paragraphes IT contredit les lignes transcrites. Cela laisse toute sa place à des recettes de fin variable, à une abréviation, à une autre segmentation ou à des annotations extérieures au texte.

## Le piège des dernières lettres

Dans IT, `chedy` termine sept dernières lignes et une seule ligne immédiatement précédente. Le mot a été repéré sur la totalité avant comparaison. Si l'on exige que les deux lignes finissent par un groupe lu de façon identique dans les deux éditions, on conserve 157 comparaisons et l'on passe à quatre contre une. Trois des sept exemples perdent leur témoin. Ils ne cessent pas pour autant d'exister.

La recherche automatique sur les quatre bifeuillets de départ retient la dernière lettre transcrite `y` dans les trois séries. En IT, 78 dernières lignes contre 49 précédentes sur 177 unités. Sur les deux autres bifeuillets, on tombe à **39 contre 39** pour IT et **26 contre 26** pour ZL. En lecture commune, c'est 24 contre 22. [Prédiction consignée](resultats/choix.csv) · [Contrastes, y compris l’antépénultième ligne](resultats/contrastes.csv)

**L'étalonnage ne permettait pas un verdict général.** En cachant des marques de trois caractères dans le quart des paragraphes, le détecteur repère souvent une fin remarquable, mais il sélectionne parfois une ou deux lettres du marqueur. La récupération exacte atteint seulement 83, 88 et 89 cahiers sur 100 pour chacun des deux procédés, sous le seuil de 90. Dans le sous-ensemble concordant, les témoins sans ajout déclenchent neuf alertes sur 100. Le plafond était cinq. Le résultat sur `y` est donc un diagnostic descriptif. [Contrôles](resultats/etalonnage.csv) · [Règles antérieures](PROTOCOLE.md) · [Méthodes](METHODS.md)

Il faudrait un autre appui pour reconnaître une convention de métier. Une unité mesurée plusieurs fois dans la même préparation donne une contrainte interne indépendante de la dernière place.
