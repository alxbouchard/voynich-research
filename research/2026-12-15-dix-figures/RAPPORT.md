# Les dix figures peuvent-elles servir d’index au texte en face ?

**Pour la règle testée, la réponse est non.** Au f. 75v, on voit dix figures debout dans une zone verte et dix inscriptions de deux lignes. Au f. 76r, neuf signes détachés permettent de partager le premier paragraphe en dix blocs. Si on les suit dans l’ordre du dessin, **aucun des dix blocs ne contient comme mot entier l’une des deux lignes correspondantes**. Même en accordant une table de remplacement libre, signe par signe et sans espaces, il manque au moins deux rangs.

[Le bassin à gauche](https://collections.library.yale.edu/iiif/2/1006209/350,1130,2060,940/full/0/default.jpg) · [Les repères à droite](https://collections.library.yale.edu/iiif/2/1006210/100,125,810,1925/full/0/default.jpg) · [Protocole](PROTOCOLE.md) · [Lecture des images](COTATION.md) · [Calculs et sources](METHODS.md)

![Matrice des reprises de légendes par les dix blocs](resultats/matrice.svg)

## Le cas qui m’aurait le plus facilement trompé

Au [septième rang](https://collections.library.yale.edu/iiif/2/1006209/1530,1360,395,360/full/0/default.jpg) se lisent `dary` et `dal`, en transcription EVA. On voit une forme transcrite `dal` à l’intérieur du **bon** bloc, le septième. Sur le [cliché de 76r.24, ligne du milieu](https://collections.library.yale.edu/iiif/2/1006210/210,1165,610,216/full/0/default.jpg), les deux éditions donnent `dalshedy`, suivi d’un groupe qui commence par `qol`. C’est la seule reprise dans l’ordre direct si l’on efface tous les espaces.

Ailleurs, la différence tient au jugement du lecteur. En [76r.32, ligne du milieu](https://collections.library.yale.edu/iiif/2/1006210/820,1490,653,180/full/0/default.jpg), l’une donne [`chey.dalshedy.qokaiin`](../../voynich_20261028/data/ZL3b-n.txt#L4169), l’autre [`chey.dal.shedy.qokaiin`](../../voynich_20261028/data/IT2a-n.txt#L2682). C’est le neuvième bloc. La suite `dal` se trouve aussi dans quatre autres blocs si l’on supprime les frontières. Il serait facile d’en tirer une histoire en choisissant à la fois la coupure, le dessin et le sens du mot.

Les sommets ondulés, les conduites et les figures se côtoient. L’inscription la plus à droite est décalée. Rien ne désigne de façon univoque **ce que** nommerait chaque paire. On n’a ici ni un mot pour « femme », ni une identification du liquide, ni un diagnostic de grossesse. Les caractères latins sont des conventions de transcription.

## Ce qui est réellement testé

Les trois choix suivants favorisent une correspondance. On peut choisir librement l’une des deux lignes à chaque rang, accepter les différentes lectures signalées et joindre les éléments d’une petite ligne. Par exemple, les deux [transcriptions de la troisième inscription](resultats/labels.csv) se ramènent à `daldy` et `dalshd`. Les deux éditions donnent alors les mêmes vingt suites. Ce sont deux lectures d’un même objet.

| Règle de copie littérale | Du premier au dernier dessin | Du dernier au premier | Meilleure permutation, un bloc par rang | Où que ce soit sur toute la page de droite |
|---|---:|---:|---:|---:|
| Mot entier de prose | 0/10 | 1/10 | 3/10 | 3/10 |
| Suite continue, tous espaces effacés | 1/10 | 2/10 | 4/10 | 6/10 |

Dans le paragraphe de 29 lignes, les trois rangs atteignables par un mot sont le quatrième (`qokal`), le sixième (`oty`) et le septième (`dal`). On ajoute le huitième (`qoted`) sans espaces. Le dernier calcul de la table donne à chaque rang toute la prose du recto, 47 lignes, même au-delà des limites des blocs et des paragraphes pour les suites continues. Les résultats numériques coïncident entre les deux éditions. Les lieux précis peuvent différer. [Toutes les correspondances](resultats/copies.csv) · [Totaux](resultats/literal.csv)

### Si la légende et la prose employaient deux conventions

On demande qu’une même table fonctionne sur toute la rangée dans un sens ou dans l’autre. Les signes différents peuvent même avoir la même sortie. On autorise également l’inversion de chaque petite ligne, appliquée partout, et deux découpages des signes. La prose conserve son ordre. On fixe les neuf coupures, sans permuter les blocs pour chercher la table.

| Transformation | Maximum parmi les 16 configurations de la famille | Autres résultats |
|---|---:|---|
| Chaque signe donne un signe, à un endroit quelconque du bloc sans espaces | 8/10 dans 5 configurations | 7/10 dans les 11 autres |
| Chaque signe donne un ou deux signes, la ligne forme un mot entier | 5/10 dans 12 configurations | 4/10 dans les 4 autres |

Les deux règles ne s’emboîtent pas. Les plafonds sont des **impossibilités conditionnelles**, établies par deux algorithmes. Ils ne comptent pas des traductions réussies. Une des tables qui atteint huit réussit par exemple à convertir `ory` en `eee`. Elle écrase trois distinctions différentes.

**Une contradiction vérifiable à la main.** Dans le sens direct, regardons le troisième bloc en lettres EVA. Les deux légendes possibles sont `daldy` et `dalshd`. Le développement de `d` doit se répéter, soit au début et en avant-dernière position, soit aux deux extrémités. Avec un ou deux caractères par signe, le [bloc 3, lignes 8 et 9](../../voynich_20261028/data/ZL3b-n.txt#L4145) offre seulement quatorze groupes de longueur suffisante, variantes incluses.

`alshckhy chcphedy chedy chekain lkain lkeedy okeedal olkeey otchy qoaiin qoked qokeey shckhy shedy`

Dans cette liste, pour `daldy`, il faut retrouver le premier caractère au début d’une avant-dernière unité, avec un ou deux caractères après cette unité. Pour `dalshd`, il faut retrouver le début à la fin. Aucune décomposition ne convient. Même la contrainte du seul troisième bloc suffit à écarter ici le modèle avec développement en un mot entier. La méthode sans espaces, elle, trouve 168, 198 et 19 tables partielles possibles pour les rangs 1, 2 et 3 pris séparément. Aucune table ne satisfait ces trois rangs ensemble dans la lecture directe, en EVA simple et selon Zandbergen–Landini. [Exemples par rang](resultats/examples.csv) · [Contradictions et tables témoins](resultats/ceilings.csv)

### Peut-on prédire sans regarder le bloc d’arrivée ?

Avant de résoudre l’ensemble, les blocs correspondant aux rangs 2 et 7 ont été retirés du calcul. Les images et les éditions avaient déjà été vues. Dans **les 32 configurations**, les huit autres obligations se contredisent. Il n’y a eu aucune prédiction à confronter aux deux blocs écartés. Les maxima sur huit vont de six à sept pour les suites continues et valent quatre pour les mots. [Résultat intermédiaire](resultats/predictions.csv) · [Seconde vérification](resultats/verification.csv)

Sur 400 jeux construits avec une table cachée et du texte parasite, le programme a retrouvé une solution complète 400 fois. La table n’est pas toujours identifiable. Dans 378 jeux, les deux suites réellement insérées aux rangs retirés figuraient parmi les sorties imposées. Dans 272, les deux rangs avaient chacun au moins une sortie imposée qui ne tombait que dans le bon bloc. Sur 400 fonds sans insertion et les 400 associations inversées des jeux construits, aucune table n’a couvert les dix. Ces contrôles vérifient le calcul dans les conditions construites. Ils ne mesurent pas les chances de rencontrer un index dans un livre médiéval. [Détail](resultats/simulations.csv)

## Et si seuls les signes en marge se répondaient ?

Sur le [bord du 75v](https://collections.library.yale.edu/iiif/2/1006209/2070,315,560,567/full/0/default.jpg), les six marques donnent `s l l o r s`. Sur le 76r, on relève `s d q s o l k r s`. Les deux `l` se distinguent sur le cliché, même si le commentaire d’en-tête de la première édition n’en compte qu’un. Deux formes sont répétées à gauche. Une seule l’est à droite. Même en renommant les signes de façon bijective et en changeant l’ordre, on ne peut apparier que cinq occurrences sur six. Avec les formes inchangées et dans l’ordre, le maximum est quatre, y compris en sens inverse. Le [relevé antérieur](https://www.thevoynich.org/assets/tools/source-items/5784feba45ac0759d1dc116d.md.read.html) étudiait déjà les ressemblances marginales. Une perte ou un renvoi qui servirait plusieurs fois reste possible. [Calcul](resultats/margin.csv) · [Exemple médiéval de signes appariés, Leyde, VLF 48, 30v](https://art-of-reasoning.huygens.knaw.nl/images/content/48f30v2.jpg)

Les deux pages se font face aujourd’hui. Elles se trouvent sur **deux bifeuillets** distincts, contrairement à la description du relevé en ligne. Avec les orientations de l’[étude 150](../2026-12-15-les-deux-moities/RAPPORT.md), cette ouverture est présente dans 24 des 120 ordres emboîtés et dans aucun des 120 ordres à feuilles pliées successives. Ce comptage ne donne pas la probabilité de l’ouverture d’origine. [Ligne du calcul](../2026-12-15-les-deux-moities/resultats/contacts.csv#L3)

## Ce qu’un vrai herbier nous empêche de conclure

Le titre latin *Abrotanum* est suivi d’un texte dont le deuxième mot est `abrotano`. La flexion suffit à faire échouer la recherche du mot exact. Dans le [Macer latin](../2026-11-18-opcheor-paralleles/latin/SOURCE.md), seules **36 notices sur 77** reprennent un mot du titre d’au moins trois lettres parmi les trente premiers mots. En abolissant les blancs on en trouve 56, avec possibilité de coïncidences. [Les 77 notices](resultats/macer.csv)

Le dossier écarte donc **une manière précise de passer du dessin au texte en face**. La fonction des neuf signes, les limites des articles, l’ordre ancien, les éventuelles flexions et les synonymes restent inconnus. Les légendes pourraient nommer ce que le texte décrit sans répétition. Changer toutes ces conventions pour sauver les rapprochements ferait perdre la prédiction qui rendait la piste intéressante.
