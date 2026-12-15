# Étude 151 · Six marques brunes et une fleur en miroir

**Au bas des feuillets 40v et 41r, les taches brunes permettent de prévoir à douze pixels près la position d'une empreinte de pétale beaucoup plus haut.** Le contact entre ces surfaces est plausible. Quand je demande au programme de retrouver lui-même quelle page a touché quelle autre, il réussit sur les deux exemples de réglage et échoue sur les trois directions supplémentaires. J'arrête donc cette recherche avant de l'appliquer aux bains.

[Protocole](PROTOCOLE.md) · [Règle avant contrôle](REGLE.md) · [Les trois autres directions](REPERES.md) · [Méthode en anglais](METHODS.md) · [Les cinq comparaisons](resultats/retrieval.csv)

## Les marques prédisent-elles la position du pétale ?

En 2025, [Jorge Stolfi, message 26](https://www.voynich.ninja/showthread.php?mode=threaded&pid=71368&tid=4955) signalait les empreintes de plusieurs fleurs à la jonction des cahiers. Les repères ci-dessous sont relevés sur les clichés numériques de Yale. Le motif était déjà signalé et les deux pages avaient été vues. L'intérêt est de comparer deux parties éloignées d'une même ouverture avec une règle de position commune.

| Sur la page de gauche | Sur la page de droite |
|---|---|
| [![Taches brunes au-dessus des feuilles vertes et tache sur la feuille, 40v](https://collections.library.yale.edu/iiif/2/1006153/400,1980,330,690/230,/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006153/400,1980,330,690/full/0/default.jpg) | [![Marques près du bord du 41r](https://collections.library.yale.edu/iiif/2/1006154/2260,1950,390,740/265,/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006154/2260,1950,390,740/full/0/default.jpg) |
| [40v, le pétale bleu-gris en bas à droite de la corolle](https://collections.library.yale.edu/iiif/2/1006153/2180,650,300,300/full/0/default.jpg) | [41r, le contour en miroir avec un fragment plus pâle en bas à gauche](https://collections.library.yale.edu/iiif/2/1006154/460,640,340,340/full/0/default.jpg) |

À livre fermé, les bords extérieurs se touchent et la droite devient la gauche. Les [six paires de points inférieurs](drops.csv) donnent une somme médiane des abscisses de 2 969 pixels et un déplacement vertical médian de −35,5 pixels. En appliquant ces deux nombres au seul centre du pétale (2 298, 801), on prévoit (671, 765,5) sur la page opposée. J'y ai relevé (681, 772), soit une [distance de 11,93 pixels](resultats/projection.csv). Le contour mesure environ une centaine de pixels de haut. L'autre marque possible est à 106,70 pixels de la prévision. L'écart entre les deux marques est compatible avec un déplacement. La seconde forme est trop partielle pour attester deux contacts distincts.

Deux taches du bas ont des bords diffus et plusieurs pourraient venir d'un même événement. Le contrôle ne prouve ni leur composition ni que taches et empreinte sont simultanées. Rien ne permet de dater le contact ou d'en déduire la place des feuilles au moment de l'écriture.

## Le problème inverse

Si l'on part d'une région de peinture connue, on peut chercher en miroir un contour plus sombre que son voisinage. Le programme parcourt pour chaque page une fenêtre définie par la taille du cliché, dans les deux directions selon le côté source. Il ne consulte ni les lettres ni les coordonnées des empreintes pour choisir la page. J'ai utilisé les identités connues pour choisir les deux premiers exemples, mettre au point l'indice et fixer le seuil. Les motifs et les cibles des autres essais avaient été décrits par Stolfi. Les [repères visuels](REPERES.md) ont été fixés avant de les mesurer.

| Source vers cible annoncée | Étape | Rang de la cible | Indice de la cible | Meilleur autre indice | Erreur de position |
|---|---|---:|---:|---:|---:|
| [32v](https://collections.library.yale.edu/iiif/2/1006137/2190,870,570,630/full/0/default.jpg) vers [33r](https://collections.library.yale.edu/iiif/2/1006138/120,900,720,660/full/0/default.jpg) | Réglage | 1 / 56 | 78,15 | 44,64 | 35 px |
| 40v vers 41r | Réglage | 1 / 56 | 61,57 | 44,67 | 2 px |
| 49r vers 48v | Contrôle | 52 / 55 | 20,22 | 31,86 | 214 px |
| 56v vers 57r | Contrôle | 5 / 56 | 30,38 | 34,83 | 222 px |
| 57r vers 56v | Contrôle | 20 / 55 | 29,35 | 47,02 | Repère indéterminé |

Les deux premières directions avaient été essayées sur 46 rectos. Le tableau indique les rangs dans le répertoire final élargi. Sur 41r, les 2 pixels d'erreur concernent la recherche du contour dans le cliché. Les 12 pixels indiqués plus haut concernent la projection géométrique à partir des taches seules.

**Au seuil de 52, aucune des trois nouvelles directions n'est reconnue.** En enlevant chaque bonne page, aucun concurrent n'est accepté non plus. Une méthode qui se tait à chaque question ne peut pas classer les ordres de reliure. Le test imposait un succès sur chacune des deux ouvertures supplémentaires. Même en acceptant le meilleur score sans seuil, les trois réponses auraient été fausses.

## Pourquoi je m'arrête ici

Les marques très pâles au milieu du texte sont bien plus difficiles à repérer que le contour d'une fleur sur du parchemin vide. Sur la première épreuve supplémentaire, la [page au revers de la source](resultats/competing.csv) ressemble davantage au gabarit que l'empreinte recherchée. Les [fenêtres de recherche](resultats/positions.csv) incluent les repères que j'avais pu situer. Les marges, le nombre de pétales, une rotation, le contraste, la nature du dépôt ou une identification initiale erronée peuvent contribuer à l'échec.

Ces résultats laissent ouvertes l'existence et l'histoire des traces signalées. Les photos n'ont pas la sensibilité d'une analyse matérielle. **Je n'ai attribué aucun score aux huit passages possibles entre feuilles du cahier des bains.** L'[étude 150](../2026-12-15-les-deux-moities/RAPPORT.md) donne leurs prédictions. L'ordre de lecture et la langue du texte restent indéterminés.

Images liées, Beinecke Rare Book and Manuscript Library, Yale University, MS 408.
