# Round 8 · La trace du premier mot

**Nous arrêtons cette expérience avant de calculer le score du Voynich.** Sur 800 livres simulés, le test a repéré les 200 livres où le premier mot d’un bloc était retouché. Il a aussi attribué ce geste à 15 livres d’un groupe témoin et à 14 d’un autre. Nous avions fixé une limite de 10 pour chacun. L’origine des répétitions du manuscrit reste ouverte.

[Rapport illustré · 2 pages](Voynich-Round-8-2026-12-20.pdf) · [English summary](SUMMARY_EN.md) · [Technical method](METHODS_EN.md) · [800 scores en CSV](results/scores.csv) · [Télécharger le dossier](https://raw.githubusercontent.com/alxbouchard/voynich-research/main/sources/Voynich-Round-8-2026-12-20.zip)

## Le geste proposé

[Valery35](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/blocks.py#L25-L33) a simulé la copie de quatre mots avec modification du premier. Son procédé donne un nombre de répétitions proche du total observé dans le groupe B pour un réglage donné. [L’audit de la fiche 25](https://github.com/alxbouchard/voynich-research/issues/25#issuecomment-7880266746) montre que d’autres propriétés restent mal reproduites. Nous avons donc cherché une trace plus précise de ce geste.

Imaginons deux passages fictifs, **A B C D X** et **A′ B C D Y**. On retrouve les trois mots B C D. Si le scribe a gardé le début de A en écrivant A′, les deux mots précédents pourraient se ressembler davantage que X et Y. Un mot identique de part et d’autre ne compte pas comme une retouche. Le test cherche cette asymétrie sur l’ensemble du livre sans connaître les emplacements choisis par le simulateur.

## Quatre façons de produire une répétition

Le seuil vient de **400 livres de développement**. Pour l’évaluation, un agent distinct a tenu secrète l’identité des procédés jusqu’à la publication des prédictions. Chaque série comprend quatre livres issus du même texte de fond. Les 200 séries sont nouvelles. Le travail s’est fait sur une seule machine, sans validation externe.

| Procédé simulé | Alertes sur 200 | Taux | Intervalle de Wilson à 95 % | Critère fixé |
|---|---:|---:|---:|---:|
| Copier quatre mots et retoucher le premier | 200 | 100 % | 98,12 à 100 % | Au moins 160 |
| Reprendre trois mots après un premier mot choisi séparément | **15** | **7,5 %** | 4,60 à 12,00 % | Au plus 10 |
| Insérer une formule de trois mots dans deux contextes | **14** | **7 %** | 4,22 à 11,41 % | Au plus 10 |
| Copier quatre mots et retoucher le dernier | 0 | 0 % | 0 à 1,88 % | Au plus 10 |

![Les quatre rangées montrent chacune 200 livres. Au seuil de 0,0353, deux groupes franchissent le plafond de 10 fausses alertes.](scores.png)

**Pourquoi conserver le résultat malgré l’arrêt ?** Le plus petit score des 200 livres du premier groupe (0,08056) dépasse le plus grand des 600 autres (0,07414). C’est une observation faite après ouverture des réponses. Elle montre que le classement a bien fonctionné dans ces simulations. Le seuil fixé à l’avance (0,03529) déclenchait trop d’alertes. Le relever après avoir vu l’écart aurait utilisé les réponses pour régler le test. Nous avons gardé le seuil et appliqué la [règle d’arrêt](PROTOCOL.md#décision).

Les 14 fausses alertes du groupe « formule » se produisent dans 14 des 15 séries qui posent aussi problème au groupe « mot choisi séparément ». Les 29 alertes se concentrent donc sur **15 textes de fond distincts**. Les intervalles des deux taux incluent 5 %. Le dépassement sur cet échantillon suffit pour arrêter selon le protocole. Il laisse une incertitude sur les taux à long terme.

## Ce que nous avons regardé dans le manuscrit

- L’[inventaire](inventory.csv) croise deux transcriptions des mêmes pages, ZL et IT. Sur 44 paires de passages de bifeuillets différents, nous avons exclu l’exemple de l’[étude 107](https://github.com/alxbouchard/voynich-research/blob/4ddcea598c2ee03773de39fd784a147361d1916f/research/2026-12-14-messages-en-double/RAPPORT.md). Les 43 paires retenues représentent **33 suites distinctes de trois mots, 61 lignes et 17 bifeuillets**. Certaines lignes interviennent plusieurs fois.
- Les longueurs des lignes, les lacunes et des fréquences connues ont servi à construire les simulations. Dans ces livres, 77 à 78 lignes en médiane contribuent au calcul, contre 61 dans le manuscrit. Les deux témoins aux taux trop élevés partagent aussi beaucoup de leur construction. Ces simulations ne couvrent qu’une partie des manières d’écrire.
- Le [verdict enregistré](results/verdict.json) porte sur la capacité du test à se tromper assez rarement. **Aucun score de ressemblance des mots voisins n’a été calculé sur le Voynich pour cette épreuve.** Le procédé de copie demeure possible. Aucun mot n’a reçu un sens vérifié. La conclusion du [Round 7](https://github.com/alxbouchard/voynich-research/blob/4ddcea598c2ee03773de39fd784a147361d1916f/research/2026-12-20-round-7/README.md) reste en vigueur.

## Vérifier les résultats

Dans ce dossier, après extraction du ZIP ou depuis le dépôt, la bibliothèque standard de Python suffit pour les deux vérifications. Le contrôle rapide recalcule la décision et les tableaux à partir des prédictions publiées. Il fonctionne hors ligne sans les transcriptions.

```sh
python3 -I -B replay.py
```

Le rejeu complet régénère l’inventaire, les deux pilotes, les 400 livres de développement, les 800 livres de l’épreuve et la décision. Depuis le dépôt, les deux fichiers se trouvent déjà au bon endroit.

```sh
python3 -I -B replay.py --full --workers 3
```

Avec le ZIP seul, enregistrer [ZL3b-n.txt](https://raw.githubusercontent.com/alxbouchard/voynich-research/4ddcea598c2ee03773de39fd784a147361d1916f/voynich_20261028/data/ZL3b-n.txt) et [IT2a-n.txt](https://raw.githubusercontent.com/alxbouchard/voynich-research/4ddcea598c2ee03773de39fd784a147361d1916f/voynich_20261028/data/IT2a-n.txt) sans modifier les octets dans un même dossier, puis ajouter `--data /chemin/vers/ce/dossier`. Ces deux fichiers sont les seules entrées à fournir. Les empreintes sont contrôlées avant tout calcul. Les liens vers les études voisines du protocole s’ouvrent dans [l’arborescence complète](https://github.com/alxbouchard/voynich-research/tree/main/research/2026-12-20-round-8).

Les tests unitaires du Round 8 se lancent depuis ce dossier avec `python3 -B -S -m unittest discover -q`. Pour une vérification des seules sommes, voir [MANIFEST.sha256](MANIFEST.sha256). Le [script du PDF et du graphique](report_fr.py) demande aussi ReportLab, Poppler et les polices indiquées dans le fichier. Il n’intervient dans aucun calcul de décision.

## Dossier de preuve

[Question et critères](PROTOCOL.md) · [Organisation de l’aveugle](PROTOCOLE.md) · [Pilotes et paramètres](FREEZE.md) · [Seuil exact](development/threshold.json) · [Prédictions masquées](blind/predictions.jsonl) · [Plan ouvert](blind/plan-ouvert.json) · [Contrôles prévus](results/controls.json) · [Observations après ouverture](results/descriptive.json) · [Crédits](https://github.com/alxbouchard/voynich-research/blob/4ddcea598c2ee03773de39fd784a147361d1916f/NOTICE.md)
