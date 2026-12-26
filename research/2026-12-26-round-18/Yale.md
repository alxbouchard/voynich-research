# Yale · Ce que l’on voit, ce que l’on suppose

Une petite tache au centre d’une étoile et une étoile lavée de jaune à travers plusieurs rayons peuvent toutes deux être décrites comme jaunes. Cette différence change profondément le test. Voir par exemple les détails du [recto](https://collections.library.yale.edu/iiif/2/1006206/1177,297,164,164/full/0/default.jpg) et du [verso](https://collections.library.yale.edu/iiif/2/1006207/1466,312,164,164/full/0/default.jpg) de f. 73. La [notice de Yale](https://collections.library.yale.edu/catalog/2002046) permet d’ouvrir les pages entières.

## Un registre et un nouveau relevé

1. [Inventaire extérieur](https://end.rito.one/solved/figures.html). Le fichier déjà cité par [l’étude 113](../2026-12-14-cinq-figures/RAPPORT.md) distingue 299 personnes. Une ligne de 29 pour les Poissons, une place libre. J’ai réparti les 78 descriptions distinctes du traitement des étoiles avant le calcul par signe. La catégorie du lavis inclut des désignations générales du jaune. Voir les [comptes](end_summary.csv) et le [code](end_counts.py). En libérant les observations de faible confiance, les coûts minimaux contre la famille imprimée deviennent 83 pour les rayons, 86 pour le jaune même ponctuel et 67 pour les récipients.
2. [Relevé sur huit images](scans.csv). J’ai recherché les emplacements des étoiles, avec des répétitions de panneaux sur certaines images. Sur une grille réduite et contrastée, j’ai pointé 297 emplacements possibles puis extrait sur les photos de départ des [carrés de 164 pixels](releve.csv). Les 4 emplacements des emblèmes centraux restent à part. Les 293 autres incluent des marques peu sûres, avec sept places laissées vides jusqu’à 300. **293 n’est donc ni un recensement des personnages ni la preuve qu’il manque sept étoiles.** Les identifiants des deux inventaires ne coïncident pas.
3. [Classement](AVANT_RELECTURE.md). Cartes mélangées, sans étiquette ajoutée, sans correction colorimétrique. J’avais déjà vu les mêmes dessins. Mes classements sur les photographies et ceux que j’ai tirés des descriptions reposent sur le même jugement. Il n’y a pas de second lecteur indépendant. À titre de diagnostic, aux Poissons, le premier classement des descriptions donne 29 lavis présumés. Les photos suggèrent surtout des points, vingt dans la seule catégorie P. L’écart empêche d’utiliser le premier compte comme mesure de peinture sur les rayons.
4. [Cas litigieux](https://collections.library.yale.edu/iiif/2/1006207/895,2024,410,410/full/0/default.jpg). Sous un bras, 12o11 peut être une traînée. La version « cartes » conserve P. Le bilan libère cette position en U. [Zone verte 12i03](https://collections.library.yale.edu/iiif/2/1006207/1970,1306,408,408/full/0/default.jpg), classement incertain. Sur les 297 cartes initiales, 30 W, 127 P, 18 C, 42 N, 80 U, y compris 1 W, 2 P et 1 N au centre des emblèmes.
5. [Récipients](recipients.csv). Sélection de 78 zones avec un récipient ou une limite possible. Seuls les personnages que je vois à l’intérieur imposent un minimum, 30 au Bélier, 13 au Taureau et 19 aux Poissons. Toutes les autres places sont libres. Je ne donne aucun sens médical ou lexical à ces formes.

## Combien de décisions faudrait-il changer ?

W = lavis apparent sur plusieurs rayons, P = point coloré au centre, C = centre net et rayons incertains, N = sans jaune apparent, U = indécidable. Les places non repérées comptent comme U. D’où les bornes W à 30 − P − N pour les rayons et W + P + C à 30 − N pour le critère large. La dernière colonne prend l’intervalle couvrant les nombres du relevé photographique et de l’inventaire à incertitude élargie, puis l’élargit encore d’une unité par étoile centrale. Cette opération sur les **totaux** ne libère pas chaque désaccord individuel. Elle n’est pas un intervalle statistique.

| Signe | Repère de 1485 | Imprimés | Rayons sur photo, revue | Avec le point | Rayons, plage élargie |
|---|---:|---:|---:|---:|---:|
| Bélier | 14 | 14 | 2–9 | 12–17 | 2–9 |
| Taureau | 15 | 15 | 0–9 | 21–28 | 0–9 |
| Gémeaux | 15 | 15 | 2–12 | 15–22 | 2–22 |
| Cancer | 20 | 20 | 0–8 | 21–29 | 0–9 |
| Lion | 5 | 5 | 0–9 | 21–29 | 0–9 |
| Vierge | 9 | 9 | 0–22 | 0–22 | 0–23 |
| Balance | 19 | 19 | 6–25 | 11–25 | 6–30 |
| Scorpion | 11 | 11–13 | 18–30 | 22–30 | 17–30 |
| Sagittaire | 23 | 20–23 | 1–4 | 27–30 | 1–11 |
| Poissons | 13 | 13 | 0–7 | 21–27 | 0–30 |

[Comptes initiaux](totaux.csv) · [Intervalles et distances](ecarts.csv) · [Sommes et variantes](souplesse.csv). Les écarts sont des différences de comptes. Si les intervalles se croisent, le coût est nul. Sinon il faut combler au minimum l’espace entre eux. On peut changer de témoin à chaque signe et même admettre les nombres intermédiaires. Ce privilège est volontairement plus souple que n’importe quel imprimé réel.

| Mode de comptage | Rayons | Tout jaune | Récipients |
|---|---:|---:|---:|
| Cartes initiales contre Venise 1485 | 59 | 47 | 48 |
| Après retour au contexte contre 1485 | 58 | 46 | 48 |
| Après retour au contexte contre les variantes imprimées | 53 | 44 | 48 |
| Plages élargies contre les variantes imprimées | **35** | **37** | **48** |

Les 35 se vérifient en prenant 5 au Bélier, 6 au Taureau, 11 au Cancer, 4 au Scorpion et 9 au Sagittaire. Les deux autres totaux du calcul le plus indulgent se contrôlent de la même manière dans les lignes « hull_review, envelope ». Il faudrait retrancher encore au moins **25, 27 ou 38** unités pour seulement atteindre dix, même sans exiger que chaque signe soit à trois ou moins. Le seuil est un choix de travail pour la copie directe. Il ne mesure aucune probabilité.

## Vérifier le feuillet 73 autrement

Les [vues de Jason Davies](https://www.jasondavies.com/voynich/#f73r/0.5/0.5/2.00) et les photos retenues de Yale présentent la même page avec une échelle et un rendu différents. Les 60 positions recalées comprennent un motif central au Scorpion. [Second relevé](f73_old.csv) et [accords sur 59 positions périphériques](accord.csv). Pour les rayons, 15 W/W en Scorpion et 18 P/P en Sagittaire. Tout autre emplacement, y compris le trentième non localisé du Sagittaire, reste libre. Le numéro 12o08 passe de P à W, le 12r04 de W à U. Ces changements expliquent pourquoi je distingue les deux décomptes. La borne 0–12 du seul rapprochement des photos diffère du 1–11 calculé plus haut avec l’inventaire. Aucune correction de pigment ni datation de la peinture n’en découle.

## Si toutes les étiquettes de signes changeaient de place

Le [cas de Ratisbonne](RATISBONNE.md) motive ce diagnostic après coup. Pour les rayons en relecture contre 1485, le coût passe de 58 à 39 après l’échange de Scorpion et Sagittaire, puis à 24 si tous les noms sont libres. Avec les plages les plus permissives, il passe de 35 à 22 puis à 9, avec une erreur maximale de 5 pour cette dernière solution. Le total 9 serait admissible à lui seul.

**Preuve par dénombrement.** Bélier, Taureau, Cancer et Lion ont chacun au plus neuf étoiles aux rayons teintés dans la plage élargie. Pour rester à trois d’écart, ces quatre groupes demandent quatre signes distincts ayant douze degrés lumineux ou moins. Les imprimés en offrent seulement trois, Lion, Vierge et Scorpion. Il en manque un. L’argument s’applique à ce jeu de tables et à ces lectures. La variante manuscrite du Taureau à onze suffit à retirer cette preuve courte pour une famille élargie. Aucune famille artificielle mélangeant ces manuscrits n’a été validée.

Le contrôle informatique par [affectation](permutations.csv) et le second calcul par [énumération](exhaustive.py) vérifient les deux limites. Les 3 628 800 permutations ne sont pas autant d’expériences indépendantes. Ni l’ordre matériel des feuillets ni un sens de lecture des cercles ne sont déduits de ce calcul.
