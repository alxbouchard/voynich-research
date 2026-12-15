# Reproduction de la phase 44

**Édition GitHub du 15 décembre 2026.** Depuis la racine, préparer un dossier neuf avec `python3 -B tools/restore_phases.py stage 44 essai44 --download --inputs entree44`. Placer d’abord les deux fichiers MSI sous `entree44/sources/` selon le [guide](../docs/REPRODUCTION_37_51.md#les-deux-images-de-f17r). Les commandes ci-dessous concernent `essai44/`. [Sources, prérequis et limites](../docs/REPRODUCTION_37_51.md).

Python 3.9 ou ultérieur et Pillow (version utilisée : 11.3.0). Depuis la racine du dépôt :

```sh
python3 voynich_phase44/src/verify.py
python3 voynich_phase44/src/replay.py
```

Le premier script vérifie les empreintes figées, les métadonnées des trois images, les pixels natifs des sept cartes et les réponses archivées. Il extrait le locus publié dans les deux transcriptions. La comparaison des pixels utilise les lignes brutes des images décodées plutôt que de recréer les cadrages avec la fonction crop.

Le second copie les sources, les réponses et le vérificateur dans un dossier temporaire neuf. Il exige que COLLATION.json et verification.json soient identiques à l'octet aux résultats archivés. Il ne contacte aucun service, ne relance aucun agent et ne mesure aucune précision paléographique. La reproductibilité de la collation ne signifie pas reproductibilité ni justesse des lectures IA.

Les fichiers des lecteurs restent inchangés. FREEZE.json atteste les entrées antérieures aux lectures ; MANIFEST.json inventorie l'ensemble de la livraison après les lectures. [Résultat du rejeu](results/replay.json).
