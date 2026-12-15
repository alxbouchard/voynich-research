# 122 · Une marque tous les huit mots ?

**Le rapprochement statistique publié par Skylar Knapp et Zora se reproduit. Le mécanisme précis des 25 simulations laisse des traces absentes du Voynich.** On peut vérifier un exemple sur un seul feuillet, sans connaître la langue et sans chercher une clé.

Dans [leur étude du tour 15](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/NOTES.md#L194-L214), les auteurs transforment cinq langues en retirant certaines lettres, en fusionnant des graphies ou en ajoutant des signes. Ils cherchent à reproduire huit statistiques du manuscrit. Ils ne proposent pas de déchiffrement. Je demande ce que ces règles nous obligeraient à trouver sur le parchemin si le scribe les avait réellement employées.

## Un test à faire avec les yeux

Le [programme](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/scripts/round15_evolve.py#L51-L70) prend des lignes de huit mots. Dans chacun des 25 systèmes retenus, il ajoute un signe fixe à leur fin. Même si toutes les lettres du huitième mot disparaissent, la marque subsiste. Entre deux marques de fin, il y a donc **au plus sept groupes non marqués**. Cela reste vrai même si un autre copiste redistribue les lignes tout en conservant les mots.

Voici trois suites de huit groupes sur f81v. Les deux [transcriptions ZL](../../voynich_20261028/data/ZL3b-n.txt#L4767-L4778) et [IT](../../voynich_20261028/data/IT2a-n.txt#L3148-L3158) concordent. Lire les dernières lettres des groupes. Dans ces transcriptions, les caractères latins sont des noms de signes sans valeur sonore établie.

| Locus | Groupes, dans l’ordre | Finales possibles |
|---|---|---|
| [f81v.2, rangs 2 à 9](https://collections.library.yale.edu/iiif/2/1006221/290,234,2346,916/1750,/0/default.jpg) | `okaiin kair okal sar ol kain olkain al` | n, r, l |
| [f81v.5, rangs 1 à 8](https://collections.library.yale.edu/iiif/2/1006221/290,234,2346,916/1750,/0/default.jpg) | `okaiin daiin otain chckhy okeedy qoky kar daiin` | n, y, r |
| [f81v.12, rangs 1 à 8](https://collections.library.yale.edu/iiif/2/1006221/822,896,1769,430/full/0/default.jpg) | `qol ol chdy shedy qokedy ytedy chetedy lkedey` | l, y |

Les deux premières rangées ne laissent que `n` et `r` en commun. La troisième ne contient aucune de ces finales. Il n’existe donc **aucun signe** répondant à la règle sur ces trois passages. Une seule occurrence de la marque par fenêtre aurait suffi.

Sur les photos, la cinquième ligne se poursuit après `qoky`. La [transcription CD](https://www.voynich.nu/data/CD2a-n.txt) s’arrête là, avec six groupes. Elle ne permet pas de contrôler cette fenêtre. La transcription GC a bien neuf groupes. Le détail et les autres contradictions sont dans le [relevé sur images](PHOTOS.md).

## Le résultat dépasse le seul exemple

- Quand on accepte les lignes visibles telles quelles, **1 610 des 4 130 lignes** traitées comme au tour 15 ont la finale dominante `y`. Il en faudrait 4 130. À [f2r](https://collections.library.yale.edu/iiif/2/1006078/1550,494,745,594/full/0/default.jpg), regarder les quatre rangées à droite de la tige. Elles finissent en `n d n y` selon les deux transcriptions. [Décompte](resultats/endings.csv).
- Quand on oublie les limites des lignes d’origine, il reste 142 fenêtres de huit mots sur les rangées entièrement concordantes en A et 1 156 en B. **Aucune finale constante ne convient**, même si les deux ensembles de Currier ont chacun leur propre marque. Il faudrait permettre au minimum 4 et 11 exceptions de position respectivement. En lisant dans l’autre sens, il faut 14 et 71 exceptions. Les fenêtres sont recouvrantes. Ce ne sont pas des essais indépendants. [Découpage et couvertures](resultats/recut.csv).
- Dans un [contrôle supplémentaire après examen](resultats/same_page.csv), 102 faces ont au moins une fenêtre concordante et 6 contredisent la règle sur leur propre texte en lecture de gauche à droite. Ce sont f80r, f81v, f104r, f104v, f107r et f112r. [Trois passages par face](resultats/same_examples.csv). Les 96 autres ne l’authentifient pas. Une seule fenêtre sur une page ne peut jamais écarter tous ses signes finaux.
- Lors de la [calibration](resultats/recut_control.csv), après redistribution en rangées de 9 à 20 mots, le programme retrouve uniquement la vraie marque dans 75 cas sur 75. Il accepte aussi une marque dans 6 des 75 mélanges adverses. Il serait donc dangereux d’en déduire une clé par simple compatibilité. [Critères et limites](RECOPIE.md).

## Les signes qui accompagnent une lettre

Certaines lettres sont écrites avec deux signes dont le second est une marque spéciale. Dans les 25 simulations, il y a au plus quatre marques spéciales, chacune placée immédiatement après sa base. Un mot intérieur ne commence jamais par une marque. Deux marques ne se suivent pas. Une base ne porte jamais deux marques différentes. Une fusion peut aussi produire la base seule. J’ai accordé à une même table les maxima de toutes les simulations, avec neuf bases possibles dont trois libres de paraître aussi sans marque. J’ai laissé le programme choisir les signes et les correspondances.

Sur 75 textes témoins à clés cachées, les secondes positions de ces paires représentent **25,57 % à 40,15 %** des signes des mots intérieurs. Le programme admet toutes les vraies solutions et retrouve exactement l’ensemble maximal correct dans 70 essais. C’est moins que les 95 % exigés pour identifier des lettres. On peut toutefois fournir une borne supérieure à la place disponible pour ces signes. [Étalonnage](ETALON.md).

| Prose concordante ZL et IT, lecture de gauche à droite | Groupes | Signes | Maximum exact sans retrait | Plafond en écartant jusqu’à 1 % des groupes |
|---|---:|---:|---:|---:|
| A, caractères EVA | 3 992 | 19 435 | 610 · 3,14 % | 1 083 · 5,57 % |
| B, caractères EVA | 8 432 | 44 671 | 1 525 · 3,41 % | 1 722 · 3,85 % |
| A, unités regroupées | 3 992 | 15 617 | 126 · 0,81 % | 1 083 · 6,93 % |
| B, unités regroupées | 8 432 | 37 752 | 659 · 1,75 % | 1 722 · 4,56 % |

Ces plafonds sont rapportés au nombre **initial** de signes et arrondis au centième. La borne avec retraits peut surestimer le maximum. Sur les **80 découpages et orientations** contrôlés, y compris par main, dans les deux sens et avec d’autres transcriptions, le plus grand plafond vaut 14,25 % en chiffres arrondis. Un [calcul indépendant, plus permissif](resultats/independent.csv), reste lui aussi sous les taux des montages sur les huit cas de concordance A/B et de sens de lecture. [Toutes les bornes](resultats/bounds.csv) · [Toutes les possibilités exactes](resultats/edges.csv).

Ceci mesure l’ampleur de cette opération possible sur les mots intérieurs **des lignes visibles**. Si les lignes ont été recoupées, des marques marginales peuvent maintenant se trouver à l’intérieur et seule l’épreuve des fenêtres conserve directement sa justification. Une langue où les lettres dédoublées seraient rares pourrait avoir un taux bien inférieur à ceux des contrôles. Cette observation n’élimine donc pas l’écriture à plusieurs signes en général.

## Ce qui a été reproduit

Les [16 mesures des deux moitiés du Voynich et les valeurs tchèques](resultats/published.csv) se retrouvent directement à partir des données publiques. Dans les quatre autres langues, les noms des [exemples publiés](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/results/round15_ambiguity.txt) indiquent le début du premier livre des Chroniques. En adoptant ce départ, je retrouve les [200 valeurs restantes](resultats/chronicles.csv). Au total, **250 valeurs sur 250** pour les simulations à la précision publiée, en réappliquant les règles gagnantes sans refaire leur sélection. Ce sont huit mesures et deux distances par règle, pas 250 confirmations indépendantes. [Ordre et recouvrement](ORDRE.md).

**Verdict.** Ces simulations démontrent que plusieurs langues peuvent être transformées de façon à reproduire des moyennes proches. Une utilisation littérale de leurs marques fixes sur les groupes transcrits est incompatible avec la page. Les marques variables, les abréviations, la fusion de signes et d’autres tailles de blocs restent ouvertes. Aucun mot du manuscrit n’est traduit par cette expérience.

[Protocole](PROTOCOLE.md) · [Reproduction](METHODS.md) · [Audit des noms de plantes](PLANTES.md) · [Sources](sources.csv)
