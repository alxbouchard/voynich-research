# Étalonnage avant application

Les trois critères du [protocole](PROTOCOL.md) passent pour les effets forts. Ouvrir les trois contrastes. Ce sont des contrôles conditionnels, avec les quantités de données et les types de candidats du projet. Les deux transcriptions et toutes les simulations partagent des hypothèses. Les issues de ces simulations ne sont pas une probabilité que les hypothèses historiques soient vraies.

| Mesure | Édition | Fort | Modéré | Nul par strate | Nul avec effet de bifeuillet | Inverse |
|---|---|---:|---:|---:|---:|---:|
| y contre o | ZL | 982 | 225 | 6 | 3 | 0 |
| y contre o | IT | 996 | 300 | 6 | 6 | 0 |
| qo dans la famille de trois | ZL | 957 | 179 | 6 | 3 | 0 |
| qo dans la famille de trois | IT | 980 | 210 | 4 | 6 | 0 |

| Localisation | Fort D | Modéré | B | L | H | Mélange par cahier |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 967 | 312 | 0 | 0 | 0 | 1 |
| IT | 986 | 334 | 0 | 0 | 0 | 0 |

Chaque cellule compte les décisions positives sur 1 000 jeux neufs. Pour les graphies, fort correspond à un écart de 40 points, modéré à 15. Pour la localisation, les emplacements D sont tirés avec les mêmes poids que le modèle testé. Le contrôle modéré moyenne les poids B et D avant normalisation. Les faux positifs conditionnels ne couvrent pas toutes les façons possibles de choisir une coupure. L’essai modéré montre pourquoi une préférence limitée peut échapper aux critères.

[Décisions et effectifs](results/controls.json) · [Générateur de témoins](calibrate.py) · Les six tableaux dont le nom se termine par _controls.csv contiennent les 32 000 décisions, sans donnée externe.

## Précisions d’exécution

Toutes les parties écrites des tests suivent les critères figés. Le voisin droit incertain marqué <~> bloque également la cible immédiatement à sa gauche. Les emplacements suivant une virgule ou un jeton incertain ne peuvent pas devenir témoins par suppression de ce jeton. Les égalités en tête sont départagées sur des produits entiers. Les dénominateurs de la comparaison principale sont ceux du protocole. Pour l’analyse commune, exiger même ligne, même nombre de champs, même indice, même rôle, même forme entière et mêmes variables d’appariement. Pour comparer les localisations communes, exiger même ligne, même nombre de champs et même rang masqué, sans utiliser le succès d’une règle. Un diagnostic plus strict demandera aussi la même liste de candidats.
