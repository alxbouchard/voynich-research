# Vérifier les marques sur le parchemin

Images de la Bibliothèque Beinecke, Yale, MS 408. Les [coordonnées et empreintes](sources.csv) correspondent aux extraits examinés. Un accord entre deux transcriptions consiste en deux lectures du même objet.

## Sur une seule face

Sur [f81v, première partie du texte](https://collections.library.yale.edu/iiif/2/1006221/290,234,2346,916/1750,/0/default.jpg), les rangées remontent légèrement vers la droite. Dans la deuxième, le premier groupe `qokedy` est écarté. Du deuxième au neuvième, les tracés de fin alternent entre une finale à jambages et deux autres formes. Je relève `nrlrlnnl` dans l’alphabet EVA. Dans la cinquième, le bloc commence au premier groupe et finit à l’avant-dernier. Le dernier `okar` reste hors du bloc. Les finales sont `nnnyyyrn`.

Dans le [second extrait de f81v](https://collections.library.yale.edu/iiif/2/1006221/822,896,1769,430/full/0/default.jpg), la troisième rangée depuis le début du nouveau paragraphe, juste sous le pli, commence par deux groupes à finale `l` puis comporte une suite de finales à boucle et queue descendante `y`. Le pli amincit les premiers traits. Les deux premières finales sont les plus difficiles à contrôler à l’œil. Les huit groupes donnent `llyyyyyy`. Les fenêtres sont celles des [lignes 2, 5 et 12 de ZL](../../voynich_20261028/data/ZL3b-n.txt#L4767-L4778) et [d’IT](../../voynich_20261028/data/IT2a-n.txt#L3148-L3158).

| f81v | EVA, huit finales | [GC, v101](https://www.voynich.nu/data/GC2a-n.txt), mêmes rangs | [CD, Currier](https://www.voynich.nu/data/CD2a-n.txt) |
|---|---|---|---|
| 2, dès le deuxième groupe | `nrlrlnnl` | `m z e y e n n e` | `M T E R E H N E` |
| 5, dès le premier | `nnnyyyrn` | `m m n 9 9 9 y m` | Seulement six groupes |
| 12, dès le premier | `llyyyyyy` | `e e 9 9 9 9 9 9` | `E E 9 9 9 9 9 9` |

La lecture de GC est ici manuelle, limitée aux huit groupes, avant l’incertitude à la fin de la ligne 2. Ces trois ensembles n’ont pas de finale commune non plus en GC. Dans CD, la cinquième rangée s’achève à `4OF9`. Après ce groupe, le scan montre trois groupes, et GC les représente par `hay.7am.ohay`. Le fichier [Gillogly](https://www.voynich.net/reeds/gillogly/voynich.now) partage la lacune. Ne pas employer ces deux éditions pour soutenir le même exemple.

## Deux exemples qui n’exigent que deux fenêtres

La sélection est faite après calcul pour permettre une vérification rapide. Les [fenêtres calculées](resultats/recut_examples.csv) sont d’abord indiquées pour chaque ensemble de Currier. Les deux exemples de gauche à droite suivants emploient chacun une seule main **attribuée** dans les métadonnées.

| Face et rangée | Fenêtre | Finales EVA | Notes de consultation |
|---|---|---|---|
| [f19r.1](https://collections.library.yale.edu/iiif/2/1006110/298,263,2130,346/1575,/0/default.jpg), main 1 | 2 à 9 | `yyyyyyny` | La chaîne de fins à queue descendante se rompt à l’avant-dernier groupe, `daiin`. Les deux signes au bord du dernier groupe sont assez pâles. |
| [f93r.2](https://collections.library.yale.edu/iiif/2/1006238/301,297,2146,301/1620,/0/default.jpg), main 1 | 1 à 8 | `mslmrosl` | Le comptage inclut deux petits `s` isolés. Il s’arrête avant le dernier `s` à gauche du dessin. L’espacement autour des isolés reste une convention sensible. |
| [f76v.14](https://collections.library.yale.edu/iiif/2/1006211/828,1040,1986,279/full/0/default.jpg), main 2 | 3 à 10 | `yyyyyyyy` | Sur l’avant-dernière rangée du paragraphe, les huit derniers groupes finissent par la même boucle descendante. Suivre la pente de gauche à droite. |
| [f33r.7](https://collections.library.yale.edu/iiif/2/1006138/338,670,1407,202/full/0/default.jpg), main 2 | 1 à 8 | `rsnrnnnr` | Dernière ligne du bloc au-dessus des fleurs. Le neuvième et dernier groupe a une queue descendante. Il ne fait pas partie des huit premiers. |

Vérification des quatre lignes en [ZL, f19r](../../voynich_20261028/data/ZL3b-n.txt#L795), [f93r](../../voynich_20261028/data/ZL3b-n.txt#L6022), [f76v](../../voynich_20261028/data/ZL3b-n.txt#L4218), [f33r](../../voynich_20261028/data/ZL3b-n.txt#L1379), et en [IT, f19r](../../voynich_20261028/data/IT2a-n.txt#L473), [f93r](../../voynich_20261028/data/IT2a-n.txt#L3910), [f76v](../../voynich_20261028/data/IT2a-n.txt#L2721), [f33r](../../voynich_20261028/data/IT2a-n.txt#L840).

## Les fins des lignes visibles

Dans le [détail de f2r](https://collections.library.yale.edu/iiif/2/1006078/1550,494,745,594/full/0/default.jpg) on voit, à droite de la partie étroite de la plante et du haut vers le bas, un groupe court, une forme en huit détachée, un autre groupe à jambage et une potence suivie d’une queue. [ZL](../../voynich_20261028/data/ZL3b-n.txt#L88-L91) et [IT](../../voynich_20261028/data/IT2a-n.txt#L48-L51) transcrivent `chaiin`, `d`, `dan`, `cthy`, soit `n d n y`. Une même finale visible à toutes ces lignes n’est pas possible avec cette convention. Ce constat laisse ouverte une marque absorbée dans d’autres tracés.
