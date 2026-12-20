# Round 8 bis · Le premier mot à l’épreuve du manuscrit

**Le seuil ajusté passe l’épreuve sur 800 nouveaux livres simulés. Le Voynich ne présente pas la trace attendue de cette retouche précise.** Sur les 43 paires de passages retenues, les mots placés juste avant une suite répétée ne se ressemblent guère plus que ceux qui viennent après. Les deux transcriptions donnent des scores proches de zéro.

[Rapport illustré · 2 pages](Voynich-Round-8b-2026-12-20.pdf) · [English summary and chart](SUMMARY_EN.md) · [Méthode en anglais](METHODS_EN.md) · [43 paires](results/pairs.csv) · [800 scores](results/scores.csv) · [Télécharger le dossier](https://raw.githubusercontent.com/alxbouchard/voynich-research/main/sources/Voynich-Round-8b-2026-12-20.zip)

## Ce qui change depuis le premier lot

L’idée inspirée par [Valery35](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/blocks.py#L25-L33) était de copier quatre mots et de retoucher le premier en gardant parfois son début. Deux passages fictifs **A B C D X** et **A′ B C D Y** contiennent alors la même suite B C D. Pour reconnaître cette manière d’écrire, nous comparons la ressemblance entre A et A′ à celle entre X et Y. Le test attend une ressemblance plus forte à gauche. Une forme identique ne compte pas comme une retouche.

Le [Round 8 initial](../2026-12-20-round-8/README.md) avait échoué sur les fausses alertes. Alex a proposé de recycler les 800 cas alors ouverts pour régler le seuil, puis d’évaluer la règle sur **800 autres livres**. C’est une nouvelle expérience. Le résultat initial reste archivé.

J’ai choisi le milieu entre le score le plus haut des témoins (0,074137931034) et le plus bas du groupe avec retouche (0,080555555556) dans le premier lot. Le [nouveau seuil](threshold.json) est **0,077346743295**. Il a été [publié avant la simulation](https://github.com/alxbouchard/voynich-research/commit/9c8573d03b8689249c4ee11620b3a20a9fe0bc55). Seul ce seuil change. Un agent a gardé les réponses jusqu’à la publication des [800 prédictions anonymes](https://github.com/alxbouchard/voynich-research/commit/d879a409bd1ec76276c023345a40bc7237f02b79). L’évaluation est interne. Les mêmes programmes ont servi aux deux lots, avec de nouvelles graines, sans réplication externe.

## Les deux seuils sur les mêmes nouveaux livres

| Procédé simulé, 200 livres par ligne | Alertes avec l’ancien seuil | Alertes avec le nouveau seuil | Intervalle de Wilson à 95 % du nouveau taux |
|---|---:|---:|---:|
| Premier mot retouché | 200 | **198** | 96,43 à 99,73 % |
| Mot précédent choisi séparément | 13 | **0** | 0 à 1,88 % |
| Formule de trois mots réutilisée | 12 | **0** | 0 à 1,88 % |
| Dernier mot retouché | 0 | **0** | 0 à 1,88 % |

La règle fixée exigeait au moins 160 détections et au plus 10 fausses alertes dans chacun des trois autres groupes. Les [contrôles de structure](results/controls.json) ont également réussi. Sur ce nouveau lot, l’ajustement a évité 25 fausses alertes en manquant deux livres avec retouche. L’ancien seuil sert uniquement à cette comparaison. Les 15 et 14 fausses alertes du premier tour concernaient le lot précédent.

Chaque série de quatre livres partage un texte de fond. Les 25 erreurs qu’aurait produites l’ancien seuil concernent 14 séries, dont 11 communes aux deux procédés. Zéro erreur observée chez les témoins ne garantit pas un taux nul en général. [Comparaison appariée](results/comparison.json) · [Second dépouillement](results/audit.json) · [Étape publiée avant le calcul sur le manuscrit](https://github.com/alxbouchard/voynich-research/commit/affa2545182cbfbf25c294ca94cb0791d97525c2).

## Le test sur le Voynich

L’[inventaire connu](../2026-12-20-round-8/inventory.csv) fournit 43 paires de passages de bifeuillets différents, réparties sur 33 suites distinctes, 61 lignes et 17 bifeuillets du groupe B. L’exemple déjà vu dans l’étude 107 reste exclu. Les deux lectures portent sur les mêmes pages. Les 33 suites ont le même poids, quel que soit leur nombre de paires.

| Lecture | Manuscrit | Zone centrale des 95 % de livres simulant la retouche du premier mot |
|---|---:|---:|
| ZL | **−0,00842** | +0,12064 à +0,33682 |
| IT | **+0,00370** | +0,11232 à +0,32240 |

Le score de décision est la plus faible des deux valeurs, soit −0,00842. **Les deux lectures tombent sous la zone attendue du premier procédé et dans les zones des deux mêmes concurrents.** Le [protocole](PROTOCOL.md) conduit donc à [écarter ce réglage](results/verdict.json). Un premier mot choisi séparément et une formule récurrente sont tous deux compatibles avec ce résultat. On ne peut pas les départager ici.

![Le trait rouge du manuscrit se trouve près de zéro et des deux groupes centraux. L’intervalle des retouches initiales est nettement à droite.](scores.png)

### Pourquoi une lecture donne-t-elle un signe négatif et l’autre un signe positif ?

Six paires ont au moins un voisin transcrit différemment. [Une seule](results/pairs.csv#L20) change de contribution au score. Devant la suite `ol cheey daiin`, le découpage à f80v.20 change le mot que l’on compare à `qoeedy` sur f84v.11.

| Lecture | f80v.20 | f84v.11 | Ressemblance à gauche |
|---|---|---|---:|
| ZL | [`ysheeyqorar`](https://github.com/alxbouchard/voynich-research/blob/36286723afab4de2094d9ee877cdbc8d9754c861/voynich_20261028/data/ZL3b-n.txt#L4688) | [`qoeedy`](https://github.com/alxbouchard/voynich-research/blob/36286723afab4de2094d9ee877cdbc8d9754c861/voynich_20261028/data/ZL3b-n.txt#L5114) | 0 |
| IT | [`ysheey.qorar`](https://github.com/alxbouchard/voynich-research/blob/36286723afab4de2094d9ee877cdbc8d9754c861/voynich_20261028/data/IT2a-n.txt#L3089) | [`qoeedy`](https://github.com/alxbouchard/voynich-research/blob/36286723afab4de2094d9ee877cdbc8d9754c861/voynich_20261028/data/IT2a-n.txt#L3421) | 2/5 |

Le point signale une séparation de mots dans la transcription. IT compare donc `qorar` à `qoeedy`. Les deux premiers signes concordent. La variation vaut exactement (2/5) ÷ 33 = 2/165 sur le score moyen. Cela suffit pour changer le signe d’un résultat voisin de zéro. Le verdict demeure le même dans les deux lectures.

## Limites et arrêt

- Les [sept retraits de cahier](results/by_quire.csv) donnent tous un score inférieur au seuil. Sans le cahier M, il reste 14 paires et 10 suites distinctes, sous les minima de 20 et 15. On ne peut donc pas invoquer sept vérifications robustes. Les retraits partagent aussi des lignes.
- Pour un nombre de paires voisin, les simulations mobilisent 79 lignes en médiane, contre 61 ici. Le modèle de fond reprend des propriétés connues du manuscrit. Les deux procédés proches de zéro partagent une partie de leur construction. Les intervalles affichés résument ces simulations particulières.
- Nous écartons la retouche du premier mot **telle qu’elle a été simulée, à cette fréquence, pour expliquer ces passages**. Cela laisse ouvertes d’autres méthodes de copie, une utilisation occasionnelle, une langue, des formules ou un texte inventé. L’expérience n’indique ni ce que les auteurs cherchaient à faire, ni le sens d’un mot.

Nous arrêtons cette piste. Les deux lots et les passages ont été examinés. Ils ne constituent plus une réserve pour une règle modifiée.

## Reproduire

Depuis le dossier `2026-12-20-round-8b`, dans le dépôt ou le ZIP extrait, exécuter les commandes suivantes avec Python standard. Le premier contrôle vérifie les engagements, les 800 décisions, les quantiles, les 43 paires avec des fractions exactes et les retraits. Il ne requiert aucune donnée supplémentaire.

```sh
python3 -I -B replay.py
python3 -I -B test_study.py -q
python3 -I -B audit_result.py
```

Le rejeu complet reconstruit aussi les 800 livres à partir du plan ouvert, vérifie les deux lectures et recalcule la décision depuis les transcriptions.

```sh
python3 -I -B replay.py --full --workers 3
```

Les deux entrées sont déjà présentes dans le dépôt. Avec le ZIP seul, enregistrer [ZL3b-n.txt](https://raw.githubusercontent.com/alxbouchard/voynich-research/36286723afab4de2094d9ee877cdbc8d9754c861/voynich_20261028/data/ZL3b-n.txt) et [IT2a-n.txt](https://raw.githubusercontent.com/alxbouchard/voynich-research/36286723afab4de2094d9ee877cdbc8d9754c861/voynich_20261028/data/IT2a-n.txt) sans changer les octets dans un même dossier et ajouter `--data /chemin/vers/ce/dossier` à la dernière commande. L’archive comprend le dossier antérieur adjacent, nécessaire au contrôle. [Manifeste](MANIFEST.sha256) · [Crédits des transcriptions](https://github.com/alxbouchard/voynich-research/blob/36286723afab4de2094d9ee877cdbc8d9754c861/NOTICE.md). René Zandbergen, Gabriel Landini, Takeshi Takahashi et les autres contributeurs sont crédités dans les en-têtes des fichiers.
