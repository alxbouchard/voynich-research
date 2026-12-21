# Trois formes apres n et l / Verification du Round 7 en ASCII

**R7-oqo** | 21 decembre 2026 UTC | [Bilan en une page](CONSTAT.txt) | [Exemples et exceptions](review/CAS.txt) | [English](SUMMARY_EN.md) | [Methods](METHODS_EN.md) | [Sources](ORIGINS.md)

Sur [f116r.15](observed/sites.csv#L941-L942), les deux transcriptions donnent cette suite.

```text
daiin.okeedy.qoky.dar.al.keedy
      ^                  ^
```

Le premier groupe se termine par `n`. Le groupe suivant commence par `o` devant `keedy`. A quelques groupes de distance, apres le `l` de `al`, la meme suite `keedy` apparait sans `o`. Sur `f80v.27`, les exemples se presentent dans l'autre ordre, `pshol.kain` puis `oltaiin.okain`.

**La preference locale est identifiable.** Dans les comparaisons de Currier B qui portent sur la meme suite et le meme panneau, la forme sans `o` ni `qo` devient rare apres `n`. La forme avec `o` seul porte l'essentiel de la difference. Cet effet concerne les formes transcrites. Son origine et le sens des groupes restent inconnus.

Cette analyse repond au [complement de la fiche 25](https://github.com/alxbouchard/voynich-research/issues/25#issuecomment-7887906534). Un lecteur y avait deja propose les quatre ecarts pour `o` et `qo`. Nous les avons recalcules, puis pose une question supplementaire. Quand le groupe porte deja une des deux marques, la finale precedente permet-elle de les departager de facon reguliere sur les differents bifeuillets ?

## 1. Le calcul que le lecteur proposait

On appelle **R** la suite de lettres qui reste lorsqu'on retire, uniquement pour comparer, un eventuel `qo` ou `o` initial. Elle commence par `k`, `t` ou `l` et contient au moins une autre lettre. On classe ainsi `keedy`, `okeedy` et `qokeedy` ensemble. La notation ne donne aucune valeur linguistique a R, `o`, `qo`, `n` ou `l`.

Sur les 1 837 lignes communes deja retenues au Round 7, on prend deux groupes voisins d'une meme ligne. Le groupe de droite ne doit pas etre le dernier. On garde pour la comparaison les couples panneau et R observes au moins une fois apres chacune des deux finales. Il en reste 135 en ZL et 131 en IT, sur 41 panneaux et 13 bifeuillets par lecture.

| Lecture | Finale a gauche | R | oR | qoR | Total |
|---|---|---:|---:|---:|---:|
| ZL 3b | n | 2 | 187 | 54 | 243 |
| ZL 3b | l | 93 | 70 | 58 | 221 |
| IT 2a | n | 3 | 185 | 52 | 240 |
| IT 2a | l | 80 | 69 | 59 | 208 |

Les chiffres precedents sont des comptes. Le tableau suivant accorde a chaque couple panneau et R le meme poids des deux cotes, proportionnel a `a*b/(a+b)` pour `a` observations apres n et `b` apres l. Un point correspond a un point de pourcentage.

| Forme | ZL apres n | ZL apres l | Ecart ZL | IT apres n | IT apres l | Ecart IT |
|---|---:|---:|---:|---:|---:|---:|
| R | 0,81 % | 40,15 % | -39,34 | 1,34 % | 35,94 % | -34,60 |
| **oR** | **76,10 %** | **34,06 %** | **+42,03** | **76,40 %** | **35,28 %** | **+41,12** |
| qoR | 23,10 % | 25,79 % | -2,69 | 22,26 % | 28,79 % | -6,52 |
| oR ou qoR | 99,19 % | 59,85 % | +39,34 | 98,66 % | 64,06 % | +34,60 |

Les ecarts sont calcules avant arrondi. Les quatre chiffres du lecteur se retrouvent au dixieme de point. Les 2 267 cases d'origine et les totaux regroupes du [Round 7](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-20-round-7/METHODS_EN.md#L76) concordent exactement pour les comptes. Le controle des ecarts publies utilise la precision du fichier. La somme des deux ecarts est exacte en fractions.

- L'ecart pour les deux marques reunies va dans le meme sens sur les 13 bifeuillets de chaque lecture. Pour `o` seul, il est positif sur 12 en ZL et 13 en IT.
- Pour `qo` seul, on trouve cinq bifeuillets positifs, sept negatifs et une egalite dans chaque lecture. Le signe de la moyenne depend du perimetre.
- Pour les suites en `k`, les 136 occurrences apres `n` en ZL et les 135 en IT portent toutes une marque dans la selection appariee. En prenant aussi les cas sans partenaire, on trouve 9 exceptions sur 356 et 11 sur 360. On lit par exemple `daiin.kedair` sur `f50v.6` en ZL comme en IT.

[Comptes par famille](audit/all_counts.csv) | [Statistiques ajustees](observed/estimates.csv) | [Cas par panneau](observed/cells.csv) | [Tous les sites](observed/sites.csv)

## 2. Les observations qui limitent la conclusion

Sur `f111v.48` on lit `cheykaiin.tain`, avec un `t` juste apres la coupure. Sur `f113r.32`, `otal.okaiin` et `otain.okaiin` ont tous deux `o`. Le registre donne tous les cas ou la meme suite apparait sur une seule ligne apres les deux finales, soit 12 en ZL et 14 en IT. Les deux lectures du meme livre se chevauchent.

Toutes familles confondues, avant l'appariement, on trouve 40 formes nues sur 781 apres `n` en ZL et 42 sur 793 en IT. Apres `l`, elles sont 405 sur 837 et 384 sur 819. Les cas apparies ne sont donc pas representatifs de toutes les jonctions.

La restriction retrospective aux deux groupes identiques au meme rang dans les deux editions avec separateurs concordants et marques locales sures laisse 50 couples panneau et R. L'ecart pour `o` reste de **+35,77 points**, celui pour `qo` passe a **-21,97**, et leur somme tombe a **+13,80**. Ce sous-ensemble ne permet pas d'isoler l'effet des erreurs de transcription de celui du choix des exemples. Il interdit de donner un ecart unique valable partout.

[Comparaisons sur une meme ligne](audit/same_line.csv) | [Formes nues apres n](audit/bare_after_n.csv) | [Par cahier, famille et bifeuillet](observed/parts.csv)

## 3. Distinguer oR de qoR quand les deux sont possibles

Apres exclusion des formes nues et nouvel appariement, 100 couples panneau et R par edition restent comparables. Seuls 49 en ZL et 53 en IT presentent effectivement les deux marques. Dans la famille `l`, il ne reste aucune variation de la marque sur les cas retenus.

| Lecture | oR parmi les marques apres n | Apres l | Ecart ajuste | Bifeuillets positifs / non nuls | Queue unilaterale |
|---|---:|---:|---:|---:|---:|
| ZL | 142/184 | 70/128 | +20,57 | 9/12 | 0,0730 |
| IT | 145/188 | 69/128 | +22,37 | 8/12 | 0,1938 |

Un bifeuillet supplementaire est a egalite dans chaque lecture. L'ecart moyen reste positif apres retrait de tout bifeuillet, de tout cahier, de toute famille initiale ou de toute suite R, un a la fois. Le cahier N presente cependant le sens inverse dans les deux lectures. Les deux nombres de bifeuillets positifs manquent le critere fixe de 0,05. Ce critere suppose des signes sans direction privilegiee, independants entre bifeuillets. Nous conservons l'ecart descriptif et nous arretons la revendication d'une preference conditionnelle forte et commune.

La [calibration](controls/gate.json) a reussi pour les situations simulees. Sur 2 000 essais par situation et par lecture, le controle fort passe 1 981 fois en ZL et 1 988 en IT. Le temoin sans preference passe 28 et 45 fois. Un temoin aux habitudes locales fortes de signe variable passe 45 fois dans chaque lecture. Une preference plus modeste, de rapport de cotes 2, n'est detectee que dans environ 41 % des cas. Les resultats permettent donc encore une association plus faible ou heterogene.

[Plan initial](PLAN.txt) | [Marges et bornes](design/support.json) | [Retraits](observed/leave_out.csv) | [Decision](observed/decision.json)

## 4. Le modele des 239 repetitions

Le modele de Valery35 apprend les frequences des trois formes apres chaque finale. Il peut aussi reprendre quatre groupes de suite et retoucher le premier. Nous avons reprogramme ces operations localement et retrouve les controles numeriques des 36 simulations publiees de B. Aucune execution de code externe. Le total de 239,42 designe des **occurrences** de triplets presents au moins deux fois en B, en moyenne sur douze livres.

| Mesure 501, fins de ligne admises | oR | qoR | Somme | Occurrences de triplets repetes |
|---|---:|---:|---:|---:|
| ZL | +41,06 | +0,61 | +41,68 | 230 |
| IT | +41,21 | -0,56 | +40,65 | 198 |
| V6 initial | -1,25 | -0,51 | -1,76 | 20,33 |
| V6 avec la finale | +38,81 | +0,74 | +39,54 | 21,25 |
| V6 avec la finale et les blocs | +38,94 | +0,07 | +39,01 | 239,42 |

**Le modele retrouve l'ordre de grandeur de la hausse de o.** La moyenne du total est inferieure au +41,68 observe. La seule regle sur la finale suffit deja a approcher l'ecart, alors que les blocs changent surtout les repetitions. Ces frequences ont ete apprises sur les autres bifeuillets du meme texte. L'accord ne permet pas d'attribuer la technique au scribe.

Pour rapprocher la comparaison du Round 7, nous avons garde ses 1 837 lignes et applique le masque de la methode 501 aux memes emplacements ZL. Il rend 318 groupes indisponibles et ramene le nombre de couples apparies de 135 a 132. Le texte donne alors **+41,74 et -2,74** points. Le modele avec blocs donne **+39,59 et -1,50** en moyenne. Il ne laisse que 35 a 59 couples apparies par livre. Aucune des 36 simulations n'offre les 100 observations par finale exigees au Round 7. Nous nous abstenons de conclure sur la conformite du modele a ce test.

[Releve brut par graine](benchmark/raw.csv) | [Appariement sur les memes lignes](benchmark/projected.csv) | [Etendues](benchmark/projected_summary.csv)

## 5. Pourquoi y a-t-il si peu de cas comparables dans le modele ?

Cet examen est retrospectif. Dans les 1 837 lignes avec le masque 501, nous avons compte les suites R observees au moins deux fois sur le meme panneau apres `n` ou `l`. Un meme R sur deux panneaux compte deux fois. ZL en a 254, le modele a blocs en a 95,67 en moyenne. Environ la moitie apparaissent apres les deux finales dans les deux cas.

Meme en reduisant les deux listes au meme nombre de places par panneau et par finale, on attend en moyenne 151,00 couples repetes dans le texte contre 74,23 dans les simulations. En equilibrant aussi la premiere lettre de R, 120,98 contre 61,93. Ces moyennes correspondent a des tirages sans remise calcules exactement, sans nouvelle decision.

Il reste une explication simple. Certains R sont beaucoup plus courants dans le livre que dans le modele. Quand on redistribue les suites sur les places du **meme cahier**, en conservant pour chaque finale et famille les frequences du livre concerne et les places de chaque panneau, on attend deja **247,76 contre 92,49** couples repetes. Sur les 158,33 couples d'ecart initial, 3,06 restent ainsi au-dela de cette comparaison. Les nombres attendus pour les couples apparies sont 137,38 contre 48,03, a comparer aux 132 et 47,25 mesures. Il manque une raison d'attribuer cet ecart a la copie locale. Cette comparaison porte sur les listes completes et se lit separement du calcul a effectifs reduits.

[Comptes](coverage/support.csv) | [Equilibrage](balance/summary.csv) | [Redistribution](frequency/decomposition.csv) | [Calculs exacts](METHODS_EN.md)

## Decision

Nous avons identifie une preference entre deux groupes voisins de certaines lignes de Currier B. L'ASCII ne permet pas de dire si le scribe ajoutait un signe, choisissait une autre forme ou si la coupure est en cause. Aucune langue, aucun sens de mot, aucune intention et aucune convention generale ne se deduisent de ce resultat. Le [test du deuxieme groupe au Round 12](https://github.com/alxbouchard/voynich-research/pull/37) reste distinct et sa conclusion reste inchangee.

Le dossier situe chaque exemple. Ouvrir localement [le lecteur hors ligne](review/LECTEUR.html) ou [le registre texte](review/CAS.txt). Les donnees deja examinees ne constituent pas une reserve pour ajuster le critere. Pour reprendre le calcul, voir [la methode et les commandes](METHODS_EN.md) et [les sources](ORIGINS.md).
