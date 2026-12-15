# Vérifications décidées après le résultat

Les [deux résultats principaux](resultats/summary.csv) sont connus depuis le commit [d960d54](https://github.com/alxbouchard/voynich-research/commit/d960d54). Les analyses ci-dessous dépendent de ce constat. Elles portent sur les **mêmes** images. Il n’y aura pas de nouvel essai sur ces pages pour remplacer une décision initiale.

## 1. Lecture de l’image

Treize boîtes dépassent 109 pixels en hauteur. En montrer chacune avec son voisinage et signaler les problèmes de rattachement. Sur les 949 sites, retenir en outre l’information de la seconde transcription IT lorsque la segmentation de la ligne peut être alignée sans équivoque. Exiger la même suite de groupes et la même lettre haute pour un contrôle restrictif. Dire combien restent. Une seconde édition n’est pas une seconde photographie.

## 2. Mesure du tracé

Il y a 75 lignes où un même `k` est présent sous la ligne et après sa fin, 38 pour `t`, 16 pour `p` et une seule pour `f`. Le `k` et le `t` ont deux montants. Ils se prêtent à une mesure de la hauteur de leur traverse. Elle est moins sensible au rattachement de la boucle supérieure ou à un bout de queue dans le rectangle. En reprenant les principes d’[ancrage de l’étude 89](../2026-12-14-gestes-du-scribe/anchors.py), calculer la hauteur du trait d’encre horizontal qui relie les deux montants au-dessus du corps des petites lettres. Utiliser le centre **horizontal** de la carte et les **autres petites lettres** de la ligne pour le repérage. Le programme n’a accès ni aux bords verticaux ni au centre vertical de la grande lettre, ni à la présence de blanc au-dessus. Chercher dans une même fenêtre de taille constante. Exprimer le résultat en pixels et en unités du corps des petites lettres locales.

Prévoir un contrôle sur tracés de construction connue. Garder la même lettre, la faire grandir verticalement de 20 % en contrôlant aussi l’échelle horizontale. Il faut retrouver la direction sur au moins 85 % de 100 paires ou plus, abstentions comprises, et une médiane entre 1,12 et 1,28. Tester aussi des bandes de bruit et de l’encre voisine au-dessus en laissant les dimensions inchangées. Le changement médian imputable à cet ajout doit rester au-dessous de 5 % en valeur absolue. Toujours comparer ensuite sur les scans bruts et sur les mêmes scans étirés. Une image dilatée déplace aussi les traits de la ligne voisine. Exiger 75 % de déplacements positifs sur toutes les cibles réelles et une médiane entre 1,12 et 1,28. Si ces exigences échouent, ne pas donner de portée à cette mesure. Montrer une sélection systématique de repères sur les scans.

Pour chaque lettre `k` et `t` de chaque ligne et de chaque côté, prendre la médiane des hauteurs éligibles. Faire le quotient dégagé / couvert pour la même lettre sur la même ligne et prendre la médiane de ces quotients. Donner les deux effectifs et les deux résultats, ainsi que la hauteur du corps des lettres voisines. Il s’agit d’un contrôle de sensibilité à la mesure, confondu avec la position horizontale. Pour séparer ces facteurs, donner aussi la statistique d’origine restreinte aux `k t` avec les deux nouvelles mesures. Une absence de recoupement avec les hauteurs initiales doit rester visible.

## 3. La bonne limite est-elle particulière ?

Un paragraphe de plus peut affecter le précédent, ou la page peut simplement se resserrer au fil des lignes. Décaler la limite d’un paragraphe examiné sur la même face, vers le haut et le bas, circulairement afin de conserver toutes les observations. Faire également le contrôle sans bouclage sur les emplacements communs. Montrer la taille du signal déplacé. Énumérer les contributions par page et montrer ce que donnent les mêmes positions après retrait des mesures les plus grandes (plus de 109 pixels). Ces contrôles ont été décidés après observation. Il ne s’agit pas d’une réserve aveugle.

La question de la **valeur** des lettres reste distincte. Le choix entre un style de plume, un mot différent, une position ajustée ou une écriture alternative nécessite des prédictions supplémentaires.
