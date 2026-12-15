# 147 · Que remplace la grande lettre ?

**Il y a des paires graphiques convaincantes. Nous ne savons pas si elles se lisaient de la même façon.** Sur des textes simulés où la règle de remplacement est connue et imposée, le test manque plus d’une fois sur deux le changement attendu. J’ai donc arrêté la comparaison statistique avant de juger les règles sur le parchemin.

[Quatorze détails de Yale](PHOTOS.md) · [Protocole](PROTOCOLE.md) · [Témoins à deux formes](resultats/joint.csv) · [Choix entre quatre solutions](resultats/choice.csv) · [Méthode et reproduction](METHODS.md)

## Deux paires à voir

- [f105r.28, `kechedy`](https://collections.library.yale.edu/iiif/2/1006258/2161,2238,403,200/full/0/default.jpg) et [f111r.36, `pchedy`](https://collections.library.yale.edu/iiif/2/1006266/570,2011,386,165/full/0/default.jpg). Regardez le petit creux juste après les deux hampes dans le premier, et le retour de plume vers la gauche à mi-hauteur du second.
- [f115v.29, `qokechy`](https://collections.library.yale.edu/iiif/2/1006275/1048,1881,402,161/full/0/default.jpg) et [f113r.8, `qopchy`](https://collections.library.yale.edu/iiif/2/1006270/1472,535,372,185/full/0/default.jpg). Cette fois le changement est interne. Les deux lectures conservent le début `qo` et la fin `chy`.

Les caractères latins désignent des éléments de transcription. Le remplacement `ke → p` suffit à passer d’une forme écrite à l’autre dans ces exemples. Il n’indique pas comment les prononcer. Il pourrait aussi relier des mots différents.

## L’idée mise à l’épreuve

Sur les [premières lignes de paragraphes du dernier cahier](../2026-12-15-blanc-au-dessus/RAPPORT.md), la probabilité de voir certaines grandes lettres change au point où s’arrête la ligne au-dessus. Si la place libre permet **simplement** d’écrire la même chose autrement, les occurrences gagnées sous une forme doivent être compensées par des pertes sous une autre. Cela suppose, entre autres, que ce choix ne déplace pas les groupes sur lesquels on raisonne.

J’ai isolé une prédiction où la grande lettre précède `ch`. Elle vient de la discussion des signes abrégés chez [Lisa Fagin Davis](https://ceur-ws.org/Vol-3313/keynote2.pdf#page=7) et de l’observation de [Nick Pelling](https://ciphermysteries.com/2026/12/02/the-voynich-manuscript-and-avoiding-eva-ech) sur la rareté de `ech`. L’hypothèse très restrictive de compensation exacte dans cette population est celle de la présente étude. Elle ne résume pas leur position.

Les 186 paires de lignes de l’étude précédente donnent 1 657 groupes après le premier. La [sélection](resultats/flow.csv) conserve 1 494 débuts de groupes, y compris ceux sans signe haut. Les autres comprennent 148 lectures non retenues par le filtre strict, 13 absences de correspondance avec la carte et 2 départs trop proches de l’origine. La [lecture visuelle des 24 repères](controls.csv) retrouve le bon côté de la limite pour 12 sur 12 dans chaque direction. Deux limites de groupes restent imprécises. Les traiter en erreurs laisserait 10 et 12, au seuil demandé. Les mêmes coordonnées servent aux simulations.

## Le test est-il assez discriminant ?

J’ai simulé des familles de signes qui occupent environ une place sur dix. Quand seule la graphie change, la part de la forme courte passe de 25 % à 75 % des membres de la famille, selon la place disponible. Sa chance relative est ainsi multipliée par neuf. La fréquence de la famille varie aussi avec la ligne, la page et l’abscisse. J’ai demandé au test de tenir compte de ces variations.

| Monde simulé, 1 000 essais chacun | Gain détecté de la forme courte | Gain détecté de l’ensemble |
|---|---:|---:|
| Aucune modification liée à la limite | 5 | 4 |
| Substitution seule | **463** | 4 |
| Substitution et hausse des chances de la famille par quatre | 994 | 936 |
| Deux effets inversés | 0 | 0 |

Pour la substitution seule, 459 essais détectent la forme courte et épargnent la somme. Le minimum convenu était 800 détections de la forme courte. La bonne performance de la dernière colonne pour une hausse de toute la famille ne répare pas ce manque.

J’ai aussi demandé au test de nommer la bonne contrepartie parmi quatre en l’autorisant à se taire. Chaque ligne ci-dessous est un nouveau scénario avec une solution imposée ou aucune. Les quatre concurrents ont des fréquences différentes.

| Bonne réponse imposée | Bonne réponse | Mauvaise | Abstention |
|---|---:|---:|---:|
| `kech / tech`, forme très rare | 0 | 1 | 999 |
| `kch / tch` | 199 | 2 | 799 |
| `ckh / cth` | 13 | 4 | 983 |
| `ch` sans signe haut | 604 | 0 | 396 |
| Aucune des quatre | — | 42 | 958 |

Pour choisir une règle, il fallait réussir au moins 800 fois par solution et se tromper au plus 20 fois par scénario. Dans le dernier cas, 33 des 42 faux choix désignent le groupe fréquent avec `ch` seul. Un rival abondant peut masquer une variation et donner l’impression trompeuse qu’il la compense.

**Les deux contrôles échouent.** Les [décisions](resultats/gates.csv) ferment la voie au rejet et au choix d’une règle avec ce dispositif. Aucun classement des quatre possibilités n’a été calculé sur les vraies lignes. Ces nombres mesurent la méthode et ne donnent aucune probabilité qu’un scribe ait pratiqué l’abréviation.

## Ce qui reste vérifiable

Après cet arrêt, j’ai suivi un [plan descriptif séparé](APRES.md). J’ai regardé les dix occurrences rares et les quatre exemples de comparaison retenus par une règle mécanique. Les deux transcriptions s’accordent localement sur les dix, malgré trois décalages de rang. [Le relevé](resultats/matches.csv) conserve aussi les cas sans forme correspondante dans l’échantillon. Ces absences ne s’étendent pas au reste du livre.

Pour trancher, une paire répétée dans **deux copies reconnaissables du même passage** aurait bien plus de poids que deux groupes choisis pour leur ressemblance. Une piste historique donne parfois un tel témoin à l’intérieur d’un seul volume. Au bas de [Munich Cgm 730, f85v](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00110714_00176/full/920,/0/default.jpg), une petite inscription semble annoncer les premiers mots du [feuillet suivant](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00110714_00177/full/920,/0/default.jpg). Il faut chercher la fonction par sa position et son rôle dans la fabrication du livre avant de comparer les graphies.
