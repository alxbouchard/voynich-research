# Règle fixée sur deux exemples

Les deux ouvertures de mise au point ont été comparées aux 46 rectos des feuillets 1 à 47 disponibles. Leurs recadrages natifs et leur localisation approximative étaient connus. Aucune comparaison numérique avec les feuillets 48 et suivants n'a servi à fixer cette règle.

- Prendre une seule petite région par hypothèse de Stolfi. La région doit contenir le motif sombre décrit et une étroite marge de support. Les trois autres sources seront cadrées avant le premier calcul sur elles, avec une marge d'environ 10 à 25 pixels. S'il y a plusieurs pétales formant le groupe, les prendre ensemble. Le cadrage n'est pas un repérage automatique du motif.
- Relever le centre approximatif du groupe imprimé, sur la photo de la cible sans superposition numérique. Si je ne distingue pas de contour suffisamment identifiable, laisser la case vide. Seuls le rang et la force du score seront alors informatifs. Le score ne peut pas servir à retrouver ensuite les points de référence.
- Seuil unique sur le maximum normalisé multiplié par la racine de la surface du recadrage source en pixels natifs, sans son cadre ajouté. Cette correction empirique tient compte du fait qu'une toute petite forme se rencontre plus facilement par hasard. Une fois corrigés, les meilleurs concurrents sont à 42,7 ou moins et les bonnes réponses à 61,5 ou plus sur les deux exemples. Fixer la coupure à **52**. Ce n'est pas une valeur statistiquement étalonnée. Elle dépend de la marge et du nombre de pixels.
- Les lectures complètes utiliseront les 56 rectos ou 55 versos disponibles, y compris les pages précédemment écartées. Aucun réglage supplémentaire en cas de désaccord. Pour les trois nouvelles directions appliquer les conditions du [protocole](PROTOCOLE.md), y compris lorsque la cible est retirée. Si les contrôles échouent, le test des contacts du cahier des bains n'aura pas lieu.

[Paramètres du gabarit](match151.py) · [Règle de décision](gate151.py)
