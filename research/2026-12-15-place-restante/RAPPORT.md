# 135 · Le manque de place en fin de ligne suffit-il ?

**Sur les 1 126 groupes où les deux transcriptions concordent, un raccourcissement en dernière position peut combler au plus 24,4 % de l’écart observé.** Même en autorisant des corrections partout, il faudrait rétablir le deuxième `e` dans au moins **47 groupes** pour annuler cet écart. Parmi les 35 candidats au bord avec un seul `e` devant `dy`, seuls 22 peuvent le réduire.

L’[étude 132](../2026-12-15-racines-et-table/RAPPORT.md#une-prédiction-qui-échoue-au-milieu-du-mot) a relevé que `ee` est moins fréquent devant `dy` que devant `y`. Par exemple, on compare `qokedy` et `qokeedy` à `qokey` et `qokeey`. Le [protocole](PROTOCOLE.md) de cette étude a été fixé au commit `28dd6d4`, **après** la découverte de l’association.

## La correction la plus favorable au raccourcissement

On conserve les seize formes et chaque strate page × début × potence de 132. Même s’il reste beaucoup de place, on permet au scribe d’avoir retiré un `e` au dernier groupe avant un dessin ou en bout de ligne. Sur les 35 candidats concordants, 3 précèdent une marque de dessin, 15 terminent la ligne et 17 précèdent un champ incertain, également admis par prudence. Les [champs non résolus](resultats/coverage.json) sont bien plus nombreux en ZL (3 073) que chez Takahashi (71).

On restaure tous les `e` admissibles devant `dy`, aucun devant `y`. Treize candidats appartiennent à des strates sans aucun témoin en `y` et ne changent donc rien. Toute autre restitution autorisée laisserait un déficit au moins aussi grand. L’écart est la différence pondérée des fréquences de `ee` devant `dy` et devant `y`, en points de pourcentage.

| Lecture | Groupes | Écart initial | Après restitution maximale | Part comblée au plus | Probabilité maximale¹ |
|---|---:|---:|---:|---:|---:|
| Takahashi | 1 954 | −16,35 | −14,43 | 11,7 % | 7,25 × 10⁻⁹ |
| Zandbergen–Landini | 1 895 | −17,36 | −12,36 | 28,8 % | 7,70 × 10⁻⁷ |
| Accord au même rang | 1 126 | −14,91 | −11,27 | 24,4 % | 0,000599 |

¹ Queue gauche exacte sous échangeabilité des variantes prévues dans chaque strate et indépendance entre strates. La borne descriptive ne dépend pas de ces hypothèses. Les trois lectures portent sur le même manuscrit. Le déficit persiste au retrait de chaque bifeuillet. [Tableau](resultats/summary.csv) · [Positions](resultats/positions.csv) · [Retraits](resultats/sheets.csv)

**En autorisant aussi l’avant-dernière place, le critère échoue.** Sur les accords, 58,0 % de l’écart peut alors disparaître. Les probabilités maximales atteignent 0,0369 sur les accords et 0,0448 en ZL, au-dessus du seuil de 0,01.

## Ce que vérifie le contrôle

Sur 1 000 simulations où seul le raccourcissement crée une association, la borne ramène les détections de 995 à 5. Elle conserve les 1 000 détections quand une forte dépendance précède la copie. [Contrôles](resultats/controls.json) · [Méthode et vérification indépendante](METHODS.md)

La borne concerne seulement le passage de `ee` à `e` à terminaison, groupe et page fixés. Une adaptation plus précoce, un déplacement, une autre abréviation ou une entrée dans la série depuis une forme exclue restent possibles. L’étude ne mesure ni l’espace réellement disponible ni l’intention du scribe. L’association concerne surtout la classe B.
