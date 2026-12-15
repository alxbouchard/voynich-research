# Contrôle du dénombrement avant le manuscrit

La première exécution sur des données artificielles s’est arrêtée à la dernière assertion. Les suites de longueurs 1 à 7 sur quatre symboles avaient toutes passé la comparaison exhaustive. Mon test manuel supplémentaire prédisait à tort un chemin de signatures et trois affectations pour `x ab ab b aab y`. La formule en donnait deux et trois. Aucune borne des anneaux n’avait été calculée.

En énumérant les 24 permutations des quatre positions intérieures, en supprimant les doublons et en ne gardant que les transitions requises, on obtient ces six suites entre `x` et `y`.

```text
aab ab b ab       aab b ab ab
ab aab b ab       ab b aab ab
ab ab b aab       ab b ab aab
```

La signature `ab` peut faire sa boucle avant **ou après** l’excursion vers `bb`. L’erreur portait sur le nombre attendu dans ce seul exemple. Aucune modification du calcul des arbres, des chemins, des affectations ou de la définition d’une équivalence. L’exemple est gardé avec une énumération explicite dans [le contrôle](paths159.py).

La deuxième exécution a ajouté la longueur 8, soit 65 536 nouvelles suites. Le calcul et le classement exhaustif coïncident sur **87 380 suites** en tout, longueurs 1 à 8, alphabet de groupes `a aa ab b`. À longueur 8 le classement donne 8 068 classes dont 1 028 uniques et 7 040 multiples. Pour chaque classe, le programme a aussi construit et vérifié un exemple, et comparé la borne circulaire au nombre réel de classes modulo rotation.

Il n’y a donc aucun écart entre la formule et les énumérations exhaustives. L’arrêt pour anomalie a précédé toute application de la borne au livre. Maintenir le même critère et la même population. En complément illustratif, la relecture a identifié cinq groupes en `c…y` sur f67r1.5, dont trois de même longueur. Vérifier séparément l’ensemble de leurs permutations dans les quatre préparations, sans en faire un échantillon aléatoire.
