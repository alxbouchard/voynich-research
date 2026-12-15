# Étude 132 · Une table pour coder les plantes ?

**Une partie des résultats du projet [Voynich Lossy Generator](https://github.com/dapmeupfam/voynich-lossy-generator/tree/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b) résiste à l’audit.** Le début des groupes de signes aide à prévoir leur fin sur d’autres feuillets. C’est la piste la plus solide. Le générateur publié laisse cependant de nombreuses formes hors de sa portée et échoue à une prédiction précise concernant leur milieu. Le lien avec les racines dépend de la manière de classer les dessins. Aucun de ces résultats ne donne la traduction d’une plante, d’une dose ou d’un mot.

## Ce qui a été refait

Nous avons repris le code de Showerhead, la même transcription IT et les cinq lots d’annotations. Les rapports sur les [120 dessins](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/analysis/phase2_replication_findings.md), les [100 simulations botaniques](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/analysis/phase4_2_findings.md) et les [familles en e](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/analysis/eseries_findings_v2.md) ont été reproduits à l’octet près. Les 72 premières lignes du rapport sur les [générateurs](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/analysis/phase4_1_findings_v2.md), tableaux compris, sont également identiques. L’interprétation rédigée à la suite diffère. Les mesures ci-dessous sont nos propres contrôles. Ce travail ne prétend pas avoir reproduit tout le dépôt tiers.

## 1. Le début prédit la fin

Le programme décompose chaque forme admissible en cinq cases. Le milieu, quatrième case, se subdivise en trois. Dans le générateur B, les trois premières cases et la dernière viennent d’une même rangée tirée parmi les combinaisons observées. Le milieu est tiré séparément.

Comparer seulement la première case à la deuxième, puis la troisième à la dernière, avantage une rangée qui recopie déjà les deux associations. Deux tirages séparés, l’un pour chaque paire, conservent aussi ces associations en moyenne avant de recoller le mot. La nouvelle découpe peut ensuite déplacer une frontière. En redécoupant les mêmes trois types de simulations, nous obtenons les divergences suivantes. Plus elles sont petites, mieux les associations de départ sont reproduites.

| Tirage avec le même milieu | Cases 1 et 2 | Cases 3 et 5 |
|---|---:|---:|
| Fragments indépendants | 0,09224 | 0,02347 |
| Deux paires séparées | 0,01345 | 0,00370 |
| Rangée entière | 0,01038 | 0,00160 |

La rangée gagne encore. Cette comparaison ne permet pas de conclure à une grille physique. Des fenêtres solidaires qui lisent ensemble `ax` ou `by` sur deux lignes d’une grille donnent déjà des signes dépendants. Le [programme A](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/scripts/synthetic_generator.py#L90-L105) fait cinq tirages indépendants sans simuler cette géométrie. Une expérience sur ce programme ne peut donc pas éliminer toutes les grilles de Cardan.

### Prédiction sur des bifeuillets écartés tour à tour

Après la découpe, nous cachons la dernière case, même si elle est vide. Le modèle simple connaît la troisième case. Un second concurrent connaît la deuxième et la troisième. Le modèle complet connaît les trois premières. Il faut apprendre uniquement sur les autres bifeuillets de la même variété. Le score mesure le supplément d’information sur la fin, en bits par groupe. Il ne compte pas des lettres traduites.

| Édition et variété | Groupes | Gain sur deux paires | Bifeuillets gagnés | Gain sur le second concurrent |
|---|---:|---:|---:|---:|
| IT A | 8 724 | 0,242 | 28/28 | 0,095 |
| IT B | 18 112 | 0,274 | 20/20 | 0,116 |
| ZL A | 7 335 | 0,239 | 28/28 | 0,087 |
| ZL B | 15 426 | 0,244 | 20/20 | 0,103 |

Ces deux éditions décrivent le même objet. Les apprentissages se chevauchent. Le découpage des cases a utilisé le groupe entier. On ne prédit donc pas la prochaine marque du scribe à partir de l’encre seule. Les simulations de contrôle récupèrent une liaison connue dans 100/100 jeux et ne la déclarent dans aucun des 100 négatifs. Dans un diagnostic supplémentaire reproduisant la découpe, les trois critères de taille et de régularité passent sur 200/200 tirages de rangées locales et 0/200 tirages de deux paires locales. Les simulations locales sont ajustées au livre. Elles montrent que le redécoupage ne suffit pas à créer ces gains dans ce témoin.

Le modèle paie une pénalité pour les combinaisons inédites. Contre les deux paires, le signe de cette perte est imposé par la formule de lissage. Il ne s’agit pas d’un résultat sur la mémoire du scribe. Le gain général établit que le **lien entre début et fin** vaut la peine d’être expliqué. Une morphologie, une convention d’écriture, de la copie avec modification ou un chiffrement pourraient aussi le produire.

[Prédiction déposée](PREDICTION.md) · [Scores](resultats/held.csv) · [Par bifeuillet](resultats/blocks.csv) · [Redécoupage](resultats/surface_synthesis.csv) · [Divergences](resultats/surface.csv)

## 2. Deux limites du générateur publié

### Les formes possibles

Nous avons énuméré les 879 rangées et 60 milieux possibles, soit 52 740 choix qui donnent 51 068 chaînes distinctes. Dans les données complètes IT de l’auteur, 29 973 des 37 886 occurrences passent le premier filtre, puis 29 420 peuvent être générées. Les 98,2 % du [décompte original](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/analysis/row_clustering_findings.md#L3-L9) se rapportent à l’étape intermédiaire. La couverture totale vaut **77,7 %**, avec 2 790 des 8 148 graphies distinctes. Le total brut comporte des incertitudes de lecture.

L’objection demeure sur un sous-ensemble plus exigeant. En prose P0 de classes A et B, IT et ZL s’accordent au même rang dans des lignes de même nombre de champs sur **3 051 occurrences exclues dès le premier filtre**, soit 1 965 formes. Exemple, `odaiin` sur f1r.14 en quatrième position puis sur f3r.20 en troisième position. Le programme sait ranger ces cas dans une catégorie de secours. Son générateur de rangées ne produit aucun de ces cas. L’objection porte sur l’algorithme publié. L’auteur lui-même envisage des variantes plus riches.

[Énumération](resultats/reach.json) · [Toutes les positions exclues concordantes](resultats/unsupported.csv)

### Une prédiction qui échoue au milieu du mot

Dans `qokey`, `qokeey`, `qokedy` et `qokeedy`, le milieu contient un ou deux `e`. On peut faire la même comparaison avec `ok`, `ot` et `qot`. Chacune de ces seize graphies n’a **qu’une construction** dans la table. Une ambiguïté de redécoupage ne peut donc pas expliquer une différence. Si le milieu est choisi indépendamment, à page et début identiques, les chances relatives de `ee` contre `e` devraient rester les mêmes devant `y` et devant `dy`.

Sur 1 954 occurrences IT, elles sont multipliées par **0,45** devant `dy` (intervalle conditionnel à 99 % de 0,32 à 0,63). En ZL le facteur vaut 0,43. Il vaut encore 0,48 sur 1 126 formes concordantes. Le signe persiste après retrait de chaque bifeuillet. **Cette comparaison renseigne principalement sur B.** Une seule strate de la variété A est informative en IT. Une compensation de longueur ou un effet graphique reste possible. Le [papier amont](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/paper/voynich_lossy_generator.tex#L494-L500) évoque déjà la dépendance du milieu. Notre contrôle isole un cas dont les constructions sont vérifiables. Les exemples de familles étaient publics avant ce diagnostic.

[Protocole limité](MILIEU.md) · [Les 16 chemins](resultats/middle_paths.csv) · [Contrôles](resultats/middle_power.csv) · [Comptage](resultats/middle.csv)

## 3. Le lien avec les racines dépend de la classification

Parmi les groupes admis, le taux présenté comme un remplissage par défaut équivaut exactement à la proportion qui commence par `ch`. Le taux est calculé sur toute la page. Il ne localise pas un nom près du dessin. Les 120 pages se décomposent en 40 pages pilotes, déjà utilisées pour retenir des caractéristiques, et 80 ajouts. Ces ajouts comprennent 38 vues d’un feuillet déjà représenté dans le pilote et 66 d’un bifeuillet déjà représenté. Nous avions lu les résultats globaux. La séparation est rétrospective.

| Comparaison des pages classées avec et sans renflement | Écart ajusté IT en points | Probabilité bilatérale de permutation |
|---|---:|---:|
| Les 40 du pilote | −6,42 | 0,0206 |
| Les 80 ajouts | −3,60 | 0,0630 |
| Les 120 ensemble | −4,56 | 0,0033 |
| Les 97 mêmes dessins, codes d’origine | −6,58 | 0,00006 |
| Ces 97 dessins, nouvelle lecture masquée | −1,53 | 0,2901 |

Les écarts comparent les moyennes dans les strates de main et variété Currier, à section identique. Une page des ajouts n’a pas de contrepartie dans sa strate. Sans ajustement, le résultat publié est bien de 12,21 % contre 16,91 % sur 120 pages. Sur les ajouts, la direction se maintient dans les deux éditions, avec un effet particulièrement marqué en main 1 A (−5,56 points sur 62 pages, analyse secondaire). Le test prioritaire sur 80 échoue au seuil annoncé de 0,025. Son contrôle simulé détecte 740 fois sur 1 000 un écart de 4,7 points. Une association plus faible reste plausible. Le contraste pour les feuilles lobées atteint seulement −1,60 point (p = 0,384). Compter directement les débuts `ch` dans les groupes alphabétiques du parseur amont, sans décomposition, suffit à produire −5,20 points pour les racines des 80 ajouts (p = 0,0205). Cette analyse secondaire n’établit aucune nécessité de la table.

### Ce qui change sur les mêmes pages

Deux contextes IA sans les scores ni les anciennes annotations ont examiné chacun 120 bas de photographies dans deux ordres différents. Les boîtes connues du texte étaient masquées. Des traits d’écriture restent visibles. Sur les 99 vues où les deux tranchent, ils s’accordent 97 fois, 32 avec renflement et 65 sans. Sur ces 97, ils s’accordent avec le codage amont sur 75. Nos lecteurs appartiennent à la même famille de modèles. Leur accord ne fait pas autorité. Le mot « bulbe » peut désigner une forme distincte, un organe botanique ou un épaississement d’une autre nature. Nous avons demandé une forme visible et publié les hésitations.

| Vue examinée | Observation au bas de la page | Ancien code de renflement | Deux nouvelles lectures | Débuts ch en IT |
|---|---|---:|---:|---:|
| [f47r](https://collections.library.yale.edu/iiif/2/1006166/700,2850,1400,830/760,/0/default.jpg) | Goutte rouge sous une tige étroite avec de fins prolongements. L’ancien code indique aussi une racine non visible. | 0 | 1 | 21/69 |
| [f10r](https://collections.library.yale.edu/iiif/2/1006094/100,2350,2410,1290/810,/0/default.jpg) | Deux ovales rouges au bout de prolongements latéraux | 0 | 1 | 15/77 |
| [f45r](https://collections.library.yale.edu/iiif/2/1006162/200,2240,2440,1400/830,/0/default.jpg) | Une longue base effilée, des bagues et plusieurs départs de tiges | 1 | 0 | 8/73 |

Ces exemples ont été choisis après comparaison, sans modifier de vote. Même en se limitant aux 67 ajouts dont la racine est visible selon l’auteur, l’écart entre codes amont est de −2,53 points (p = 0,171). À l’avenir, un critère morphologique partagé entre lecteurs indépendants serait plus utile qu’un nouvel ajustement sur ces mêmes images.

[Protocole](PROTOCOLE.md) · [Codes à l’aveugle](lecteurs.json) · [120 vues et dénominateurs](resultats/pages.csv) · [Comparaisons](resultats/priority.csv) · [Les 15 traits et contrôles](resultats/tests.csv) · [Puissance](resultats/power.csv)

### Le problème des cent simulations botaniques

L’[expérience amont](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/scripts/phase4_2_ablation.py#L190-L220) n’observe que les deux premières cases tirées. Une pièce dont la probabilité est la fréquence globale de ce couple donne exactement la même loi pour le nombre de succès par page. Tout le reste de la table disparaît du calcul. Le tirage détruit les différences entre mains et entre pages et prend comme dénominateur synthétique le nombre total de groupes, y compris ceux que le modèle écarte dans le réel. Zéro dépassement en 100 tirages ne permet pas d’établir le seuil annoncé de 0,0001. Même dans un modèle échangeable, le plus petit rang corrigé serait 1/101. Cela n’élimine pas le problème de choix du modèle témoin.

## 4. Pourquoi 72 familles deviennent 30 puis 12

La page de rencontre est celle où l’on trouve au moins deux variantes d’une famille. Le [script amont](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/scripts/eseries_test.py#L228-L277) limite le comptage aux pages où une variante est attestée dans le vrai livre. Cela garde toutes les rencontres réelles par définition, mais écarte des rencontres simulées.

Exemple, `qoky`, `qokey`, `qokeey` et `qokeeey`. On observe 59 pages de rencontre. Les 1 000 mêmes tirages en attendent 44,54 avec le filtre et **59,49** avec comptage complet. Un cas apparemment exceptionnel rentre ainsi dans la norme du modèle.

| Test sur les 97 familles | Sous 5 % sans correction | Après correction de Holm |
|---|---:|---:|
| 1 000 tirages d’origine, filtre de pages | 72 | résolution insuffisante |
| Les mêmes tirages, toutes les pages | 30 | résolution insuffisante |
| 19 999 tirages supplémentaires, filtre de pages | 72 | 54 |
| Les mêmes tirages supplémentaires, toutes les pages | 31 | 11 |
| 9 999 tirages, contrôle section, Currier et main | 12 | 0 |

Les témoins vérifient la portée du biais. Sur 1 000 paires synthétiques indépendantes de fréquence comparable, le filtre donne 448 alertes, contre 26 en comptant partout. Dans le contrôle stratifié, ces nombres sont 402 et 18. Avec 12 pages communes imposées sur 24, le test corrigé retrouve les 1 000 cas de chaque modèle. Cette calibration porte sur des paires de cette fréquence, pas sur toutes les familles. Les cooccurrences peuvent encore refléter des conventions locales.

Les variantes courtes précèdent les longues dans 6 392 comparaisons contre 5 784. Des occurrences appartiennent à plusieurs comparaisons. Inverser ensemble l’ordre sur un même bifeuillet donne p = 0,240 pour le manuscrit, p = 0,021 dans A et p = 0,329 dans B. La direction observée dans A mérite d’être rapportée, sans généralisation ni interprétation en dose.

[Plan et correction](SERIES.md) · [97 familles](resultats/series.csv) · [Synthèse](resultats/summary_series.csv) · [Contrôles](resultats/series_power.csv) · [Ordre](resultats/order_summary.csv)

**Verdict.** La formation des groupes suit des contraintes reproductibles. La version finie du générateur ne suffit pas à produire les formes du manuscrit, et sa règle d’indépendance du milieu échoue dans un cas identifiable. Le calcul des rencontres surestime leur caractère exceptionnel. Une association exploratoire avec les dessins demeure dans les annotations originales. Rien ici ne prouve une table matérielle, la présence ou l’absence d’un message, ni un sens botanique de `ch`.

[Reproduction et sources en anglais](METHODS.md) · [Empreintes](RESULTATS.csv) · [Relevé des limites du modèle à 12 cases déjà étudié](../2026-12-21-formation-des-mots/RAPPORT.md)
