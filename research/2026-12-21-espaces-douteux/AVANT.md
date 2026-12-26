# Note écrite avant calcul (exploratoire, données déjà vues)

Constat de départ (lu dans research/2027-01-02-signes-interchangeables/RESULTATS.json, avant tout calcul) :
dépendance entre mots voisins, gain prédictif sur pages tenues à part moins mélange :
Voynich B 0,216 (ZL) / 0,186 (IT) ; fabriqué v6 B 0,106 (un seul tirage) ; Timm 0,143 ; Pline 0,163.
Voynich A 0,128 / 0,100 ; fabriqué v6 A 0,108.

Q1. L'écart B est-il réel ? Il ne l'est pas si la dispersion entre tirages du procédé (v6 et v7,
3 graines chacun) ou entre partitions des pages couvre la valeur du manuscrit.
Règle : écart retenu si ZL B et IT B dépassent le maximum des 6 tirages B, et si l'écart
dépasse l'étendue observée sur 5 partitions des pages.

Q2. D'où vient la dépendance ? Description, sans règle de décision :
 - part captée par la seule fin du mot précédent (1 ou 2 derniers caractères EVA) ;
 - supplément apporté par l'identité du mot précédent au-delà de sa fin ;
 - part due aux couples identiques ou à un caractère près.
Contrôles attendus : le latin doit montrer un supplément lexical net ; le procédé v6/v7 doit
être surtout expliqué par la fin du mot (sa règle d'accord porte sur le dernier signe et ses
copies sont locales à la page). Si ces contrôles ne se comportent pas ainsi, la décomposition
n'est pas interprétable.

Ce que ce calcul ne peut pas trancher : une récurrence de formules copiées d'une page à l'autre
et une syntaxe produiraient toutes deux un supplément lexical transférable.
2026-12-21T22:56:05Z
