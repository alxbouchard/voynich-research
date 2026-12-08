# Signes nuls et abréviations

14 décembre 2026. **Aucun déchiffrement. Aucune traduction.** Les sorties du solveur sur le Voynich ne sont pas des lectures.

**Résultat.** Ajouter des signes nuls ou des abréviations ne change rien. Les huit témoins sont lus à plus de 99,9 %, signes nuls et abréviations compris. Le Voynich reste entre 4,0 et 4,5 bits par signe, sans gain dû à l'ordre des mots, dans les 16 combinaisons testées. Les deux échappatoires sont écartées pour les pages A et B, en latin et en italien, avec le découpage en signes composés.

Le [protocole](PROTOCOLE.md) a été commité avant les calculs (commit `69367d7`), le solveur figé après réglage sur un seul témoin (commit `47ca934`).

## Ce qui est testé

Chaque signe composé (`ch`, `sh`, `cth`, `ii`, `ee`…, sinon un signe EVA) reçoit une valeur :

- **mode nuls** : une lettre, ou rien ;
- **mode abréviations** : une lettre, ou l'un des 40 groupes de deux lettres les plus fréquents de la langue.

La clé est cherchée sur quatre pages sur cinq et appliquée à la cinquième. La mesure est le nombre de bits par signe sur ces pages réservées. Le gain d'ordre est ce que l'on perd en mélangeant les mots à l'intérieur de chaque page.

## Témoins : le solveur retrouve les nuls et les abréviations

Un texte connu, absent du modèle de langue, est chiffré avec les signes mêmes de la section. En mode nuls, deux signes totalisant 15 % des occurrences ne valent rien et sont semés au hasard. En mode abréviations, quatre signes valent chacun deux lettres.

| Mode | Section, langue | Valeurs retrouvées | Signes spéciaux retrouvés | Bits | Gain d'ordre |
|---|---|---:|---:|---:|---:|
| Nuls | B, latin (réglage) | 100 % | 2 sur 2 | 2,94 | 1,01 |
| Nuls | B, italien | 99,97 % | 2 sur 2 | 3,03 | 0,92 |
| Nuls | A, latin | 100 % | 2 sur 2 | 2,95 | 1,00 |
| Nuls | A, italien | 100 % | 2 sur 2 | 3,03 | 0,92 |
| Abréviations | B, latin | 99,99 % | 4 sur 4 | 3,08 | 2,10 |
| Abréviations | B, italien | 99,99 % | 4 sur 4 | 3,07 | 2,06 |
| Abréviations | A, latin | 100 % | 4 sur 4 | 3,12 | 2,16 |
| Abréviations | A, italien | 99,96 % | 4 sur 4 | 3,36 | 1,85 |

Le test a donc de la puissance dans les huit cas. En mode nuls, le gain d'ordre du témoin est plus faible (environ 1) parce que le solveur peut toujours se replier sur « tout est nul », qui coûte 3,95 bits par signe.

## Voynich

| Mode | Section, langue | Bits ZL | Gain ZL | Bits IT | Gain IT |
|---|---|---:|---:|---:|---:|
| Nuls | B, latin | 4,23 | −0,08 | 4,19 | −0,35 |
| Nuls | B, italien | 4,28 | 0,15 | 4,31 | −0,05 |
| Nuls | A, latin | 4,26 | −0,06 | 4,03 | 0,28 |
| Nuls | A, italien | 4,30 | 0,03 | 4,50 | −0,16 |
| Abréviations | B, latin | 4,11 | 0,12 | 4,47 | −0,38 |
| Abréviations | B, italien | 4,50 | −0,21 | 4,41 | 0,01 |
| Abréviations | A, latin | 4,17 | 0,26 | 4,27 | −0,08 |
| Abréviations | A, italien | 4,48 | 0,24 | 4,44 | 0,21 |

Le critère demandait un gain d'au moins la moitié de celui du témoin (0,5 en mode nuls, 1,0 en mode abréviations) et des bits au plus 0,3 au-dessus du témoin (environ 3,3). **Aucune des 16 combinaisons n'est compatible.** [Résultats](RESULTATS.json) · [bilan](BILAN.json)

Deux observations :

- En mode nuls, le Voynich fait moins bien que la solution triviale « tout est nul » (3,95 bits). Le solveur ne trouve aucun sous-ensemble de signes qui, une fois les autres retirés, ressemble à du latin ou à de l'italien.
- La part de signes que le solveur déclare nuls ou abrégés change d'un essai à l'autre (de 0 à 28 %). Une vraie clé serait stable.

## Où en est la tentative

| Famille | Sections et langues | Verdict |
|---|---|---|
| Un mot = une ou deux lettres | B, latin | écartée (8 décembre) |
| Un signe composé = une lettre | A et B, latin et italien | écartée (13 décembre) |
| Idem, avec signes nuls | A et B, latin et italien | écartée |
| Idem, avec abréviations de deux lettres | A et B, latin et italien | écartée |

## Ce que cet essai n'établit pas

- Nuls et abréviations ne sont pas testés ensemble.
- Une abréviation de plus de deux lettres, ou dont la valeur dépend de la place dans le mot, n'est pas couverte.
- Une transposition des lettres (mots écrits à l'envers, lettres déplacées) n'est pas couverte.
- Un seul regroupement des signes, latin classique et italien surtout moderne.
- La recherche de clé n'utilise que les 30 000 premiers signes de chaque section, ce qui suffit pour les témoins.

## Corrections en cours d'étude

Deux défauts ont été corrigés avant les résultats rapportés ici. Le premier solveur tombait dans le piège « tout est nul » ; il cherche maintenant les lettres d'abord et n'autorise les nuls qu'en seconde moitié du recuit. Mon script échouait ensuite sur les signes rares absents de l'échantillon de recherche ; ils sont maintenant traités comme illisibles.

## Reproduction

Mêmes préparatifs que les études des 8 et 13 décembre, puis depuis ce dossier :

```sh
g++ -O2 -o "$T/solveur2" solveur2.cpp
python3 nuls.py "$T" RESULTATS.json
python3 bilan.py RESULTATS.json BILAN.json
```

Environ deux heures sur quatre cœurs.
