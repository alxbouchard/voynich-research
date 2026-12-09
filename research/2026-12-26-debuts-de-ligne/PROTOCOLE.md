# Protocole — comment sont faits les mots de début de ligne ?

26 décembre 2026. Rédigé et commité avant le calcul.

## Question

Dans le Voynich, le premier mot d'une ligne ne commence pas par les mêmes signes que les autres mots. Le procédé de fabrication du 19 décembre imitait cela en ajoutant un signe devant le mot, et fabriquait ainsi des formes absentes du manuscrit. Deux explications sont comparées.

- **Signe ajouté** : le scribe écrit un mot ordinaire et met un signe devant.
- **Mot choisi** : le scribe écrit un mot ordinaire, mais préfère en début de ligne ceux qui commencent par certains signes.

## Données

Transcription ZL, pages A et B séparées. Les premiers mots de paragraphe (lignes marquées `<%>`) sont traités à part des autres débuts de ligne, parce qu'ils sont connus pour porter des signes ornés. Les mots sont découpés en signes composés. Takahashi (IT) en vérification si la marque de paragraphe y figure.

## Mesures

Les pages sont séparées en deux moitiés (une sur deux). Le vocabulaire « ordinaire » est celui des mots qui ne sont ni premiers ni derniers de leur ligne, pris dans l'autre moitié.

1. **Existence.** Part des mots dont la forme entière existe dans le vocabulaire ordinaire de l'autre moitié, et part dont la forme **privée de son premier signe** y existe. Calculées pour les débuts de ligne, les débuts de paragraphe et, comme repère, les mots ordinaires.
2. **Prédiction.** Nombre moyen de bits qu'il faut pour prédire un mot de début de ligne de l'autre moitié, selon trois règles :
   - *ordinaire* : comme un mot du milieu de ligne ;
   - *mot choisi* : le premier signe suit la répartition des débuts de ligne, puis le mot est tiré parmi les mots ordinaires commençant par ce signe ;
   - *signe ajouté* : un signe, tiré selon l'excès de chaque signe en début de ligne, suivi d'un mot ordinaire.
   Les formes inconnues sont prises en charge par l'enchaînement de signes à mémoire 2 (poids 1 %).

## Règle

« Signe ajouté » est **soutenu** si, pour A et B : la forme privée de son premier signe existe plus souvent pour les débuts de ligne que pour les mots ordinaires, **et** la règle *signe ajouté* prédit mieux que *mot choisi* d'au moins 0,3 bit par mot. « Mot choisi » est soutenu dans le cas inverse. Sinon : mélange des deux, à décrire.

## Limites connues avant calcul

- Les deux explications ne s'excluent pas : un scribe peut faire l'un ou l'autre selon le mot.
- Retirer le premier signe d'un mot ordinaire donne souvent un autre mot ordinaire ; c'est pourquoi les mots ordinaires servent de repère.
- Les lignes sont celles de la transcription.
