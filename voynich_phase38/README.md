# Phase 38 — audit d’une clé publiée

**NOT_TRANSLATION. Objectif de déchiffrement encore ouvert.**

Cette expérience applique une interprétation partielle de la table de Caspari et Faccini aux mots transcrits du manuscrit. Toutes les alternatives sont conservées. Les correspondances avec deux lexiques incomplets sont comparées à des changements de clé et à des textes générés ; aucune sortie n’est une traduction validée.

La table publiée contient des choix laissés au lecteur. Les annexes annoncées n’ont pas été récupérées par les liens publics consultés. Cet audit ne prétend donc ni reproduire toutes les lectures des auteurs ni réfuter toute variante de leur hypothèse.

Les critères et les sources sont dans PROTOCOL.json, KEY.json et SOURCES.json. Les 200 allers-retours à clé connue de development/CHECKS.json vérifient le logiciel uniquement.

Pour exécuter dans une copie sans data/ ni results/ :

```sh
python3 -B src/checks.py
python3 -B src/study.py
```

Les anciens dossiers ne sont pas modifiés. Livraison locale uniquement.
