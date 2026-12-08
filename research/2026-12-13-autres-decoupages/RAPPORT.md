# Autres découpages des mots : mot entier, trois morceaux, signes composés

13 décembre 2026. **Aucun déchiffrement. Aucune traduction.** Les sorties du solveur sur le Voynich ne sont pas des lectures.

**Résultat.** Un seul des trois découpages donne un test qui a de la puissance : les signes composés. Avec lui, un texte connu chiffré dans l'inventaire du Voynich est lu à 94–100 %, sur les pages A comme B, en latin comme en italien. Le Voynich, lui, reste à plus de 4,1 bits par lettre et l'ordre de ses mots n'apporte presque rien. La famille « un signe composé = une lettre, plusieurs signes possibles par lettre » est écartée pour les quatre combinaisons. Les découpages en mot entier et en trois morceaux n'ont pas de puissance et ne concluent rien.

La chaîne, le budget et le seuil de 20 occurrences sont ceux de l'[étude du 8 décembre](../2026-12-08-message-ou-generateur/RAPPORT.md). Le [protocole](PROTOCOLE.md) a été commité avant les calculs (commit `6a4b749`). Règle fixée : le Voynich n'est calculé que si le témoin apparié est lu à au moins 80 %.

## Témoins appariés : quel découpage permet un test ?

Un témoin apparié est un texte connu, chiffré avec l'inventaire exact de symboles d'une section, puis soumis à la chaîne sans la clé.

| Découpage | Section, langue | Symboles gardés | Mots exacts parmi les mots lus | Puissance |
|---|---|---:|---:|---|
| Mot entier | B, latin | 175 | 31 % | non |
| Mot entier | B, italien | 166 | 16 % | non |
| Mot entier | A, latin | 72 | 22 % | non |
| Mot entier | A, italien | 77 | 11 % | non |
| Trois morceaux | B, latin | 303 | 70 % | non (seuil 80 %) |
| Trois morceaux | B, italien | 307 | 21 % | non |
| Trois morceaux | A, latin | 158 | 11 % | non |
| Trois morceaux | A, italien | 151 | 19 % | non |
| **Signes composés** | B, latin | 32 | **99,8 %** | oui |
| **Signes composés** | B, italien | 31 | **97,8 %** | oui |
| **Signes composés** | A, latin | 31 | **94,8 %** | oui |
| **Signes composés** | A, italien | 30 | **94,4 %** | oui |

- **Mot entier :** les mots fréquents ne couvrent que 60 % du texte des pages B. Il reste trop peu de suites de cinq symboles connus pour que le solveur travaille.
- **Trois morceaux :** la recherche automatique ne choisit presque jamais trois morceaux (439 mots sur 23 039 dans les pages B). Ce découpage est donc très proche de celui du 8 décembre, et son témoin en latin manque le seuil de peu.
- **Signes composés :** 34 symboles pour environ 100 000 lettres dans les pages B. C'est le cas le plus favorable au solveur.

## Signes composés : le Voynich n'est pas un message de cette famille

| Section, langue | Témoin : bits | Témoin : gain d'ordre | Voynich ZL : bits | Voynich ZL : gain | Voynich IT : bits | Voynich IT : gain |
|---|---:|---:|---:|---:|---:|---:|
| B, latin | 2,72 | 2,19 | 4,20 | −0,03 | 4,22 | −0,16 |
| B, italien | 2,82 | 2,43 | 4,32 | 0,06 | 4,31 | 0,13 |
| A, latin | 2,77 | 2,16 | 4,13 | 0,21 | 4,19 | 0,05 |
| A, italien | 2,93 | 2,21 | 4,19 | 0,40 | 4,32 | 0,12 |

Le critère demandait un gain d'au moins 1,1 environ et au plus 3,0 à 3,2 bits. Aucune combinaison n'en approche, dans les deux transcriptions. Mélanger les mots du Voynich à l'intérieur de chaque page ne dégrade presque pas le score, alors que cela détruit un vrai message (de 2,7 à 4,9 bits pour le témoin). [Résultats](RESULTATS.json) · [bilan](BILAN.json)

Exemple de sortie du solveur sur les pages B, qui n'est pas une lecture : `eotum otam osdeti xati idarti cadaielti aeesti rdeti tuin`. Le solveur fabrique des terminaisons d'allure latine parce que les fins de mots du Voynich sont très répétitives.

## Ce que cela ajoute

- Le résultat sur les signes composés rejoint celui des phases 4 et 49, obtenu avec d'autres programmes. La nouveauté est le témoin apparié : il montre que l'échec ne vient pas d'un manque de texte ni du solveur.
- Le test couvre maintenant les pages A et l'italien, que l'étude du 8 décembre laissait non concluants, mais seulement pour ce découpage.
- Avec l'étude du 8 décembre, deux familles sont écartées pour les pages B en latin : une ou deux lettres par mot, et une lettre par signe composé.

## Ce que cet essai n'établit pas

- Les découpages en mot entier et en trois morceaux restent non testés, faute de puissance.
- Une lettre par signe composé avec des **signes nuls**, des abréviations ou une transposition des lettres n'est pas couverte.
- Latin classique et italien surtout moderne seulement.
- Le regroupement des signes (`ch`, `sh`, `cth`, `ii`, `ee`…) est un choix parmi d'autres.

## Correction en cours d'étude

Le premier lancement prenait pour le témoin italien une tranche de Dante qui chevauchait le texte d'entraînement du modèle. Les témoins italiens ont été refaits avec les 120 000 derniers signes, absents du modèle. Le texte latin du témoin a aussi été allongé avec Pline 16, absent du modèle, parce que Columelle 12 seul était trop court pour le découpage en signes.

## Reproduction

Mêmes préparatifs que l'étude du 8 décembre (solveur, `latin.bin`, modèle italien élargi `italien2.bin`, textes latins téléchargés), puis depuis ce dossier :

```sh
python3 lancer.py "$T" RESULTATS.json
python3 bilan.py RESULTATS.json BILAN.json
```

Environ une heure et demie sur quatre cœurs.
