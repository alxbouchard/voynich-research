# Une plante, deux qualités. Pourrait-on les lire sans connaître la langue ?

**Étude 129 · 15 décembre 2026 UTC.** La méthode retrouve dans un traité latin les cinq mots qui donnent le chaud ou le froid, le sec ou l’humide et le mot qui les relie. Dans le Voynich, **aucun choix de quatre mots stables ne peut donner les deux qualités au début de la moitié des 95 faces retenues** selon IT. Même en consultant toutes les réponses avant de choisir, on atteint au mieux **20 faces**. Le seuil était de **48**.

[Question et seuils avant le décompte](PROTOCOLE.md) · [Témoins fixés avant l’ajustement](ETALONS.md) · [Reproduction en anglais](METHODS.md) · [Les 17 fichiers](RESULTATS.csv)

## La démarche d’un lecteur d’herbiers

Sans identifier la moindre plante, on peut tirer une prédiction des anciennes notices. Le [*Tacuinum sanitatis*, BnF latin 9333](https://medimanus.chs.harvard.edu/app/en/pharmantica/tacuinum_sanitatis) décrit des figues fraîches comme chaudes et humides (001v), des coings comme froids et secs (005r). Les pêches (002v) sont froides au deuxième degré et humides au troisième. Les degrés peuvent donc séparer les deux termes.

Je donne au programme le début de chaque notice, jusqu’à douze places. Une forme répétée conserve le même numéro. Le programme cherche deux possibilités devant un mot central, deux derrière, avec les quatre combinaisons attestées. Le nom des mots et leur longueur ne guident aucun choix. Sur les 117 premières notices, il trouve 90 tables possibles. La gagnante est unique, son cas le plus rare est attesté 12 fois. Une fois les noms rétablis, ses cinq formes donnent ceci.

| Formules retrouvées dans les 87 notices suivantes | `sicca`, sèche | `humida`, humide |
|---|---:|---:|
| `frigida et`, froide et… | 7 | 6 |
| `calida et`, chaude et… | 18 | 16 |

**47 occurrences dans 46 notices.** En 063v, le jaune d’œuf est chaud et humide, le blanc froid et humide. Cette notice compte une fois. Les douze places suivantes de chaque notice n’en donnent que deux au total. Aucun des 9 999 mélanges à l’intérieur des ouvertures, ni des 9 999 redistributions entre notices à rang constant, n’atteint la couverture observée (p empirique de 0,0001 pour chacun). Les pêches échappent à la formule contiguë, mais sont bien comptées quand on laisse libres l’ordre et les séparations.

[Positions vérifiables](resultats/locations.csv) · [Résultats des témoins](resultats/historical.csv) · [Permutations](resultats/standard_hist.csv)

## Ce qu’un même procédé rate

Dans le [*Circa instans* en ancien français](https://wellcomecollection.org/works/qbfergkx), j’ai conservé 222 débuts sur les 227 rubriques recensées dans l’[inventaire](dorveaux.csv). Cinq débuts manquent. Le programme apprend `tierz` ou `segont`, puis `degre`, puis `et` ou `c`. L’apostrophe de `c’est` coupe le mot. La règle passe de 30/111 à **8/111**, une des quatre combinaisons disparaît. Les deux p valent pourtant 0,0001. Les seuils de couverture et de diversité évitent ici de confondre une petite régularité et le modèle recherché.

En reprenant après coup les deux axes sans exiger la conjonction, quatre graphies françaises fréquentes couvrent 76/222 ouvertures. Avec 18 graphies, on monte à 177/222. La flexion, la graphie, l’OCR et les homonymes comme `ses` peuvent tous intervenir. Il s’agit d’un [diagnostic de sensibilité](resultats/spelling.csv). On ne peut pas le traiter comme une reconnaissance du sens. Même les sources divergent. Comparer le [Satyrion en français, paragr. 1077](https://iiif.wellcomecollection.org/image/b31364317_0210.jp2/full/850,/0/default.jpg) et [l’imprimé latin, f213r](https://archive.org/download/BIUSante_pharma_res011020/page/n439_w1000.jpg) sur le sec ou l’humide. L’imprimé latin sert à cette vérification ponctuelle.

Dans les vers du [*Macer*](../2026-11-18-opcheor-paralleles/latin/SOURCE.md), aucune table n’est apprise. Même en choisissant les quatre mots qui marchent le mieux sans ordre, **17/77** est le maximum. C’est un ouvrage de plantes avéré. Une recherche qui s’arrêterait au résultat numérique manquerait cette réalité.

## La contrainte appliquée au Voynich

J’utilise les premières lignes de prose des faces botaniques, dans l’ordre de la transcription, y compris les passages de part et d’autre d’une tige. La sélection principale donne 95 faces attribuées à la main 1, classe A. Les 45 premières et les 50 suivantes sont séparées par cahier. **Aucune** des quatre lectures n’offre une seule table complète dans les 45 premières. Le programme s’abstient. Il n’a aucune prédiction à noter sur les 50 suivantes. [Débuts localisés](resultats/openings.csv) · [Décisions](resultats/tables.csv)

Peut-on faire mieux sans exiger l’ordre, l’adjacence, le mot central, le degré ni même la présence des quatre combinaisons ? J’autorise toute liste de deux formes pour le premier axe et de deux autres pour le deuxième. Une face compte si elle contient un membre de chaque liste. On peut choisir après avoir vu les 95 faces. Dans une version encore plus favorable, chaque champ illisible peut prendre la valeur qui manque à sa face.

| Lecture des 95 mêmes faces | Maximum sur formes lisibles | Champs incertains utilisables, au plus deux par face | Maximum en les accordant librement |
|---|---:|---:|---:|
| IT stricte | 20 | 1 | **20** |
| ZL stricte | 19 | 112 | **66** |
| ZL, frontières douteuses toutes jointes | 19 | 55 | 47 |
| ZL, frontières douteuses toutes séparées | 19 | 52 | 43 |

En **ZL stricte avec lacunes libres**, l’objection ne tient plus. Atteindre 66 en inventant les champs manquants ne fournit aucune confirmation. Les trois conventions ne couvrent pas tous les découpages possibles. Les transcriptions décrivent le même témoin et ne constituent pas des réplications indépendantes.

**Vérification directe.** Parmi 690 formes IT, il reste 1 549 paires capables à elles seules de couvrir 20 faces en comptant la lacune de f15v. Un second programme, sans réduction des formes équivalentes, vérifie les 719 457 couples de paires disjointes encore possibles. Deux solutions atteignent 20. La première liste contient `chol` et `daiin`. La seconde contient `chor` avec `shol` ou `shy`. Inverser les axes ou les sens ne modifie aucune réponse. [Contre-calcul](audit129.py) · [Deux solutions](resultats/audit.json) · [Faces comptées](resultats/support.csv)

Sur [f38v, cliché Yale](https://collections.library.yale.edu/iiif/2/1006149/full/1000,/0/default.jpg), les douze groupes retenus sont `okchop chol shotol oteol okeey s | chor d aiin d choiin shey`, la barre indiquant la coupure du dessin. Les groupes 2 et 7 suffisent. La spectaculaire [série de la sixième ligne](https://collections.library.yale.edu/iiif/2/1006149/1510,2600,962,163/full/0/default.jpg) ne joue aucun rôle dans cette réussite apparente.

Même cinq codes seraient insuffisants. Les [cinq formes les plus répandues](resultats/frequency.csv) donnent 28, 19, 16, 16 et 15 faces. En ajoutant l’unique position illisible on atteint au plus 95 présences. Il en faudrait 96 pour 48 faces. Au moins six codes seraient nécessaires, sans garantie qu’ils suffisent. Avec 20 faces de main 2, classe B, les maxima IT sont de 6 puis 7. Sur les 127 faces admissibles toutes mains réunies, ils sont de 20 dans les deux cas. [Toutes les bornes](resultats/ceilings.csv)

## Portée

Le test écarte sous IT l’emploi systématique ou majoritaire, dans cette fenêtre, de **deux choix binaires écrits en quatre mots fixes distincts**. Il n’exclut ni les qualités médicales, ni le vocabulaire botanique, ni une autre segmentation. Une qualité incluse dans une terminaison, une notation combinée, plusieurs flexions ou des notices commençant ailleurs échappent à cette contrainte. Le plafond peut servir à rejeter une proposition. À lui seul il ne peut pas la valider. Sur le latin, les termes attendus couvrent 154/204 notices, mais le meilleur score libre de 195/204 est obtenu avec des mots de rubrique et de liaison.

Les [400 comparaisons exhaustives](resultats/validation.json) concordent. Le procédé restitue 100/100 tables implantées, même sans noms, et 0/100 témoins mélangés franchissent les seuls seuils de couverture et de répétition. Les [cas fabriqués](resultats/known.csv) ont une formule volontairement nette. Le *Tacuinum* a inspiré le modèle. Les textes médiévaux et les faces du manuscrit étaient déjà connus du projet. Les deux échecs sur des herbiers réels montrent exactement pourquoi il serait excessif de trancher le genre du Voynich ici.
