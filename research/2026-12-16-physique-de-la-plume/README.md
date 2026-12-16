# Peut-on reconnaître une recharge à sa trace ?

**Note de méthode du 16 décembre 2026 · Simulation physique simplifiée · Après l’étude 161**

Un scribe peut retremper sa plume avant d’en avoir besoin. L’encre supplémentaire peut rester dans le bec. Dans ce cas, même en connaissant parfaitement la quantité déposée sur le trait suivant, on peut manquer une recharge réelle.

[Film en anglais, 30 s](Ink-and-the-Quill-30s.mp4) · [Décisions avant calcul](QUESTIONS.md) · [Méthode et reproduction en anglais](METHODS.md) · [Équations et code](ink.js) · [Mesures publiées et vidéos](SOURCES.md) · [Limite par conservation](BORNE.md)

![Les deux traces diffèrent quand une plume arrive à sec. Elles peuvent coïncider quand la charge suffit ou quand le geste sans recharge ralentit.](deposit.png)

**Suite du 16 décembre.** L’[épreuve à vitesse libre](suite/README.md) montre qu’un geste ralenti peut aussi imiter le troisième trait. Une pause sans apport peut renforcer la trace si de l’encre déjà présente atteint la pointe. [Exemple simulé en anglais](suite/The-Pause-Test-30s.mp4) · [Mesures à prévoir](suite/ESSAI.md)

## Ce que j’ai calculé

Deux plumes identiques commencent pleines. Chacune trace 20 mm à 5 mm/s, quitte la feuille pendant cinq secondes et reprend sur 20 mm. Une seule retourne dans l’encre. Je fais varier la charge et la manière dont le débit baisse à mesure que la réserve se vide. Les traits sont des trajets de référence. Les durées et les quantités simulées ne sont pas des mesures médiévales.

| Hypothèse de débit | Charge exprimée en mm à plein débit | Encre déposée sans recharge, en % du second trait avec recharge |
|---|---:|---:|
| Stable jusqu’à épuisement | 30 | 50,0 % |
| Stable jusqu’à épuisement | 60 | 100,0 % |
| Baisse sous 15 % de réserve | 30 | 49,1 % |
| Baisse sous 15 % de réserve | 60 | 100,0 % |
| Proportionnel à la réserve | 30 | 51,3 % |
| Proportionnel à la réserve | 60 | 71,7 % |

[Six cas à vitesse fixe](cases.csv). Une charge de 60 mm représente le volume nominal pour 60 mm à 5 mm/s à plein débit. Quand le débit s’affaiblit, cette unité ne donne plus la distance jusqu’à la panne. Les pourcentages comparent des volumes de liquide. Ils ne mesurent ni la noirceur ni la probabilité de reconnaître une recharge.

**Contrôle positif.** Avec 30 mm d’autonomie et un débit constant, la plume sans recharge écrit les 10 premiers millimètres du deuxième trajet puis s’épuise. Celle qui a repris de l’encre termine les 20 mm. Avec 60 mm d’autonomie, elles tracent toutes deux les 20 mm et déposent autant à chaque endroit. La différence demeure dans la réserve.

**Le cas le plus instructif.** Dans la dernière ligne du tableau, je change uniquement la vitesse du deuxième geste sans recharge. Je la calcule précisément pour reproduire le dépôt de la plume rechargée. Elle passe de 3,12 à 2,50 mm/s. Les deux gestes prennent alors 7,11 et 4,00 secondes. Un second calcul numérique retrouve le même dépôt de liquide sur chacune des [200 portions de 0,1 mm](profile.csv). Le ralentissement est construit à cette fin. Aucune personne n’a été observée en train de le faire.

À vitesse constante de 2,81 mm/s environ, on peut aussi retrouver le volume total en 7,11 secondes. Cette fois, le liquide se répartit autrement, davantage au début et moins à la fin. Ce diagnostic a été ajouté après le premier calcul. Il explique pourquoi il vaut la peine de mesurer tout le trajet.

## Que révèle un troisième trait ?

J’ai ajouté [ce contrôle](SUITE.md) après le premier calcul. Je reprends les deux exemples où les plumes ont déposé autant d’encre à chaque endroit sur les 40 premiers millimètres, avec une charge nominale de 60 mm. Je leur impose ensuite le même trajet de 30 mm à 5 mm/s, sans autre recharge.

- **Débit stable.** La plume rechargée auparavant encre 30 mm. L’autre arrive à sec après 20 mm. Sur les 10 premiers millimètres, on ne pouvait toujours pas les distinguer. J’ai choisi la longueur de 30 mm pour qu’une seule plume arrive à sec.
- **Débit proportionnel à la réserve.** Après le ralentissement construit sur le deuxième trait, les deux plumes reprennent la même vitesse. La plume rechargée dépose 0,1367 µL et l’autre 0,0826 µL, soit **39,6 % de moins**. Cette différence dépend de la charge et de la loi choisies.

Le [calcul de contrôle](follow.js) vérifie aussi que deux réserves identiques donnent le même dépôt à geste identique. La différence se révèle ici parce qu’on impose le geste suivant et qu’on interdit une nouvelle recharge. Sur une page ancienne, on ne maîtrise ni l’un ni l’autre. Le film montre les deux premiers trajets.

## Ce qui relève de la physique, et ce qui reste supposé

La conservation de la matière impose une limite. Si les deux trajets ont reçu au moins 36 unités d’encre et que la plume ne pouvait en porter que 33 au maximum, un apport a dû avoir lieu, toutes autres sources exclues. Il peut s’être produit à plusieurs endroits. Si les incertitudes rendent une seule charge suffisante, le même raisonnement impose de s’abstenir. [Calcul détaillé et conditions](BORNE.md)

Pour la demande en liquide du support, je reprends une loi d’étalement publiée par [Kim et ses collègues](https://softmath.seas.harvard.edu/wp-content/uploads/2019/10/2011-23.pdf#page=4). Lors d’un essai au stylo-plume sur papier de riz, leur modèle prévoyait 0,82 mm pour un trait mesuré à 0,7 mm. Pour une pointe posée deux secondes, le rayon prédit de la tache était de 3,0 mm, contre 1,3 mm observé. Une pointe en l’air ne forme pas cette tache.

Les trois lois de vidange, la capacité, la recharge complète, l’absence d’évaporation et l’absence de redistribution de l’encre pendant la pause sont des hypothèses. Une goutte extérieure ou un changement de pression, d’angle ou de support pourraient modifier le résultat. Le modèle ne calcule pas la largeur et la couleur finales d’un trait privé d’encre. Deux dépôts égaux par millimètre peuvent donc donner des images différentes.

## Ce que l’on sait du Voynich

Le [rapport McCrone hébergé par Yale, p. 1 à 3 et tableau I](https://library.yale.edu/sites/default/files/2026-06/voynich_analysis.pdf) décrit une écriture compatible avec une plume d’oiseau et des encres ferro-galliques pour les échantillons de texte et de dessin. Les particules examinées présentent une opacité variable, approximativement liée au fer détecté. Le rapport ne permet pas de convertir le gris d’un pixel en quantité d’encre liquide. Il ne donne pas non plus la capacité du bec.

L’[étude 161](../2026-12-16-retour-a-lencrier/RAPPORT.md) s’est arrêtée à 75,8 % sur un contrôle artificiel dont le seuil était de 80 %. La présente note ne relève pas ce score. Le [pilote à huit calligraphes](../2026-12-16-retour-a-lencrier/pilot/DECISIONS.md) compare la noirceur au cœur des traits, une grandeur différente. Aucun seuil, geste, fichier ou résultat du pilote n’a été changé. Aucun nouveau scan du Voynich n’a été analysé.

## Une expérience qui pourrait faire mentir le modèle

Indépendamment du pilote, un banc d’essai moderne pourrait tracer trois segments de même longueur à vitesse de contact constante, sans retremper la plume. Une balance suffisamment précise et un témoin d’évaporation permettraient de mesurer le dépôt de chacun, en contrôlant l’encre perdue ailleurs. Le modèle proportionnel prévoit que le rapport entre les dépôts successifs reste le même. Le modèle à débit stable prévoit trois dépôts égaux tant que la charge suffit. Une baisse reproductible dès le départ suivie d’un rapport variable contredirait les deux formes simples, sous les hypothèses fixées. Il faudrait d’abord vérifier que l’instrument sépare des dépôts connus et que la différence attendue excède l’erreur de mesure. Cette expérience reste à faire.

Même une recharge vérifiée n’indique pas pourquoi la personne écrivait. Pour comparer copie et composition, il faudrait ensuite des tâches connues, des scripteurs réservés et des résultats obtenus sur les seules pages sèches. On peut aussi recopier un texte inventé auparavant. **Aucune conclusion sur l’intention des scribes ni aucun déchiffrement ne découlent du calcul.**
