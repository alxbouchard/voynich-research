# 121 · Cinq mots dans une page. Qu’est-ce qui les oblige à être là ?

**Il existe au moins deux façons très différentes de placer les cinq mots proposés par Hauer et Kondrak. Aucune des cinq positions ne s’impose.** En prenant l’une des préparations possibles de la page, on peut toutefois isoler une contrainte de clé. Cette contrainte contredit celle de la première ligne publiée en 2018. Les essais des auteurs sont distincts. Je compare ce qu’il faudrait pour en faire **une seule** lecture du manuscrit.

**Complément de l’[étude 124](../2026-12-15-lettres-repetees/RAPPORT.md).** Le fichier publié par Reddy donne une autre version de f1r. Ses 72 premiers groupes comptent 243 positions, dont deux astérisques. Les résultats ci-dessous restent propres aux préparations de `voynich.now` annoncées ici.

## Une lettre supplémentaire

Dans [la publication de 2016, p. 84, section 5.4](https://aclanthology.org/Q16-1006.pdf#page=10), les auteurs signalent cinq exemples après inspection d’une sortie de programme. Ils n’indiquent pas leur emplacement. Le tableau donne deux possibilités trouvées ici avec les seuls groupes sans astérisque. Les positions sont des rangs à partir de 1, dans les 72 premiers groupes de f1r. Les gloses viennent des auteurs et ne désignent aucun dessin identifié.

| Forme donnée | Glose proposée | Possibilité A | Possibilité B |
|---|---|---|---|
| הצר | étroit | 20 · `QAR` | 22 · `8AD` |
| איכר | agriculteur | 11 · `2OR9` | 59 · `SO89` |
| אור | lumière | 66 · `ZOR` | 27 · `ZO8` |
| אויר | air | 6 · `ZOR9` | 71 · `ZO89` |
| אש | feu | 39 · `OE` | 63 · `O2` |

La graphie proposée pour « air » reprend exactement les lettres de « lumière » et ajoute le **yod**. La même lettre doit aussi figurer dans le deuxième mot. Si une lettre a un seul signe propre et si le scribe a réordonné les lettres à volonté, ces inclusions subsistent. Les deux colonnes ajoutent le signe `9`. Il en va de même pour [tous les placements avec astérisque littéral et sans les groupes douteux](resultats/main_positions.csv).

Voici un exemple de clé pour chaque colonne. Les caractères sont les **codes de transcription** de Currier. Le chiffre `9` est le nom d’un signe.

| Cas | Correspondances |
|---|---|
| A | `9` → י · `Z` → ו · `O` → א · `R` → ר · `2` → כ · `E` → ש · `A` → ה · `Q` → צ |
| B | `9` → י · `Z` → ו · `O` → א · `8` → ר · `S` → כ · `2` → ש · `A` → ה · `D` → צ |

Il est possible de vérifier les deux solutions à la main. Rien ne fixe l’ordre des lettres dans chaque groupe. Les lettres hé et tsadé peuvent même être échangées dans chaque solution, car elles n’apparaissent que dans le premier indice.

## Une contradiction limitée mais vérifiable

Les [quatre clés de la ligne publiée en 2018](../2026-12-14-cle-hebraique/resultats/03-ligne/keys.csv) exigent **`9` → ו, vav**. Ici les cinq indices exigent **`9` → י, yod** sous la lecture littérale de 241 signes. On ne peut donc pas les réunir sous une seule clé injective, même en laissant chaque mot choisir sa propre permutation. Une [seconde énumération par intersections](resultats/audit.csv) vérifie les comptes sans connaître les clés.

Cette vérification n’attribue pas aux auteurs l’usage d’une même clé pour les deux sorties. Elle ne réfute ni tous les usages de l’hébreu ni la possibilité d’une autre transcription. L’[étude 118](../2026-12-14-cle-hebraique/RAPPORT.md) documente séparément l’écart d’une lettre entre 2016 et 2018.

## Ce que l’on a réellement mis dans le test

Les 241 signes annoncés se retrouvent en partant de [voynich.now](https://www.voynich.net/reeds/gillogly/voynich.now) et en laissant seulement `OM` dans `[O82*]OM`. C’est une reconstruction hypothétique. Le [début de f1r.4](https://collections.library.yale.edu/iiif/2/1006076/434,699,541,161/full/0/default.jpg) montre une marque avant l’ovale. CD lit `2OM`. La catégorie IVTFF de f1r est texte, celle de f1v est botanique. Le fichier fourni aux auteurs, ses éventuelles corrections et la convention de comptage restent inconnus. Les sept astérisques du passage de 241 signes occupent sept groupes différents.

| Entrée | Signes | Placements des cinq mots | Clés partielles | Positions imposées | Valeurs imposées |
|---|---:|---:|---:|---:|---|
| f1r, `OM`, astérisque traité comme un signe | 241 | 35 | 52 | 0 | `9` → י |
| Idem, groupes incertains inéligibles | 241 | 27 | 36 | 0 | `9` → י et `Z` → ו |
| Idem, chaque astérisque libre | 241 | 285 | 434 | 0 | aucune |
| f1r, CD, astérisque littéral | 242 | 28 | 42 | 0 | `9` → י |
| f1v, CD | 248 | 361 | 168 | 0 | aucune |
| f2r, CD, sans groupe incertain | 255 | 15 | 8 | 2 | `8` → י, `E` → ו, `P` → כ |
| f26r, CD | 320 | 0 | 0 | — | — |

Les clés ne portent que sur les signes employés par les cinq groupes. Les 35 placements donnent 26 choix de groupes distincts une fois les répétitions regroupées et deux clés par choix. Les 24 codes de la première ligne du tableau incluent l’astérisque. Il n’existe pas d’injection **globale** de ces 24 codes dans 22 lettres. La condition locale est donc généreuse. [Toutes les mesures](resultats/fits.csv) · [Indices et positions](resultats/sites.csv) · [Entrées](resultats/inputs.csv).

Avec les cases libres, `9` perd sa valeur forcée. Même là, le test explicite d’extension des quatre clés de 2018 reste négatif. Si plusieurs signes peuvent noter la même lettre, les cinq indices rentrent partout dans les séries testées, même sur f26r. Dans le cas principal, aucune suite de lettres nouvelle n’est imposée dans les 143 groupes qui suivent sur f1r. Si l’on exclut les groupes incertains, il reste une seule annonce, sur un signe isolé [dont la séparation même est contestée](PHOTOS.md). Aucune confirmation par une lecture externe.

## Pourquoi une liste plausible ne suffit pas

J’ai chiffré 140 passages en hébreu connu de 144 mots chacun et caché la clé. Dans les 72 premiers, cinq vrais mots des mêmes longueurs sont donnés sans emplacement. Leur groupe de lettres est unique dans cette moitié. On cherche ensuite quelles lettres d’autres groupes s’imposent dans les 72 mots réservés. La vérité ne sert qu’à vérifier la réponse. Puis l’un des cinq indices est remplacé par un mot de même longueur dont les lettres n’apparaissent ensemble dans aucun groupe de la première moitié.

| Texte | Passages | Cinq places imposées | Au moins une place et une nouvelle prédiction | Faux indice accepté |
|---|---:|---:|---:|---:|
| Maïmonide, Dispositions humaines | 43 | 1 | 4 | 41 |
| Genèse | 97 | 1 | 4 | 90 |

Toutes les vraies solutions survivent et les 18 prédictions faites lorsque les indices sont exacts sont justes. Il n’y a que **8 passages sur 140** qui passent les deux étapes. Surtout, **131 fausses listes sur 140 sont compatibles**. Les fausses listes donnent même 40 assertions de position erronées et 17 prédictions de groupes erronées sur 22. [Contrôles](resultats/summary.csv) · [Blocs individuels](resultats/controls.csv).

Les cinq formes publiées se recoupent beaucoup. En les implantant exactement à des endroits cachés sur 143 nouveaux montages des **mêmes** textes, les deux étapes réussissent dans 36 cas. Un seul yod changé en bet dans le deuxième indice laisse encore 133 listes erronées compatibles. [Contrôle complémentaire](resultats/plant_summary.csv). La déformation artificielle du texte interdit d’y voir un échantillon linguistique indépendant.

**Conséquence pour les illustrations.** Même si « étoile », « plante », « racine » ou « femme » figuraient réellement sur une page, l’hypothèse qu’ils s’y trouvent ne donne pas leur position. Il manque un emplacement désigné par une preuve indépendante ou une prédiction exacte sur un autre passage. Aucune des équivalences de ce rapport ne doit servir de mot traduit.

[Protocole](PROTOCOLE.md) · [Décision après calibration](ETALON.md) · [Images](PHOTOS.md) · [Méthode et reproduction](METHODS.md) · [Sources](sources.csv)
