# Phase37 — consensus de fins et clés instables

**NOT_TRANSLATION.** Travail local du17novembre2026. Voir PROTOCOL.json, DEVELOPMENT.md et, après exécution, RAPPORT.md.

Le modèle ne lit ni langue, ni dictionnaire, ni clé connue. Il tente de normaliser le premier signe des premiers mots de ligne vers un alphabet chiffré de référence. Il ne produit pas du texte clair.

Reproduction depuis une copie sans data/ ni results/ :

```sh
python3 -B src/checks.py
python3 -B src/generate.py
python3 -B src/study.py
```

Les transcriptions du manuscrit sont seulement hachées pour intégrité avant le seuil. Leur analyse est conditionnée à la réussite de tous les contrôles prévus. Les sources et archives précédentes ne sont pas modifiées.
