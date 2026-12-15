# Une correction vérifiable dans l’illustration de l’article

Le [premier code](source124.py) appliqué aux 43 pages donne 17 597 mots, 3 923 formes distinctes, 77 820 signes hors espaces et 35 caractères différents. On trouve 255 des 258 groupes imprimés à la même place. Les trois écarts aux rangs 117, 129 et 178 de la figure s’expliquent si on transcrit un `c` EVA isolé par `C` comme un `e`. Cette correction **découle de la figure**. L’examen de ses conséquences a déjà donné 258/258 pour la page, 3 920 pour les formes distinctes et 95 416 signes avec un espace simple entre les groupes. La table ainsi corrigée sera celle du calcul principal. Le fichier du [premier essai](resultats/reconstruction.json) reste inchangé.

## Vérifications annoncées après correction

- Mesurer l’entropie des mots sur ces 17 597 groupes. La [table 1](https://aclanthology.org/W11-1511.pdf#page=3) donne 9,666 bits.
- Sur l’édition IT complète, relever la couverture en pages, le nombre de mots et de formes en appliquant strictement cette table. Les valeurs de contrôle publiées sont 225, 37 919 et 8 114.
- Sur f1r et les débuts des autres pages de plantes, établir les 72 premiers groupes de cette **autre** source, compter les signes et confronter la première ligne à l’impression de 2016. La question est de savoir si la source des 43 pages permet de reconstituer l’entrée des cinq exemples. L’étude 121 n’avait pas établi cette entrée. Si les chiffres ne suffisent pas, ne pas choisir une page ou une lecture selon le résultat désiré.
- Ne pas modifier la conversion pour obtenir 95 465 caractères. Le caractère `1` se rencontre une fois dans notre reconstitution et n’est pas dans la liste imprimée à partir d’un sous-échantillon de 10 000 mots. Le fait que 49 soit aussi le nombre de `iir` est une coïncidence remarquée, et la figure imprimée n’est plus un jeu de test.
