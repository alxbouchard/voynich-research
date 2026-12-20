# Garde des lots R8

Le plan comporte 200 répétitions appariées de quatre livres. Une répétition partage un entier de 128 bits, transmis à chaque appel de génération. Le gardien tire les graines et les pseudonymes avec `secrets`, écarte les collisions et mélange les 800 entrées avec `secrets.SystemRandom().shuffle`. Chaque identifiant comporte 32 caractères hexadécimaux minuscules. Aucun numéro de répétition n’y figure.

L’engagement publié dans `engagement.sha256` est le SHA-256 des octets de l’unique plan JSON, LF final compris. Le gardien vérifie les 800 couples distincts de répétition et de mécanisme, les 200 graines et l’unicité des pseudonymes. La commande `commit` a déjà servi. Elle refuse d’écraser le plan.

## Interface des deux programmes

- Le module de génération expose `generate(base_seed: int, mechanism: str) -> tuple` et renvoie deux lectures sérialisables en JSON. Il utilise les graines fournies et s’abstient de placer les paramètres de simulation dans les lectures.
- Le programme de notation, sans argument, lit sur son entrée standard un objet JSON par ligne avec les trois clés `id`, `a`, `b`. Il répond immédiatement sur sa sortie standard avec le même `id`, une `prediction` booléenne et les éventuels champs numériques finis. Les noms des champs doivent rester constants. Chaque réponse occupe au plus 1 Mio, LF compris.
- Les deux programmes doivent travailler livre par livre, sans apprentissage entre livres, données conservées, journalisation ni accès externe. Le programme de notation doit vider sa sortie après chaque réponse. Les scripts utilisent la bibliothèque standard et les fichiers de soutien inventoriés.
- Quatre paires de processus se partagent le plan mélangé par entrelacement déterministe. Chaque paire attend la réponse avant de générer le livre suivant. Le lanceur a au plus quatre livres en cours et conserve uniquement les réponses et les empreintes des entrées terminées. Le paramètre `--timeout` vaut 300 secondes par livre ou fin de flux par défaut.

## Contrôle préalable des fichiers

Les commandes ci-dessous s’exécutent dans le dossier du gardien, sous macOS ou Linux avec Python 3. Le test autonome travaille dans des sous-dossiers temporaires et utilise uniquement des exemples inventés.

```sh
python3 -B -S test_keeper.py -v
python3 -B -S keeper.py inventory --generator "$GENERATE" --scorer "$SCORE" --support "$AIDE"
```

Les variables représentent les chemins fournis par l’équipe. Répéter `--support` pour chaque dépendance locale ou l’omettre s’il n’y en a aucune. Les noms de base doivent être distincts. L’inventaire calcule l’empreinte de `keeper.py` et de chaque source sans les exécuter. L’équipe fixe le champ `bundle` avant la production. Une empreinte SHA-256 constitue un contrôle d’intégrité. L’authentification de la provenance des fichiers reste à la charge de l’équipe.

## Production et vérification par le gardien

`COMMIT` désigne l’engagement déjà annoncé. `BUNDLE` est l’empreinte convenue de l’inventaire exact. Les fichiers autorisés sont copiés côte à côte dans un sous-dossier temporaire. Le lanceur vérifie leurs empreintes avant et après le passage. Les programmes sont démarrés avec `-S -B -u -X utf8`, un environnement réduit et `PYTHONHASHSEED=0`.

```sh
python3 -B -S keeper.py run --generator "$GENERATE" --scorer "$SCORE" --support "$AIDE" --bundle "$BUNDLE" --workers 4 --commit "$COMMIT"
```

Pour une collecte externe, la commande suivante importe des réponses déjà produites. Les deux modes s’excluent. Un import ne vérifie ni le générateur ni le cheminement des données.

```sh
python3 -B -S keeper.py import --file "$REPONSES" --commit "$COMMIT"
```

Les deux commandes écrivent `resultats/predictions.jsonl` et `resultats/manifeste.json` après validation des 800 réponses. Le dossier ne peut être remplacé par un nouveau passage. L’empreinte renvoyée porte sur le JSONL canonique ordonné par pseudonyme. Faire constater cette empreinte par l’équipe et attendre son retour explicite avant toute ouverture. La vérification seule ne publie aucune correspondance.

```sh
python3 -B -S keeper.py verify --commit "$COMMIT" --sha256 "$PREDICTIONS"
```

## Ouverture et reproduction

Le gardien utilise `release` seulement après réception de l’empreinte externe stabilisée des 800 réponses et autorisation d’ouverture. La commande revérifie le plan, le manifeste et les réponses, puis crée `plan-ouvert.json` sans écrasement. La relecture utilise ce plan et les programmes figés. Elle n’exige ni dossier privé ni exemplaire sauvegardé des livres. Pour contrôler également les deux lectures, reprendre la valeur `inputs_sha256` du manifeste de production.

```sh
python3 -B -S keeper.py release --commit "$COMMIT" --sha256 "$PREDICTIONS"
python3 -B -S keeper.py replay --plan plan-ouvert.json --commit "$COMMIT" --sha256 "$PREDICTIONS" --inputs-sha256 "$ENTREES" --generator "$GENERATE" --scorer "$SCORE" --support "$AIDE" --bundle "$BUNDLE" --workers 4
```

La sérialisation locale utilise `json.dumps` avec `sort_keys=True`, `ensure_ascii=False`, `allow_nan=False` et `separators=(",", ":")`, puis un LF et l’encodage UTF-8. L’empreinte des entrées porte sur l’objet canonique associant chaque pseudonyme au SHA-256 hexadécimal de sa ligne d’entrée. Conserver la même version Python et les mêmes sources pour la reproduction.

## Limites

Le dossier privé a les droits 0700 et ses fichiers 0600. Les échanges entre programmes passent par des tubes anonymes. Le lanceur n’enregistre aucun livre sur disque. Les programmes fournis doivent eux-mêmes respecter cette règle. Les processus partagent le compte local et la machine. Un processus malveillant disposant des mêmes droits pourrait fouiller le disque, observer les délais ou contourner les contrôles. Le gardien ne dispose d’aucun tiers indépendant, d’horodatage certifié ou de mécanisme de preuve du moment où l’équipe lui a communiqué une empreinte. Le protocole dépend aussi de la séparation des rôles et de l’examen des sources.
