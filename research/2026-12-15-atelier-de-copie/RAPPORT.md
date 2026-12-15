# 139 · Ce que trahirait un scribe en imitant le Voynich

**Quatre gestes inventés, deux prédictions manquées.** Le premier résultat écarte un retour régulier de morceaux de mots à l'intensité des recettes testées. Le second est plus fort. Parmi toutes les suites lisibles examinées, aucune ne conserve quatre pas consécutifs du geste de copie testé entre deux lignes. Il reste possible de fabriquer un texte sans message par d'autres moyens. Aucune langue n'a été identifiée.

[Les gestes qu'un apprenti pourrait faire](GESTES.md) · [Les 38 lignes vues au départ](resultats/extraits.csv) · [Décisions avant mesure](PROTOCOLE.md) · [Précisions](CALIBRATION.md) · [Methods](METHODS.md)

## À quoi sert l’imitation libre ?

J’ai demandé à trois agents IA, sans leur transmettre les résultats antérieurs, d’inventer une procédure qu’on pourrait enseigner à un apprenti. Chacun a vu le début des mêmes quatre pages. Les trois ont suggéré de faire revenir une partie du mot **trois places plus loin**. Cette convergence peut refléter une habitude du modèle d’IA lui-même. Elle donne une prédiction à contrôler. Un autre essai, sans matériel, proposait de regarder les intervalles au-dessus de la plume. Une dernière proposition, celle d’une dictée coupée en son milieu, demande un autre test.

Le modèle qui invente peut connaître le Voynich par son entraînement. J'ai exclu de l’évaluation les quatre bifeuillets entiers contenant les exemples. Il reste [179 faces](resultats/faces.csv) déjà étudiées. Les deux transcriptions portent sur le même livre.

## Une mémoire qui survit au retour à la ligne

Imaginez trois coquilles. On y dépose des débuts et des fins. On écrit le groupe, puis on rend les deux morceaux ou on en garde un avant de passer à la coquille suivante. Si l'on conserve le `d` de `daiin` dans la première coquille, on peut écrire `daiin chol qokeey dain`. Ce petit exemple explique le geste. La mesure demande deux caractères communs pour limiter les ressemblances fortuites. Le décalage attendu est toujours trois, même si la plume a changé de ligne entre-temps.

J'ai mesuré la fréquence des débuts identiques à trois places de distance, moins la moyenne aux distances deux et quatre. Dans les imitations, le plus petit excès sur une même ligne dépasse **9 points** en A et **11 points** en B. Pour chacune des huit combinaisons de procédé, variété et transcription pertinentes, 100 séries simulées sur 100 sont détectées. Aucune alerte dans les seize séries de 100 témoins par mélange ou retour à deux places. Ce sont des simulations appariées, pas des manuscrits différents. [Étalonnage](resultats/etalonnage.csv)

| Texte | Fenêtres sur une ligne | Excès sur une ligne | Fenêtres à cheval sur deux lignes | Excès au retour à la ligne |
|---|---:|---:|---:|---:|
| A, IT | 2 596 | +0,38 point | 933 | +1,31 point |
| A, ZL | 1 311 | +0,06 point | 455 | +2,69 points |
| B, IT | 8 297 | −0,72 point | 1 526 | −0,41 point |
| B, ZL | 4 550 | −1,03 point | 775 | −1,03 point |

Il fallait au moins 4 points sur une ligne et 3 au retour. En A, le petit excès au retour change de signe entre les deux tranches et disparaît en utilisant toutes les paires admissibles. En B il n'y a aucun pic à trois. La version à deux paquets prévoyait en plus une forte préférence des fins pour deux places. Elle donne autour de 29 points en simulation, contre 1,56 et 2 points sur une même ligne en B. [Comptages contrôlables à la main](resultats/enumeration_retards.csv) · [Mélanges respectant la place sur la ligne](resultats/bilans.csv) · [Fins et mots différents](resultats/retards.csv)

## Une copie qui démonte le mot du dessus

Le scribe regarde chaque blanc de la ligne précédente. Il prend le début du mot **à droite** du blanc, puis la fin du mot **à gauche**. Après quatre blancs, on pourrait retrouver les trois groupes centraux du haut. Voici l'essai fabriqué à partir de [f75r.1](resultats/extraits.csv).

```text
en haut           kch|edy    k|ary    ok|eey    qok|ar    sh|y
en bas, simulé         k|edy    ok|ary   qok|eey    sh|ar
```

Le `k` du premier groupe du bas et le `ary` du deuxième reconstituent `kary`. La coupe du deuxième doit aussi livrer le `ok` de `okeey`. On peut ignorer la place de toutes les coupes et les essayer toutes, tant qu'un groupe n'est coupé qu'une fois.

Après implantation sur environ une paire de lignes utilisable sur dix, le lecteur retrouve le geste dans **100 essais sur 100** pour chaque transcription, que les autres mots aient été mélangés ou laissés en place. Sur lignes mélangées, zéro alerte dans chaque série de 100 sans ajout ou avec le geste opposé. Sur les paires disjointes du manuscrit, **aucun** raccord dans les 7 626 fenêtres en IT et les 4 089 en ZL. [Contrôles](resultats/raccords_etalon.csv) · [Critères et sous-ensembles](resultats/raccords.csv)

J'ai étendu la vérification à toutes les paires admissibles, même lorsqu'une ligne sert à deux comparaisons. Une seconde méthode essaie toutes les coupes qui respectent les six caractères de bord indispensables. [Ses comptes](resultats/enumeration.csv) reproduisent le zéro.

| Édition | Suites de quatre en bas | Positions face à une suite de trois en haut | Bords compatibles | Découpages essayés après ce filtre | Raccords intacts |
|---|---:|---:|---:|---:|---:|
| IT | 13 358 | 103 066 | 17 | 8 295 | 0 |
| ZL | 8 633 | 48 628 | 10 | 5 495 | 0 |

À [f17v, lignes 2 et 3, IT](../../voynich_20261028/data/IT2a-n.txt#L424-L425) et [ZL](../../voynich_20261028/data/ZL3b-n.txt#L725-L726), la suite du haut `okol odaiin okal` paraît riche de reprises dans `odaiin okal oldaiin chockhol`. Les six extrémités sont bonnes. Seul le groupe central est récupérable dans ce sens. Le premier devrait recevoir le début de `odaiin` et la fin de `okal`. Aucune de leurs coupures ne donne `okol`.

## Un faux succès que l'on peut vérifier soi-même

Ce diagnostic vient **après** les résultats. Dans l'autre sens d’assemblage, la [lecture IT de f56r.1–2](../../voynich_20261028/data/IT2a-n.txt#L1517-L1518) donne `chor chy chy` au-dessus de `kor chy chykey choty`. Chacun des trois groupes semble récupérable, considéré isolément.

1. Le `ch` de `chy` joint au `or` de `kor` redonne `chor`. Il faut donc couper `ch|y`.
2. Pour obtenir le premier `chy` on doit alors prendre `ch` dans `ch|ykey`, puis `y` dans le groupe précédent.
3. Pour le dernier `chy`, il faut `ch` dans `ch|oty` et le `y` de `chyke|y`. Le groupe déjà coupé `ch|ykey` devrait changer de coupe.

La [transcription ZL](../../voynich_20261028/data/ZL3b-n.txt#L2440-L2441) sépare autrement plusieurs formes de ce passage. Ce cas illustre le danger de choisir une coupure pour chaque réponse voulue. [Tous les candidats après examen des bords](resultats/bords_possibles.csv)

Ces résultats laissent ouverts une réutilisation irrégulière, des séquences courtes ou retouchées, des unités de lecture différentes, un message et une fabrication sans message. Ils disent seulement ce qu'une imitation à règles fixes aurait dû laisser de visible dans les régions transcrites retenues.
