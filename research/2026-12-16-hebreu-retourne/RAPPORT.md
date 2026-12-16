# Étude 162 · Que lit-on quand on retourne le feuillet 88 ?

16 décembre 2026 · [Méthode en anglais](METHODS.md) · [Sources](SOURCES.md) · [34 fichiers de résultats](RESULTATS.csv) · [Vérificateur hors ligne](methods/verify.py)

**Verdict.** J’abandonne la lecture directe proposée. Elle oblige le même signe à se comporter comme une lettre hébraïque très rare en fin de mot. Il termine pourtant presque un groupe sur deux dans l’échantillon de contrôle du Voynich. Le test n’identifie aucune langue. L’orientation physique de la feuille sous la plume du scribe reste inconnue.

## De la ressemblance à une prédiction

Un lecteur du documentaire a proposé de tourner l’image de 180° et de lire **הבט**, qui peut bien signifier « Regarde ! » en hébreu. La forme existe dans [Genèse 15,5](https://biblehub.com/text/genesis/15-5.htm). La présence du mot hébreu dans un autre manuscrit donne un témoin vérifiable.

- [Détail à l’endroit](https://collections.library.yale.edu/iiif/2/1037112/1260,1133,550,210/full/0/default.jpg) · [même détail à 180°](https://collections.library.yale.edu/iiif/2/1037112/1260,1133,550,210/full/180/default.jpg) · [ligne entière](https://collections.library.yale.edu/iiif/2/1037112/515,1092,1320,160/full/0/default.jpg) · Beinecke MS 408, f88r, photographie Yale 1037112.
- Le plan du film vers 1 min 27 encadre `okol`. La flèche bleue ajoutée sur la capture montre le groupe 6 de f88r.11, au-dessus du cadre. Le repérage proposé est `[1510,1166,1619,1234)` en pixels. L’étiquette `okol`, plus bas, se trouve en f88r.15. Le mot désigné sur la capture est transcrit **`shy`**.

| Édition du même manuscrit | Ligne f88r.11 en transcription EVA |
|---|---|
| [Zandbergen–Landini, ligne 5706](../../voynich_20261028/data/ZL3b-n.txt#L5706) | `yokeody.cheom.qoor.cheeb.ykeor.shy.sam<$>` |
| [Takahashi, ligne 3701](../../voynich_20261028/data/IT2a-n.txt#L3701) | `yokeody.cheom.qoor.chees.ykeor.shy.sam<$>` |

Le demi-tour met le début visuel de chaque groupe à droite. En lisant alors de droite à gauche, **l’ordre des composants au sein d’un groupe est conservé**. L’ordre vertical des lignes s’inverse. J’ai donc essayé `s → ה`, `h → ב` et `y → ט`. Le groupe `sh` pourrait être un seul signe. Le test de la lettre finale s’applique encore si `y` reste un composant distinct avec une valeur stable.

## 1. Le premier groupe contraint déjà la lecture

Le premier groupe `yokeody` a sept positions. Il doit commencer et finir par *tet*, avec les mêmes lettres aux positions 2 et 5. **Zéro** des 115 612 formes normalisées du lexique satisfait même ces seules contraintes. L’ajout d’homophones qui font converger plusieurs signes vers une même lettre ne change rien. Une graphie absente du lexique reste possible.

Sur les trois derniers groupes `ykeor.shy.sam`, en revanche, la lecture imposée autorise **7 037** combinaisons de formes attestées sous une substitution injective, ou **36 660** si deux signes distincts peuvent avoir la même valeur. Ces combinaisons n’ont reçu aucun score de grammaire ou de sens. Pour la ligne entière, le compte reste nul dans les deux éditions et sous les deux règles.

Le programme autorise les 441 solutions témoins, dont une expression biblique attestée. Il trouve au moins deux solutions dans 439 cas. Les passages de contrôle sont dans le lexique par construction. Ce test mesure la compatibilité d’une clé partielle, sans avoir à reconstruire une langue.

[Voisinage et ligne](results/K_summary.json) · [Contrôles de compatibilité](results/K_controls.csv) · [Règle](methods/WORD.md)

## 2. Le test décisif se déroule loin du mot choisi

J’ai écarté les feuillets 80 et 81 et toutes les lignes contenant `shy`, puis retenu les 858 lignes de prose P0 où les deux transcriptions coïncident sans lecture ou espace incertain. Le test porte sur les groupes de 3 à 8 caractères EVA. La comparaison hébraïque retient les mêmes longueurs en lettres. Elle n’impose aucune correspondance de langue, de genre ou de scribe entre les livres.

| Dernier caractère | Cas | Total | Part |
|---|---:|---:|---:|
| Voynich, `y` | 2 627 | 5 830 | **45,06 %** |
| Dix textes témoins, *tet* | 1 305 | 240 667 | **0,54 %** |
| Manuscrit hébreu Or. 10037, *tet*, contrôle secondaire | 76 | 30 918 | **0,25 %** |

Avant le décompte, j’avais fixé une limite large à **5 %**. Les 53 feuillets avec au moins 30 groupes la dépassent tous. La part varie de 22,10 % à 57,00 % selon la longueur. Le décalage persiste sur les deux éditions prises séparément. Le taux hébreu maximal observé parmi les dix textes de taille suffisante est 1,09 %.

Sur 237 extraits chiffrés de 1 000 mots, le test conserve 236 vraies clés. Après ajout de dix exemples du mot proposé, il en conserve 235. Il rejette dans les deux cas les 237 permutations où *tet* remplace une lettre finale fréquente choisie sur un autre texte. Ce dernier chiffre concerne cette erreur particulière. Il ne mesure pas toutes les fausses clés possibles.

[Feuillets](results/T_folios.csv) · [Comptes par longueur](results/T_data.json) · [Étalonnage](results/T_gate.json) · [Chaque bloc](results/T_blocks.csv)

## 3. Peut-on sauver la lecture en changeant de lettre ?

Cette question a émergé **après** le test précédent. J’ai figé une comparaison exploratoire plus générale avant l’ouverture de 30 autres éditions. Je laisse libres les longueurs et tout l’intérieur d’un groupe. Je suppose uniquement qu’un groupe donne un mot et que chaque dernier caractère EVA impose toujours la même dernière lettre.

Si quatre fins de groupe couvrent 90 % des cas, elles doivent produire au plus quatre lettres couvrant au moins 90 % des mots. Le raisonnement vaut pour n’importe quel choix de lettres et autorise plusieurs signes à donner la même lettre. Pour les quatre premières concentrations cumulées, j’ai fixé les plafonds à 35 %, 55 %, 70 % et 82 %.

**29 titres de taille suffisante, 1 344 640 mots examinés**, au plus 100 000 par titre. Les 661 blocs complets de 2 000 mots passent tous les quatre critères. Le maximum pour une seule finale dans un bloc est 501 sur 2 000, soit **25,05 %**. Les passages partagent parfois auteurs, citations et formules. Cette comparaison ne représente pas toutes les formes d’hébreu.

| Groupes de toutes longueurs | `y` final | Part minimale | Exceptions au moins, quatre critères réunis |
|---|---:|---:|---:|
| Mêmes 858 lignes claires | 2 737 / 6 283 | 43,56 % | 538 |
| ZL, toutes les lignes P0 retenues | 12 344 / 32 701 | 37,75 % | 899 |
| IT, toutes les lignes P0 retenues | 13 062 / 32 183 | 40,59 % | 1 889 |

Pour les deux dernières lignes, les occurrences de `shy` sont réintégrées. Chaque virgule incertaine peut ajouter un mot au dénominateur. Une seule finale certaine par champ entre points peut contribuer au numérateur. Il s’agit d’une borne sur les découpages marqués. Elle ne couvre pas d’autres frontières de mots entièrement absentes des transcriptions.

Dans le premier cas, à effectif constant, 2 737 − ⌊0,35 × 6 283⌋ = **538**. Si l’on garde toutes ces finales et qu’on ajoute seulement des mots au dénominateur, il en faudrait au moins 1 537. Pour IT, c’est la somme des quatre finales dominantes qui impose le plus d’exceptions. Les excès se recouvrent, on retient le maximum. Ces chiffres ne mesurent pas le nombre de fautes des scribes.

**Contre-exemples conservés.** Les sections H et P et la main attribuée 1 de ZL, considérées séparément, satisfont les plafonds. Une règle lisant la dernière lettre à partir du *premier* caractère EVA satisfait également les plafonds dans les trois séries. Ce sens exige une autre convention de lecture. Mélanger les finales entre les mots témoins détruit les correspondances tout en laissant passer les 661 blocs. Réussir le test ne prouve donc pas que l’on sait lire.

[Règle et choix antérieurs aux nouveaux témoins](methods/BOUND.md) · [Titres](results/E_books.csv) · [Blocs](results/E_blocks.csv) · [Deux sens](results/E_total.csv) · [Sections et mains](results/E_bygroup.csv) · [Détail par ligne](results/E_rows.csv)

## 4. Ce que montrent les photographies

J’ai entraîné un lecteur de lignes sur 34 pages du manuscrit hébreu Or. 10037, réglé le modèle sur 8 autres et évalué sur les 20 pages restantes. Son taux d’erreur est de 2,59 % sur 55 686 caractères, espaces compris. Il préfère le bon sens sur les 1 519 lignes assez longues. Il en accepte 1 337 au seuil fixé et n’accepte aucune des 1 146 lignes latines témoins, chaque fois en essayant les deux orientations.

**Échec à l’extérieur de ce livre.** Le lecteur manque le mot hébreu authentique dans le [codex de Léningrad, page 14 du fichier](https://upload.wikimedia.org/wikipedia/commons/d/d4/Leningrad-codex-01-genesis.pdf#page=14). Il produit `מבפ` à la place de `הבט`. Le mot entier manque dans les lignes d’évaluation d’Or. 10037. La capacité à reconnaître cette forme dans d’autres écritures reste donc sans contrôle positif réussi.

Dans le cadre étroit du style appris, aucune des 466 lignes du Voynich sur 79 feuillets ne franchit le seuil, dans les deux sens. Sur 65 repères communs avec `shy`, les 63 zones localisées sur 62 repères et 43 feuillets ne donnent jamais exactement `הבט`. La ligne du film, examinée à part, reste sous le seuil. Les sorties forcées du modèle ne sont pas des lectures. [Scores](results/V_decision.json) · [Contrôles et échec extérieur](results/V_checks.json) · [Couverture des zones](results/V_anchor_coverage.csv) · [Tous les scores de l’image](results/V_target.csv)

L’ordre vertical des lignes peut-il nous aider ? Sur un livre à direction connue, dix séparations autour de titres donnent la bonne direction et cinq restent muettes. Dans le Voynich, après exclusion des quatre feuillets pilotes, cinq feuillets favorisent la progression de haut en bas sur l’image habituelle, un l’inverse et trois s’abstiennent. Il fallait au moins douze feuillets informatifs. Il n’y en a que six. Les dessins et des lignes centrées intercalées brouillent même certains cas. [Les 13 vues à vérifier](results/L_crops.csv) · [Les votes](results/L_result.json) · [Les règles](methods/LAYOUT.md)

## Où je m’arrête

Je déclare forfait sur cette lecture. Une écriture tournée, une abréviation entière, une finale qui change avec le contexte ou des espaces différents restent des possibilités. Aucune n’apporte ici une prédiction indépendante du mot suivant. Des [légendes retournées](../2026-12-15-retour-de-plume/RAPPORT.md#L36) existent. Les [78 croisements simulés de S89](../2026-12-14-gestes-du-scribe/RAPPORT.md#L45-L48) donnent les mêmes pixels après inversion de l’ordre des traits dans un modèle à encre uniforme. Déduire la position du scribe exige donc des repères matériels supplémentaires. Pour rouvrir cette piste, il faudrait par exemple une correspondance de signes justifiée ailleurs, fixée avant de lire de nouveaux passages, puis capable de prédire leur contenu. Un lecteur de formes devrait aussi réussir sur d’autres mains hébraïques de même époque.

Un deuxième entraînement complet sur la même machine, avec les mêmes données et la même graine, a reproduit les poids et les scores. Une seconde exécution des calculs avec le modèle figé a reproduit les 34 fichiers de résultats. Cela vérifie le calcul sans apporter de nouveau témoin.

La [concordance reproductible](methods/concordance.py) fournit les deux textes, les passages où ils divergent et les liens vers les images. Dans la prose commune, `okol` apparaît 52 fois sur 51 lignes. Sa dispersion, seule, ne permet pas de le traduire par « inconnu ».
