# Peut-on retrouver l’ordre des signes sans les lire ?

**Voynich, round 6 · Études 158 à 160 · 15 décembre 2026**

Une règle apprise dans les paragraphes du Voynich retrouve l’ordre des groupes indiqué par les transcriptions sur **32 à 38 des 41 anneaux** étudiés, quand elle doit choisir entre cet ordre et l’ordre inverse. Cette même règle laisse au moins deux arrangements différents à égalité sur **chacun des 41 anneaux**. Sur un anneau de 37 groupes, on peut en construire plus de quatorze millions.

La distinction compte pour le déchiffrement. Une règle peut reconnaître dans quel sens des groupes se suivent et échouer à les remettre à leur place. Même un générateur auquel nous n’avons confié aucun message réussit l’épreuve du sens. **Je déclare forfait pour le déchiffrement avec ces données. Aucune traduction ne résulte de ce travail.**

[Les 41 détails de Yale](PHOTOS.md) · [Méthode et vérification en anglais](METHODS.md) · [Programme de reproduction](verify.py) · [Animation en anglais](film/README.md)

## Un exemple à vérifier en deux images

Suivre l’anneau intérieur de [f70v1.12, à Yale](https://collections.library.yale.edu/iiif/2/1006201/full/1200,/0/default.jpg). Les deux transcriptions donnent les mêmes groupes aux deux endroits.

| Position | Voisin précédent | Groupe | Voisin suivant |
|---|---|---|---|
| [5, sous la cuve quadrillée](https://collections.library.yale.edu/iiif/2/1006201/1780,952,612,495/full/0/default.jpg) | `cheokeeo` | **`okeodal`** | `shol` |
| [15, près du visage retourné](https://collections.library.yale.edu/iiif/2/1006201/921,1858,649,571/full/0/default.jpg) | `chekey` | **`okeolol`** | `chees` |

Ces lettres latines servent à désigner des formes dans les fichiers [ZL](../../voynich_20261028/data/ZL3b-n.txt#L3531) et [IT](../../voynich_20261028/data/IT2a-n.txt#L2224). Aucune prononciation n’est supposée. Les deux groupes ont sept caractères, commencent par `o` et finissent par `l`. Si on les échange, toutes les jonctions entre caractères de bord restent intactes. La distance d’édition aux voisins pourrait-elle les départager ?

![Les deux groupes à leur place, puis échangés. Les quatre distances sont identiques.](voisins.svg)

Chacun est à **exactement** la même distance de chacun des quatre voisins. À la position 5, les distances valent 3/4 et 5/7 pour les deux candidats. À la position 15, elles valent 6/7 et 6/7. Aucune pondération de ces quatre nombres ne peut changer l’égalité. La photographie, elle, distingue très bien les deux emplacements. L’ambiguïté appartient à nos mesures.

L’exemple a été choisi après les tests. C’est aussi une des deux erreurs communes du calcul d’orientation. Le [certificat](resultats/proofs.json) contient les fractions et un autre cas sur f67r1.6, où les éditions divergent sur les signes internes.

## 158 · Où commence le texte d’un cercle ?

Les marques que le dessinateur a placées entre certains groupes pourraient délimiter un début. J’ai demandé à deux agents de relever les traits, les cadres et les lacunes sur les photographies, sans leur fournir les transcriptions ni la règle d’initiale à tester. Ils partagent un modèle. Leur accord ne remplace pas deux expertises humaines indépendantes.

Les relevés [A](releves/A.csv) et [B](releves/B.csv) donnent [25 rapprochements à 40 pixels ou moins](resultats/marks.csv), répartis sur 23 bandes. Ils donnent la même qualification à 18 marques. Deux bandes ont deux marques chacune. Il reste 21 bandes avec une seule marque nette de chaque côté, avant les filtres de main et de longueur. Un même cadre traverse parfois plusieurs bandes.

**L’épreuve s’est arrêtée au contrôle positif.** Pour tester un transfert, les quatre initiales simples `p t k f` devaient d’abord reconnaître au moins deux tiers des vrais débuts de paragraphe, y compris dans les écritures attribuées à la main 4, qui porte ici les anneaux. Les limites basse et haute accordent ou refusent les signes incertains.

| Cas dans les paragraphes | ZL 3b | IT 2a |
|---|---:|---:|
| Débuts marqués, toutes mains | 605 à 612 sur 707 | 616 à 618 sur 714 |
| Lignes ordinaires, toutes mains | 284 à 295 sur 3 250 | 281 à 287 sur 3 242 |
| Débuts marqués, main 4 | **5 sur 8** | **5 sur 8** |
| Lignes ordinaires, main 4 | 4 sur 35 | 4 sur 35 |

Il fallait six succès locaux. Les cinq succès commencent par `t`. Les trois autres débuts sont `dar`, `shokchy` et `otchey` dans les deux éditions. Huit exemples suffisent à constater l’échec du critère. Ils permettent mal d’estimer une fréquence générale. **Aucun test des initiales suivant les marques circulaires n’a été fait.** La fonction de ces marques reste ouverte.

[Protocole](PROTOCOLE.md) · [Décisions avant calcul](AVANT.md) · [Paragraphes individuels](resultats/prose158.csv) · [Contrôles, autres origines et textes flottants](resultats/control158.json)

## 159 · Les paragraphes prédisent-ils le sens des raccords sur les anneaux ?

La [convention de transcription](../../voynich_20261028/data/IVTFF_format.txt#L793-L795) indique déjà que `Cc` suit la circonférence dans le sens des aiguilles d’une montre. La question est plus précise. Si on retire l’image, le repère horaire et la position du début, **les seules habitudes de voisinage apprises ailleurs dans le livre favorisent-elles ce parcours plutôt que le parcours inverse ?**

[Currier](https://www.voynich.nu/extra/curr_main.html) avait remarqué des dépendances à travers les blancs. La [phase 9](../../docs/phases/09_rapport_integral.txt) en avait déjà exploité pour prédire l’initiale suivante. Ici, on transporte une seule règle des lignes droites vers les tours complets de la main 4. On peut tourner la liste d’autant de cases qu’on veut, la somme ne change pas. On inverse l’ordre des groupes entiers, en gardant intacts leurs signes internes.

### La règle et ses témoins

On apprend, dans les lignes de 24 supports, à quel point la dernière lettre d’un groupe et la première du suivant se rencontrent plus ou moins souvent que leurs fréquences respectives ne le laissent attendre. On compare les deux sommes sur le cercle, fermeture comprise. Un groupe incertain garde sa place et rend ses deux raccords muets. Il n’y a aucun apprentissage sur les anneaux. Les programmes ignorent les noms des images, des langues et des objets.

Les virgules de ZL indiquent des blancs incertains. Les joindre ou les séparer change les groupes et l’apprentissage. Les deux traitements d’IT produisent ici le même calcul. Les trois colonnes de résultats portent sur le même manuscrit.

| Épreuve | ZL joint | ZL séparé | IT |
|---|---:|---:|---:|
| Blocs de prose de 30 groupes, autres supports | 320/362 | 354/391 | 344/382 |
| Blocs de prose et petits textes, main 4 | 7/9 | 8/9 | 9/9 |
| Blocs ordinaires mélangés, égalités pour moitié | 50,03 % | 49,88 % | 50,00 % |
| Suites générées sans message avec raccords orientés | 1 000/1 000 | 1 000/1 000 | 1 000/1 000 |
| **Anneaux du manuscrit** | **32/41** | **38/41** | **36/41** |

Le piège est simple à reproduire. Un tirage donne à chaque groupe une fin `y` ou `l`. Après `y`, le suivant commence par `q`. Après `l`, il commence par `o`. Le milieu est choisi au hasard parmi quatre suites. Cela suffit pour obtenir mille succès. Une fois ces groupes mélangés, le score tombe à 49,75 % en comptant les égalités pour moitié. Cette construction a été faite pour montrer ce que la règle peut confondre. Elle ne reconstitue pas la méthode du scribe.

[Contrôles](resultats/control159.json) · [Générateur](direction159.py) · [Périmètre et motifs d’exclusion](resultats/scope159.csv) · [Chaque raccord](resultats/edges159.csv)

### Ce qui résiste et ce qui change

Le seuil de 28 succès sur 41 est franchi dans les trois préparations. On retrouve **31 anneaux** dans le sens édité avec toutes les préparations, **deux** dans le sens inverse et **huit** où la réponse change. Un retrait de n’importe quel raccord laisse 26 de ces 31 succès communs intacts.

| Support IVTFF | ZL joint | ZL séparé | IT |
|---|---:|---:|---:|
| I1, f67–68 | 6/8 | 8/8 | 6/8 |
| J1, f69–70 | 11/14 | 12/14 | 11/14 |
| K1, f71–72, hors f71r | 12/15 | 15/15 | 15/15 |
| L1, f73 | 3/4 | 3/4 | 4/4 |

Aucun des 4 999 mélanges de chaque préparation n’atteint les réussites observées. Chaque mélange redistribue les groupes à l’intérieur de leur anneau. Il détruit aussi de possibles procédés de copie. Les inversions séparées des anneaux et les mélanges sont deux contrôles proches de la symétrie et ne fournissent pas deux preuves indépendantes.

**La principale limite est matérielle.** Les 41 tours occupent 19 panneaux sur seulement quatre supports, tous attribués à la même main. Si chaque support porte une seule convention commune, les quatre sommes positives représentent une chance sur seize sous inversion symétrique par support, soit 6,25 %. Ce contrôle plus prudent ne franchit pas 2,5 %. Je retiens le contraste descriptif sur ces tours et m’abstiens de généraliser à d’autres mains ou à d’autres manuscrits.

- [f69v.2](https://collections.library.yale.edu/iiif/2/1006199/1536,697,760,260/full/0/default.jpg) est un échec stable, y compris si on retire le raccord qui pousse le plus vers l’inverse. Un blanc est traité différemment par les deux éditions.
- [f70v1.12](https://collections.library.yale.edu/iiif/2/1006201/1092,879,1036,469/full/0/default.jpg) est plus fragile. En ZL joint et en IT, la réponse change si l’on enlève les jonctions touchant un groupe commençant par `q`. Ces deux échecs ne justifient pas de retourner le texte.
- [L’examen des photographies](PHOTOS.md) porte sur un arc de chacun des 41 tours. Sur les 32 anneaux partiellement couverts par les coordonnées du registre, le tour net est horaire. Trois déplacements aberrants sont documentés. Les neuf autres arcs ont été repérés avec les transcriptions. La relecture mot par mot du tour complet reste à faire.

[Résultats](resultats/ring159.json) · [Accord individuel](resultats/agreement159.csv) · [Audit en fractions exactes](resultats/audit159.json)

### Combien d’ordres différents ont exactement les mêmes scores ?

Ce diagnostic est venu **après** le résultat d’orientation. Sur [f67r1.5, en haut](https://collections.library.yale.edu/iiif/2/1006194/1030,684,999,602/full/0/default.jpg), [à droite](https://collections.library.yale.edu/iiif/2/1006194/1940,1460,560,990/full/0/default.jpg) et [en bas à gauche](https://collections.library.yale.edu/iiif/2/1006194/230,2330,920,765/full/0/default.jpg), on trouve `chokeody`, `choteedy` et `choteoky`. Dans ZL, ce sont les places 3, 10 et 23. Dans IT, la troisième est la 21. Chaque forme fait huit caractères et va de `c` à `y`. Leurs **six** arrangements conservent chaque contribution au calcul. Deux autres groupes ont les mêmes bords à des longueurs différentes, ce qui donne 120 arrangements si l’on renonce à la longueur fixe.

On peut aller plus loin. Sur les 37 groupes de cette ligne ZL, **2 496** parcours de paires de bords conservent toutes les transitions entre paires. Chacun admet **5 760** distributions des groupes entiers, après déduction des répétitions. La première forme `soairol`, unique ici, reste à sa place. On compte donc **au moins 14 376 960 ordres circulaires distincts**, original compris, qui obtiennent exactement les deux mêmes scores. Pour les 36 groupes d’IT, la construction en donne 6 912 000.

Ces nombres comptent des suites abstraites des mêmes groupes. Une partie ne tiendrait peut-être pas dans l’espace disponible. Rien ne les rend également plausibles pour un lecteur connaissant la langue ou une clé. Il n’y a aucune raison de les appeler des traductions.

| Médiane des bornes inférieures par tour | ZL joint | ZL séparé | IT |
|---|---:|---:|---:|
| 41 tours | 10 368 | 55 296 | 6 912 000 |
| 31 succès communs | 5 760 | 55 296 | 2 073 600 |

Les écarts reflètent entre autres la segmentation et les coupures dues aux lectures incertaines. Sur chaque tour, permuter des groupes intérieurs de mêmes bords suffit déjà pour obtenir une autre suite. Les exemples publiés ont été choisis exprès pour déplacer de nombreux voisins. Ils ne représentent pas un tirage typique.

[Décision après le premier calcul](BORNE_AVANT.md) · [Erreur dans un exemple témoin et correction](CONTROLE_BORNE.md) · [Bornes](resultats/bounds159.csv) · [Un autre ordre par cas](resultats/examples159.csv) · [Seconde vérification](proofs.py)

## 160 · Le scribe aurait-il choisi ce qui ressemble le plus aux voisins ?

La question vient de l’ambiguïté précédente. Supposons deux emplacements de même longueur et de mêmes bords. Si un atelier choisit une fois sur deux la combinaison la plus ressemblante aux voisins et tire au hasard le reste du temps, **il doit retenir l’arrangement le plus ressemblant trois fois sur quatre**, hors égalités.

Avant de consulter les réponses, on a figé la règle, déterminé le nombre de paires utilisables et vérifié la capacité du test à distinguer 50 % de 75 %. Les deux candidats viennent du même tour. Les quatre voisins restent fixes. Les écarts se mesurent par le nombre minimal d’insertions, de suppressions ou de substitutions, divisé par la longueur la plus grande. Le choix minimise la somme des quatre distances.

| Préparation | Paires | Égalités | Le plus ressemblant est à la bonne place | Probabilité d’aussi peu de succès ou moins sous 75 % |
|---|---:|---:|---:|---:|
| ZL joint | 61 | 10 | **28/51** | 0,001417 |
| ZL séparé | 67 | 14 | **27/53** | 0,000135 |
| IT | 73 | 10 | **33/63** | 0,000086 |

Sur 1 000 jeux simulés avec une préférence de 75 %, le test rejette l’indifférence 945 fois. Sur 1 000 jeux simulés à pile ou face, il rejette la préférence forte 946 fois. Dans chaque série, il rejette à tort la vraie règle 15 fois. Un exemple archivé de génération par copie, celui de Timm, donne 176/329 avec 97 égalités. Cette méthode de comparaison peut donc manquer un procédé de fabrication pourtant connu.

Sur f67r1.5 dans ZL, elle retrouve correctement les places de `chpar` et `chdar`. Elle préfère à tort intervertir `chokeody` et `choteedy`, d’un dixième de point. Dans IT, les choix disponibles diffèrent. Le programme y apparie `chokeody` à `choteoky` et retrouve leurs places. On ne peut pas compter ces verdicts comme des votes indépendants.

Les égalités aussi donnent un résultat vérifiable. Selon la préparation, **9, 12 ou 10 anneaux** ont au moins un échange qui conserve à la fois les longueurs, chaque jonction dans les deux sens et la somme des distances aux voisins. On peut donc construire plusieurs agencements de ces tours sans modifier aucune des deux mesures. [Vérification des échanges](resultats/proofs.csv).

**J’abandonne la préférence forte dans le modèle précisé.** Le calcul suppose des choix indépendants à 75 % ou, plus généralement, une probabilité conditionnelle d’au moins 75 % à chaque décision. Une préférence plus faible, une règle qui varie selon les pages ou un autre procédé de copie restent possibles. Les résultats ne démontrent ni le hasard ni l’absence de sens.

[Décision et règles d’arrêt](PROTOCOLE_160.md) · [Contrôles et puissance](resultats/control160.json) · [Toutes les paires](resultats/choices160.csv) · [Retrait des supports](resultats/choices160.json)

## Ce que j’en conclus

Je privilégie l’idée d’une convention qui règle au moins une partie de l’enchaînement des formes. L’ordre observé sur les anneaux garde quelque chose des habitudes des paragraphes. Un lecteur qui découpe systématiquement les formes de la même façon peut lui aussi contribuer au signal.

Une notation de spécialiste, une langue transformée et un procédé d’imitation orienté peuvent tous produire cet effet. Le résultat ne dit rien de spécifique en faveur d’un faux destiné à impressionner un public, d’un interprète exclusif ou d’une fonction religieuse. Les [témoignages discutés au round précédent](../2026-12-15-prague-rome/RAPPORT.md) restent des pièces historiques distinctes.

Un progrès décisif exigerait qu’une règle choisisse entre les formes **sans les avoir vues à leur place**, refuse des imitations semblables et prédise une lecture vérifiable sur un passage indépendant. Une glose dont l’alignement serait établi, une seconde copie apparentée ou un système de lecture documenté pourraient apporter cette information. Changer encore le seuil ou la distance sur ces mêmes anneaux ne la fournirait pas. Je m’arrête là.
