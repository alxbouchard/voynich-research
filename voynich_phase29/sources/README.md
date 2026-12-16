# Témoins historiques de la phase 29

Ces quatre cas ont déjà servi au développement. Ils permettent de vérifier la lecture des fichiers et de détecter une régression. Toute validation indépendante demande d’autres cas dont les réponses restent cachées.

| Cas | Texte de départ | Transformation |
| --- | --- | --- |
| [c012](regressions/c012) | Apulée, extrait fixe | Douze lettres reçoivent chacune un second signe commun. |
| [c013](regressions/c013) | Même passage d’Apulée que c012 | Même codage et ajout d’un signe en fin de mot. |
| [c017](regressions/c017) | Vocabulaire de César | Substitution simple. Le `a` final appartient au mot. |
| [c035](regressions/c035) | Vocabulaire de Dante | Même piège avec un autre vocabulaire et une autre clé. |

Chaque répertoire contient `plain_fit.txt` et `cipher_fit.txt` (1 000 mots), puis `plain_transfer.txt` et `cipher_transfer.txt` (400 mots). Les deux derniers cas utilisent un tirage avec remise parmi des formes ayant un seul `a`, en finale. Les quatre `truth.json` historiques restent introuvables. Les paramètres utilisés pour reconstruire des chaînes de caractères ne garantissent pas la restitution des fichiers de réponses originaux.

## Contrôler les octets

Depuis la racine du dépôt, avec Python 3.9 ou plus récent, exécuter la commande suivante hors ligne.

```sh
python3 -B tools/restore_controls.py
```

Le [script](../../tools/restore_controls.py) repart des [témoins de P10](../../voynich_phase10/data) et du [latin de P28](../../voynich_phase28/data/source_texts/latin.txt). Il vérifie les entrées, reconstruit les 16 textes et la notice puis compare les octets aux copies et à [FREEZE.json](../FREEZE.json). Les empreintes connues ont servi à restituer le format exact. Aucun décodeur n’est évalué ici. L’option `--out ../controle-p29` écrit ces 17 fichiers dans un dossier neuf hors du dépôt. Le contrôle séparé du livre d’Austen de P24 est aussi exécuté.

[PHASE28_NOTICE.md](PHASE28_NOTICE.md) est la copie historique dont trois liens ont été remis dans leur état d’origine. Ses chemins sont relatifs à P28. Utiliser les copies [Perseus](../../voynich_phase28/sources/PERSEUS_README.md) et [Manzoni](../../voynich_phase28/sources/manzoni.txt). Le `PROVENANCE.json` cité manque toujours. Voir les [crédits et licences](../../NOTICE.md), les [provenances de P10](../../voynich_phase10/data/source_phase2.json) et les [limites du résultat scientifique](../RAPPORT.md).

## For agents

Run `python3 -B tools/restore_controls.py` from the project root to check all 16 texts and the historical notice against the frozen hashes. Use the four cases for regression tests only. The two Apuleius cases share a passage. The other two deliberately use real word endings. All four original `truth.json` files remain unavailable. Preserve that distinction in downstream work.
