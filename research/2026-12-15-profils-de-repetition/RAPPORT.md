# 125 · Pourquoi le Voynich ressort comme de l’hébreu

**Le classement publié en 2016 se reproduit. Il ne suffit pas à identifier une langue.** Avec le programme de Hauer et Kondrak, les 43 pages du Voynich et des fichiers d’entraînement du même laboratoire, on retrouve les deux distances imprimées et les huit rangs cités pour deux méthodes. Un contrôle change l’interprétation. Le même test donne l’hébreu en tête sur une œuvre en judéo-arabe et sur 30 textes assemblés sans nouveau message.

[Les huit rangs](resultats/fingerprints.csv) · [Les 380 distances de chaque méthode](resultats/dora_perl.csv) · [Les contre-exemples](resultats/dora_transfer_totals.csv) · [Reproduction](METHODS.md)

## Une expérience que l’on peut refaire

En 2016, [Hauer et Kondrak, p. 82](https://aclanthology.org/Q16-1006.pdf#page=8) comparent les groupes de signes du manuscrit aux traductions de la Déclaration universelle des droits de l’homme. Pour leur méthode des profils, `FCC89`, troisième groupe de [f81v](https://aclanthology.org/W11-1511.pdf#page=2), comporte cinq signes. Un seul, `C`, revient deux fois. On le classe donc dans la case **2, 1, 1, 1**. Changer les lettres de nom ou les mélanger dans le mot ne change rien à cette case.

Nous avons retrouvé trois éléments complémentaires.

1. Le [fichier de Sravana Reddy](https://github.com/sravanareddy/deciphervoynich/blob/643b881b2937bae8193814d8ff5d6e99a48bf7c5/data/voy.b.paged.wds) donne 17 597 groupes, 3 920 formes et 95 465 octets. Les [incertitudes du texte](../2026-12-15-lettres-repetees/RAPPORT.md) sont conservées.
2. Le [programme de 2016](https://github.com/bmhauer/hk-langid/blob/e86ef47f79fef9a68438260436050a37e29d4c45/langid_probdist.pl) a été exécuté sans modification. L’option `-s` conserve les chiffres du côté chiffré. Sans elle, la routine retire **19 898 positions** dont les signes codés par des chiffres.
3. Les auteurs n’avaient pas joint leurs données au [dépôt de 2016](https://github.com/bmhauer/hk-langid/blob/e86ef47f79fef9a68438260436050a37e29d4c45/README#L11-L18). Nous avons d’abord testé [les fichiers complets de SeedLing](TRANSFERT.md). Puis un agent a retrouvé [l’archive de Hauer et ses collègues pour Dorabella en 2021](https://doi.org/10.5281/zenodo.4819086). J’en ai lu les 380 fichiers d’entraînement avec espaces. Les huit versions manquantes sont exactement les huit plus courtes de SeedLing. Les deux fichiers de code concernés sont identiques à ceux de 2016 après retrait de la première ligne ajoutée en 2021.

| Profil des répétitions | Rang publié et retrouvé | Distance de 2016 | Notre calcul, références du laboratoire |
|---|---:|---:|---:|
| Hébreu | 1 | 0,020 | 0,020214 |
| Malais en écriture arabe | 2 | 0,048 | 0,047649 |
| Arabe standard | 3 | non indiquée | 0,049079 |
| Amharique | 4 | non indiquée | 0,057579 |

Avec la **fréquence des signes seuls**, on retrouve aussi le mazatèque `mzi` au rang 1, le mozarabe au 3, l’italien au 8 et le ladino au 10. L’hébreu arrive **264ᵉ** sur cette mesure. Le programme Perl et notre calcul distinct concordent à moins de 10⁻¹² sur les [760 distances de cette comparaison](resultats/dora_perl.csv) et sur [3 040 distances de l’essai initial](resultats/original.csv).

**Portée.** Les deux valeurs arrondies et les huit rangs sont de bons indices sur les données utilisées. L’identité octet par octet avec les entrées privées de 2016 reste inconnue. Nous n’avons pas reproduit la troisième méthode de cette section, le déchiffrement d’essai, ni l’ensemble de l’article.

## Reste-t-il quelque chose à longueur égale ?

[René Zandbergen posait la question](https://voynich.nu/misc/misc_01.html). Oui. Sur le corpus de Reddy, l’hébreu est premier pour les longueurs seules et premier aussi sur les répétitions quand on impose un poids égal aux longueurs 3 à 6. Pour ce dernier test, 352 références disposent d’assez de mots à chacune des quatre longueurs.

À titre d’exemple, la case **2, 1, 1, 1** regroupe 1 212 des 4 244 mots de longueur cinq du manuscrit et 62 des 173 mots de même longueur de la référence hébraïque. Chaque case ne coïncide pas exactement. Le classement compare l’ensemble du tableau. [Tous les effectifs](resultats/profiles.csv)

La [distance complète](resultats/precision.json) de 0,020214 se décompose en 0,012383 pour les longueurs et 0,007831 pour le reste, pondéré par les longueurs communes. Ce sont des contributions à un **écart**. On ne peut pas convertir leur rapport en pourcentage d’hébreu ou de ressemblance expliquée.

| Lecture des mêmes 43 faces | Groupes | Rang de l’hébreu sur 380, profils | Rang sur 352, longueurs 3 à 6 à égalité |
|---|---:|---:|---:|
| Reddy, Currier | 17 597 | 1 | 1 |
| Reddy sans les groupes douteux | 17 496 | 1 | 1 |
| Takahashi, caractères EVA | 17 584 | 2 | 1 |
| Takahashi, unités composées du dépôt | 17 584 | 3 | 53 |
| ZL, conversion Currier | 15 065 | 1 | 1 |
| ZL, caractères EVA | 15 075 | 3 | 1 |
| ZL, unités composées du dépôt | 15 075 | 3 | 53 |
| GC, alphabet v101 | 16 031 | 2 | 34 |

Les deux lignes Takahashi à 17 584 groupes permettent d’isoler le changement d’unité sans changer un seul mot sélectionné. Par exemple, la convention du dépôt regroupe `ee` en un signe. La lettre doublée disparaît alors du profil. La comparaison des 49 lectures donne à l’hébreu les rangs 1 à 5 avec les profils, et 151 à 271 avec les fréquences seules. Parmi ces 49 lectures, 18 le mettent en tête pour les profils. Elles se recouvrent. [Lectures](resultats/queries.csv) · [Rangs](resultats/dora_hebrew.csv)

## Peut-on lui faire confiance sur un texte inconnu ?

**Contrôle positif.** Avant de comparer le manuscrit, nous avons masqué les deux dernières parties de chaque texte de SeedLing avec une substitution fixe et des permutations internes. La méthode reconnaît 319 versions sur 380 en développement et 342 sur 380 en test. L’hébreu est deuxième puis premier. À longueur égale, le résultat final tombe à **124 sur 307 admissibles** et l’hébreu est deuxième. Ce dernier test, pris seul, ne peut donc exclure une langue. La [partition par nombres de groupes](PROTOCOLE.md) diffère des fichiers du laboratoire. Nous ne retrouvons pas à l’identique les taux de la [table 1](https://aclanthology.org/Q16-1006.pdf#page=5). Les 97,1 % de cette table appartiennent au déchiffrement d’essai. [Contrôles](resultats/calibration.csv)

**Contrôle de clé.** Changer la substitution à **chaque mot** conserve tous les profils des 760 segments. Dans chacun, au moins une lettre est alors chiffrée de plusieurs façons avant la permutation. Cette méthode ne peut pas détecter, à elle seule, si le texte obéit à une même substitution bijective. [Vérifications](resultats/encrypted.csv)

**Contrôle historique.** Les auteurs remarquent que l’hébreu est plus proche d’un extrait du Voynich de taille comparable que de toute autre traduction. Pour les [fichiers du laboratoire](resultats/dora_neighbours.csv), le plus proche voisin de l’hébreu parmi les 379 autres est l’arabe standard à **0,037607**. Demandons à la fois un premier rang et une distance inférieure à cette limite. Comparons aussi des blocs consécutifs de 819 groupes, taille de leur référence hébraïque.

| Texte soumis | Distance à l’hébreu | Deux conditions sur le texte entier | Blocs de 819 qui les remplissent |
|---|---:|---:|---:|
| Voynich, 43 faces | 0,02021 | oui | 16 / 21 |
| *Kuzari*, traduction hébraïque | 0,01961 | oui | 47 / 58 |
| *Kuzari*, original en judéo-arabe | 0,02420 | oui | 32 / 57 |
| Bible hébraïque, WLC | 0,04794 | non | 6 / 373 |
| 30 simulations du copiste, conversion Currier | 0,02594 en médiane | 30 / 30 | 424 / 510 |
| Même copiste, caractères EVA | 0,06128 en médiane | 0 / 30 | 0 / 510 |

- Les quatre ouvrages hébraïques anciens choisis pour cette épreuve réussissent comme textes entiers avec les 27 graphies. Le [*Kuzari* de Juda Halevi](https://www.sefaria.org/Kuzari) réussit dans **deux langues**. Il est écrit en caractères hébreux dans les deux éditions. La Bible hébraïque et les règles du nouveau mois de Maïmonide échouent. Les trois textes latins restent en dehors du seuil. [Éditions et crédits](resultats/books.csv)
- Les 30 simulations assemblent des mots sans contenu à transmettre et réutilisent du matériau du Voynich. Cette dépendance permet d’isoler une question. **Une nouvelle suite sans message peut-elle conserver la signature qui fait gagner l’hébreu ? Oui.** Les 30 réussissent aussi à placer l’hébreu en tête à longueur égale en Currier. Cela n’explique ni l’origine du répertoire utilisé ni la façon dont le vrai manuscrit fut créé.
- Sur 1 000 tirages de 819 groupes sans remise dans le Voynich, 994 satisfont les deux conditions. Ces tirages se recouvrent. Ce résultat diffère des blocs consécutifs, plus sensibles aux changements de page et de rubrique. Les [résultats individuels](resultats/dora_transfer.csv) identifient les deux procédures.
- Avec les [textes entiers de SeedLing](resultats/transfer_totals.csv), la référence hébraïque passe à 1 275 groupes, le seuil à 0,026689. L’original judéo-arabe est alors légèrement plus proche de l’hébreu moderne que sa traduction. Une des quatre œuvres hébraïques passe les deux conditions, et les 30 simulations en Currier les passent encore. Les deux jeux restent distincts.

## Conclusion

**Le signal est réel et dépend de la façon de compter les traits.** La proximité avec l’hébreu persiste au-delà des seules longueurs dans plusieurs lectures. Le test laisse pourtant passer des contre-exemples dont la langue ou le mécanisme est connu. Il ne décide donc ni du sens, ni du système d’écriture, ni de l’existence d’une clé.

Le profil **2, 1, 1, 1** de `FCC89` oublie précisément **quel** signe revient deux fois. Une substitution fixe qui conserve les signes oblige les deux `C` à donner deux exemplaires de la même lettre. C’est une contrainte supplémentaire que la statistique publiée ne mesure pas.

[Protocole initial](PROTOCOLE.md) · [Transfert](TRANSFERT.md) · [Ajout de la source de 2021](DORABELLA.md) · [Méthode technique et sources](METHODS.md)
