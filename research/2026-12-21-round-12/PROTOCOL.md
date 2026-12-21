# Round 12 / La deuxieme place

21 decembre 2026 UTC. Specification avant les simulations de travail, la calibration finale et les reponses. [Projet initial](plan/PLAN.txt), [choix des sites](plan/METHODE.txt), [ce qui ferait changer la conclusion](DESIGN.txt). Tout le nouveau dossier de recherche est en ASCII.

## Comparaison

On dispose de deux lignes de continuation sans balise de dessin. Dans la premiere, X ouvre la ligne. Dans la seconde, X occupe un rang impair au moins egal a 3. Dans chaque cas Y suit X et est lui-meme suivi d'un groupe. Les deux lignes ont le meme X entier et autant de groupes dans la liste L. On fixe aussi le cahier, la main attribuee, la section, la classe de Currier. L'autre liste, right, fixe a la place de la longueur le nombre de groupes restant apres Y. Voir les [111 paires](plan/output/odd_L.csv) et les [70 controles](plan/output/odd_right.csv). Les listes partagent 60 lignes et 40 sites Y. Les deux editions lisent le meme manuscrit.

Pour la maquette de calibration, tout groupe lisible de rang pair a ete remplace par w avant selection. Les 3 634 positions possibles sont decrites par des adresses, un rang de gauche j commencant a zero, un nombre de groupes n, les balises de l'edition et un entier x arbitraire commun aux occurrences d'un meme X. Les caracteres de Y n'y figurent pas. Aucun choix a partir de sa longueur ou de son initiale. Le test concerne les suites pour lesquelles les deux lectures permettent le meme appariement et le meme nombre de champs.

## Regle de classement

1. Dans M puis T, retirer l'union des lignes et X des deux listes de tous les cahiers. Le compte de controle est 302 lignes et 58 X. En apprentissage, utiliser tous les sites admissibles restants du cahier. L est la position initiale de X, I son autre position. Dans chaque classe, sur une ligne ayant k sites retenus de cette classe, chaque site compte pour 1/k. Une ligne donne donc au plus un vote par classe. M a 98 lignes L et 95 lignes avec au moins un I. T en a 186 et 195.
2. Deux classements separes par edition, soit quatre en tout. Pour chaque initiale litterale a-z de Y, classer selon le rapport des frequences L et I lissees par un demi-vote par lettre dans chaque classe. Le facteur de normalisation des deux classes est constant entre lettres. Les deux effectifs egaux a zero recoivent le meme rapport que tout rapport unitaire avant normalisation. Comparer par produits croises entiers. Aucune categorie rajoutee, aucune fusion apres lecture. Les deux classements principaux sont ajustes avant de noter un seul groupe reserve.
3. Sur le cahier T utiliser uniquement le classement appris sur M, et inversement. Par paire, tirer l'ordre des deux initiales a pile ou face, de facon commune aux deux lectures d'une meme paire. Donner au comparateur seulement ces deux initiales et le classement appris. Il designe la plus caracteristique de L. L'evaluateur connait l'ordre. Une bonne reponse vaut 1, une erreur 0, une egalite 1/2. Ne retirer aucune egalite du denominateur. Publier bonnes reponses, erreurs, egalites, nombre de lettres identiques, score et sorties individuelles si l'application est autorisee.
4. Les 16 paires principales et 10 paires de controle hors M et T ne participent pas a la decision. A titre descriptif on leur presente les deux classements et on ne tranche qu'en cas d'accord strict.
5. Etudes de fragilite. Retirer a tour de role chaque bifeuillet du cahier teste (les deux lignes de la paire comptent pour l'exclusion), chaque X teste, puis chaque bifeuillet du cahier d'apprentissage, en reajustant dans ce dernier cas. Pas de reappariement. Examiner les deux listes. Verifier en plus T sans les 6 sites attribues a la main 2. Ne jamais modifier le classement principal pour remedier a une inversion. La stabilite demandee ci-dessous porte sur les deux listes. Ne pas retenir une convention entre mains si le retrait des six sites en inverse le sens.
6. Permutation par blocs. Dans chaque liste et chaque lecture, grouper les paires par le bifeuillet de la ligne ou X est en tete. Considerer les 2^11 echanges possibles des deux places, avec une meme decision d'echange pour tout le bloc. Les deux cahiers pesent autant. Comparer la moyenne observee au nombre de configurations qui l'egalent ou la depassent. C'est un indicateur de diagnostic conditionnel. Plusieurs bifeuillets temoins peuvent participer a plusieurs blocs. Les 11 decisions ne garantissent pas une loi historique d'echangeabilite.

## Decision globale, commune aux deux lectures

Les deux sens et les deux editions doivent reussir ensemble. Calculer pour chaque edition et chaque liste le score moyen des deux cahiers, en donnant le meme poids a M et T. Soit S le minimum de ces quatre moyennes. Le plan n'autorisait pas de seuil choisi sur le livre. Le seuil sera fixe une seule fois sur les temoins de travail, suivant les regles ci-dessous.

Pour un appel positif, il faut a la fois

- un score strictement superieur a 1/2 dans chacune des huit cellules (liste, sens, lecture),
- un score qui reste strictement superieur a 1/2 dans ces cellules apres chaque retrait ci-dessus,
- au plus 5 % des permutations a egalite ou meilleures pour chaque liste et lecture,
- S au moins egal au seuil fixe sur les temoins de travail.

Pour l'analyse conditionnelle avec changement de segmentation, reconstituer les listes et les exclusions. S'abstenir si une liste d'un sens a moins de 12 paires ou moins de 3 bifeuillets de site, ou si le nombre de lignes d'apprentissage d'une classe est inferieur a 30. Les abstentions sont des non-detections, sont publiees et ne sont pas retirees des 1 000.

## Epreuves avant le livre

Voir [scenarios et graines](CONTROLS.md). Avec 250 tirages de travail par mecanisme, retenir le premier seuil dans 0,55 / 0,575 / 0,60 / 0,625 / 0,65 / 0,675 / 0,70 / 0,725 / 0,75 qui donne au plus 8 appels sur 250 dans **chacun** des temoins concurrents. S'il n'y en a aucun, retenir 0,75 et le signaler. Aucune selection d'un autre modele. Enregistrer ces comptes et le seuil avant les tirages de validation. Les simulations de travail ne sont pas la validation.

Sur les 1 000 nouveaux tirages de chaque scenario, exiger au moins 800 succes pour la preference commune forte et au plus 50 pour **chaque** concurrent. Les deux intensites plus faibles sont des positifs de sensibilite, sans seuil d'admission. La methode doit passer l'ensemble avant toute notation du manuscrit. L'echec d'une seule condition impose l'arret. Aucun seuil retouche, aucune mesure historique de secours.

Si la calibration reussit, ajuster les quatre classements et les variantes sans ouvrir les reponses reservees. Verrouiller les fichiers de poids et les sources avant de calculer les choix. Aucune nouvelle validation externe n'est revendiquee. Une formule partagee produisant exactement les memes distributions de lettres est indiscernable de l'effet vise. Ce test porte sur une preference observable, pas sur le geste ni sur un sens.
