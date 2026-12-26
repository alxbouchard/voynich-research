# Transposition : mots à l'envers, signes déplacés, anagrammes

15 décembre 2026. **Aucun déchiffrement. Aucune traduction.**

**Résultat.** Aucune des transpositions testées ne rapproche le Voynich d'un texte latin ou italien. Les quatre ordres fixes échouent dans les 32 combinaisons. Pour les anagrammes, le Voynich gagne nettement sur sa version aux signes redistribués, mais le générateur sans message de Timm et Schinner gagne autant : ce gain vient de la régularité de composition des mots, pas d'un message. Dans les deux parties, les témoins sont lus à 94–100 %.

Le [protocole](PROTOCOLE.md) a été commité avant les calculs (commit `92284cb`), avec deux addenda datés.

## Partie 1 : ordres fixes

Chaque signe composé vaut une lettre. On défait un réarrangement supposé, puis on lance le solveur du 8 décembre. Pages A et B, latin et italien, deux transcriptions : 8 combinaisons par réarrangement.

| Témoin (sans transposition, même budget) | Mots lus exactement | Bits | Gain d'ordre |
|---|---:|---:|---:|
| B, latin | 99,8 % | 2,71 | 2,19 |
| B, italien | 96,5 % | 2,83 | 2,34 |
| A, latin | 94,7 % | 2,77 | 2,16 |
| A, italien | 94,0 % | 2,92 | 2,19 |

Un témoin transposé puis remis en ordre redonne exactement ce témoin : sa puissance vaut pour les quatre réarrangements.

| Réarrangement supposé | Bits du Voynich (8 combinaisons) | Gain d'ordre |
|---|---:|---:|
| Mots écrits à l'envers | 3,99 à 4,56 | −0,41 à 0,32 |
| Page lue du dernier signe au premier | 4,00 à 4,36 | 0,02 à 0,29 |
| Dernier signe du mot déplacé en tête | 4,42 à 4,89 | −0,05 à 0,16 |
| Premier signe du mot déplacé en queue | 4,31 à 4,70 | −0,16 à 0,07 |

Le critère demandait au plus 3,0 à 3,2 bits et un gain d'au moins 1,1. **Aucune des 32 combinaisons n'en approche.** [Résultats](RESULTATS_ORDRES.json) · [bilan](BILAN.json)

## Partie 2 : anagrammes

Hypothèse : chaque mot du Voynich contient les lettres d'un mot clair, rangées dans un ordre de convention. Le solveur trie les lettres de chaque mot avant de les noter : seul le contenu du mot compte.

| Section, langue | Témoin : lettres exactes | Témoin : bits | Témoin : gain | Voynich ZL : bits | Voynich ZL : gain | Voynich IT : bits |
|---|---:|---:|---:|---:|---:|---:|
| B, latin | 99,5 % | 2,60 | 1,05 | 3,42 | 1,09 | 3,37 |
| B, italien | 100 % | 2,74 | 1,93 | 3,59 | 1,23 | 3,55 |
| A, latin | 99,7 % | 2,64 | 1,13 | 4,04 | 1,02 | 3,85 |
| A, italien | 99,9 % | 2,83 | 2,02 | 4,09 | 1,18 | 3,92 |

Le gain est ici l'écart entre le texte réel et le même texte dont les signes ont été redistribués entre les mots d'une page.

Le critère avait deux conditions. La première, sur le gain, est remplie partout. La seconde, sur les bits (au plus 0,3 au-dessus du témoin, soit 2,9 à 3,1), ne l'est nulle part : le Voynich reste 0,6 à 1,4 bit au-dessus. **Non compatible dans les quatre combinaisons.**

### D'où vient ce gain ? Le générateur en fait autant

Contrôle ajouté après les résultats des pages B, inscrit au protocole avant son calcul.

| Texte | Bits, latin | Gain, latin | Bits, italien | Gain, italien |
|---|---:|---:|---:|---:|
| Générateur de Timm et Schinner (sans message) | 3,67 | 1,19 | 3,72 | 1,28 |
| Voynich B | 3,42 | 1,09 | 3,59 | 1,23 |
| Voynich A | 4,04 | 1,02 | 4,09 | 1,18 |
| Témoin apparié (vrai message) | 2,60 à 2,64 | 1,05 à 1,13 | 2,74 à 2,83 | 1,93 à 2,02 |

Un texte fabriqué sans message gagne autant que le Voynich quand on compare ses mots à des mots aux signes redistribués. Ce gain mesure donc une seule chose : les mots ne sont pas des tirages au hasard de signes. C'est vrai du Voynich comme du générateur, et connu depuis longtemps. Ce qui distingue un vrai message, c'est le niveau atteint : 2,6 à 2,8 bits. Le Voynich et le générateur restent ensemble entre 3,4 et 4,1. [Résultats](RESULTATS_ANAGRAMMES.json) · [générateur](RESULTATS_GENERATEUR.json)

**Réserve ajoutée le 22 décembre 2026** (date réelle, contrairement à [celles de cette étude](../../docs/JOURNAL.md#correction-sur-les-dates-des-études-de-décembre)). Le verdict ne change pas : le critère compare le Voynich à ses témoins, pas au générateur. Mais le fichier du texte de Timm et Schinner commence par 35 lignes de commentaires (sur 1 235), et cette étude les lisait comme du texte. Le solveur n'a pas été relancé sans ces lignes, car les textes latins et italiens dont il se sert ne sont pas dans le dépôt. Les valeurs du générateur, dans le tableau ci-dessus, ne sont donc pas revérifiées : on ne sait pas s'il gagne toujours autant que le Voynich. L'explication du gain par la régularité des mots, juste au-dessus et au début du rapport, en dépend et reste à confirmer. [Détail de l'erreur](../2026-12-21-espaces-douteux/RAPPORT.md#autres-etudes)

## Ce que cet essai n'établit pas

- Quatre ordres fixes seulement. Les transpositions par colonnes, par grille, ou sur des blocs plus longs que le mot ne sont pas couvertes.
- La partie 2 suppose que les espaces séparent de vrais mots, et qu'un signe composé vaut une lettre.
- La partie 2 a été allégée faute de temps : une seule redistribution pour ZL, aucune pour IT.
- Latin classique et italien surtout moderne.

## Incidents

- Le solveur d'anagrammes a demandé deux corrections avant tout résultat : un défaut qui gonflait le nombre de symboles, puis un recuit trop court. Les deux sont décrits dans le premier addendum.
- Le conteneur a redémarré pendant la partie 1. Les 30 premiers résultats étaient enregistrés et le script a repris à la suite.

## Reproduction

Mêmes préparatifs que les études précédentes, puis depuis ce dossier :

```sh
g++ -O2 -o "$T/solveur3" solveur3.cpp
python3 modele_anagramme.py "$T/latin_ana.bin" $(cat "$T/latin_files.txt")
python3 modele_anagramme.py "$T/italien_ana.bin" "$T/dante_modele.txt" "$T"/dl/ita/*.txt
python3 transposition.py "$T" RESULTATS_ORDRES.json ordres
python3 transposition.py "$T" RESULTATS_ANAGRAMMES.json anagrammes
python3 transposition.py "$T" RESULTATS_GENERATEUR.json generateur
```

Environ quatre heures sur quatre cœurs, dont deux pour les anagrammes.
