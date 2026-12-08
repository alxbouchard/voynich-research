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

## Addendum du 8 décembre 2026, après les premiers résultats

Rédigé et commité **après** la campagne initiale et **avant** tout calcul du Voynich avec le seuil décrit ici.

**Ce qui a été constaté.** Aucune combinaison ne passe le critère initial. Mais deux contrôles ajoutés montrent que ce résultat n'est pas informatif :

- `puissance.py` : les contrôles Naibbe raccourcis à 16–44 lettres par symbole ne sont plus lus (0 à 18 % de mots exacts). Le Voynich découpé n'offre que 14,5 à 18,6 lettres par symbole.
- `temoin_apparie.py` : un texte connu, chiffré avec l'inventaire exact de symboles d'une section du Voynich, n'est pas lu non plus sans autre précaution.

**Modification.** Les symboles vus moins de 20 fois dans les blocs d'ajustement sont traités comme illisibles (`seuil=20`). Le reste de la chaîne et le budget sont inchangés.

**Puissance mesurée avec ce seuil, sur les témoins appariés :**

| Section, langue | Mots exacts parmi les mots lus | Gain d'ordre |
|---|---:|---:|
| B, latin | 93,1 % | 2,19 |
| B, italien | 27,8 % | 0,74 |
| A, latin | 1,5 % | 0,44 |
| A, italien | 8,4 % | 0,58 |

Le test n'a de puissance démontrée que pour **les pages B en latin**. Les trois autres combinaisons sont calculées et publiées, mais déclarées d'avance **non concluantes**.

**Critère pour B en latin** (transcription ZL, vérification IT) : compatible avec un message de cette famille seulement si le gain d'ordre du Voynich atteint au moins la moitié de celui du témoin apparié (1,09) et si ses bits réservés ne dépassent pas ceux du témoin de plus de 0,3 (3,75). Sinon : la famille testée, avec ce découpage et le latin classique, est écartée pour les pages B.
