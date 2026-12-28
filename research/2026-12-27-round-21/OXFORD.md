# Oxford · que disent les renvois 89 et 95 ?

**Le même renvoi est lisible sur les deux planches.** Dans le Canon. Misc. 408 de la Bodleian, le [f. 41r, no 89](https://iiif.bodleian.ox.ac.uk/iiif/image/43f0378e-2667-4e3e-b3e0-b1e8f20e00ad/full/2200,/0/default.jpg) et le [f. 44r, no 95](https://iiif.bodleian.ox.ac.uk/iiif/image/6c1f7b90-86e3-493e-9f8a-26bfc366f918/full/2200,/0/default.jpg) montrent chacun une forme abrégée que nous développons en *CX a tergo*, soit le verso du feuillet 110 de la numérotation du renvoi. Les lectures ne permettent pas de ranger les deux notices l'une par rapport à l'autre, ni de dire ce qui se trouve sur la page désignée.

Cette note répond à [Valery35](https://github.com/alxbouchard/voynich-research/issues/77#issuecomment-8134431898) après la clôture des comparaisons. Les neuf images appartenaient déjà au corpus de l'étude 90. Le coordinateur connaissait l'hypothèse. Les lecteurs n'ont reçu que des détails sans le numéro de l'article, le nom de la plante, l'ordre physique ou la question sur 89 et 95. Il s'agit d'une contre-lecture documentaire par des instances d'IA de même famille. La fenêtre 88–96 reste hors évaluation.

## Deux résolutions, quatre lecteurs

| Largeur du cliché | Accords certains sur le nombre | Accord sur la présence d'un groupe supplémentaire | Développement du groupe |
|---|---:|---:|---|
| 512 px, [A](data/oxford_small_a.csv) et [B](data/oxford_small_b.csv) | 6/11 | 11/11 | Incertain |
| 2 200 px, [A](data/oxford_high_a.csv) et [B](data/oxford_high_b.csv) | 11/11 | 11/11 | *a tergo* proposé sur les 5 groupes par les deux lecteurs |

[Décision préalable](OXFORD-AVANT.md) · [résultat initial](OXFORD-512.md) · [empreintes des vignettes](data/oxford_archive.csv). Au premier passage A hésite sur 95, B sur 89. Chaque hésitation empêche une conclusion commune. Au second passage, deux autres lecteurs ont reçu les mêmes onze fenêtres, avec les bornes multipliées par 2 200/512 et arrondies au pixel le plus proche, sans déplacement. Images présentées en 540 × 210 px, rééchantillonnage Lanczos. Ordres tirés avec Random.shuffle de Python sur les champs 1 à 11, graines 521 et 529, puis 522 et 530. Les coordonnées et les identifiants de feuillets ont été réintroduits après lecture. Le changement simultané de lecteurs et de résolution interdit d'attribuer le gain à la résolution seule.

| Champ | Face de la planche | Contexte rétabli | Lecture normalisée |
|---:|---|---|---|
| 1 | [40v](https://iiif.bodleian.ox.ac.uk/iiif/image/0c127acb-9523-4195-978d-870273cc1584/full/2200,/0/default.jpg) | 88 | CX, *a tergo* |
| 2 | [41r](https://iiif.bodleian.ox.ac.uk/iiif/image/43f0378e-2667-4e3e-b3e0-b1e8f20e00ad/full/2200,/0/default.jpg) | 89, Rondella | **CX, *a tergo*** |
| 3 | [41v](https://iiif.bodleian.ox.ac.uk/iiif/image/097545d7-9ef6-4644-aba9-7ed9e011f16a/full/2200,/0/default.jpg) | légende du haut, proche de Granellaria | CX, *a tergo* |
| 4 | [41v](https://iiif.bodleian.ox.ac.uk/iiif/image/097545d7-9ef6-4644-aba9-7ed9e011f16a/full/2200,/0/default.jpg) | renvoi à droite, association à 90 incertaine | CXI |
| 5 | [42r](https://iiif.bodleian.ox.ac.uk/iiif/image/7e747b80-0aff-4629-bfb5-5ca2ed9e9cc8/full/2200,/0/default.jpg) | 91 | CXI |
| 6 | [42v](https://iiif.bodleian.ox.ac.uk/iiif/image/b227e441-35f9-4f63-a6f3-aa1aa02f0117/full/2200,/0/default.jpg) | 92 | CXI |
| 7 | [43r](https://iiif.bodleian.ox.ac.uk/iiif/image/cec6b347-8177-46a7-a6ac-c3d7eaf30bb7/full/2200,/0/default.jpg) | 93, en haut | CXI |
| 8 | [43r](https://iiif.bodleian.ox.ac.uk/iiif/image/cec6b347-8177-46a7-a6ac-c3d7eaf30bb7/full/2200,/0/default.jpg) | *Lunaria*, en bas | **CXL, *a tergo*** |
| 9 | [43v](https://iiif.bodleian.ox.ac.uk/iiif/image/3bea53de-bac1-4ac2-b776-2ce47c055a8e/full/2200,/0/default.jpg) | 94 | CXI |
| 10 | [44r](https://iiif.bodleian.ox.ac.uk/iiif/image/6c1f7b90-86e3-493e-9f8a-26bfc366f918/full/2200,/0/default.jpg) | 95, Granellaria | **CX, *a tergo*** |
| 11 | [44v](https://iiif.bodleian.ox.ac.uk/iiif/image/7db00c9c-d7dd-4b6a-ac19-d536d3315635/full/2200,/0/default.jpg) | 96 | CXI |

Le dernier jambage de *Cxj* est normalisé en I. L'absence d'un qualificatif dans la fenêtre est rapportée comme telle. Les graphies des noms sont indicatives. Les [anciens relevés A](../2026-12-14-manuscrits-apparentes/lectures/ox-a.csv) et [B](../2026-12-14-manuscrits-apparentes/lectures/ox-b.csv) hésitaient déjà sur 90. Ils emploient aussi la lecture *Gramellaria*. Le nom ressemblant au f. 41v mérite d'être signalé. Cela ne donne pas deux occurrences certaines du nombre 95.

**Deux des neuf faces portent deux adresses différentes.** Les entrées numérotées 91 à 94 appuient le passage à CXI. La formule « tous les renvois intermédiaires portent CXI » serait fausse. Prendre une seule lecture par image supprimerait notamment *Lunaria* et son 140 verso.

## Une difficulté analogue à Florence

Le [dessin de 89](https://improntedigitali.unifi.it/iiif-server/6e41f672-cfca-457d-a28b-0b31d2eb6623/full/1450,/0/default.jpg) et la [rubrique de 89](https://improntedigitali.unifi.it/iiif-server/509e5444-b3ad-43c0-bafe-4691b96cdb78/full/1450,/0/default.jpg) concordent. Pour le [dessin de 95](https://improntedigitali.unifi.it/iiif-server/1f9408cf-a14e-4417-816f-f4f8666e3297/full/1450,/0/default.jpg), le premier relevé donne 64r et la découpe masquée donne 63r. La seconde s'accorde avec l'ancienne cote du [recto moderne 64](https://improntedigitali.unifi.it/iiif-server/509e5444-b3ad-43c0-bafe-4691b96cdb78/full/1450,/0/default.jpg), où le titre de Granellaria suit 89. Le [recto suivant](https://improntedigitali.unifi.it/iiif-server/7d31d978-cd16-4f5e-ae68-b9b763ba4a56/full/1450,/0/default.jpg) porte toutefois un numéro ambigu à côté de Gratilia, lu « 95? » et « 95 » lors de l'étude 90. [Le raccord strict](data/florence_join.csv) ne donne donc pas de cible unique à 95. Nous conservons cet échec d'identification. Le contraste I098–I099 de [Pavie](discordant.csv) concerne 89 et 90 dans l'ordre des dessins, sans crédit pour 95. Il était déjà exposé.

## Témoin négatif plus difficile pour un futur essai de silhouettes

Fixer avant l'essai l'unité « dessin et légende locale », les zones autorisées et les cas à plusieurs sujets. Cacher adresse, titre, rang, texte voisin et mise en page. Déterminer la vérité à partir des titres lisibles dans chaque témoin, sans les communiquer au lecteur. Puis dissocier deux questions.

1. **L'image identifie-t-elle la notice ?** Brouiller uniquement les identités des notices qui commencent sur la **même face de destination** dans le second livre. Ce faux appariement préserve exactement le succès par page et détruit l'identité. Sur les groupes de taille k supérieure à un, une permutation uniforme laisse en moyenne une identité juste par groupe, soit 1/k par dessin dans un groupe complet. Comparer aux permutations complètes, y compris les points fixes. Une face avec un seul candidat est sans information pour ce test. Donner séparément le taux d'identité exacte, le taux de bonne face et les abstentions.
2. **L'image aide-t-elle à retrouver la page ?** Le premier brouillage est incapable de trancher cette question. Construire le second témoin avec des candidats voisins dans l'ordre et semblables par la forme, situés sur des faces différentes. Choisir à l'avance les critères de ressemblance et la fenêtre de rang. Comparer à l'ordre seul, surtout aux endroits où les témoins divergent. Séparer les faces à une seule plante de celles qui en portent plusieurs. En l'absence d'assez de groupes, conclure à l'insuffisance.

Ce sont des propositions de contrôle. Aucune expérience de reconnaissance de silhouettes n'a été menée ici. Aucun feuillet de destination d'Oxford n'a été utilisé pour cette note.
