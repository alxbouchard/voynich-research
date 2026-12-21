# Round 12 / Le deuxieme groupe

**Aucune regle commune solide ne ressort de cette comparaison.** Quand la meme forme est ecrite en tete de ligne et a l'interieur, l'initiale du groupe suivant aide un peu dans le cahier M. Le classement applique dans T se trompe plus souvent qu'il ne reussit. Le test principal avait en outre un defaut de calibration que nous avons pu quantifier apres coup.

21 decembre 2026 UTC | [En deux minutes](CONSTAT.txt) | [181 exemples en texte](review/CAS.txt) | [Lecteur local](review/LECTEUR.html) | [English](SUMMARY_EN.md) | [Reproduction](METHODS_EN.md) | [Sources](ORIGINS.md)

## Le pari du Round 12

Au [Round 11](https://github.com/alxbouchard/voynich-research/pull/36), nous avons examine des formes juste apres une interruption indiquee par la transcription. Cette fois, nous retenons des **lignes sans interruption**. Deux lignes contiennent le meme groupe X entier. Il ouvre la premiere ligne et se trouve a l'interieur de la seconde. Dans chaque ligne, Y vient immediatement apres X.

On melange les deux initiales de Y. Un classement appris dans un autre cahier doit reconnaitre celle qui vient de la deuxieme place. Le programme qui choisit recoit uniquement ces deux lettres et le classement. On cherche ainsi une information de position qui subsisterait au-dela de X, meme pour un X jamais utilise a cette place dans l'apprentissage.

## Le premier exemple donne raison a la regle. Les deux autres la contredisent.

Dans notre [proposition du 20 decembre](plan/PLAN.txt), on avait masque les deux suites de `qokain` sur f77r. Dans la [transcription IT](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L2777-L2780) comme dans [ZL](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt#L4287-L4290), chacune des deux lignes a six groupes. Le point represente un espace certain dans l'edition.

| Paire | En debut de ligne | A l'interieur | Choix appris dans T | Verdict dans M |
|---|---|---|---|---|
| L008 | f77r.31 `qokain.chckhy` | f77r.28 `qokain.olcheedy` | c | Juste |
| L090 | [f80v.40](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L3109) `qokain.ol` | [f80r.15](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L3030) `qokain.chey` | c | Erreur |
| L098 | [f75v.47](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L2626) `qokain.olshey` | [f80r.13](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt#L3028) `qokain.chedy` | c | Erreur |

Les deux dernieres paires ont ete choisies apres mesure pour illustrer la limite. L'entree du comparateur est exactement `o c` dans ces trois cas. A lui seul, un classement de ces lettres ne peut jamais resoudre ces trois exemples. Dans le controle R064, f77r.31 est compare a f80r.15, et les lettres sont toutes deux `c`. Une egalite vaut un demi-point.

## Le transfert dans les deux sens

La liste principale L fixe le nombre de groupes sur la ligne. Le controle right fixe le nombre de groupes restant **apres Y**. Chaque paire fixe aussi le cahier, la main attribuee, la section et la classe de Currier. Les lettres et les balises proviennent des deux transcriptions ASCII. Un groupe de transcription n'a pas necessairement le statut d'un mot.

| Liste | Appris dans | Teste dans | Paires | Justes | Erreurs | Egalites | Score |
|---|---|---|---:|---:|---:|---:|---:|
| L | T | M | 56 | 23 | 14 | 19 | 58,04 % |
| L | M | T | 39 | 13 | 14 | 12 | 48,72 % |
| right | T | M | 39 | 20 | 13 | 6 | 58,97 % |
| right | M | T | 21 | 6 | 10 | 5 | 40,48 % |

Le score vaut (justes + egalites / 2) / paires. Le hasard donne 50 % en moyenne. En donnant autant de poids a chaque sens, on obtient **53,38 %** sur L et **49,73 %** sur right. La decision prend la plus faible des quatre moyennes, deux listes fois deux editions. Les deux lectures aboutissent aux memes choix. Les deux initiales divergentes sur 322 sites reserves concernent L029 et L095. Les deux lectures different aussi sur 5 des 836 initiales d'apprentissage.

- **Ce qui tient.** De T vers M, le nombre de bonnes reponses depasse celui des erreurs d'au moins trois apres chaque retrait prevu. En retirant les six sites attribues a la main 2 dans l'apprentissage T, les scores de ce sens restent identiques.
- **Ce qui echoue.** De M vers T, les ecarts entre bonnes reponses et erreurs sont de -1 et -4. Les retraits donnent de -3 a +5 sur L et de -8 a +2 sur right. La direction n'est pas stable. Sur 2 048 echanges par blocs, 454 atteignent ou depassent le score de L et 1 053 celui de right. Le protocole demandait au plus 5 % dans chaque liste. Ces fractions sont des diagnostics conditionnels, sans garantie d'independance entre les blocs.
- **Portee.** Les 16 autres paires de L donnent 6 justes, 4 erreurs et 6 egalites en demandant l'accord des deux classements. Les 10 autres de right donnent 4, 1 et 5. Leurs effectifs sont trop faibles par cahier pour en faire un troisieme transfert. Elles restent hors decision.

[Choix individuels](results/observed/pairs.csv) | [Comptes](results/observed/cells.csv) | [Moyennes et blocs](results/observed/windows.csv) | [282 retraits](results/observed/leave_one_out.csv) | [Autres cahiers](results/observed/other.csv) | [Decision](results/observed/decision.json)

## Une limite du test decouverte apres la mesure

**Le seuil de 67,5 % etait inaccessible sur L avec ce type de classement.** On peut le verifier une fois les reponses revelees, meme en autorisant un classement different pour chaque cahier, liste et transcription. Ces calculs surestiment volontairement les possibilites du transfert.

1. Sur les 95 paires principales, 31 proposent la meme lettre deux fois. Dans M, ces 19 egalites coutent 9,5 points sur 56. Dans T, les 12 egalites coutent 6 points sur 39.
2. Pour chaque paire de lettres distinctes, une preference fixe commet au moins autant d'erreurs que le sens minoritaire. Ces erreurs incompressibles enlevent 10 points dans M et 6 dans T. Meme en permettant des choix cycliques, la meilleure moyenne vaut (36,5 / 56 + 27 / 39) / 2 = **67,20 %**.
3. Un classement ordonne coute un point de plus dans M. Les votes pour `c` contre `l` sont de 1 contre 0, pour `l` contre `q` de 3 contre 1 et pour `q` contre `c` de 2 contre 0. Respecter ces trois majorites a la fois est impossible. Des classements qui perdent exactement ce point existent. Leur moyenne est (35,5 / 56 + 27 / 39) / 2 = **66,31 %**. Permettre des rangs egaux ne releve pas ce plafond. Le demi-point equivaut en moyenne a un ordre aleatoire entre les lettres a egalite.

La liste right permettait **76,47 %** avec connaissance des reponses. Le classement appris y atteint 49,73 %. Ce controle, l'inversion entre cahiers et les echanges par blocs gardent leur valeur descriptive meme si l'on ignore le seuil. Aucun seuil n'a ete deplace. Les plafonds ne concernent ni les autres groupes, ni les approches disposant d'autres informations.

[Votes orientes](results/audit/orientations.csv) | [Ordres temoins et cycles](results/audit/cells.csv) | [Bornes exactes](results/audit/maximum.csv) | [Comparaison avec les simulations](results/audit/collision_check.csv)

## Pourquoi la calibration a pu reussir

Les 3 500 premiers livres artificiels ont servi a fixer le seuil. Sur 14 000 autres livres, la procedure trouve 986 des 1 000 effets forts, 139 des 1 000 intermediaires et 1 des 1 000 faibles. Le plus trompeur des dix concurrents, une preference differente tiree pour chaque cahier, produit 39 appels sur 1 000. Ces simulations ne produisent que des initiales aux positions du plan, avec leurs dependances. Les textes complets ne sont pas simules.

Dans les 1 000 positifs forts, le maximum de paires aux lettres identiques est **14 en ZL et 16 en IT**, loin des 31 observees dans chaque lecture. Certains concurrents en produisent davantage. La calibration estime donc la sensibilite a un mecanisme precis dont les choix sont beaucoup plus faciles a separer. Elle ne permet pas de dire qu'on aurait retrouve 98,6 % des conventions du manuscrit. La comparaison de ces nombres d'egalites, comme le calcul du plafond, est retrospective.

[Projet d'origine](plan/PLAN.txt) | [Critere d'arret](DESIGN.txt) | [Protocole](PROTOCOL.md) | [Simulations](CONTROLS.md) | [Seuil fixe](FREEZE.txt) | [Calibration](CALIBRATION.md)

## Decision

J'abandonne la revendication d'une preference forte et commune **detectable par ce classement** dans les deux cahiers. L'avantage dans un seul sens merite d'etre conserve comme observation fragile. La part de la main, du sujet et du cahier reste indeterminee. Le seuil inaccessible et la faible sensibilite aux effets moderes empechent d'elargir cet echec a toute convention de position. Rien ici ne determine le sens d'un groupe, l'intention d'un scribe ou la nature linguistique de l'ouvrage.

Les listes de 111 et 70 paires partagent 60 lignes et 40 cibles. Les 302 lignes et les 58 formes X reservees ont ete exclues des deux apprentissages. Les transcriptions avaient deja ete consultees par le projet. Les controles sont internes. Toute nouvelle etude devrait annoncer une prediction differente sur des observations exterieures a cette selection et verifier que ses temoins ressemblent aux cas difficiles qu'elle devra distinguer. Ces paires ne sont plus une reserve.

La serie s'arrete ici. [Procedure de reproduction](METHODS_EN.md) et [origine des donnees](ORIGINS.md). Pour un examen rapide, telecharger le dossier, ouvrir `review/LECTEUR.html` localement ou consulter `review/CAS.txt`. Le lecteur n'utilise ni image ni connexion.
