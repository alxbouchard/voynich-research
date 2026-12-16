# Une plume peut-elle repartir plus chargée sans retourner à l’encrier ?

**16 décembre 2026 · Note de méthode après l’étude 161 · Simulation**

**Oui au niveau de la pointe, dans le modèle testé.** Pendant que la main s’arrête, de l’encre déjà présente plus haut peut alimenter le bec. Dans un exemple à vitesse constante, les 5 mm après la pause reçoivent **22,7 % de liquide de plus que les 5 mm juste avant**, sans ajout d’encre. Une telle remontée, si elle se voyait sur la page, ne prouverait donc pas un trempage à elle seule. Aucun de ces nombres ne provient d’une page du Voynich.

[Film en anglais, 30 s](The-Pause-Test-30s.mp4) · [Équations, vérifications et reproduction](METHODS.md) · [Ce qu’il faudrait filmer et mesurer](ESSAI.md) · [Simulation précédente](../README.md)

![Simulation en anglais. En cinq secondes de repos, le bec se remplit tandis que la quantité totale demeure à 360,3 nanolitres. Le tracé dépose davantage au début puis moins à partir de 37 mm environ, face à une continuation sans pause.](rest.png)

## Ce qu’il faut corriger dans l’interprétation précédente

Dans la [première simulation](../SUITE.md), deux plumes avaient produit exactement le même dépôt sur deux trajets de 20 mm. Une seule avait repris de l’encre. Au troisième trajet de 30 mm, **en imposant aux deux plumes la vitesse de 5 mm/s**, le modèle à débit proportionnel donnait un écart de 39,6 %. J’ai retiré cette contrainte pour vérifier ce qu’un observateur qui ignore la vitesse pourrait réellement reconnaître.

| Histoire de la plume | Durée de contact du deuxième trajet | Durée de contact du troisième | Temps de contact total, premier trajet compris |
|---|---:|---:|---:|
| Plein après le premier trajet | 4,00 s | 6,00 s | 14,00 s |
| Aucun apport, geste ralenti | 7,11 s | 16,10 s | 27,21 s |
| Apport partiel après le deuxième trajet | 7,11 s | 6,00 s | 17,11 s |

**Les trois dépôts coïncident à chaque endroit** dans cette loi de débit. Un second programme d’intégration l’a vérifié sur 700 portions de 0,1 mm par histoire. Le geste sans recharge ralentit volontairement jusqu’à 1,30 mm/s. Je l’ai construit pour vérifier la possibilité d’une confusion. Cela ne dit pas à quelle fréquence une main humaine le ferait. L’égalité concerne le volume de liquide par millimètre, sans garantie que l’aspect sec soit identique.

[Plan initial](PLAN.md) · [Vitesses, temps et bilans](exact.csv) · [Dépôts par portion](profiles.csv)

## Peut-on au moins prouver qu’il a fallu reprendre de l’encre ?

Les deux premiers trajets restent les mêmes. J’allonge le troisième. La charge, choisie pour les calculs, correspond à 60 mm au débit nominal. La vitesse est libre entre 1 et 10 mm/s. Ce sont des hypothèses numériques.

| Troisième trajet | Quantité totale déposée, en part de la charge initiale | Ce qu’on peut conclure |
|---|---:|---|
| 30 mm | 84,89 % | Une plume sans recharge peut tout reproduire. |
| 40 mm | 91,56 % | Reproduire le profil exact sans ajout exigerait de descendre à 0,82 mm/s. Les seuls totaux par trajet restent compatibles avec une plume sans recharge. |
| 60 mm | 101,99 % | La conservation impose un apport si le volume et la capacité sont exacts et si la plume est la seule source. |

Dans ce modèle, le profil exact exclut l’absence de recharge **au-delà de 36,28 mm** avec la plage de vitesses retenue. La seule quantité cumulée dépasse la charge **au-delà de 55,64 mm**. Aucune de ces distances ne constitue un seuil pour un manuscrit réel.

La résolution et l’erreur de mesure importent. À 40 mm avec des portions de 1 mm, une incertitude de ±1 % sur chaque dépôt laisse l’apport nécessaire tandis que ±5 % autorise de nouveau une imitation sans apport. À 60 mm, la conservation seule perd sa force dès qu’une baisse de 1,95 % du dépôt total est admise, même si la capacité est parfaitement connue. Avec la loi de débit et les vitesses bornées, des portions de 1 mm imposent encore un apport à ±5 %, et cessent de l’imposer à ±10 %. Ces tolérances sont des limites de mesure supposées. Ce ne sont pas des probabilités.

[36 configurations de résolution et d’erreur](grid.csv) · [Borne par conservation](mass.csv) · [Calcul dans le sens du tracé](intervals.js) · [Calcul inverse indépendant](verify.py)

## Peut-on situer l’apport ?

Une plume sans recharge peut ralentir au deuxième trajet, puis recevoir à la deuxième pause exactement ce que l’autre avait reçu à la première. Elle retrouve alors **la même réserve**. Toute la suite peut être identique à vitesse égale. Une page plus longue ne résout pas cette ambiguïté.

Si le geste suivant peut encore changer de vitesse, le dosage n’a même pas à être exact. Pour le troisième trajet de 60 mm, un ajout tardif compris entre **9,26 % et 41,23 %** de la capacité suffit, selon la vitesse choisie. L’obligation de faire le plein à chaque trempage éliminerait cette explication dans la simulation. Nous n’avons aucune raison de l’imposer aux scribes.

Connaître la durée de contact de la pointe en mouvement peut aider si l’on mesure aussi le liquide déposé et si la loi d’écoulement est connue. Chronométrer une phrase pauses comprises ne suffit pas. On peut faire durer exactement **37,21 secondes** les trois histoires du tableau en modifiant les deux pauses en l’air. À débit stable, des réserves différentes peuvent aussi laisser le même dépôt pendant le même temps de contact.

[Décisions sur le temps](TEMPS.md) · [Quantités tardives possibles](late.csv) · [Inversion du temps de contact](timing.csv)

## Le test du repos

Le premier modèle supposait toute l’encre immédiatement disponible. J’ai séparé une partie au bec, capable de contenir un tiers du total, et une partie plus haute. Dans cet exemple, l’écart de remplissage entre les deux se réduit de moitié en cinq secondes de repos. Ce choix sert à produire une hypothèse que l’on pourra contredire. Il ne vient d’aucune mesure de plume d’oiseau.

Après 25 mm de préparation à 5 mm/s, la pointe est remplie à 39,2 %. Cinq secondes en l’air la ramènent à 56,8 %. La quantité totale dans la plume demeure à 360,3 nanolitres. Le calcul conserve la matière.

**Deux comparaisons sont à distinguer.**

- Le long d’un même tracé, les 5 mm précédant le repos ont reçu 16,95 nL et les 5 mm suivants 20,80 nL. Voilà l’augmentation de 22,7 % qui pourrait ressembler à une recharge.
- Dans deux essais partant du même état, les 5 premiers millimètres après la préparation reçoivent 14,94 nL si on continue aussitôt, 20,80 nL si on attend cinq secondes, et 35,88 nL si on refait le plein. Le graphique compare les deux premiers cas, soit un excédent de 5,86 nL.

Après 37,01 mm de reprise dans cet exemple, la plume reposée dépose **moins par millimètre**. Sur la tranche de 70 à 75 mm, le déficit atteint 0,40 nL. Après 100 mm il reste cependant un excédent **cumulé** de 11,43 nL. Il tend vers zéro si les plumes se vident entièrement. Le point de passage varie de 14,79 à 84,93 mm dans les douze configurations examinées. Ce ne sont ni une estimation historique ni un intervalle de confiance.

[Contrôle du sens de variation](ORDRE.md) · [Hypothèses du repos](REPOS.md) · [Quatre témoins](rest.csv) · [Prédiction](PREDICTION.md) · [Les 20 portions](prediction.csv) · [Sensibilité](sensitivity.csv)

## Une autre cause peut-elle donner le même effet ?

Oui. Multiplier le débit par 1,5 dans un modèle à réserve unique produit également une inversion, vers 48,66 mm. Si on laisse libres le débit de départ et la charge, une autre paire de courbes peut même reproduire tout l’écart à cinq secondes. Les volumes absolus sont différents. Il faut conserver les deux mesures. Une variation calculée de l’efficacité du transfert permet aussi de réécrire exactement le modèle à deux compartiments. Cette identité ne démontre aucune rotation réelle du bec.

[Objections testées](RIVALES.md) · [Exemples de mesure trompeuse](order.csv) · [Contrôle des autres mécanismes](rivals.js)

## Conclusion pour le Voynich

L’[étude 161](../../2026-12-16-retour-a-lencrier/RAPPORT.md) reste arrêtée à son contrôle préalable. Le [pilote proposé](../../2026-12-16-retour-a-lencrier/pilot/DECISIONS.md) sur la noirceur des traits conserve ses critères. Aucun scan du Voynich ni relevé réservé n’a été exploité. Le [rapport McCrone, p. 1 à 3](https://library.yale.edu/sites/default/files/2026-06/voynich_analysis.pdf) ne donne ni les vitesses de contact ni une conversion du gris en volume initial.

On peut imaginer un copiste qui s’arrête pour retrouver sa ligne et un auteur qui s’arrête pour choisir ses mots. À geste, plume et support identiques, ces modèles prédisent le même dépôt. Un texte inventé peut aussi avoir été recopié. **Je m’arrête ici sur cette piste avec les scans disponibles.** Une reprise sérieuse demanderait de tester le [repos sans trempage sur de vraies plumes](ESSAI.md), puis de vérifier séparément si des tâches connues se distinguent sur des pages sèches de personnes nouvelles. Aucun passage n’a été déchiffré.
