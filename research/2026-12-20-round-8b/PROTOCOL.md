# Round 8 bis · Un nouveau test du seuil de détection

**Protocole du 20 décembre 2026 UTC, avant génération des 800 nouveaux livres.** L’expérience porte sur une hypothèse de fabrication du texte. Le [Round 8 publié](https://github.com/alxbouchard/voynich-research/tree/36286723afab4de2094d9ee877cdbc8d9754c861/research/2026-12-20-round-8) conserve son verdict d’arrêt. Les 800 cas ouverts au Round 8 deviennent ici des données de réglage. La nouvelle épreuve est une validation interne sur d’autres tirages des mêmes simulateurs. Elle partage le profil du manuscrit et les hypothèses des programmes. Une validation externe manque toujours.

## Une seule modification

Le [Round 8](../2026-12-20-round-8/PROTOCOL.md) cherchait si la retouche du premier mot d’un bloc de quatre laisse une ressemblance particulière devant les trois suivants. Le score S est le plus faible des deux écarts moyens entre la ressemblance des mots précédents et celle des mots suivants, mesurés sur les deux transcriptions. Le lecteur ignore les emplacements des interventions. Deux programmes vérifient les scores.

Les 200 scores positifs du premier lot dépassaient ceux des 600 autres livres. Depuis les prédictions et les étiquettes **déjà ouvertes**, prendre la moyenne arithmétique du plus haut score des témoins (0,074137931034) et du plus bas score positif (0,080555555556), arrondie à 12 décimales. Ce milieu maximise la distance à l’exemple le plus proche de chaque côté parmi les deux extrêmes observés. Il reste sensible aux cas extrêmes et n’est pas une estimation d’un seuil universel.

**Seuil unique fixé pour cette épreuve, S strictement supérieur à 0,077346743295.** Le plafond des fausses alertes et le minimum de détections restent ceux de la première épreuve. Aucune possibilité de choisir entre plusieurs seuils après observation.

## Nouvelles données et aveugle

Un agent gardien conserve le plan de 200 tirages inédits, chacun décliné en quatre livres. Le [fichier d’engagement](plan.sha256) contient le SHA-256 du plan avant exécution. Il y a 800 identifiants masqués. Aucun identifiant ni aucune graine de l’épreuve précédente ne doit être réutilisé. Les graines des pilotes et du développement sont également exclues. Chaque agent travaille sur la même machine. Les empreintes permettent de contrôler les octets et la chronologie du dépôt, sans attestation indépendante des rôles.

Les quatre livres d’une série partagent le même fond et le même placement des blocs. Les 200 séries sont les unités indépendantes de simulation. Les deux transcriptions d’un livre et les quatre livres d’une série sont liés. Les programmes, les données de base et les quatre procédés restent ceux du [gel précédent](../2026-12-20-round-8/FREEZE.md). L’[inventaire](../2026-12-20-round-8/inventory.csv) et le cas exclu de l’étude 107 étaient connus. Les fréquences et la disposition des lignes ont servi à construire les simulations. Le score des voisins dans le manuscrit n’a pas été consulté pour cette décision.

1. Publier ce protocole, le [nouveau seuil](threshold.json), le plan sous forme d’empreinte, les empreintes des composants et le programme de décision avant la production du lot.
2. Produire une fois les 800 livres. Publier les prédictions masquées et leur reçu avant de demander les étiquettes au gardien. Seule une panne documentée sans ouverture ni lecture de résultats partiels permet de reprendre à l’identique.
3. Ouvrir le plan et vérifier les engagements, les 800 prédictions, le nombre de séries, les empreintes des programmes et la séparation des lots. Contrôler les calculs au moyen d’un second dépouillement avant toute application historique. Toute incohérence bloque cette application.
4. Exécuter les critères fixés ci-dessous, conserver le résultat, puis arrêter sans nouvel ajustement.

## Décision sur les simulations

Les [conditions de réalisme et de soutien](../2026-12-20-round-8/PROTOCOL.md#témoins-et-réalisme) du premier tour restent applicables, y compris la disposition exacte des deux lectures, les médianes par famille et les seuils de 20 paires, 15 triplets et 8 bifeuillets. Au moins 90 % de chaque famille doivent atteindre ces minima. Un livre insuffisant compte comme non détecté. Aucun remplacement. Les médianes de chaque lecture doivent être positives pour le premier mot retouché et négatives pour le dernier.

| Procédé | Règle sur 200 livres |
|---|---:|
| Retoucher le premier mot et copier les trois suivants | Au moins 160 alertes |
| Reprendre les trois mots après un premier mot choisi séparément | Au plus 10 alertes |
| Répéter une formule de trois mots | Au plus 10 alertes |
| Retoucher le dernier mot | Au plus 10 alertes |

En cas d’échec, **ne calculer aucun score de retouche du manuscrit**. Rapporter les comptes et intervalles de Wilson à 95 % pour chaque famille, les diagnostics de structure et les erreurs appariées. Les plafonds portent sur les comptes observés. Un taux mesuré inférieur ou égal à 5 % n’établit pas que le taux de la population soit inférieur à 5 %. En complément descriptif, compter sur ces mêmes 800 scores les alertes qu’aurait produites l’ancien seuil de 0,035294117647 et les séries communes aux erreurs des deux procédés centraux. Ne choisir aucun critère à partir de cette comparaison.

## Décision sur le manuscrit, uniquement si toutes les conditions passent

Appliquer une fois, à titre exploratoire, la [règle historique inchangée](../2026-12-20-round-8/decide.py) aux deux lectures de Currier B, avec les quantiles des **nouveaux** témoins. Vérifier les 43 paires de 33 triplets sur 61 lignes et 17 bifeuillets. Publier les scores, intervalles de référence et retraits d’un cahier à la fois. Les intervalles centraux sont les centiles 2,5 et 97,5 par interpolation linéaire, séparément dans chaque lecture.

- **Privilégier le procédé précis** uniquement si les deux scores dépassent le seuil, tombent chacun dans les 95 % centraux du premier procédé et restent strictement positifs et suffisamment soutenus après chaque retrait de cahier.
- **Écarter ce réglage précis** si les deux scores sont sous le centile 2,5 de la retouche du premier mot, avec soutien suffisant sur l’ensemble, et que les deux figurent dans les 95 % centraux d’au moins un même procédé concurrent. Cette décision ne permet pas d’identifier celui qui a produit le manuscrit.
- **Rester indécis** dans les autres cas. Aucun regroupement a posteriori de méthodes, aucune reformulation des critères, aucune prolongation par séries de seuils.

Ce test examine une propriété de l’écriture. Il ne peut établir le sens des mots, la présence ou l’absence d’un message, les intentions des scribes ni le caractère frauduleux d’un livre.
