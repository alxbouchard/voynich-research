# Protocole — autres découpages des mots

13 décembre 2026. Rédigé et commité avant tout calcul. Suite de l'étude du 8 décembre, dont la chaîne (solveur, modèles de langue, budget, seuil de 20 occurrences) est reprise sans changement.

## Question

L'étude du 8 décembre a écarté, pour les pages B en latin, l'idée qu'un mot note une ou deux lettres, avec un seul découpage automatique en deux morceaux. Trois autres découpages sont essayés ici.

| Découpage | Unité qui vaudrait une lettre |
|---|---|
| **Mot entier** | chaque mot |
| **Trois morceaux** | début, milieu et fin de mot, trouvés par longueur de description minimale ; un mot peut rester entier ou n'avoir que deux morceaux |
| **Signes composés** | chaque signe, en regroupant `cth ckh cph cfh ch sh iii ii eee ee` ; les espaces ne comptent pas |

## Règle : pas de test sans puissance démontrée

Pour chaque découpage, section (A, B) et langue (latin, italien élargi), un **témoin apparié** est d'abord calculé : un texte connu chiffré avec l'inventaire exact de symboles de la section, puis soumis à toute la chaîne sans la clé.

- Si le témoin est lu à au moins 80 % (mots exacts parmi les mots lus, bloc réservé), le test est lancé sur le Voynich : texte réel et trois mélanges des mots à l'intérieur de chaque page, transcription ZL, puis IT.
- Sinon, la combinaison est déclarée **sans puissance** et le Voynich n'est pas calculé.

## Critère

Comme le 8 décembre. Une combinaison est **compatible avec un message de cette famille** seulement si le gain d'ordre du Voynich atteint la moitié de celui du témoin et si ses bits réservés ne dépassent pas ceux du témoin de plus de 0,3. Sinon la famille est écartée pour cette section, cette langue et ce découpage.

## Limites connues avant calcul

- Trois découpages parmi une infinité.
- Le découpage en signes composés revient à une substitution à plusieurs signes par lettre, déjà essayée autrement aux phases 4 et 49.
- Latin classique et italien surtout moderne.
- Les sorties du solveur ne sont pas des traductions.
