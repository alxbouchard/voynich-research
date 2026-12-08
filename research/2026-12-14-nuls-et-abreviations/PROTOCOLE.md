# Protocole — signes nuls et abréviations

14 décembre 2026. Rédigé et commité avant tout calcul sur le Voynich. Le solveur est nouveau ; il est mis au point sur un seul témoin (pages B, latin) avant d'être figé.

## Question

L'étude du 13 décembre a écarté l'idée qu'un signe composé vaut toujours une lettre. Deux échappatoires classiques restent :

- **Signes nuls** : certains signes ne valent rien et servent à brouiller.
- **Abréviations** : certains signes valent deux lettres d'un coup (comme les signes médiévaux pour *us*, *um*, *er*, *qu*).

## Modèle

Découpage en signes composés du 13 décembre (`cth ckh cph cfh ch sh iii ii eee ee`, sinon un signe EVA). Chaque signe reçoit une valeur :

- mode **nuls** : une lettre, ou rien ;
- mode **abréviations** : une lettre, ou l'un des 40 groupes de deux lettres les plus fréquents de la langue.

Le solveur (`solveur2.cpp`) cherche ces valeurs par recuit. Un signe nul coûte autant qu'une lettre tirée sans contexte ; sans ce coût, tout déclarer nul serait toujours gagnant. La mesure est le nombre de bits par signe sur les pages réservées (une page sur cinq), clé cherchée sur les autres. La recherche utilise les 30 000 premiers signes d'ajustement pour tenir le temps de calcul.

## Témoins appariés

Pour chaque mode, section (A, B) et langue (latin, italien élargi) : un texte connu absent du modèle de langue est chiffré avec l'inventaire exact de signes de la section.

- mode nuls : des signes totalisant environ 15 % des occurrences sont déclarés nuls et insérés au hasard ;
- mode abréviations : quatre signes notent chacun un groupe de deux lettres fréquent, employé 8 fois sur 10 quand il se présente.

**Puissance démontrée** si la valeur retrouvée est la bonne pour au moins 80 % des occurrences de signes. Sinon la combinaison est déclarée sans puissance et le Voynich n'est pas calculé.

Les réglages du solveur (nombre de balayages, températures) sont fixés sur le témoin B latin du mode nuls. Les sept autres témoins servent de validation.

## Critère pour le Voynich

Texte réel et trois mélanges des mots à l'intérieur de chaque page, transcription ZL ; texte réel et un mélange pour IT. **Compatible avec un message de cette famille** seulement si le gain d'ordre atteint la moitié de celui du témoin et si les bits réservés ne dépassent pas ceux du témoin de plus de 0,3.

## Limites connues avant calcul

- Les nuls et les abréviations sont testés séparément, pas ensemble.
- Une abréviation de plus de deux lettres, ou qui dépend de la place dans le mot, n'est pas couverte.
- Avec les nuls, le solveur peut toujours descendre au coût « tout est nul » : les bits du Voynich sont plafonnés et seul l'écart au témoin et le gain d'ordre comptent.
- Latin classique et italien surtout moderne.
