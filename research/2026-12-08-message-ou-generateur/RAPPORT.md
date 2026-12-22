# Chaque mot note-t-il une ou deux lettres ? Message ou générateur, à budget égal

8 décembre 2026. **Aucun déchiffrement. Aucune traduction.** Les sorties du solveur sur le Voynich ne sont pas des lectures.

**Résultat.** Un solveur qui lit à 96 % un texte latin ou italien chiffré par Naibbe, sans en recevoir les tables, ne tire rien du Voynich. Dans la seule combinaison où le test a une puissance démontrée, les pages Currier B lues en latin, la famille « un mot = une ou deux lettres » est écartée pour le découpage essayé. Pour les pages A et pour l'italien, le test n'a pas assez de puissance et ne conclut rien.

## L'idée testée

Les signes du Voynich se suivent de façon trop prévisible pour qu'un signe vaille une lettre. L'essai suppose donc que l'unité est plus grosse : un mot vaut une lettre, ou bien son début vaut une lettre et sa fin une autre. Plusieurs débuts ou fins peuvent noter la même lettre. C'est le principe du chiffre Naibbe de Greshko (2025), qui produit un texte d'allure Voynich à partir de latin ou d'italien.

La chaîne coupe automatiquement chaque mot en un ou deux morceaux, puis cherche par recuit simulé la lettre de chaque morceau. La clé est cherchée sur quatre blocs sur cinq, puis appliquée telle quelle au cinquième. La mesure est le nombre de bits par lettre sur ce bloc réservé : environ 3 pour un texte lu, 4,5 à 5,5 pour du bruit. Le **gain d'ordre** est ce que l'on perd en mélangeant les mots à l'intérieur de chaque bloc : il mesure ce que l'ordre réel des mots apporte.

Le [protocole](PROTOCOLE.md) a été commité avant les calculs sur le Voynich (commit `693df37`), son addendum avant le second passage (commit `f2ae7be`). Les deux commits datent de la même session : c'est un gel local, pas un préenregistrement externe.

## Calibration : le solveur lit un vrai message de cette famille

| Contrôle (tables non fournies) | Rôle | Mots réservés lus exactement | Bits, texte réel | Bits, mots mélangés | Gain d'ordre |
|---|---|---:|---:|---:|---:|
| Pline 16 chiffré, modèle latin | développement | 96,3 % | 3,00 | 4,55 | 1,55 |
| Columelle 12 chiffré, modèle latin | validation | 96,2 % | 2,98 | 4,53 | 1,55 |
| Dante chiffré, modèle italien | validation | 95,8 % | 2,97 | 5,12 | 2,15 |
| Pline 16 chiffré, modèle italien | mauvaise langue | 7,4 % | 4,75 | — | — |
| Dante chiffré, modèle latin | mauvaise langue | 10,4 % | 4,30 | — | — |

La calibration est validée : les deux contrôles de validation dépassent le seuil de 80 %. Le solveur distingue aussi la bonne langue de la mauvaise.

## Premier passage : aucun critère atteint, mais test sans puissance

Critère fixé : gain d'ordre ≥ 0,78 et bits réservés ≤ 3,28.

| Texte | Lettres par symbole | Bits réels, latin | Gain, latin | Bits réels, italien | Gain, italien |
|---|---:|---:|---:|---:|---:|
| Générateur de Timm et Schinner | 17,6 | 4,97 | −0,03 | 5,29 | 0,09 |
| Voynich A, ZL | 14,5 | 4,75 | 0,15 | 4,97 | 0,17 |
| Voynich B, ZL | 18,6 | 4,91 | 0,24 | 5,52 | 0,12 |
| Voynich A, IT | 14,9 | 4,61 | 0,06 | 4,98 | 0,02 |
| Voynich B, IT | 18,6 | 4,83 | 0,29 | 5,23 | 0,36 |

Aucune combinaison n'approche le critère. **Ce passage ne prouve pourtant rien.** Le découpage donne 1 035 à 1 492 symboles pour le Voynich, contre environ 400 pour Naibbe. Il reste 15 à 19 lettres par symbole, contre 80 à 100 dans les contrôles. Un [contrôle de puissance](PUISSANCE.json) ajouté après coup le confirme : raccourcis à 16–44 lettres par symbole, les contrôles Naibbe ne sont plus lus (0 à 18 % de mots exacts) et leur gain d'ordre tombe entre −0,08 et 0,53, comme celui du Voynich.

Ce contrôle a été interrompu par une limite de temps : 7 des 12 tailles prévues ont été calculées, aucune pour Dante.

## Second passage : un test qui a de la puissance pour les pages B en latin

Deux ajouts, décrits dans l'addendum :

- **Témoin apparié.** Un texte connu est chiffré avec l'inventaire exact de symboles d'une section du Voynich et leurs fréquences. Il répond à la question : si cette section était un message de la famille testée, la chaîne le lirait-elle ?
- **Seuil.** Les symboles vus moins de 20 fois sont traités comme illisibles.

| Section, langue | Témoin apparié : mots exacts parmi les mots lus | Témoin : bits | Témoin : gain | Voynich ZL : bits | Voynich ZL : gain | Voynich IT : bits | Voynich IT : gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| **B, latin** | **93,1 %** | **3,45** | **2,19** | **5,34** | **0,10** | **5,23** | **0,15** |
| B, italien | 27,8 % | 5,54 | 0,74 | 5,60 | 0,51 | 5,46 | 0,47 |
| A, latin | 1,5 % | 5,00 | 0,44 | 5,16 | −0,03 | 5,03 | −0,15 |
| A, italien | 8,4 % | 5,41 | 0,58 | 5,39 | 0,28 | 5,12 | 0,07 |

Pour **B en latin**, le témoin est lu : le test peut donc voir un message de cette famille. Le critère exigeait un gain d'au moins 1,09 et au plus 3,75 bits. Le Voynich donne un gain de 0,10 (ZL) et 0,15 (IT), à plus de 5,2 bits. **Les pages B ne sont pas un texte latin noté de cette façon, avec ce découpage.**

Les trois autres lignes étaient déclarées non concluantes avant calcul, parce que le témoin lui-même n'y est pas lu. Pour B en italien, le gain du Voynich (0,47 à 0,51) est du même ordre que celui du témoin non lu (0,74) : cette ligne ne permet ni d'écarter ni de retenir quoi que ce soit. Le modèle italien repose sur un seul auteur et 0,7 million de lettres ; c'est la faiblesse la plus simple à corriger.

### Complément : modèle italien élargi

Le modèle italien a été reconstruit sur 9,5 millions de lettres et six auteurs (Dante, Arioste, Manzoni, Capponi, Cantù, et quatre romans et recueils du XIXe siècle ; [sources](SOURCES_ITALIEN.json)). Avec lui, le témoin apparié des pages B n'est toujours pas lu : 26,5 % de mots exacts parmi les mots lus, gain d'ordre 0,75 ; pages A : 14,5 % ([détail](TEMOIN_APPARIE_ITALIEN2.json)). Le test n'ayant pas de puissance démontrée en italien, il n'a pas été lancé sur le Voynich avec ce modèle. **L'italien reste non concluant.** Les textes ajoutés sont surtout du XIXe siècle, alors que le témoin chiffré est de Dante ; cet écart peut expliquer une part de l'échec.

Avec le même seuil, le générateur de Timm donne un gain de −0,04 en latin et 0,07 en italien.

## Trois mesures qu'aucune clé ne peut améliorer

Mesures sur environ 9 000 mots par texte, comparées au même texte mélangé page par page ([détail](MESURES.json)).

| Texte | Un mot répété aussitôt | Attendu par hasard | Ressemblance entre voisins, écart au hasard | Effet de début de ligne (bits) |
|---|---:|---:|---:|---:|
| Latin, Pline 16 | 0,00 % | 0,46 % | −0,008 | — |
| Italien, Dante | 0,04 % | 0,86 % | −0,012 | — |
| Pline chiffré par Naibbe | 0,21 % | 0,44 % | −0,002 | — |
| Dante chiffré par Naibbe | 0,19 % | 0,44 % | −0,004 | — |
| Générateur de Timm | 0,95 % | 1,04 % | +0,020 | 0,07 |
| Voynich A | 0,92 % | 0,89 % | +0,012 | 0,14 |
| Voynich B | 1,00 % | 0,93 % | −0,001 | 0,19 |

Les langues et leurs versions chiffrées évitent de répéter un mot deux fois de suite. Le Voynich et le générateur le répètent aussi souvent que le hasard. Le premier mot d'une ligne du Voynich commence par des signes différents des autres mots, ce qu'un texte simplement réparti en lignes ne fait pas. Ces mesures ne prouvent pas l'absence de sens. Elles disent que si un message existe, la ligne et le mot n'y jouent pas le rôle qu'ils ont dans un texte suivi.

**Réserve ajoutée le 2 janvier 2027.** La mesure d'ordre des mots de `mesures.py` (information mutuelle entre mots voisins, moins la même sur un texte mélangé) s'est révélée peu fiable sur des textes courts : voir l'[étude des signes interchangeables](../2027-01-02-signes-interchangeables/RAPPORT.md). Les deux autres mesures de cette section ne sont pas concernées.

**Erratum du 22 décembre 2026** (date réelle, contrairement à [celle de la réserve ci-dessus](../../docs/JOURNAL.md#correction-sur-les-dates-des-études-de-décembre)). La conclusion ne change pas. Le fichier du texte de Timm et Schinner commence par 35 lignes de commentaires et annonce des pages de 29 lignes. Pour le tableau ci-dessus, cette étude lisait ces commentaires comme du texte et comptait 30 lignes par page. Avec les vraies pages, la ligne « Générateur de Timm » devient 0,95 %, 1,17 %, +0,013 et 0,06. Ce générateur répète donc un mot deux fois de suite un peu moins souvent que le hasard (0,95 % contre 1,17 %), et non « aussi souvent ». Pour le Voynich, la phrase reste juste. Le solveur lisait aussi ces commentaires. Il n'a pas été relancé sur ce texte, donc ses résultats pour le générateur, plus haut, ne sont pas revérifiés. Les critères de l'étude ne s'en servent pas. [Explication](../2026-12-21-espaces-douteux/RAPPORT.md#autres-etudes) · [Valeurs avant et après correction](../2026-12-21-espaces-douteux/TIMM.json)

## Ce que cet essai n'établit pas

- Un seul découpage automatique a été essayé. Il donne trois à quatre fois plus de symboles que Naibbe, signe que le Voynich n'a pas la structure de ce chiffre.
- Le latin est classique, l'italien est celui de Dante. Aucune autre langue n'a été essayée.
- Le résultat ne dit rien des pages A, ni d'un codage où un mot vaudrait un mot entier, un nombre ou une abréviation.
- Le seuil de 20 et le témoin apparié ont été ajoutés après avoir vu le premier passage.
- Les pages réservées ne sont pas des pages jamais vues : le projet travaille sur ces transcriptions depuis la phase 1.

## Mon avis, distinct des résultats

Cet avis n'est pas démontré par l'essai. Trois faits pèsent ensemble : les signes sont trop prévisibles pour un alphabet, l'ordre des mots porte très peu, et la ligne est une unité. Un chiffre lettre par lettre ou syllabe par syllabe s'accorde mal avec eux, et cet essai retire une version calibrée de cette famille pour les pages B en latin. Restent deux explications que je ne sais pas départager : un système où chaque mot renvoie à une entrée d'un répertoire perdu (mots, nombres ou abréviations), illisible sans ce répertoire, et un texte fabriqué sans message. Dans les deux cas, aucun solveur ne peut réussir à partir du seul texte. Un progrès demanderait une information extérieure : un passage dont le contenu est connu par ailleurs.

## Reproduction

Python 3 avec NumPy et pandas, g++. Les textes latins viennent de The Latin Library, par le dépôt `cltk/lat_text_latin_library` ; leurs adresses et empreintes sont dans [SOURCES_LATIN.json](SOURCES_LATIN.json). Ils ne sont pas copiés ici. Depuis ce dossier, après `python3 ../../tools/hydrate.py` :

```sh
T=$(mktemp -d)
python3 telecharger_latin.py "$T/dl/lat"
g++ -O2 -o "$T/solveur" solveur.cpp
python3 modele_langue.py "$T/latin.bin" $(ls "$T"/dl/lat/*.txt | grep -v columella.rr12)
python3 fabriquer_controles.py "$T" "$T/dl/lat/columella_columella.rr12.txt"
python3 modele_langue.py "$T/italien.bin" "$T/dante_modele.txt"
python3 executer.py "$T" "$T/RESULTATS.json"
python3 bilan.py "$T/RESULTATS.json" "$T/BILAN.json"
python3 puissance.py "$T" "$T/PUISSANCE.json"
python3 temoin_apparie.py "$T" "$T/TEMOIN_APPARIE.json" 20
python3 temoin_apparie.py "$T" "$T/TEMOIN_APPARIE.json" 1
SEUIL=20 python3 executer.py "$T" "$T/RESULTATS_SEUIL20.json" voynich timm
python3 bilan_seuil.py "$T/RESULTATS_SEUIL20.json" "$T/TEMOIN_APPARIE.json" "$T/BILAN_SEUIL20.json"
python3 mesures.py "$T" "$T/MESURES.json"
```

La campagne complète prend environ deux heures sur quatre cœurs. Cette suite de commandes n'a pas été rejouée d'un bout à l'autre dans un dossier neuf ; chaque étape a été exécutée une fois pendant l'étude. Le recuit lance six graines en parallèle : les résultats sont déterministes à graine fixée.

Fichiers : [résultats du premier passage](RESULTATS.json) · [bilan](BILAN.json) · [résultats avec seuil](RESULTATS_SEUIL20.json) · [bilan avec seuil](BILAN_SEUIL20.json) · [témoins appariés](TEMOIN_APPARIE.json). Le chiffre Naibbe et ses tables sont de Michael A. Greshko, [DOI 10.1080/01611194.2025.2566408](https://doi.org/10.1080/01611194.2025.2566408).
