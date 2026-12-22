# Round 14 · Quand deux plantes sont citées, laquelle fleurit en avril ?

22 décembre 2026 UTC · [English summary](SUMMARY_EN.md) · [Méthode et reproduction](METHODS_EN.md) · [Sources et sélection](ORIGINS.md) · [Protocole](PROTOCOL.md) · [Décision pour les agents](decision.json)

**Arrêt avant le Voynich.** Sur les 35 passages originaux retenus, le lecteur a raison 31 fois. Une règle qui associe la première plante au premier mois proposé rencontré dans le texte donne exactement les mêmes réponses, jusqu’aux quatre erreurs. La proximité fait un peu mieux, avec 32 bonnes réponses. Ces livres ne démontrent donc aucun avantage de notre lecteur sur ces raccourcis. Le manuscrit n’a reçu aucun score.

![Chaque colonne correspond à un passage. Le lecteur et l’ordre se trompent dans les quatre mêmes colonnes. Les mêmes textes simulés donnent 40 000 réponses justes contre le bon registre et 19 926 contre un autre.](validation-fr.png)

## Le piège d’avril

Dans [*The Book of Bulbs* de Samuel Arnott](https://www.gutenberg.org/cache/epub/44843/pg44843-images.html), la première plante, *Sprekelia formosissima*, peut être mise en terre en avril. Ses fleurs apparaissent vers juin. Une seconde plante, *S. Cybister*, fleurit vers avril. Le lecteur doit choisir entre ces deux attributions.

| Plante | Mois de floraison indiqué par Arnott | Réponse du lecteur |
|---|---|---|
| *S. formosissima* | Juin | Avril |
| *S. Cybister* | Avril | Juin |

Le mot « avril » est parfaitement repérable. Pour répondre, il faut distinguer l’action de planter de celle de fleurir. Le lecteur échoue, même avec les plantes et les mois déjà balisés. La proximité échoue aussi. Le cas 195 commence à la ligne 3112 de l’édition 44843. Le groupe éditorial de cet ouvrage était déjà représenté au Round 9. Il sert ici d'illustration interne.

À l’inverse, [John Parkinson, en 1629](https://www.gutenberg.org/cache/epub/69425/pg69425-images.html), décrit d’abord un asphodèle blanc, puis un jaune. Plus loin, il donne juillet pour le jaune et août puis septembre pour le blanc. Le lecteur associe correctement les deux premiers mois à leurs sujets malgré l’ordre inversé. C’est son **seul gain sur l’ordre** dans tout le dossier imprimé. Ce passage a attiré notre attention avant la sélection supplémentaire. Nous lui avons même fourni les deux bons en-têtes. Une fois cet exemple écarté, le lecteur et l’ordre réussissent tous deux les 14 autres cas de cette série. [En-têtes et passages, dont la ligne 10012](controls/cross.csv).

## Qu’avons-nous réellement vérifié ?

Le [Round 13](https://github.com/alxbouchard/voynich-research/pull/43) montrait qu’un procédé regardant une image pouvait donner l’impression de transmettre une information sur elle. Cette fois, la question porte sur un lien à deux possibilités. Deux plantes, deux mois et deux appariements sont proposés. Dans les contrôles construits, le choix entre les deux appariements dépend d’un tirage invisible au lecteur. On change ensuite la formulation, puis le fait lui-même.

Pour les livres, la réponse attendue est le premier mois explicite de l’expression de floraison attribuée à chaque sujet. Ce mois peut désigner la fin d’une floraison. Nous n’avons vérifié ni l’exactitude botanique des livres ni la saison réelle d’une plante. La sélection des noms, de leurs alias et des deux mois candidats apporte déjà une part importante de la lecture.

Les [64 publications anglaises](controls/sources.csv) ont des identifiants différents des 107 du Round 9 et des 13 du Round 13. Le repérage automatique a parcouru [98 322 blocs](controls/coverage.csv), titres et éléments annexes compris. J’ai examiné les [295 passages candidats](controls/screening.csv) dans 43 titres, puis conservé 35 passages de 13 titres, dont deux tableaux et une publicité. Les 21 autres publications n’avaient aucun passage signalé par ces filtres. Les séries complémentaires portent le total des publications contributrices à 18. Rien ne justifie de les appeler 18 auteurs indépendants.

| Matériel | Cas | Lecteur | Ordre | Proximité |
|---|---:|---:|---:|---:|
| [Passages d’origine](controls/anchors.csv), 13 titres | 35 | 31 | 31 | 32 |
| [Deux fiches assemblées](controls/joins.csv), 2 titres | 80 | 77 | 77 | 77 |
| [Deux extraits de prose assemblés](controls/joins.csv), 9 titres | 27 | 27 | 27 | 27 |
| [Renvois choisis chez Parkinson](controls/cross.csv), exploratoires | 15 | 15 | 14 | 0 |

Une abstention compte comme un échec. Pour la proximité, deux égalités dans les passages d’origine et 15 chez Parkinson, où les en-têtes précèdent tous les mois. Les deux notices d’une paire assemblée proviennent du même ouvrage. L’auteur n’a pas rédigé leur juxtaposition. Les quatre lignes ne sont pas additionnées en un score de validation.

Sur les 35 passages d’origine, le lecteur s’en remet à l’ordre 33 fois. Les deux autres réponses, guidées par des renvois, aboutissent au même choix. La proximité corrige trois erreurs mais s’abstient deux fois. Même un lecteur parfait aurait ici au maximum trois points d’avance sur la proximité, soit 8,6 points de pourcentage. C’est moins que les quatre cas sur 40 recherchés en simulation. Ce constat de plafond ne transforme pas 35 passages en un lot de 40. [Réponses individuelles](results/printed.csv) · [Résultats par publication](results/printed_summary.csv) · [Erreurs et désaccords](results/discordances.csv).

## Un mécanisme peut transmettre un fait

Dans la réserve simulée, chaque famille compte 1 000 lots de 40 décisions. Les 200 lots de mise au point par famille restent séparés. Une seule version tirée au sort compte pour la réponse principale. La récupération robuste exige aussi de suivre le fait à travers deux formulations et leurs inversions. La dernière colonne ci-dessous compte des lots, les deux précédentes des décisions.

| Ce que reçoit le producteur | Lecteur sur 40 000 | Ordre sur 40 000 | Récupération robuste sur 1 000 |
|---|---:|---:|---:|
| Le fait, deux clauses directes | 40 000 | 40 000 | 1 000 |
| Le fait, renvois connus | 40 000 | 19 961 | 1 000 |
| Le fait, renvois distants et variantes | 37 973 | 19 964 | 999 |
| Le fait, règle mécanique fixe | 40 000 | 20 276 | 1 000 |
| Un choix de gabarit indépendant | 20 038 | 20 038 | 0 |
| Un indice visuel indépendant | 20 109 | 20 034 | 0 |
| Des fragments copiés indépendamment | 19 976 | 19 974 | 0 |
| Texte identique aux renvois connus, autre corrigé | 19 926 | 20 055 | 0 |
| Le fait, renvois inconnus du lecteur, épreuve supplémentaire | 20 010 | 20 010 | 0 |

Trois observations se complètent.

1. **Le même texte peut répondre à une question et échouer sur une autre.** Pour chaque essai avec renvois connus, le témoin avec un autre corrigé reçoit exactement le même texte. Seul le registre des faits recherchés change pour la réponse principale. Le score passe de 100 % à 49,815 %. Ce témoin est apparié à l’original.
2. **Une règle mécanique peut réussir à 100 %.** Si elle connaît le fait, elle peut le noter en appliquant une convention fixe. Réussir ne suffit donc pas pour établir qu’une personne écrit en langue naturelle, ni même qu’elle souhaite être comprise.
3. **Un vrai renseignement peut rester invisible.** Quand le rédacteur emploie exclusivement des termes de renvoi absents de l’apprentissage, le lecteur obtient 50,025 % et ne réussit aucune récupération robuste. Le fait figure pourtant dans la construction. Un résultat voisin du hasard ne prouverait pas que le texte est vide.

Les contrôles obligatoires passent dans leurs familles simulées. Le [décompte des formes distinctes](results/variety.csv), effectué après les scores, montre que les 40 000 choix principaux mobilisent seulement 16 formes différentes pour la règle mécanique, 1 200 pour les renvois connus et 25 249 pour les renvois distants. Il s’agit de répétitions d’une expérience sur des constructions délimitées. Par construction, leur texte ne change pas quand on inverse un fait qu’ils ne voient pas. Sur la seule réponse principale, ils franchissent le seuil de précision dans 7, 11, 9 et 4 lots sur 1 000 respectivement. [Réserve](results/reserve_summary.csv) · [Détail des lots](results/reserve.csv) · [Mise au point séparée](results/development_summary.csv).

## Pourquoi je m’arrête ici

Le [protocole](PROTOCOL.md) exigeait au minimum 14 groupes indépendants, chacun avec au moins 40 cas et assez d’inversions pour départager les règles. Aucun groupe de passages originaux n’atteint ce volume. Le maximum est de six. Les deux séries de 40 fiches assemblées se résolvent tout aussi bien par l’ordre. Les livres ont été examinés pour constituer les exemples, sans deuxième annotation indépendante. La seconde [implémentation des calculs](audit.py) vérifie les résultats du logiciel, elle ne valide pas mes attributions.

Sur le Voynich, nous n’avons pas de série comparable où l’identité des deux sujets et des deux attributs serait démontrée et où une autre source donnerait la bonne association à l’insu du lecteur. Une plante supposée reconnaissable ne fournit pas ce corrigé. **Le Round 14 ne tranche ni la présence d’un message, ni l’imitation, ni la langue.** Aucun seuil n’a été abaissé, aucune seconde mouture n’a été essayée sur les livres ouverts.

La donnée qui justifierait une reprise serait une série inédite de correspondances contrôlables par une autre source, avec des cas où l’ordre et la proximité se trompent de façon prévisible. Une nouvelle proposition devrait montrer à l’avance comment départager ces réponses. Refaire le même test sur les mêmes cas servirait à vérifier le logiciel.

## Reproduire

Depuis le dossier de l’étude ou l’archive extraite, avec Python 3.10 ou plus récent.

```sh
python3 -B replay.py --tables-only
python3 -B -m unittest -v test_round14
python3 -B replay.py --workers 4
```

La première commande recalcule les choix imprimés grâce aux [positions enregistrées](results/positions.csv). La dernière refait les simulations hors ligne. Les [instructions de reproduction intégrale](METHODS_EN.md#reproduction) précisent comment vérifier les 64 textes et refaire aussi les calculs par une seconde méthode. Les fichiers des livres ne sont pas redistribués. [Empreintes](MANIFEST.sha256) · [Vérifications](results/audit.json) · [Plan initial](planning/PROPOSITION.md) · [Gel de la méthode](DESIGN.md) · [Gel avant la réserve](FREEZE.md).
