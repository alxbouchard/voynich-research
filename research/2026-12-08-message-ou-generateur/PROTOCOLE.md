# Protocole — message ou générateur, à budget égal

8 décembre 2026. Rédigé et commité avant tout calcul du solveur sur le Voynich, sur les textes sans message et sur les deux contrôles de validation.

## Hypothèse testée

Une seule famille : chaque mot du manuscrit note **une ou deux lettres** d'un texte latin ou italien écrit sans espaces. Un mot est soit entier (une lettre), soit formé d'un début et d'une fin (une lettre chacun). Plusieurs débuts ou fins peuvent noter la même lettre. C'est la famille du chiffre Naibbe de Greshko (2025), sans ses tables.

## Chaîne de calcul

1. **Découpage** (`commun.py`) : chaque forme est gardée entière ou coupée en deux par longueur de description minimale. Aucun texte clair n'intervient.
2. **Solveur** (`solveur.cpp`) : recuit simulé qui attribue une lettre à chaque symbole. Score : modèle de lettres d'ordre 5 moins une pénalité d'écart aux fréquences de la langue.
3. **Mesure** : la clé est cherchée sur 4 blocs sur 5. Elle est ensuite appliquée sans retouche au cinquième bloc. La mesure retenue est le nombre de **bits par lettre sur ce bloc réservé**. Plus il est bas, plus la sortie ressemble à la langue.

Budget identique pour tous les textes : 6 graines, 1 000 balayages, mêmes températures, même pénalité. La graine retenue est celle du meilleur score d'ajustement, jamais celle du meilleur score réservé.

## Ce qui a été réglé, et sur quoi

Le coût par signe du découpage (8 bits), la pénalité (2) et les températures (400 → 5) ont été réglés sur **un seul texte** : le livre 16 de Pline chiffré par Naibbe, déjà présent dans le dépôt. Ce texte est un contrôle de développement. Le solveur n'y reçoit pas les tables.

## Contrôles de validation, non utilisés pour le réglage

- Columelle, *De re rustica* 12, chiffré par Naibbe avec une nouvelle graine. Ce livre est exclu du modèle latin.
- Dante, derniers 15 % du fichier, chiffré par Naibbe. Le modèle italien est construit sur les 85 % précédents.

**Calibration validée** si chacun des deux atteint au moins 80 % de mots exactement lus sur le bloc réservé.

## Textes sans message, même budget

- Chaque texte avec l'ordre de ses mots **mélangé à l'intérieur de chaque bloc** (3 mélanges). Le découpage et les fréquences sont conservés, l'ordre est détruit.
- Le texte publié du générateur de Timm et Schinner, réel et mélangé.

## Critère pour le Voynich

Pour chaque texte, le **gain d'ordre** G est : bits réservés moyens des trois mélanges, moins bits réservés du texte réel.

Transcription principale : Zandbergen–Landini, pages Currier A et B séparées, latin et italien. Takahashi sert de vérification.

Une combinaison section × langue est dite **compatible avec un message de cette famille** seulement si les deux conditions sont réunies :

1. G du Voynich ≥ la moitié du plus petit G des trois contrôles Naibbe ;
2. bits réservés du Voynich réel ≤ le plus mauvais des deux contrôles de validation + 0,3.

Sinon : **aucune lecture dans cette famille**. Dans les deux cas, G du Voynich est comparé à G du générateur de Timm.

Si la calibration n'est pas validée, aucun résultat sur le Voynich n'est interprété.

## Limites connues avant calcul

- Un seul découpage automatique est essayé. Un autre découpage peut donner un autre résultat.
- Seuls le latin classique et l'italien de Dante servent de langue cible.
- Le projet et l'auteur de ce test connaissent déjà ces transcriptions. Les blocs réservés ne sont pas des pages jamais vues.
- Un succès sur Naibbe établit une capacité dans cette famille, pas une capacité générale.
- Les sorties du solveur sur le Voynich ne sont pas des traductions.
