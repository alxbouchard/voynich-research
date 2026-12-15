# 123 · Peut-on remettre `daiin` à sa place ?

**Oui, plus souvent que le hasard.** Après avoir retiré `daiin` en laissant les autres mots dans leur ordre, le programme retrouve sa place **109 fois sur 190** dans la transcription ZL et **168 fois sur 285** dans IT. On lui indique le tiers de la ligne où chercher. En choisissant uniformément parmi les places encore permises, on attendrait respectivement **79,35 et 116** bonnes réponses.

Ce résultat écarte une façon de remplir les lignes, celle qui choisit indépendamment et à chances égales parmi ces places. Une consigne qui dépend des formes voisines reste possible. **Rien ici ne permet de lire « et ».**

## Une réussite et une erreur sur le même bifeuillet

[![Troisième ligne du f3r, Bibliothèque Beinecke, Yale, MS 408](https://collections.library.yale.edu/iiif/2/1006080/351,695,1022,146/full/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006080/full/full/0/default.jpg)

**f3r.3** · `ochor qocheor chol daiin cthy`. Retirer le groupe dont le premier signe évoque un huit. Le scribe aurait pu le placer **avant** ou **après** `chol` dans ce test. Le modèle complet choisit après, avec un poids de 0,740 en ZL et 0,854 en IT. Le scan et les lectures [ZL](../../voynich_20261028/data/ZL3b-n.txt#L131) et [IT](../../voynich_20261028/data/IT2a-n.txt#L71) le placent là.

[![Septième ligne du f6v, Bibliothèque Beinecke, Yale, MS 408](https://collections.library.yale.edu/iiif/2/1006087/516,929,938,179/full/0/default.jpg)](https://collections.library.yale.edu/iiif/2/1006087/full/full/0/default.jpg)

**f6v.7** · `ychos ychol daiin cthol dol`. Même nombre de groupes, même tiers. Le modèle choisit cette fois **après** `cthol`, avec 0,635 et 0,610. L’encre et les transcriptions [ZL](../../voynich_20261028/data/ZL3b-n.txt#L295) et [IT](../../voynich_20261028/data/IT2a-n.txt#L170) le placent une position plus tôt. Dans la transcription GC, le signe ou groupe de signes noté `8am` occupe aussi les rangs 4 et 3 des deux lignes. Les deux exemples ont été choisis après mesure. Les lignes du bifeuillet A3 étaient toutes exclues de l’apprentissage des modèles qui ont fait ces deux choix.

## Ce que le modèle utilise

Le [tour 20 de Knapp et Zora](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/NOTES.md#L235-L240) laisse le remplissage ouvert. Les auteurs signalent eux-mêmes le biais de leur [comparaison du voisin suivant](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/scripts/round20_aiin.py#L58-L73). Notre [épreuve](PROTOCOLE.md) conserve chaque ligne, ses interruptions et tous ses autres mots. On pose une seule question par ligne avec au moins deux réponses possibles. Les textes de référence sont découpés en lignes artificielles. Les indices de forme comprennent la place, les longueurs, les débuts et fins de mots ainsi que des ressemblances de copie. Le modèle complet ajoute l’identité des deux voisins et des fréquences de mots et de couples.

| Mot retiré et texte | Bonnes réponses du modèle complet | Attendues au hasard | Gain des formes en bits | Gain complet en bits | Apport du lexique |
|---|---:|---:|---:|---:|---:|
| `et` chez Celse | 112 / 190 | 74,48 | +0,234 | +0,284 | +0,050 |
| `et` du Liber de coquina | 137 / 190 | 80,67 | +0,183 | +0,389 | +0,206 |
| `et` de la Vulgate | 140 / 190 | 76,56 | +0,081 | +0,439 | +0,358 |
| `daiin` de Timm, texte artificiel | 69 / 153 | 57,50 | −0,029 | −0,033 | −0,004 |
| `daiin` du Voynich, ZL | 109 / 190 | 79,35 | +0,114 | **+0,112** | −0,002 |
| `daiin` du Voynich, IT | 168 / 285 | 116,00 | +0,165 | **+0,156** | −0,009 |

Le gain est la moyenne du logarithme en base deux du poids attribué à la vraie place divisé par son poids au hasard. Une erreur faite avec assurance coûte davantage. Dans chaque texte latin et dans chacune des deux transcriptions du Voynich, aucun des 4 999 tirages uniformes avec réapprentissage n’atteint le gain complet observé, soit p = 0,0002 avec la correction usuelle. La règle annoncée passe. Elle demandait aussi un gain positif en A, en B et sur les lignes concordantes. Les deux transcriptions représentent le **même objet**.

Dans les trois témoins latins, l’information lexicale améliore le score. Dans les deux transcriptions du Voynich, les formes seules font aussi bien ou mieux, avec 109 et 177 places correctes. Un mot rare, des variantes orthographiques ou un découpage inadéquat peuvent masquer une vraie dépendance lexicale. Ces écarts ne constituent ni une identification grammaticale ni une preuve d’absence de syntaxe.

## Limites qui changent la lecture

- **Les effectifs diffèrent.** Sur 731 occurrences ZL lisibles, 174 appartiennent à 83 lignes multiples, 300 sont au bord d’un tronçon et 67 n’ont qu’une place. Restent les 190 choix. Sur 805 occurrences IT, 200 sont dans des lignes multiples, 263 au bord et 57 sans choix. Le double `daiin daiin` est bien attesté à [f19v.4](../../voynich_20261028/data/ZL3b-n.txt#L818) et [f25r.5](../../voynich_20261028/data/ZL3b-n.txt#L1061). Ces cas ne sont pas expliqués par l’épreuve.
- **Le signal est plus fragile dans certains sous-ensembles.** Sur les 65 lignes de champs et coupures concordants, 35 et 41 places correctes, pour 28,17 attendues. En ZL, p = 0,0404 et le gain de +0,041 bit devient −0,020 à poids égal par bifeuillet. Le gain ZL en A passe également sous zéro avec cette pondération. Il serait abusif d’annoncer que tous les sous-groupes passent séparément à 1 %.
- **Une insertion mécanique peut réussir.** Dans une [vérification postérieure](APRES.md), cinq des trente textes du copiste sans message du dépôt atteignent le seuil global pour un texte. Leur gain maximal de 0,093 bit reste sous les gains du manuscrit, avec seulement 99 à 156 choix. Une consigne artificielle qui préserve les jonctions `y|q` et privilégie l’avant-dernière place donne même 143/190 et +0,371 bit sur le fond ZL. Cette consigne inventée après mesure montre une ambiguïté, elle n’explique pas historiquement l’écriture.
- **Le motif concret reste exploratoire.** Dans les lignes retenues, `daiin` précède `qo…` 16 fois au lieu de 28,10 attendues en ZL et 27 au lieu de 38,33 en IT. Il y a donc des exceptions dans les deux lectures. Les données ne disent pas si la contrainte vient du tracé, de la formation des groupes ou du message.

**Verdict.** La place du groupe est partiellement prévisible. Aucune de ces prédictions ne retrouve une lettre claire, un référent dessiné ou un sens. Les [essais de lecture des listes](../2026-11-18-noms-dans-une-phrase/enumeration/alignement/RAPPORT.md) restent négatifs.

[Effectifs](resultats/inventory.json) · [Lignes et prédictions](resultats/manuscript_predictions.csv) · [Scores et sous-groupes](resultats/manuscript_scores.csv) · [Témoins](resultats/controls_scores.csv) · [Copiste simulé](resultats/copist_scores.csv) · [Détails des bords](resultats/patterns.csv) · [Méthode et sources](METHODS.md)
