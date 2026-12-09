# Protocole — le texte a-t-il été produit en tournant des roues ?

17 décembre 2026. Rédigé et commité avant le calcul.

## Se mettre à la place de l'auteur

Vers 1400–1440, quelqu'un qui veut écrire un livre illisible dispose de peu de moyens : remplacer les lettres par des signes, ajouter des signes nuls, abréger, écrire à l'envers, tenir un répertoire. Tous ont été testés du 8 au 16 décembre et écartés.

Il lui reste un outil très en vogue à l'époque : les **roues combinatoires** de Raymond Lulle et les volvelles, ces disques de parchemin concentriques que l'on tourne pour former des combinaisons. Le manuscrit lui-même est plein de diagrammes circulaires. Avec une roue de débuts de mots et une roue de fins, on fabrique un mot à chaque position ; en tournant une roue d'un cran, on obtient le mot suivant. Cela expliquerait la structure rigide des mots et la ressemblance entre mots voisins.

## Ce que cette idée prédit

Chaque mot est coupé en un début et une fin par le découpage automatique du 8 décembre. Pour deux mots voisins sur une même ligne :

1. **Une seule roue bouge.** Les paires où un seul des deux morceaux change devraient être plus fréquentes que si les mots de la page étaient dans un ordre quelconque.
2. **La roue tourne dans un sens.** Quand le début reste et que la fin passe de `a` à `b`, le passage inverse `b` vers `a` devrait être rare. Même chose pour les débuts quand la fin reste.

## Mesures

- Part des paires voisines où exactement un morceau change, comparée à 200 mélanges des mots à l'intérieur de chaque page.
- **Indice de sens** : pour chaque couple de valeurs (a, b) vu au moins 5 fois dans un sens ou l'autre, écart entre le nombre de passages a→b et b→a, rapporté à leur somme ; moyenne pondérée sur tous les couples. Comparé à 2 000 tirages où le sens de chaque paire est choisi à pile ou face. 0 = aucun sens privilégié, 1 = toujours le même sens.

Textes : Voynich A et B (ZL, puis IT), le générateur de Timm et Schinner, et un texte latin (Pline 16) comme repères.

## Règle

La fabrication par rotation de roues est **soutenue** si, pour A et B dans les deux transcriptions, l'indice de sens dépasse le hasard d'au moins 0,10 avec une probabilité inférieure à 0,01. Sinon elle est **écartée** sous cette forme simple. La première mesure est descriptive : la ressemblance entre voisins est déjà connue.

## Limites connues avant calcul

- Deux roues seulement, et un découpage automatique des mots.
- Un auteur qui tournerait ses roues au hasard, ou qui les changerait souvent, ne laisserait pas de sens privilégié.
- Un résultat positif décrirait un procédé de fabrication, pas un message.
