# Round 10 · Y avait-il la place pour un grand signe après le dessin ?

**La position du signe est remarquable. La cause reste ouverte.** Dans 263 lignes où deux transcriptions concordent, les quatre formes notées `k`, `t`, `p` et `f` en EVA ouvrent 29 fois le deuxième groupe après une interruption et jamais le premier. J’ai testé une explication simple. À la reprise, le haut d’un de ces signes aurait-il nécessairement heurté le dessin ou la ligne du dessus ?

[Note illustrée, 2 pages](Voynich-Round-10-2026-12-20.pdf) · [English summary](SUMMARY_EN.md) · [Méthode et reproduction](METHODS_EN.md) · [Registre des 13 examens](results/cases.csv) · [Verdict chiffré](results/verdict.json) · [Sources](ORIGINS.md)

## Trois images qui expliquent le résultat

| [f2r, ligne 10](https://collections.library.yale.edu/iiif/2/1006078/full/full/0/default.jpg) | [f27r, ligne 8](https://collections.library.yale.edu/iiif/2/1006126/full/full/0/default.jpg) | [f30r, ligne 10](https://collections.library.yale.edu/iiif/2/1006132/full/full/0/default.jpg) |
|---|---|---|
| ![Le signe passe à côté de la tige](figures/f2r.10.w6.png) | ![Le signe rencontre le texte et du pigment](figures/f27r.8.w7.png) | ![Le masque du signe est douteux](figures/f30r.10.w5.png) |
| **Passage retenu.** La tige reste à gauche des deux silhouettes essayées. | **Contact.** Le premier signe emprunté heurte encore 177 pixels au décalage le plus favorable. | **Exemple écarté.** L’espace semble libre, mais le masque du signe emprunté prend aussi un morceau de la ligne du dessus. |

Schémas calculés à partir des photos de Yale et de la carte de Ryan Allen, CC BY 4.0. Le gris indique le groupe retiré. Le bleu montre le haut de l’initiale empruntée, le contour fin l’ensemble de ses positions ordinaires et le rouge le contact au centre. Les trois signes viennent respectivement de `f2r.9.w2`, `f27r.9.w2` et `f30r.9.w4`. Cliquer sur les folios pour consulter les originaux. Les [coordonnées](results/cases.csv) permettent de retrouver les emplacements exacts.

## Ce qui est établi

Le signalement de [BTTP1605, relayé dans la fiche 23](https://github.com/alxbouchard/voynich-research/issues/23), mérite crédit. [MarcoP avait déjà formulé l’observation générale en 2019](https://www.voynich.ninja/thread-2945.html) et [discuté certaines formes fréquentes](https://www.voynich.ninja/thread-2945-page-2.html). La priorité du décompte précis reste ouverte. La contribution du présent travail est le test de la place disponible au-dessus du premier groupe.

L’[audit antérieur](https://github.com/alxbouchard/voynich-research/issues/23#issuecomment-7885570835) distingue les interruptions, les lignes et les débuts illisibles. Les deux cas de début de paragraphe, f28v.7 et f40r.8, sortent du périmètre. Le [décompte resserré](results/initials.csv) exige une seule interruption hors ouverture de paragraphe et l’accord des deux premiers groupes lisibles dans ZL3b et IT2a au même numéro de ligne.

| Sélection emboîtée | Lignes | Début du 1er | Début du 2e | Présence dans le 1er | Présence dans le 2e |
|---|---:|---:|---:|---:|---:|
| Concordance entre éditions | 263 | 0 | 29 | 120 | 126 |
| Repères de l’herbier | 137 | 0 | 20 | 62 | 71 |
| Reprises réservées pour le test | 82 | 0 | 11 | 37 | 41 |
| Reprises mesurables | 62 | 0 | 7 | 28 | 27 |

Ces colonnes comptent la présence d’au moins une des quatre lettres de transcription. Un signe composé peut contenir une de ces lettres. Deux transcriptions des mêmes dessins ne constituent pas deux expériences indépendantes. Dans cet échantillon, le premier groupe peut donc contenir ces formes. C’est leur absence **au tout début** qui demande une explication.

## Ce que montrent les superpositions

Les [137 repères](reperes.csv) concernent 56 panneaux sur 29 bifeuillets. Un bifeuillet est une feuille pliée qui relie deux feuillets du livre. J’ai réservé des bifeuillets entiers. Six pour la mise au point, six pour les témoins et dix-sept pour l’évaluation géométrique. La distribution des initiales était connue. La mesure de superposition restait à faire. Les 126 autres lignes concordantes sont hors de cet inventaire.

- **Témoins.** Après masquage de 53 grandes initiales existantes, au moins une autre initiale passe dans 35 cas et toutes passent dans 20. Sur 54 passages libres traversés ensuite par un trait artificiel, 43 deviennent des contacts et 11 restent incertains. Aucun ne reste libre. Un trait placé tout près sans croisement conserve les 54 passages libres. Ces traits artificiels sont plus nets que certaines encres anciennes.
- **Masquage.** Les 91 lectures témoins ont franchi le seuil prévu. Les 104 environnements et 189 initiales ont été classés sur des vues mélangées avant consultation de leurs identifiants et des résultats. Le dessin voisin était visible dans 59 des 62 reprises, avec trois cas douteux. Aucune des 62 initiales n’a été classée comme grande forme autonome. Cette lecture a été faite en interne par la même IA.
- **Pertes.** Parmi les 82 reprises, neuf n’ont pas de ligne de base fiable, sept n’ont pas de correspondance exploitable dans la carte, trois manquent de signe comparable et une diverge dans la lecture. Restent 62 positions sur 29 panneaux et 15 bifeuillets, dont 48 attribuées au groupe A et 14 au groupe B.
- **Mesure.** Pour chaque position, on transporte à taille réelle le haut d’une à trois initiales du même panneau. Leur choix précède le calcul des contacts. Le bord d’encre gauche et la ligne de base fixent l’emplacement. Les décalages de ±4 et ±6 pixels servent à vérifier la stabilité. Un passage libre exige zéro collision à chacun des 117 décalages pour chaque signe. Un contact exige au moins 12 pixels et au moins 2,5 % du haut de chaque signe à chacun des décalages.

| Position | Libre | Incertaine | Contact | Total |
|---|---:|---:|---:|---:|
| Ensemble des reprises mesurables | 16 | 43 | 3 | 62 |
| Dont reprises appariées | 11 | 28 | 3 | 42 |
| Positions ordinaires appariées | 6 | 36 | 0 | 42 |

Sur les 16 passages libres, 11 résistent à des décalages élargis, 4 au réglage plus sensible et 3 aux deux. Dix disposent d’au moins deux signes, résistent aux décalages élargis et remplissent les critères visuels masqués. Ils couvrent **cinq bifeuillets**. Les [dix examens détaillés](results/visual_review.csv) écartent sept cas à cause de tracés tronqués, de marques pâles ou de masques qui emportent un trait voisin. Ces réserves ne changent aucun classement numérique. Même des contours incomplets peuvent donner une fausse impression d’espace.

## Pourquoi je m’arrête

**Trois exemples restent plausibles.** f2r.10, f7r.7 et f7r.9 proviennent tous du **même bifeuillet A2**. Les deux lignes de f7r réutilisent les mêmes signes. Les cinq silhouettes distinctes retenues sont toutes notées `k`. Seul f2r.10 conserve le passage libre au réglage sensible. Le [protocole fixé avant les témoins](PROTOCOL.md) exigeait quatre bifeuillets distincts, dont deux au réglage sensible, et au moins trois après le retrait de n’importe lequel. Ici, retirer A2 ne laisse aucun exemple.

**L’explication par une forte obstruction échoue aussi à convaincre.** Les trois contacts sont près de la ligne supérieure. À f27r.8, un peu de pigment intervient également. Ils représentent 3/62 des reprises mesurables, loin de la moitié exigée. Sur 42 paires, la différence moyenne entre les taux de contact, en donnant le même poids à chaque bifeuillet, est de +4,67 points. Trois bifeuillets présentent un écart positif et douze sont à égalité. Le test des signes unilatéral donne p = 0,125. Il fallait au moins sept écarts, une moyenne d’au moins 20 points et p ≤ 0,01. Les cas incertains restent dans les dénominateurs. Ce résultat laisse ouverte la possibilité d’un effet plus faible.

Je conserve la régularité de position et les trois exemples locaux. Je **suspends le jugement sur la cause**. La prudence du scribe, ses habitudes graphiques, le choix de l’emplacement et la segmentation du texte peuvent encore intervenir ensemble. On ignore aussi si le dessin avait déjà sa forme actuelle. Le test porte sur le haut d’une initiale, sans garantie sur la place d’un groupe entier. Aucun mot n’a reçu de sens vérifié.

Le progrès utile serait un tracé indépendant des silhouettes et des traits pâles sur d’autres bifeuillets, avec des critères fixés avant de voir les résultats. Les 13 cas examinés peuvent aider à vérifier le matériel. Ils sont désormais connus. Je n’ajuste aucun seuil sur eux.

## Vérifier le dossier

Après extraction du [kit](../../sources/README.md#round-10) ou depuis ce dossier dans le dépôt, le contrôle des registres utilise uniquement Python 3.10 ou plus récent.

```sh
python3 -I -B verify.py
```

La [reproduction sur les scans](METHODS_EN.md#replay) nécessite le dépôt, les 56 JPEG d’origine et la version précise de la carte des signes. Le [relevé des fichiers](MANIFEST.sha256) et les [crédits](ORIGINS.md) accompagnent les programmes. Une réexécution peut retrouver les mesures. Elle réemploie les mêmes décisions visuelles.
