# Ce qu’on peut prédire et ce qu’on peut relire

15 décembre 2026 · Études 123 et 124

**La position d’un mot est parfois prévisible. Son sens reste inconnu.** Voici deux comparaisons qui permettent de voir la différence sur le manuscrit.

1. [Retirer `daiin` de la ligne et retrouver sa place](../2026-12-15-place-de-daiin/RAPPORT.md). En indiquant le tiers de la ligne, le modèle choisit la bonne place 109 fois sur 190 en ZL et 168 fois sur 285 en IT. Un tirage uniforme en donnerait environ 79 et 116. On voit [une réussite sur f3r](https://collections.library.yale.edu/iiif/2/1006080/351,695,1022,146/full/0/default.jpg) et [une erreur sur f6v](https://collections.library.yale.edu/iiif/2/1006087/516,929,938,179/full/0/default.jpg). La forme des groupes voisins suffit à faire aussi bien. Certaines insertions mécaniques réussissent aussi.
2. [Refaire la transcription d’un article avant de tester une langue](RAPPORT.md). Les 95 465 octets publiés par Sravana Reddy s’expliquent jusqu’à [la tache sur f103r](https://collections.library.yale.edu/iiif/2/1006254/1140,326,1250,318/full/0/default.jpg). Sur f1r, deux sources donnent quatre et cinq signes au même rang. La lecture hébraïque à cinq lettres exige d’abord de justifier la version longue. Les cinq exemples isolés ne fournissent pas de solution indépendante à ce problème.

**Vérification.** Depuis la racine du dépôt, lancer `python3 -B research/2026-12-15-lettres-repetees/verify124.py` pour les [29 fichiers de résultats](RESULTATS.csv). Les deux études ont aussi été recalculées dans une copie distincte. Pour reproduire les calculs avec les entrées externes, voir les méthodes [123](../2026-12-15-place-de-daiin/METHODS.md) et [124](METHODS.md).
