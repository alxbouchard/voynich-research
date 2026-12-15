# 143 · Comment un faux dictionnaire peut sembler obligatoire

**La même forme, `oteos`, est imposée aux mêmes quatre signes dans les 46 solutions de notre test. Pourtant elle apparaît dans neuf des dix signes, et la moitié des échanges de dessins sur un seul dépliant la rendent tout aussi nécessaire.** Nous n’avons identifié aucun mot pour un astre ou un tempérament.

[Les livres de santé, leur prix et leurs lecteurs](HISTOIRE.md) · [Les douze notices médiévales](LECTURES.md) · [Quatorze emplacements sur le parchemin](PHOTOS.md) · [Méthodes et reproduction](METHODS.md)

## Le même Scorpion appelle deux réponses

Dans le manuel allemand LJS 463, copié en 1443, le [Scorpion est dessiné sous Mars, f33r](https://iiif-images.library.upenn.edu/iiif/3/50d5f8bc-c477-4d82-9b32-8f1ac0d76bd1/full/1150,/0/default.jpg). Pourtant la [fin de sa notice, f26r](https://iiif-images.library.upenn.edu/iiif/3/46fce0cf-3d09-41ad-8a20-8da57c61b095/full/1150,/0/default.jpg), mentionne la Lune. L’autre copie, [Heidelberg 291, f16r](https://digi.ub.uni-heidelberg.de/diglit/cpg291/0043), donne aussi la Lune. Dans les deux livres, une relation illustrée et une affinité exprimée en prose peuvent coexister. Sur les dix signes à comparer avec le Voynich, les deux listes d’astres de Penn diffèrent à six endroits.

Autre piège sur [la page montrant le Scorpion, f25v](https://iiif-images.library.upenn.edu/iiif/3/2d6e85eb-fea1-4254-a103-97d529ab97b5/full/1150,/0/default.jpg). Vénus est nommée tout en haut. La rubrique montre que cette fin de paragraphe concerne encore la Balance. Associer le nom au dessin de la même page induirait en erreur, même dans un livre lisible.

## Une prédiction fixée à partir de ces notices

Si les mots qui reviennent dans ces conclusions étaient aussi écrits à l’identique dans les cercles du Voynich, on devrait y trouver des mots communs à des combinaisons précises de signes. La prédiction principale AT exige cinq formes différentes. On n’utilise que les rôles qui reviennent. Les signes et l’ordre des panneaux sont ceux de l’[inventaire des douze panneaux](notices.csv). [Plan fixé avant la comparaison](PROTOCOLE.md).

| Rôle dans les deux livres lisibles | Signes requis | Formes possibles dans au moins une des 46 solutions |
|---|---|---|
| Lune | Bélier, Cancer, Scorpion | `al`, `ar`, `oteey` |
| Mercure | Gémeaux, Sagittaire | `otey`, `otoar` |
| Vénus | Taureau, Balance | `cheedy`, `otar`, `oteey`, `otey` |
| Flegmatique | Cancer, Lion, Scorpion, Poissons | `oteos` |
| Mélancolique | Taureau, Gémeaux, Vierge | `okeey`, `otaiin`, `otey` |

La dernière colonne est une liste de compatibilités formelles. **Aucune équivalence n’est proposée.** Ainsi les deux lignes « Mercure » et « Vénus » ne peuvent pas utiliser `otey` dans la même solution. [Les 46 solutions](resultats/les_46.csv) · [Tous les candidats et les positions](resultats/candidats.csv).

Nous prenons les 36 inscriptions circulaires, à l’exclusion des légendes isolées. Les deux Béliers et les deux Taureaux sont réunis par signe. Le Capricorne et le Verseau ne participent pas. Il reste dix signes. Les transcriptions IT et ZL lisent, selon une convention stricte, 923 groupes sur 955 et 725 sur 860. La même forme doit être présente au moins une fois dans chaque signe exigé, dans chaque édition. La position à l’intérieur de ce signe est libre. Les deux éditions portent sur les mêmes pages.

## Une table qui passe trop facilement

| Tableau demandé | Solutions IT | Solutions ZL | Solutions communes | Réattributions qui gardent au moins une solution commune |
|---|---:|---:|---:|---:|
| D · 4 astres des images | 6 420 | 684 | 429 | 80 640 / 80 640 |
| A · 3 astres des conclusions | 185 | 50 | 32 | 80 640 / 80 640 |
| T · 2 tempéraments des conclusions | 8 | 7 | 3 | 55 872 / 80 640 |
| **AT · les 5 rôles ensemble** | **813** | **168** | **46** | **49 488 / 80 640** |

On échange les noms des signes doubles entre eux et ceux des huit signes simples entre eux, sans déplacer un seul mot à l’intérieur de leur bloc. Le résultat observé est compris dans les décomptes. Dans le contrôle limité aux cinq signes simples du dépliant f72, 96 des 120 configurations autorisent AT.

**Pourquoi ce mot-là ?** Les deux transcriptions ont `oteos` partout sauf au Sagittaire. Les quatre signes désignés pour le premier tempérament n’ont ensemble aucun autre groupe entier commun. Ce mot occupe alors la case et libère les autres possibilités. Son excès de présence le rend commode. Voir [l’occurrence requise du Cancer](https://collections.library.yale.edu/iiif/2/1006203/6718,473,400,300/full/0/default.jpg) et [celle du Bélier, en dehors de ce groupe](https://collections.library.yale.edu/iiif/2/1006202/538,1047,400,300/full/0/default.jpg).

Le [diagnostic ajouté après observation](DIAGNOSTIC.md) compte 39 080 redistributions sur 80 640 qui imposent au moins une réponse, dont 21 520 qui imposent `oteos` au même rôle. Dans le contrôle local, **60 sur 120** forcent la même association. Aucun réétiquetage ne donne une clé AT unique. Ces proportions décrivent les arrangements possibles. Elles n’estiment pas la probabilité que le manuscrit soit médical. La fréquence de `oteos` avait déjà fait l’objet d’un [relevé des anneaux](../2026-11-17-oteos-anneaux-zodiaque/RAPPORT.md).

## Ce qu’on peut écarter

Si chaque nom récurrent doit figurer **seulement** sur ses signes, deux des cinq rôles AT ont un candidat dans l’inventaire commun. Aucune des 80 640 redistributions ne remplit les cinq. Cette version exclusive de la table échoue sur les groupes entiers lisibles, même avec les seules sondes du test, bien avant toute question de traduction. L’épreuve d’exclusivité est sévère. Un autre chapitre pourrait légitimement nommer un astre. Les signes inconnus ou les flexions peuvent aussi masquer une récurrence.

À l’inverse, si l’on permet plusieurs choix aux séparations douteuses, les 46 solutions deviennent 506. Avec des fragments de quatre lettres elles deviennent 4 608 590, avec trois lettres 106 494 056. Chercher des ressemblances plus courtes n’aide pas à décider. [Comptes](resultats/tables.csv) · [Redistributions](resultats/permutations.csv) · [Diagnostic](resultats/diagnostic.csv).

## Ce que vérifient les contrôles

1. Dans les deux manuscrits lisibles, les cinq mots sont récupérés ensemble une seule fois après normalisation des synonymes et des flexions. C’est attendu puisque le tableau vient de ces mêmes notices. Avec les graphies de travail, au plus deux rôles passent dans Penn et un dans Heidelberg. En particulier, Lune peut se dire en allemand ou en latin. Ce [petit contrôle](resultats/lecture_cachee.csv) interdit d’interpréter l’échec du mot exact comme l’absence d’une idée.
2. Les [400 insertions dans les cercles existants](resultats/temoins_bilan.csv) gardent toutes le dictionnaire implanté parmi les réponses, même si un de ses emplacements doit être restauré par un champ inconnu. Aucune valeur injectée n’est obligatoire. Les anciennes solutions restent valables par construction. Ce résultat ne mesure donc pas la puissance du décodeur.
3. Sur un [témoin positif supplémentaire](POSITIFS.md) dans lequel chaque signe possède d’abord un vocabulaire privé, les 400 dictionnaires sont retrouvés exactement, soit 1 400 valeurs correctes. Les 400 essais échouent après retrait d’une occurrence indispensable. Ce [cas volontairement facile](resultats/prives_bilan.csv) teste la logique du programme. Le vrai obstacle demeure le partage de nombreux mots entre signes.
4. Une énumération directe retrouve les 46 solutions et les distributions des maximums pour AT. Les 20 fichiers de résultats ont été reproduits à l’identique après export du code. Les [contrôles algorithmiques](resultats/petits_cas.csv) et cette reproduction ne remplacent ni une relecture paléographique indépendante, ni un passage inédit.

**Décision.** La méthode permet d’expliquer une fausse certitude précise. Elle n’identifie aucun sens. Je ferme cette piste de dictionnaire par simple cooccurrence sur les signes. Une suite exigerait une contrainte externe sur la fonction et l’emplacement du texte, capable d’annoncer autre chose avant de le lire.
