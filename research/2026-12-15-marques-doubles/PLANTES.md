# Peut-on reprendre les noms de plantes de la comparaison biblique ?

Le dépôt de [Skylar Knapp et Zora](https://github.com/sknapp1991/voynich-vs-scripture/tree/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb) donne un index utile de propositions par dessin. **Je n’en tire aucun nouveau mot traduit.** Les auteurs signalent dans leurs [notes](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/NOTES.md#L122-L143) la faiblesse de l’épreuve sur un herbier connu. Le lexique multilingue employé, produit de mémoire par une IA, n’est pas disponible. Les réserves qui suivent viennent d’un audit du code et des éditions. Je n’ai pas relancé ces deux recherches.

## La plante qui met le test en difficulté

Pour [f9v](https://www.voynich.nu/q02/index.html#f9v), les trois [attributions recensées](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/results/plant_ids.json#L571-L607) emploient le genre *Viola*. Cette convergence n’identifie pas l’espèce. Les [notes historiques](https://www.voynich.nu/extra/herb_oldid.html) montrent que Petersen et Ethel discutaient de leurs propositions. Petersen cite O’Neill.

1. La [normalisation](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/scripts/round14_plant_cribs.py#L25-L35) ne garde que le premier mot. Elle enlève la finale et traite le `v` comme une voyelle. De *Viola* il reste **l**. Le seuil de trois ou quatre consonnes rend ce nom inéligible. Des synonymes du fichier manquant pourraient rester admissibles.
2. Le [contrôle, lignes 100 à 120](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/scripts/round14_plant_cribs.py#L100-L120), ne cherche que parmi les huit premiers mots. Au [chapitre XL du Macer](https://la.wikisource.org/wiki/De_viribus_herbarum#XL._Violae.), l’ouverture est « Nec roseus superare decor, nec lilia possunt / fragrantes violas ». Le nom arrive **au neuvième mot**. [Décompte des deux vers](../2026-11-18-opcheor-paralleles/latin/vers.tsv#L1343-L1344).
3. Dans le [solveur](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/scripts/round14_plant_cribs.py#L46-L80), deux codes ne peuvent avoir la même consonne. La [clé de référence](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/scripts/round14_plant_cribs.py#L160-L167) donne la valeur `k` aux codes de `c q x k` et `s` aux codes de `z s`. L’ensemble de la clé de référence est donc hors du domaine de la recherche. Cela n’empêche pas de réussir des matches partiels sur certains mots.

Le résultat négatif ne peut pas servir à exclure *Viola*. Le dessin reste une suggestion à croiser avec une véritable lecture de la page.

## Deux notices sous un seul premier mot

Au [tour 17](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/scripts/round17_copy_shape.py#L49-L61), la longueur du chapitre est stockée sous le premier mot du titre. *Elleborus albus* fait 59 vers et *Elleborus niger* en fait 26. La seconde longueur remplace la première sous la même clé. [Vers et titres LVI à LVII](../2026-11-18-opcheor-paralleles/latin/vers.tsv#L1775-L1859).

Le [tableau de sortie](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/results/round17_copy_shape.txt) associe 26 vers à f3v, f10v, f44r et f96r. Pour [f44r](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/results/plant_ids.json#L2350-L2372) le terme *Veratrum* apparaît. [Le carnet d’Ethel](../2026-11-18-noms-dans-les-notices/NOMS_ANCIENS.md) indique une préférence pour l’ellébore blanc. La bonne longueur à comparer reste indéterminée. Choisir l’une des deux après observation de la taille du texte poserait un problème supplémentaire.

Ces deux cas expliquent pourquoi je ne traite pas cet index comme un ensemble de traductions acquises. Ils ne montrent ni que le Voynich suit le *Macer* ni qu’un recalcul donnerait une corrélation intéressante.
