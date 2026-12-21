# Expérience 22 · Quelles notices Stolfi a-t-il déjà examinées ?

21 décembre 2026 · [Protocole](PROTOCOLE.md) · [Inventaire par identifiant](NOTICES.csv) · [Reproduction hors ligne](METHODS.md)

**Sur les 366 notices recensées, aucune ne dispose d’un historique qui garantisse son indépendance.** Dans les fichiers de travail de Jorge Stolfi, 59 identifiants du *Shennong Bencao Jing* apparaissent en lien avec des passages du Voynich. On écarte aussi 53 autres identifiants par prudence. Les 254 restants ont un historique incertain. La colonne `admissible` vaut donc 0 partout selon la règle 4 du protocole. Aucun nouveau rapprochement n’a été recherché.

## Traces retrouvées

Chaque ligne du CSV reçoit la première classe applicable du tableau. Les autres colonnes conservent les recoupements. Un 0 dans une colonne de source indique seulement l’absence de trace relevée dans cette source.

| Classe | Nombre | Motif |
|---|---:|---|
| couple | 53 | Un nom de [fichier .dic](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/dics/) relie le code à un passage. 395 fichiers représentent 79 couples distincts, variantes 0 à 4 regroupées. Pour 21 codes, plusieurs passages sont mentionnés. |
| repere | 10 | [Fiche de travail](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/cribs/) sans couple dans cet index. Sur 55 codes avec fiche, 45 figurent aussi dans la classe précédente. |
| extrait | 9 | [Extrait préparé](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/bencao/clean/wh/) sans les deux indices précédents. Les trois premières classes couvrent les 72 codes identifiés. |
| ancien | 6 | Identifiant supplémentaire cité dans les [anciens fichiers de travail](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/by-hand/) en regard d’un ou plusieurs passages. |
| cite | 17 | Stolfi a cité 21 identifiants pour leurs répétitions en [mai, message 534](https://www.voynich.ninja/thread-4746-page-54.html). Quatre étaient déjà comptés. |
| plage | 16 | Reste de b1.2.018 à b1.2.046. Stolfi indique une douzaine d’essais dans cet intervalle sans les énumérer. Par prudence, tout l’intervalle est écarté. |
| revision | 1 | b3.3.579 apparaît dans une note de scission avec un ancien identifiant déjà examiné. Son indépendance reste incertaine. |
| inconnu | 254 | Aucun des indices ci-dessus. À vérifier avant toute sélection. |

### Pourquoi les seuls fichiers récents ne suffisent pas

Le [coq, b1.4.096, f105v.32](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf#page=7) et [b1.4.100, f114r.04](https://www.voynich.ninja/showthread.php?mode=threaded&pid=95530&tid=4746) sont déjà publiés. Les anciens fichiers ajoutent b1.2.023 dans [f105v.18](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/by-hand/f105v.18.txt), b1.4.101, b2.5.118, b3.2.035 et b3.2.039 dans [f107r.48](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/by-hand/f107r.48.txt), puis b3.3.080 dans [f114r.04](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/by-hand/f114r.04.txt). Ces références documentent des pistes envisagées. Elles ne disent pas lesquelles l’auteur a retenues.

L’[ancienne fiche b3.3.080](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/by-hand/JUNK/b3.3.080.txt) porte le titre 郁核. Le [fichier de décembre](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/bencao/ctp/bencao-5.utf), lignes 41–49, 815–819 et 1059–1063, mentionne b2.5.519, b3.3.579 et b3.3.080 dans la révision. Ce dernier numéro désigne désormais 鼠李. Sur sept identifiants absents en [février](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/bencao/ctp/SAVE/2026-02-22-110000/bencao-3.uts), six ont déjà un extrait. Le septième est précisément b3.3.579. Le changement de numérotation ne fournit donc aucune réserve garantie.

### Limite et décision

Stolfi [évoque en juillet environ 35 propositions sur 67 essais](https://www.voynich.ninja/thread-4746-page-81.html) sans donner dans ce bilan la liste exhaustive des échecs. Les [52 codes cités en novembre](https://www.voynich.ninja/showthread.php?mode=threaded&pid=95308&tid=4746) figurent parmi les 72 extraits actuels. Ces nombres portent sur des opérations et des dates différentes. Les [comparaisons globales antérieures](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/../072/Note-072.txt) compliquent aussi l’identification de passages indépendants.

Suspendre le test prospectif. Il faut un relevé daté des identifiants et passages déjà examinés, y compris les essais abandonnés et les traitements globaux, avec les versions utilisées. Un lecteur indépendant à qui on masque les propositions publiées pourrait en évaluer la reproductibilité. Cette relecture seule ne validerait aucune traduction.

## Refaire le relevé

Depuis la racine du dépôt, exécuter `python3 -B research/2026-12-21-experience-22/reproduire.py --check`. Le [script](reproduire.py) repart de quatre relevés datés. Il vérifie chaque octet du CSV, y compris les identifiants, les recoupements et l’ordre des lignes. Sans option, il écrit le CSV sur la sortie standard.

La [note P51, ligne 45](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_phase51/research_notes/anchor_search/SEARCH_NOTE.md#L45) signalait que l’article de Stolfi était inaccessible lors de cette recherche. Nous avons pu le consulter pour ce relevé. Les travaux antérieurs restent inchangés.

Le CSV donne la ligne dans `bencao-5.utf` (SHA-256 `19143f7b91fc14bbdfdb961c57ffc2e61f2d7b8b11620b9b507d57466b91db0b`). La ligne 296 porte à la fois une annotation et l’identifiant b1.2.070. Le relevé des noms `CODE-bN.N.NNN.utf` du dossier wh concorde avec ceux de [py](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/bencao/clean/py/) et [en](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/Notes/077/bencao/clean/en/). Le script utilise la liste wh pour retrouver les fiches et les fichiers .dic par code. Les colonnes by_hand et archive_junk signalent un fichier nommé par identifiant. Les passages et textes chinois sont omis du CSV. Relevé public partiel, répertoires modifiables, aucun accès au journal privé de l’auteur.
