# 148 · Deux photos, une seule inscription

Une façon d’apprendre à lire serait de trouver le même passage écrit deux fois pour une raison connue. Dans certains manuscrits, le copiste ajoute au bas d’un cahier un mot du début du suivant pour guider l’assemblage. C’est une [réclame](https://lemo.irht.cnrs.fr/45/enjeux-scientifiques.htm). Elle peut donner deux écritures indépendantes du même mot, même lorsque le lecteur ignore sa langue.

**Je n’en ai identifié aucune dans les marges inférieures visibles du Voynich.** J’ai pu retrouver les 17 marques de cahier attendues. La meilleure ressemblance entre deux séquences de petits mots s’explique par une découpe du parchemin. Cette observation empêche d’utiliser ces deux images comme deux lectures d’un même passage.

[Protocole](PROTOCOLE.md) · [Les 44 détails avec liens directs](resultats/PHOTOS.md) · [Les 20 positions de cahier](resultats/gatherings.csv) · [Méthode et reproduction](METHODS.md)

## D’abord un livre médical où le procédé fonctionne

Dans [Munich, Cgm 730](https://kdih.badw.de/datenbank/handschrift/87/1/8), le manuel de santé de l’[étude 143](../2026-12-15-astres-et-humeurs/HISTOIRE.md), le mot du bas de la [vue 176](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00110714_00176/full/920,/0/default.jpg) annonce le début de la [vue 177](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00110714_00177/full/920,/0/default.jpg). Ce cas connu a été écarté du contrôle.

J’ai parcouru les 26 bas de page pairs des vues 124 à 174. Deux [candidats](munich.csv) ont été enregistrés avant de comparer chacun à huit débuts présentés sans numéro, dans un ordre mélangé. Les [deux choix](answers.csv) correspondent à la [bonne vue](resultats/transfer.csv).

| Lecture approximative du bas | Choix | Début retrouvé |
|---|---|---|
| [126 · Colericus](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00110714_00126/full/920,/0/default.jpg) | G | [127 · 62r](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00110714_00127/full/920,/0/default.jpg), au-dessus d’un double cercle vide |
| [152 · vnd vn…](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00110714_00152/full/920,/0/default.jpg) | E | [153 · 74r](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00110714_00153/full/920,/0/default.jpg), avec la même grande descente puis la même boucle dans le deuxième mot |

Dans le second cas, `vnd` seul serait insuffisant. Je ne tranche pas toutes les petites lettres qui suivent. Le cas complet `Colericus` suffit au seuil fixé. La vue 126 montre aussi ce mot en tête de paragraphe. Sa troisième apparition au-dessus du cercle vide fait voir le danger d’une traduction fondée uniquement sur la proximité avec un dessin. Je n’ai pas vérifié la couture de ces cahiers. Le contrôle montre la reconnaissance d’un rappel graphique dans ce livre. Il n’est ni indépendant de toute connaissance du volume ni une mesure de sensibilité à l’écriture du Voynich.

## Le piège de la découpe

Ouvrir d’abord le [bas de la vue du 101v et du 102r](https://collections.library.yale.edu/iiif/2/1006251/0,2898,8176,966/1850,/0/default.jpg). Les [deux groupes près du bleu](https://collections.library.yale.edu/iiif/2/1006251/4372,3032,705,360/full/0/default.jpg) paraissent légender un dessin. Ils se trouvent en réalité sur la feuille qu’on voit en dessous. Ils correspondent à la [fin de la ligne 53 du 103r](https://collections.library.yale.edu/iiif/2/1006254/1661,2968,716,302/full/0/default.jpg), `lchedy.loty` dans les deux transcriptions. Le [début du 103r](https://collections.library.yale.edu/iiif/2/1006254/full/1000,/0/default.jpg) est tout autre, `pchedal.shdy`.

Après ce repérage visuel, j’ai [fixé](superposition.md) une vérification géométrique. Une transformation calculée sur la partie gauche doit aussi faire coïncider la partie droite sans nouvel ajustement. Vérification préalable sur le [numéro 2 du 16v](https://collections.library.yale.edu/iiif/2/1006105/2330,3495,370,235/full/0/default.jpg), qui [dépasse sous le 17v](https://collections.library.yale.edu/iiif/2/1006107/2317,3479,368,234/full/0/default.jpg).

| Deux cadrages | Gauche utilisée pour le calage | Droite sans recalage | Meilleur décalage témoin de 40 px à droite |
|---|---:|---:|---:|
| Numéro du cahier 2 | 0,958 | 0,962 | −0,035 |
| Deux groupes du 103r | 0,871 | 0,906 | 0,038 |

Les nombres sont des [corrélations du contraste local](resultats/registration.csv). La ligne au-dessus donne 0,181 à droite dans la deuxième paire. Les deux fenêtres avaient été vues avant le calcul. Il s’agit d’un contrôle de l’interprétation matérielle des photos, sans probabilité de découverte. Il n’y a ici aucune nouvelle occurrence à ajouter aux transcriptions.

## Les autres cas difficiles

| Position | Ce qui est visible | Ce que la comparaison autorise |
|---|---|---|
| [57v](https://collections.library.yale.edu/iiif/2/1006187/2268,3162,493,361/full/0/default.jpg) | Boucle large avec barre supérieure | Le [58r](https://collections.library.yale.edu/iiif/2/1006188/full/900,/0/default.jpg) débute par une forme haute suivie de plusieurs signes. La marque isolée reste sans identification. [Notice du cahier 8](https://www.voynich.nu/q08/index.html) et [hypothèse de Worley](https://stephenbax.net/?p=1972). |
| [Dépliant des rosettes](https://collections.library.yale.edu/iiif/2/1006231/6424,6514,896,496/full/180/default.jpg) | Près du soleil, `oparodam` probable en tournant la vue, fRos.136 chez ZL. Un autre groupe plus pâle demeure incertain. | Le [87r](https://collections.library.yale.edu/iiif/2/1006232/full/900,/0/default.jpg) débute par `poalshsal`. La vue des rosettes est une ouverture intérieure. IT ne fournit pas ces lignes. |
| [99v.44](https://collections.library.yale.edu/iiif/2/1006247/1710,2772,822,499/full/0/default.jpg) | `koleearol` dans un espace étroit entre deux dessins. Les deux éditions le classent comme étiquette. | La première étiquette du [100r](https://collections.library.yale.edu/iiif/2/1006248/full/900,/0/default.jpg) donne `chosaroshol` et la première ligne du texte continu commence par `pcheol`. Aucun des deux ne répète le mot. |
| [108v.53](https://collections.library.yale.edu/iiif/2/1006265/1268,2942,1263,404/full/0/default.jpg) | Une ligne décalée à droite, `olchar.ol,chedy.lshy.otedy` chez ZL. IT réunit `olchedy` et indique un nouveau paragraphe. | Le [111r](https://collections.library.yale.edu/iiif/2/1006266/full/900,/0/default.jpg) commence par `kcholchdar`. Les feuillets 109 et 110 sont perdus. Impossible de vérifier le successeur initial. |

[Extraits diplomatiques des fichiers](resultats/readings.csv) · [Catalogue des 20 débuts regardés](resultats/tops.csv). Les termes en caractères latins servent à localiser des formes dans les transcriptions.

## Portée de la réponse

Les [111 bandes inférieures](resultats/yale.csv) représentent 109 photographies portant un verso, plus les rectos [67r](https://collections.library.yale.edu/iiif/2/1006194/1975,3415,429,239/full/0/default.jpg) et [103r](https://collections.library.yale.edu/iiif/2/1006254/229,3399,437,241/full/0/default.jpg), où figurent les numéros 9 et 20. Les [notes de premier passage](versos.csv) couvrent le quart inférieur de ces photos. Les 102 numéros de feuillets conservés ont chacun un verso représenté. Le bas visible d’un dépliant n’inclut pas nécessairement chaque bord interne. Les marques retrouvées sont connues, y compris les [ordinaux abrégés](https://ciphermysteries.com/the-voynich-manuscript/voynich-quire-numbers). Leur existence montre que quelqu’un a utilisé une convention ordinaire de mise en ordre. Son identité et sa participation éventuelle à la copie demeurent inconnues.

Sur les 20 positions numérotées, les cahiers 16 et 18 ont disparu, la fin du 12 manque, les 15 et 17 sont suivis d’une lacune, le 20 termine le volume. Il reste 14 transitions nominales. Certaines commencent par un cercle ou un diagramme. L’ordre ancien est [discuté](https://manuscriptroadtrip.wordpress.com/2025/01/19/voynich-codicology/). Un bord rogné ou une écriture pâlie peut cacher une annonce. **Aucune paire de passages lisibles n’est établie ici par la couture du livre.** Cela laisse ouverte la fonction de nombreuses notes et maintient l’abstention sur la [valeur des lettres hautes](../2026-12-15-contrepartie/RAPPORT.md).
