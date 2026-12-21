# Une lettre, deux plis et deux paires de traces

## Question

Une tache que l’on peut amener sur une autre par transparence ne la touche pas forcément. Un autre pan de la feuille peut s’interposer. J’ai donc séparé trois questions sur la lettre de Marci à Kircher, conservée à part à Yale sous la cote **Beinecke MS 408A**.

1. Les marques 1 et 2, puis 3 et 4, se rapprochent-elles quand on utilise les plis réellement visibles sur la feuille ?
2. Les faces tachées peuvent-elles se toucher **en même temps** ?
3. Les irrégularités de deux dépôts sont-elles assez complémentaires pour reconnaître un arrachement ?

La reconstruction, les numéros et la proposition de deux points de fixation viennent d’**Andrew Steckley**, [*The Marci Letter Reconsidered*](https://quantumlynxresearch.com/research/marci-letter-reconsidered), [figures 2 et 4](https://quantumlynxresearch.com/research/marci-letter-reconsidered/pdf) et [carte annotée](https://quantumlynxresearch.com/static/marci-letter-map/index.html). C’est une hypothèse de recherche, accompagnée de [réserves des lecteurs publiées par l’auteur](https://quantumlynxresearch.com/articles/marci_reconsidered_peer_reviews). L’apport de cette vérification est de mesurer sur plusieurs clichés, de compter les couches de papier et de mettre en échec un critère de correspondance plus exigeant. Les images étaient connues lors de la conception. Il n’y a ni échantillon indépendant ni certitude sur la composition des traces.

## Où regarder

Sur le [recto de Yale](https://collections.library.yale.edu/iiif/2/1170955/full/1200,/0/default.jpg), deux dépôts rouges se voient tout en haut. Le pli vertical de droite **V2** sépare ces deux marques. À gauche, **V1** borde une languette étroite. Sur le [verso](https://collections.library.yale.edu/iiif/2/15754261/full/1200,/0/default.jpg) le côté droit du recto se retrouve à gauche de l’écran. Les marques 3 et 4 sont près du bas, sous le pli transversal **H4**. Les numéros continuent de désigner les mêmes points physiques quand on retourne la feuille.

Les photographies de [Yale, objet 2041454](https://collections.library.yale.edu/catalog/2041454) et celles de la [séance d’Andrew Steckley](https://quantumlynxresearch.com/static/marci-beinecke-session/index.html) représentent **une seule lettre**. Les mesures ont été répétées sous trois éclairages ou prises de vue. Il n’y a pas trois lettres concordantes.

## Première réponse — Les centres arrivent à moins de 1,1 mm

Les axes sont ajustés sur la trace des plis, sans utiliser comme axe le milieu des deux marques. J’ai repéré les centres à la main. Les distances ci-dessous sont des résultats de calcul en millimètres, arrondis au centième pour contrôler la reproduction numérique. La précision physique est sensiblement moindre.

| Clichés, recto puis verso | 1 vers 2 en rabattant V2 | 3 vers 4, simple projection par V2 | 3 vers 4 avec H4 puis V2 |
|---|---:|---:|---:|
| Yale 1170955 et 15754261 | 0,50 | 0,93 | 0,37 |
| Steckley 0009 et 0017, lumière réfléchie | 0,52 | 0,28 | 1,04 |
| Steckley 0047 et 0051, lumière transmise | 0,34 | 0,78 | 0,40 |

La colonne centrale montre pourquoi une superposition sur écran ne suffit pas. Sur le cliché 0017, elle est même meilleure que le résultat avec deux plis.

* Les mauvaises paires 1–6 et 3–8 donnent au moins **23,6 mm**, bien au-delà du diamètre de comparaison de 14 mm. Replier 4 sur 8 par H4 seul laisse au moins 24,7 mm. H2 échoue également. V1 laisse les deux centres du même côté. Sa réflexion mathématique hors de la feuille ne correspond à aucun pliage possible de cette paire.
* Un décalage de chaque axe de ±1 mm dans notre grille donne au pire **2,72 mm**. Si l’on ajoute une incertitude de position de 0,5 mm par centre dans le sens défavorable, la borne atteint 3,72 mm. Avec 1 mm par centre, elle atteint 4,72 mm. Le critère fin de 3,5 mm ne résiste donc pas à toutes ces incertitudes, même si un fort recouvrement reste plausible. Le modèle ne tient compte ni du gauchissement ni d’une évolution locale du pli.
* Les repères de contrôle artificiels donnent 0 mm pour des taches conçues pour coïncider et 20 mm pour un déplacement connu de 20 mm. Ce contrôle vérifie la formule. Il ne valide pas la lecture humaine des centres.

## Deuxième réponse — L’ordre compte

Poser la lettre texte vers soi. Remonter la bande du bas sur le texte le long de H4. Rabattre ensuite le pan droit sur l’ensemble le long de V2. Les deux marques du haut se font alors face, et celles du bas aussi. Dans la bande basse, **les deux versos marqués se retrouvent entre les deux couches médianes**.

| Premier mouvement | Second mouvement | Contact 1–2 | Contact 3–4 |
|---|---|---|---|
| H4 sur le texte | V2 sur le texte | oui | oui |
| H4 sur le texte | V2 par-dessous | non | non |
| H4 par-dessous | V2 sur le texte | oui | non |
| H4 par-dessous | V2 par-dessous | non | non |
| V2 sur le texte | H4 dans l’un ou l’autre sens | oui | non |
| V2 par-dessous | H4 dans l’un ou l’autre sens | non | oui |

On peut reproduire la dernière comparaison avec une feuille marquée des deux côtés. [Le calcul des couches](layers.py) inverse l’ordre de chaque pile et les faces de chaque couche mobile à chaque rabattement. Dans **un seul des huit cas**, les deux contacts sont simultanés. Le résultat vaut pour deux rabattements complets des pans indiqués sur une feuille mince. Il ne date pas les plis. D’autres séquences, un geste local, un dépliage intermédiaire ou deux opérations à des dates différentes restent possibles.

### Trois traces encore visibles

Les traces [6](https://quantumlynxresearch.com/static/marci-letter-map/articles/mark-6.md) et [8](https://quantumlynxresearch.com/static/marci-letter-map/articles/marks-7-8.md) longent V2 sur le même pan, à environ 15–16 mm du pli. La différence de distance au pli est de 0,1 à 1,3 mm. Après H4, la trace 8 arrive à la hauteur des traces 3 et 4 à 0,6–1,4 mm près. Elle reste décalée latéralement d’environ 25 mm. Il n’y a donc pas de troisième transfert établi.

**Observation ajoutée après la première mesure.** Le contour incomplet de la marque verte 7 près de la déchirure donne un centre approximatif à 21 mm de V1. Après les deux mouvements, 7 et 8 restent visibles du côté supérieur de la pile, sur des pans distincts. Leurs centres estimés sont décalés de 0 à 0,5 mm dans la direction perpendiculaire à H4 et séparés latéralement d’environ **100 à 101 mm**. Cette disposition est facile à vérifier sur une maquette. Elle ne démontre ni un espacement intentionnel ni l’utilisation d’un même outil. La déchirure et le retournement de la languette empêchent de placer la marque 5 avec la même assurance. Je ne reconstruis donc pas un rectangle à quatre points.

## Troisième réponse — Un indice visuel qui résiste mal au changement de position

D’après la [proposition sur les marques 1 et 2](https://quantumlynxresearch.com/static/marci-letter-map/articles/mark_1_2.md), des îlots restés d’un côté pourraient correspondre à des vides de l’autre. Le calcul cherche donc une corrélation **négative** dans un disque intérieur de 5 mm de rayon. Il compare 16 orientations à la même position prédite par le pli, puis leur accorde exactement la même liberté de glisser de 2 mm.

| Cliché | Miroir prévu, position fixe | Meilleur miroir prévu avec glissement | Meilleure orientation concurrente avec glissement | Rang du miroir après glissement |
|---|---:|---:|---:|---:|
| Yale | −0,333 | −0,388 | −0,502 | 5/16 |
| 0009 | −0,329 | −0,358 | −0,532 | 5/16 |
| 0047 | −0,502 | −0,523 | −0,482 | 1/16 |

**Sans déplacement, la réflexion prévue arrive première sur les trois clichés.** C’est un indice qui mérite d’être conservé. Dès que l’on autorise le même jeu partout, la rotation de 180° sans réflexion fait mieux sur les deux vues en lumière réfléchie. Sur 0047, l’avance de la bonne orientation n’est que de 0,041. Le minimum demandé était de 0,10, associé à une corrélation au plus égale à −0,40 et à un maximum intérieur, sur Yale et au moins une autre prise. Les rayons de 4 et 6 mm ne sauvent pas la conclusion. Le témoin artificiel complémentaire permet de retrouver le décalage exact. Un simple gradient donne plusieurs solutions et une surface uniforme ne donne aucune corrélation exploitable.

**Verdict.** La géométrie donne un ordre de pliage plausible pour deux contacts simultanés. La forme seule ne suffit pas à établir que deux masses se sont séparées. Restent ouvertes la fonction des marques, la matière, la date, l’identité du volume et la personne qui a manipulé le document. Pour juger du livre, il faut revenir aux [papiers conservés](PAPIER.md) et aux [témoignages historiques](PRESSE.md).

[Cadre des essais](cadre.md) · [Méthodes et commandes](METHODS.md) · [Centres](reperes.csv) · [Axes échantillonnés](plis.csv) · [Toutes les orientations](contact.csv)
