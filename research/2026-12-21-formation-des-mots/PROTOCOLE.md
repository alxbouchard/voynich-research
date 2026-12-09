# Protocole — comment les mots rares du Voynich sont-ils formés ?

21 décembre 2026. Rédigé et commité avant le calcul.

## Question

L'étude du 19 décembre a montré qu'un procédé de copie reproduit la structure du texte mais pas ses mots : il invente des formes que le manuscrit n'emploie pas. Avant d'essayer une autre règle, on mesure quelle règle prédit le mieux les formes que le manuscrit crée réellement.

## Dispositif

Les pages d'une section sont séparées en deux moitiés (une page sur deux). La première moitié sert à apprendre. On regarde ensuite les **formes nouvelles** de la seconde moitié : celles qui n'apparaissent pas dans la première. Les mots sont découpés en signes composés (`ch`, `sh`, `cth`, `ii`, `ee`… comptés comme un signe).

## Règles comparées

| Règle | Idée |
|---|---|
| Enchaînement de signes, mémoire 1 | chaque signe dépend du précédent |
| Enchaînement de signes, mémoire 2 | chaque signe dépend des deux précédents |
| Enchaînement de signes, mémoire 3 | chaque signe dépend des trois précédents |
| Grille en douze cases | cases remplies indépendamment (étude du 19 décembre) |
| Début + fin | un début connu collé à une fin connue |
| Une retouche | un mot connu modifié d'un seul signe (remplacé, ajouté ou retiré) |

Chaque règle est apprise sur les formes de la première moitié, chaque forme comptant une fois.

## Mesures

- **Surprise** : nombre moyen de bits que la règle attribue à une forme nouvelle de la seconde moitié. Plus il est bas, mieux la règle prédit les formes que le manuscrit crée.
- **Justesse** : on fait fabriquer 20 000 formes à la règle, on garde celles qui sont absentes de la première moitié, et on compte la part qui existe dans la seconde. C'est la qualité dont un procédé de fabrication a besoin.
- **Part de nouveauté** : part des formes fabriquées qui sont absentes de la première moitié.

## Lecture

Pas de seuil : l'étude classe les règles. La meilleure servira de base à une troisième version du procédé de fabrication. Les pages A et B sont traitées séparément, transcription ZL puis IT. Un texte latin (Pline 16, lettres simples) sert de repère pour savoir si le classement est propre au Voynich.

## Limites connues avant calcul

- Six règles seulement.
- La justesse dépend de la taille de la seconde moitié : une forme correcte mais absente de ces pages compte comme fausse. Les règles sont comparées entre elles, pas à un idéal.
- Le découpage en signes composés est un choix.
