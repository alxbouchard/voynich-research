# Round 15 · Deux recettes, un même but ?

**22 décembre 2026 · Arrêt au test sur les recueils historiques.** La règle trouve souvent où une deuxième recette commence. Elle reconnaît rarement que les deux recettes visent le même but. **Aucun score n’a été calculé sur le texte du Voynich.**

[Rapport illustré, 2 pages](Voynich-Round-15-FR.pdf) · [English summary](SUMMARY_EN.md) · [Figure](results_en.png) · [Méthode et reproduction](METHODS_EN.md) · [Sources](SOURCES.md) · [Décision vérifiable](results/verdict.json)

## Le cas qui explique le résultat

Dans le [recueil de Cambridge Add. 9308](https://medieval.lib.cam.ac.uk/catalogue/University%20Library/MS-ADD-09308), la rubrique du feuillet 18r annonce une préparation d’huile de rose. [Au verso](https://cudl.lib.cam.ac.uk/view/MS-ADD-09308/50), le rédacteur annonce une autre manière de faire cette huile. Les intitulés donnent la réponse.

Une fois les titres retirés, les six premiers mots retenus de la première préparation parlent des fleurs de rose. La deuxième commence par l’huile. Restent en commun deux mots très ordinaires, équivalents à « prenez » et « de ». Le programme retrouve la coupure et annonce un nouveau sujet. La [ligne de décision](results/decisions.csv) `MS-ADD-09308_18r-78_18v-79` permet de suivre cette erreur.

À quelques feuillets de là, il fait l’erreur inverse. Un texte mentionne du vin blanc, l’autre du blanc d’œuf. La forme *whit* suffit à faire proposer un même but. Les deux rubriques concernent les yeux, mais distinguent douleur et gonflement. Les deux lecteurs ont retenu des indications distinctes. Ce choix dépend de la précision demandée. Voir `MS-ADD-09308_23r-87_23v-88`. Les exemples ont été choisis après mesure pour expliquer les décisions.

## La question posée

Une marque pourrait signaler une autre solution au même problème. Cela suppose qu’on sache distinguer trois situations lorsque les indications explicites disparaissent.

| Rôle | Question à trancher |
|---|---|
| A · alternative | Le rédacteur décrit-il une autre préparation autonome pour le même but ? |
| S · étape | Poursuit-il la préparation en cours ? |
| N · nouveau sujet | Commence-t-il une préparation dont l’objet a changé ? |

Le [projet initial](planning/PROPOSITION.md) vient d’une série de remèdes d’Oxford. Ce cas a été écarté des témoins. Nous avons fixé [la règle et les seuils](PROTOCOL.md), [les critères documentaires](ADMISSION.md) puis [les précisions de calcul](BEFORE_SCORES.md) dans l’historique Git local avant de sortir les résultats. Il s’agit d’un enregistrement interne. Le dépôt public vient après l’essai.

## Comment les cas ont été retenus

Nous avons recueilli **106 fichiers sur 108 références** dans trois collections. Deux notices de Cambridge sont restées indisponibles. Certains fichiers ne contiennent que des notices ou des extraits. La [liste des sources](data/manifest.csv) et l’[inventaire](data/inventory.csv) documentent aussi les volumes sans exemple exploitable.

Après retrait des exemples de développement, 21 recueils fournissent 117 alternatives présumées. Pour chacune, nous avons cherché dans le même volume deux recettes voisines portant sur des objets différents. Chaque bloc de deux recettes fournit deux coupures possibles, la séparation entre les recettes et le début d’une action interne. Les deux blocs appariés donnent ainsi quatre décisions à vérifier ensemble.

Deux agents IA de la même plateforme ont lu séparément les **468 transitions**, avec les rubriques et le contexte, sans les réponses proposées ni les résultats. Ils ont rendu la même réponse 446 fois, dont 32 fois « incertain ». C’est une vérification interne. **Une expertise humaine indépendante manque.** Un doute ou un désaccord écarte le bloc du bilan strict. Le rapprochement de douze mots consécutifs permet aussi de filtrer des reprises textuelles. Les quatre décisions doivent être confirmées pour garder un ensemble complet. Il en reste **58 sur 117, dans 14 recueils**.

La préparation utilise les titres, le balisage et, en anglais, des amorces de verbes pour proposer les coupures. Le calcul reçoit seulement des numéros qui permettent de comparer des mots et des comptages du même volume. Cette aide à la préparation rend la localisation plus facile qu’une recherche libre. Aucune page entière à segmenter, aucune image à interpréter.

## Ce que le test retrouve

| Question | Résultat strict |
|---|---:|
| Choisir la bonne coupure entre les deux proposées | **108 sur 116** · 3 égalités et 5 erreurs |
| Faire le même choix en utilisant uniquement la forme d’ouverture | 105 sur 116 · 3 égalités et 8 erreurs |
| Reconnaître deux solutions pour le même but et choisir la bonne coupure | **7 sur 58** |
| Annoncer à tort un même but pour deux sujets différents | 4 sur 58 |
| Classer correctement une étape interne à l’endroit donné | 87 sur 116 |

Avec un demi-point par égalité pour la localisation seule, le gain sur l’ouverture seule vaut 2,59 points. L’[intervalle descriptif par famille](results/intervals.csv) va de 0 à 6,12 points. L’ouverture fournit l’essentiel de la performance. Seules deux défaites franches de cette règle simple deviennent des victoires franches. [Huit comparaisons](results/localization.csv) · [Détail des erreurs](results/confusion.csv).

| Origine | Recueils retenus | Alternatives | Reconnues au bon endroit |
|---|---:|---:|---:|
| CoReMA, Graz | 6 | 15 | 2 |
| Cambridge, Add. 9308 | 1 | 15 | 2 |
| Folger Shakespeare Library | 7 | 28 | 3 |
| **Total** | **14** | **58** | **7** |

Sur les 58 alternatives, la règle annonce 40 changements de sujet et 11 étapes. Dans **50 cas sur 58**, les deux débuts n’ont aucun mot commun assez rare selon le critère fixé. Même en corrigeant parfaitement le repérage de l’ouverture, la condition de vocabulaire bloquerait ces 50 cas. Garder les blocs confirmés isolément donne 8 sur 72. Reprendre les 117 présélections, avec leurs incertitudes, donne 20 sur 117.

## Ce qu’une simple répétition peut imiter

Le [décompte des emplacements déjà publiés](planning/positions.csv) laisse au plus huit positions hors du bifeuillet qui a inspiré la question. Quatre appartiennent à un seul bifeuillet, les quatre autres à quatre bifeuillets différents. Nous avons reproduit cette concentration dans des lots de huit passages de cinq familles de recueils. Chaque famille pèse un cinquième. Une décision exige à la fois le rôle A et la bonne coupure sans égalité. Un lot est déclaré positif si les succès ainsi pondérés atteignent 80 %.

| Situation construite sur les témoins | Lots positifs sur 5 000 tirages | Probabilité exacte sur ce jeu | Critère prévu |
|---|---:|---:|---:|
| Alternatives retenues | 3 | 0,03138 % | au moins 80 % |
| Sujets différents | 0 | 0,000078 % | au plus 5 % |
| Marque sur une étape ou au point le plus central des deux | 0 par cas | 0 % | au plus 5 % par cas |
| Sujets différents, deux mots du premier début recopiés sur le second | 425 | **8,52 %** | au plus 5 % |
| Même manipulation avec six mots | 4 493 | **88,95 %** | au plus 5 % |

Les [probabilités exactes](results/lots.csv) comptent les possibilités du tirage défini. Les 5 000 essais réutilisent les mêmes livres. Le remplacement artificiel des mots peut rendre la phrase incohérente. Il révèle la fragilité de la mesure, sans attribuer cette pratique à un scribe. Une convention qui pose une marque en connaissant déjà la relation donne exactement les mêmes observations que le témoin A.

**Changer le seuil de déclaration ne résout pas ce problème.** À 80 %, la règle manque déjà presque tous les lots de vraies alternatives et accepte trop de copies. En abaissant ce seuil, on conserverait au minimum les mêmes fausses alertes. En le relevant, on ne pourrait pas récupérer de vraies alternatives supplémentaires. Cette conclusion découle du sens de la comparaison, sans nouvel essai de seuil.

Les 14 familles fournissent au mieux **deux lots sans famille commune**. Même avec des décisions parfaites, ce serait insuffisant pour garantir les taux exigés. Les témoins ne reproduisent pas non plus deux marques dans un seul paragraphe, configuration présente dans les huit positions projetées. Ces limites suffisent chacune à empêcher l’application.

## Ce que nous avons corrigé

Dans [Cambridge Add. 2994, f. 205v–206v](https://medieval.lib.cam.ac.uk/catalogue/University%20Library/MS-ADD-02994), le passage d’une rubrique sur la goutte à une autre sur les douleurs osseuses avait été proposé comme changement d’objet. La notice signale que les deux expressions peuvent désigner la même affection. Les deux lecteurs ont répondu « incertain ». Ce recueil est absent du résultat strict. L’étiquette N d’origine reste visible dans les fichiers pour permettre l’audit. **Elle ne constitue pas une réponse établie.** Dans les [14 transitions qui se chevauchent](results/add2994_all.csv), la règle n’annonce aucune alternative, y compris pour les 12 reprises explicites. Cette série illustre le problème sans ajouter 14 observations indépendantes.

## Décision

On peut retrouver un début de recette tout en perdant la relation entre deux recettes. Copier quelques mots peut au contraire donner l’illusion d’une relation. **J’abandonne cette règle pour interpréter les étoiles du Voynich.** L’hypothèse d’une autre solution reste ouverte. Le résultat ne renseigne ni sur la langue, ni sur l’existence d’un message, ni sur l’intention des auteurs. Aucun essai sur le feuillet 111, aucune modification des seuils.

Les exemples et les résultats sont désormais connus. Pour rouvrir la question, il faudrait un indice différent capable de retrouver des buts communs exprimés avec des mots différents, des témoins nouveaux où les marques ont un rôle documenté et une vérification indépendante. Les résultats actuels servent à vérifier une reproduction.

**Vérification hors ligne.** Dans ce dossier, lancer `python3 -B verify.py`. La [méthode technique](METHODS_EN.md) précise ce qui est reproductible, les dépendances et les écarts au projet initial.
