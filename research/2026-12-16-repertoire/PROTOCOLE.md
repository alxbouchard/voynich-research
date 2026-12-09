# Protocole — le Voynich peut-il être un texte suivi noté mot pour mot ?

16 décembre 2026. Rédigé et commité avant le calcul. L'étude du 8 décembre avait déjà mesuré la répétition immédiate sur deux textes ; le sens probable du résultat est donc connu d'avance. Ce protocole fixe la mesure, le panel et la règle avant de l'étendre.

## Question

Les solveurs ont écarté les chiffres où un signe ou un morceau de mot vaut une lettre. Il reste l'idée d'un **répertoire** : chaque mot du Voynich remplace un mot d'un texte clair. Un solveur ne peut pas l'attaquer, faute de prise. Mais un tel système laisse intactes toutes les propriétés qui ne dépendent que de l'identité des mots et de leur ordre. On peut donc comparer le Voynich à de vrais textes sans rien déchiffrer.

## Mesure

Pour une distance d = 1, 2 ou 3 : nombre de fois où un mot est identique au mot situé d places plus loin dans la même page, divisé par le nombre attendu si les mots de chaque page étaient dans un ordre quelconque. Le nombre attendu est calculé exactement à partir des fréquences de chaque page.

- Rapport de 1 : les mots se suivent comme tirés au hasard dans la page.
- Rapport proche de 0 : la langue évite de répéter un mot aussitôt.

Cette mesure ne change pas si l'on remplace chaque mot par un autre. Un répertoire où plusieurs mots codés valent le même mot clair ne peut que la faire baisser.

## Panel

Tous les textes latins et italiens déjà téléchargés qui comptent au moins 9 000 mots, tronqués à 9 000 mots et coupés en pages de 150 mots : prose technique (Pline, Columelle, Caton, Varron, Vitruve), encyclopédie (Isidore), histoire, philosophie, vers (Dante, Arioste), romans. Le Voynich : pages A et pages B, tronquées à environ 9 000 mots, pages réelles, transcription ZL puis IT. Le texte du générateur de Timm et Schinner, pages de 30 lignes.

## Règle

L'idée d'un texte suivi noté mot pour mot est **compatible** si le rapport à distance 1 du Voynich tombe à l'intérieur de l'étendue observée dans le panel. Elle est **écartée** s'il dépasse le maximum du panel, pour A et pour B, dans les deux transcriptions.

## Limites connues avant calcul

- Le panel ne contient ni liste pure, ni table de nombres, ni litanie. Un texte de ce genre pourrait répéter davantage.
- Le latin et l'italien ne représentent pas toutes les langues.
- La règle ne dit rien d'un répertoire qui changerait l'ordre des mots.
