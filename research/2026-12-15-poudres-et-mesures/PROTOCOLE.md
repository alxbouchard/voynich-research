# 142 · Une quantité répétée avant une unité de poids

Question fixée après avoir vu les scans et l'ensemble de l'étude 141, avant de rechercher ce schéma dans les paragraphes. Le témoin est **une préparation transmise par deux copies apparentées**. Le but est de vérifier une condition nécessaire à une lecture possible. Il n'est pas de déterminer si un paragraphe donné est médical.

## Signature historique choisie

Dans la première des poudres sur [Penn, LJS 463, f71v](https://iiif-images.library.upenn.edu/iiif/3/1b3910cd-58e9-4a3f-9f14-6178c4cbaf5d/full/1350,/0/default.jpg) et [Heidelberg, Cpg 291, f59r](https://digi.ub.uni-heidelberg.de/diglitData/image/cpg291/4/059r.jpg), nous lisons huit emplois de `lot` avec une quantité immédiatement avant. Hypothèse de lecture après normalisation des chiffres (les tracés i/j varient) et abstraction de la ponctuation :

| Témoin | Suite proposée |
|---|---|
| P | 3 3 1 1 1 2 1 1 |
| H | 3 3 1 1 1 1 1 2 |

On teste la contrainte plus faible d'avoir dans un paragraphe au moins huit blocs disjoints, **dans n'importe quel ordre et à n'importe quels intervalles**, avec un même U pour l'unité et trois expressions distinctes A, B et C pour les quantités. Il faut pouvoir retenir cinq AU, deux BU et un CU. On autorise d'autres emplois des mêmes formes et des intervalles vides. On autorise aussi la lecture de droite à gauche. Ces libertés facilitent une correspondance fortuite. Les fréquences seules ne donnent pas la valeur d'une quantité.

## Trois modes de transcription

1. **Séparé**. A, B, C et U sont chacun un groupe transcrit. On autorise aussi qu'une quantité ressemble à U. Recherche exacte de huit paires sans partage de position. Calculer séparément une borne charitable où chaque champ douteux peut être remplacé par un groupe au choix. Donner aussi le maximum d'occurrences d'un groupe isolé avec et sans ces jokers.
2. **Contracté**. Les trois doses complètes sont des groupes distincts. Ne requérir aucune racine commune. Il suffit de trois fréquences ordonnées au moins égales à 5, 2, 1. Compter les groupes manquants en tenant compte des déficits simultanés, y compris avec jokers. Il s'agit d'une relaxation qui perd U.
3. **Sans espaces**. Concaténer les caractères EVA minuscules, conserver la place d'un champ incertain par une barrière qui empêche de former une dose à travers ce champ. A, B, C et U sont chacun une chaîne non vide. Trouver la longueur maximale possible de U, donc la possibilité d'une unité d'au moins 1, 2, 3 caractères et au-delà. Pour une largeur fixée, donner toutes les chaînes U possibles et un témoin pour chacune, sans choisir de vocabulaire. Chercher aussi le cas plus exigeant d'un compte par bâtons comme les formes normalisées `j`, `ij`, `iij`. Si X code le bâton initial, R la finale et l'unité ensemble, il faut cinq R, un XR et deux XXR disjoints. X est une chaîne non vide quelconque, R doit avoir au moins deux caractères. Rapporter les longueurs de R. Une éventuelle identité de la finale et du bâton est permise. Aucune reconstruction des anciens blancs n'est requise.

Une absence sans espaces n'est une exclusion exacte que sur les chaînes complètes de l'édition considérée. Avec champs douteux elle porte sur les seuls blocs lisibles. On ne confondra pas une longueur EVA avec un nombre de signes tracés. Les 261 paragraphes et deux transcriptions dépendent de l'[étude 141](../2026-12-15-fin-des-recettes/METHODS.md). Utiliser la lecture stricte pour les groupes. Pour le flux sans espaces, supprimer aussi les virgules d'espacement incertain avant lecture. Indiquer les recouvrements des témoins sur les deux éditions au niveau du paragraphe et de la chaîne, les mains attribuées, les lignes et les incertitudes. Il s'agit de deux relevés d'un même livre déjà étudié, sans échantillon aveugle.

## Vérification et conditions d'arrêt

- Les positions de la préparation doivent être des solutions dans les deux schémas de chiffres normalisés pris directement sur les scans. Seuls les poids sont relevés, les noms sont masqués. Tester 100 nouveaux tirages de codes par copie, orientations alternées, avec quantités courtes et longues, chiffres imbriqués ou non, groupes séparés, fusionnés et sans blancs. Pour les chiffres imbriqués, le test doit retrouver le noyau injecté et son bâton parmi les solutions, même après suppression des blancs. Exiger 100 % d'inclusion de la réponse vraie dans le modèle concerné, sans assimiler inclusion et choix unique.
- Vérifier l'existence des témoins par une seconde méthode exhaustive sur de petits cas, incluant chevauchements, champs invalides, déficit d'une occurrence et textes sans injection. Vérifier les certificats positifs. Suspendre les exclusions en cas d'écart.
- Mesurer les rencontres fortuites après 199 permutations des groupes dans chaque ligne en conservant les places invalides. Garder la longueur, les mots des lignes et la répartition par feuillet. Les effectifs contractés sont invariants. Comparer les profils sans espaces pour U de longueurs 1, 2, 3 et R de longueurs 2, 3, 4. Ces distributions servent à montrer le pouvoir de discrimination perdu à mesure qu'on assouplit l'écriture. Aucun choix de sens à partir d'un meilleur score. Même un excès demande une autre préparation, des ancrages indépendants et une prédiction réussie avant de parler de lecture.
- Les contrôles sur un exemple, ses recodages et les permutations ne supposent aucune fréquence des longues séries dans un vrai manuel. Une infirmation concerne seulement la convention précise et la série choisie. Les unités implicites, abréviations variables, indications de poids différentes, autres paragraphes, variantes de lecture et systèmes contextuels restent ouverts.
