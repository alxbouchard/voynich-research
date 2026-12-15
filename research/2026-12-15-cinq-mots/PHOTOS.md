# Les endroits qui départagent les lectures

Consultation visuelle des détails officiels de la Beinecke Library, MS 408. Les liens ouvrent les zones des scans et les [empreintes](sources.csv) fixent les exemplaires consultés. Les écritures Currier, EVA et v101 ne découpent pas toujours un tracé de la même manière. Les transcriptions portent sur le même objet. Leur accord ne constitue pas trois témoignages historiques.

### f1r, deux familles de solutions

- Sur les [trois premières lignes](https://collections.library.yale.edu/iiif/2/1006076/490,442,2079,332/full/0/default.jpg) et les [lignes 7 à 9](https://collections.library.yale.edu/iiif/2/1006076/481,1020,2112,309/full/0/default.jpg), on peut chercher directement les groupes courts. Dans la colonne A du [rapport](RAPPORT.md), `ZOR9` (ligne 1, rang 6) et `ZOR` (ligne 8, avant-dernier groupe) doivent commencer par le même signe. [ZL](../../voynich_20261028/data/ZL3b-n.txt#L24-L34) et [IT](../../voynich_20261028/data/IT2a-n.txt#L6-L17) ont `shory` et `chor`. L’initiale du deuxième groupe tombe dans une tache, sans que je puisse certifier le petit signe au-dessus de la barre. Je ne l’utilise pas comme ancre.
- Dans la colonne B, `SO89` (ligne 8, deuxième groupe) et `ZO89` (ligne 9, quatrième groupe) doivent être **différents** pour donner « agriculteur » et « air ». ZL et IT transcrivent tous deux `shody` aux deux endroits, GC donne deux fois `2o89`. On peut voir un trait au-dessus de la barre, peu contrasté ligne 8. Une même entrée ne peut avoir deux ensembles de lettres différents sous la règle testée. Ce désaccord suffit pour ne pas transporter cette solution d’une transcription à l’autre.
- Il s’agit de l’examen des deux colonnes données en exemple. Les [35 possibilités](resultats/main_positions.csv) ne sont pas 35 observations indépendantes sur les scans.

### f1r, la prédiction sur la suite

La seule [prédiction](resultats/new.json) en écartant les groupes incertains porte sur `Z` en f1r.16, rang 123. Le fichier de Gillogly et CD ont `ZO.SOE.Z.O8AD`. Dans le [détail de la ligne](https://collections.library.yale.edu/iiif/2/1006076/474,1870,1045,176/full/0/default.jpg), l’encre est assez faible en milieu de groupe et le tracé ne me permet pas de garantir une coupure après le signe. [ZL](../../voynich_20261028/data/ZL3b-n.txt#L41) et [IT](../../voynich_20261028/data/IT2a-n.txt#L21) donnent `sho.chol.shodan`. GC porte `3o.1oe.2o8aN`. Les trois rattachent l’initiale au reste du troisième groupe. Une lecture de vav comme mot isolé manquerait donc de justification même si l’on retenait les cinq indices.

### f2r, l’expérience de comparaison

Sur les [premières lignes du feuillet](https://collections.library.yale.edu/iiif/2/1006078/379,510,1759,561/1200,/0/default.jpg), le texte passe entre les fleurs. Cette page compte 255 signes pour les 72 groupes de CD. **Elle n’a pas la longueur annoncée par les auteurs.** Les positions suivantes sont imposées seulement en prenant cette autre entrée et en évitant les cases libres.

1. [Ligne 4 entre les fleurs](https://collections.library.yale.edu/iiif/2/1006078/393,696,906,290/full/0/default.jpg). Sous la potence à deux boucles figurent une barre puis un ovale et **deux** formes semblables à un huit. CD segmente `SPO8.89`. [ZL](../../voynich_20261028/data/ZL3b-n.txt#L89) marque une séparation incertaine dans `chtod,dy` et [IT](../../voynich_20261028/data/IT2a-n.txt#L49) sépare `chtod.dy`. GC a `1ko8,89`. Je vois une différence d’espacement mais ne peux garantir que les deux formes sont dans des mots distincts. Le premier groupe de la paire a le rang 21 dans CD.
2. [Ligne 6 à droite de la tige oblique](https://collections.library.yale.edu/iiif/2/1006078/1584,800,594,211/full/0/default.jpg). Sur la ligne inférieure, à gauche, une forme en huit précède la barre, l’ovale et le dernier signe. Un espace visible la sépare du groupe suivant. CD porte `8SOE` au rang 41. [ZL](../../voynich_20261028/data/ZL3b-n.txt#L91) et [IT](../../voynich_20261028/data/IT2a-n.txt#L51) donnent `dchol`, GC donne `81oe`. Le groupe lui-même est plausible. Sitôt qu’on laisse les cases illisibles ailleurs prendre une valeur libre, aucune des deux positions n’est imposée.

Ces contraintes dépendent d’un choix de page, de la transcription et des cinq formes à chercher. Aucun dessin ne confirme le sens d’un groupe.
