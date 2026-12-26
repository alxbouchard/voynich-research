# Ce que les autres livres permettent de prévoir

La présence de trente places suggère, parmi d'autres possibilités, les trente degrés attribués à chaque signe dans certaines tables d'astrologie. Une série d'images pourrait exprimer une propriété de chaque degré. Il faut une prédiction qui change d'un signe à l'autre. L'idée de tester ici le jaune et les récipients est la mienne. Un précédent sur les degrés masculins et féminins a fait l'objet d'un [retrait de la correspondance revendiquée](https://voynich.site/en/hypotheses/zodiac-degrees/). Le [Round 17](https://github.com/alxbouchard/voynich-research/pull/71) avait comparé des scènes individuelles de degrés. Il ne suffit pas que deux cercles comptent trente places.

## Quatre imprimés

La colonne des qualités partage les trente degrés en plages, avec des termes correspondant à lumineux, ténébreux, enfumés et vides. Une autre rubrique énumère séparément des degrés dits « en fosse ». Une même place peut avoir une qualité et appartenir à la liste des fosses. Il n'y a aucune inférence sur l'efficacité de ces pratiques astrologiques.

| Témoin | Ce qu'on lit | Écart total en degrés lumineux face à A | Meilleur ordre décalé ou renversé | Écart total en fosses |
|---|---|---:|---:|---:|
| A · al-Qabīṣī, dit Alcabitius, [Venise, 1485](https://archive.org/details/9410575.nlm.nih.gov/page/n21/mode/1up) | [Suite et fosses](https://archive.org/details/9410575.nlm.nih.gov/page/n22/mode/1up), longueurs | 0 | — | 0 |
| B · [Guido Bonatti, Augsbourg, 1491](https://archive.org/details/guidobonatusdef00bona/page/n55/mode/1up) | [Suite des tableaux](https://archive.org/details/guidobonatusdef00bona/page/n56/mode/1up), longueurs | 0 | 36 | 1 |
| W · [William Lilly, Londres, 1647, p. 116](https://archive.org/details/b30338724/page/n149/mode/1up) | Bornes cumulées, [emploi des catégories](https://archive.org/details/b30338724/page/n150/mode/1up) et [comparaison avec une chute](https://archive.org/details/b30338724/page/n151/mode/1up) | 2 | 34 | 0 |
| S · [Alcabitius, Venise, 1512](https://archive.org/details/BSG_4V358INV1048RES_P1/page/n16/mode/1up) | Longueurs, volume retenu sur notice avant lecture du tableau | 3 | 33 | 0 |

Ce sont des témoins liés. Deux éditions sont du même ouvrage, les deux incunables A et B sont sortis des presses d'Erhard Ratdolt. Lilly est beaucoup plus tardif. Ces contrôles montrent qu'on retrouve une série connue malgré quelques variantes. Ils ne vérifient ni l'usage de couleurs au XVe siècle pour représenter ces qualités, ni le taux d'erreur d'un classement photographique.

- [Relevé brut](tables.csv). En Sagittaire, A donne 9 lumineux, 3 obscurs, 7 lumineux, 4 enfumés, 7 lumineux. Total 23 lumineux. Dans S, les 7 et les 4 portent les qualités inverses. Total 20 lumineux. **Onze positions** divergent malgré trois unités d'écart au total. En Taureau, A et B ont tous deux quinze degrés lumineux, mais quatre positions divergent. Le contrôle porte sur une condition nécessaire, les effectifs. [Positions développées](positions.csv).
- Les livres donnent de quatre à six fosses pour chaque signe retenu. J'ai lu 22 en fin de ligne de la Vierge dans B, avec un dernier chiffre discutable. Une substitution de 23 n'aurait pas d'effet sur le nombre. La différence en Sagittaire concerne le 30 absent dans B.
- Dans W, le premier caractère des Poissons présente un fût et une amorce recourbée sur la gauche. Je l'ai lu *d* endommagé. La borne suivante est déjà lumineuse. Deux plages consécutives de même type seraient atypiques mais possibles, comme le montre S. [Une autre reproduction du même tirage](https://archive.org/details/ca-william-lilly/page/n137/mode/1up) montre aussi le défaut. Les deux images ne permettent pas de le lever définitivement. En lisant *l* on ajoute six degrés lumineux aux Poissons. L'écart total de W devient huit, dont six sur ce seul signe. [Ce contrôle échoue alors](sensibilite.csv). Seul le résultat descriptif reste dans cette branche de lecture.
- Un autre [Alcabitius de 1491](https://archive.org/details/9410576.nlm.nih.gov/page/n16/mode/1up) a été consulté lors de la préparation. Je n'ai pas retenu son tableau pour le contrôle. Le début de la Balance est incomplet dans ma lecture et la première qualité de la Vierge incertaine. Ce volume est distinct du Bonatti de 1491.

Sur dix lignes de chaque imprimé, [les 57 mauvais ordres testés](controle.csv) sont neuf rotations non triviales et dix rotations du sens inverse par comparaison. Tous échouent sur les degrés lumineux. Tous passent sur les fosses seules. Ce second caractère est donc incapable à lui seul de confirmer un ordre. Une différence de 25 avec le Bélier de Yale en fait néanmoins un moyen de contredire le modèle direct. Aucun seuil de signification ne résulte de cette procédure.

## La comparaison avec les manuscrits limite le résultat

Quatre cotes ont été [retenues au préalable](AVANT_MANUSCRITS.md) par la présence du traité. Pal. lat. 1340, Erfurt, est un ajout exploratoire. [Texte relevé en notation abrégée](temoins.csv) · [Sommes et lignes utilisables](variantes.csv).

| Biblioteca Apostolica Vaticana | Lignes retenues | Scorpion | Sagittaire | Réserve principale |
|---|---:|---:|---:|---|
| [Pal. lat. 1414, 4r](https://digi.vatlib.it/view/MSS_Pal.lat.1414/0013), probablement Paris | 9 | 11 | 16 | Dernier 4 apparent de la Vierge, somme 31 |
| [Pal. lat. 1408, 47r](https://digi.vatlib.it/view/MSS_Pal.lat.1408/0099), Allemagne | 3 | — | — | Scorpion 29 places et Sagittaire 32 selon ma lecture |
| [Pal. lat. 1376, 254v](https://digi.vatlib.it/view/MSS_Pal.lat.1376/0519), Ratisbonne | 8 | 11 | 16 | Vierge 31, Balance tronquée |
| [Pal. lat. 1382, 2v](https://digi.vatlib.it/view/MSS_Pal.lat.1382/0014) et [3r](https://digi.vatlib.it/view/MSS_Pal.lat.1382/0015), partie italienne | 1 | — | — | Uniquement l'énumération du Bélier dans le texte |
| [Pal. lat. 1340, 169v](https://digi.vatlib.it/view/MSS_Pal.lat.1340/0346), Erfurt | 7 | 11 | 23 | Tableau en bas à gauche à pivoter d'un quart de tour antihoraire |

La fin du Sagittaire se lit « va 7 » à Paris et à Ratisbonne, soit sept places vides. À Erfurt et dans A, je lis « lu 7 », sept places lumineuses. Cela change la prédiction de sept unités d'un coup. Autre variante, la deuxième plage du Taureau se lit vide à Ratisbonne et Erfurt. Le total lumineux passe de quinze à onze. Même dans un seul livre, les degrés 21 à 24 du Bélier paraissent ténébreux dans la table de Ratisbonne, vides dans le [passage en prose](https://digi.vatlib.it/view/MSS_Pal.lat.1376/0534). Ces différences peuvent relever des copies, des leçons utilisées, d'une correction ou d'une erreur de lecture actuelle.

Sur les 41 lignes visées, 28 exploitables. Aucune copie manuscrite ne permet ici un contrôle complet sur dix signes. Certaines lignes lisibles sortent de la tolérance des imprimés. **Aucun transfert général à la famille manuscrite n'est validé.** La comparaison des trois couples Scorpion–Sagittaire est descriptive. Leur direction commune est informative. Leur ressemblance ne mesure pas trois probabilités indépendantes.

## Deux bons scores qu'il faut expliquer

Sur les quatorze regroupements possibles d’une à trois qualités, en accordant les plages élargies et en comptant même un point central, deux passent la limite dans l'enveloppe imprimée. Tout sauf « vide » donne 3 d'écart, maximum 2. Tout sauf « ténébreux » donne 4, maximum 3. Ces choix sont intervenus après examen. Dans les deux cas, les cinq places du Bélier qui changent de catégorie chez Bonatti font échouer le contrôle. Sur la seule relecture photographique, les couples deviennent 15 et 8, puis 6 et 5. Les chiffres figurent dans [souplesse.csv](souplesse.csv) et [sensibilite.csv](sensibilite.csv). Il n'y a pas lieu d'ajuster les catégories pour les sauver.
