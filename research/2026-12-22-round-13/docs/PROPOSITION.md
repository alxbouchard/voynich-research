# Le texte peut-il révéler un détail caché du dessin ?

**22 décembre 2026 · Proposition et vérification des effectifs.** J’ai compté les cas disponibles avant de décider s’il valait la peine de tester le texte. Aucun score de prédiction du Voynich n’a été calculé dans ce dossier.

## Ce que je voudrais retrouver

Imaginons deux phrases, « la fleur est bleue et la racine est rouge » et « la fleur est rouge et la racine est bleue ». Les deux emploient exactement les mêmes mots. **Quel organe est bleu ?** Pour répondre, il faut retrouver une relation. Ces exemples illustrent le principe du test. Ce sont des phrases inventées et aucun dessin du manuscrit n’est présumé les représenter.

On demanderait à une règle fixée à l’avance de retrouver une relation de ce genre sur des pages tenues à part. Le prédicteur ne verrait que les groupes de signes transcrits en ASCII dans leur ordre, sans numéros, légendes, retours à la ligne, dimensions ni coordonnées. Les réponses proviendraient d’une description du dessin établie séparément, texte masqué. L’ordre de présentation des deux choix serait tiré au sort. Une relation connue sur d’autres pages devrait rester prévisible dans une combinaison nouvelle.

La [fiche 42](https://github.com/alxbouchard/voynich-research/issues/42#issuecomment-7933096402) explique le choix de cette question. Des mesures de vocabulaire peuvent rester identiques après une forte désorganisation de la prose. Pour évaluer ce qu’apporte l’ordre, il faut que la bonne réponse dépende d’un fait extérieur au texte.

## Ce qu’on peut vérifier dès aujourd’hui

Le [relevé de couleurs du 9 décembre](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-09-mots-et-couleurs/RAPPORT.md) ne trouvait pas de marque régulière du bleu ou du rouge dans le vocabulaire. Je reprends ses seuils tels quels. Le bleu est compté à partir de 0,03 % des pixels de la page et le rouge à partir de 0,10 %. Ces mesures concernent la page entière. Elles ne localisent ni racine ni fleur. Une couleur ajoutée après la rédaction pourrait être sans rapport avec la prose.

Je retiens les pages d’herbier avec paragraphes communes aux deux transcriptions, une même feuille de parchemin pliée en deux (bifeuillet), la même attribution de main et la même classe textuelle de Currier pour chaque comparaison. « Même côté » désigne ici deux rectos ou deux versos selon la foliotation, sans supposer que les deux pages se présentent côte à côte.

| Question | Effectif vérifié |
|---|---|
| Pages avec relevés et prose | 119 pages sur 33 bifeuillets |
| Pages franchissant les deux seuils | 16 pages sur 14 bifeuillets |
| Deux pages franchissant les deux seuils, de même côté et appariées comme ci-dessus | 1 paire, f44r et f45r |
| Deux pages de statut bleu différent | 26 bifeuillets |
| Même exigence, avec le même statut rouge | 25 bifeuillets |
| Statut bleu différent et même côté, sans contrainte sur le rouge | 19 bifeuillets |
| Statut bleu différent, même côté et même statut rouge | 21 paires sur 18 bifeuillets, répartis dans 7 cahiers |

**La version forte s’arrête ici.** Même avant de demander où se trouve chaque couleur, on n’a qu’une paire candidate. Aucune inversion réelle n’a été établie. Même en acceptant deux feuilles différentes du même cahier, avec main, classe et côté identiques, on obtient au maximum quatre paires sans réutiliser de page. Même quatre réponses justes sur quatre donneraient une chance sur seize (6,25 %) en supposant quatre choix indépendants et équiprobables. Cette hypothèse simplifiée sert seulement à illustrer la limite du petit effectif.

**Question plus limitée.** À partir du texte seul, laquelle de deux pages dépasse le seuil de bleu ? Sur les rectos [f10r](https://collections.library.yale.edu/iiif/2/1006094/full/900,/0/default.jpg) et [f15r](https://collections.library.yale.edu/iiif/2/1006102/full/900,/0/default.jpg), la part de rouge est voisine de 1,1 % dans les deux cas. Le bleu passe de 0,617 % à 0,008 %. C’est un exemple public de ce qu’on chercherait à prédire. Les deux textes peuvent contenir des mots différents. Le contrôle de l’ordre conserve les mots de chaque page séparément.

Les 18 bifeuillets sont un maximum avant vérification des longueurs de texte et de la fiabilité des couleurs. Trois bifeuillets (B2, D2, E3) donnent chacun deux paires. On ferait la moyenne dans chacun d’eux pour éviter qu’ils pèsent deux fois. Le corpus a déjà servi à d’autres études. Une validation par cahier écarté ne le rend pas inédit.

## Le piège du premier feuillet

Le côté du bifeuillet qui porte le bleu peut varier selon le cahier et la main. Pour quantifier la marge de comparaison, j’ai énuméré les échanges possibles. On échange ensemble toutes les paires retenues d’un bifeuillet, puis on conserve le nombre de pages au-dessus du seuil sur le feuillet numéroté le plus tôt dans chaque groupe.

| Contrainte sur ce décompte | Répartitions admissibles, original compris | Plus petite probabilité unilatérale si elles sont équiprobables |
|---|---:|---:|
| Par cahier | 32 | 1/32 |
| Par cahier et main | 4 | 1/4 |
| Par cahier, main et côté | 1 | 1 |

Ces nombres valent pour ce schéma précis d’échanges groupés. Il ne permet pas d’atteindre 5 % dès qu’on préserve les deux premiers facteurs. Simuler davantage de tirages des mêmes quatre possibilités n’y changerait rien. Conserver les images fixes et transformer le texte permet de poser une question sur un procédé d’écriture particulier. Cela ne crée aucune observation indépendante.

## L’épreuve préalable que je propose

1. **Vérifier que la méthode sait réussir.** Constituer des lots de notices illustrées lisibles où le texte décrit explicitement un détail visible. Enlever les titres et rendre chaque mot opaque par un identifiant stable dans le livre. Garder des ouvrages entiers pour la validation de la méthode. À l’intérieur de chaque ouvrage, apprendre sur certains cahiers et prédire sur les autres. Prévoir aussi des passages lisibles qui parlent uniquement des usages de la plante. Un texte peut être porteur de sens sans parler des couleurs.
2. **Lui opposer des imitations difficiles.** Essayer la copie locale de groupes, des formules répétées et un remplissage guidé par la palette ou la place disponible, sans règle reliant couleur et organe. Donner aux imitations les mêmes avantages matériels. Inclure un cas dans lequel le remplissage code mécaniquement un détail visuel. S’il est prévisible, le résultat montre précisément qu’une dépendance à l’image ne suffit pas à établir une description intentionnelle.
3. **Isoler la contribution de l’ordre.** Comparer sur les mêmes paires une règle utilisant seulement les fréquences de mots et la même règle enrichie des successions de deux mots. Ajouter un témoin fondé sur la mise en page et la position du feuillet. Refaire l’apprentissage sur des copies où l’on échange uniquement des mots intérieurs de même longueur dans chaque ligne en gardant les extrémités fixes. Vérifier combien de voisinages changent réellement. Si les échanges sont trop rares pour faire échouer les témoins lisibles, s’abstenir.
4. **Mesurer le gain.** Compter les bonnes attributions, les égalités valant un demi-point. Comparer au hasard (50 %), au meilleur témoin et aux versions réordonnées. Publier les écarts et l’incertitude par ouvrage et par cahier. Garder un cahier entier hors apprentissage à chaque passage. Tester la robustesse à son retrait. Les deux transcriptions du Voynich compteraient comme deux lectures du même livre.
5. **Décider avant de mesurer.** Sur un premier lot externe, fixer la règle, la taille minimale d’effet à détecter, les exclusions et le seuil de décision. Sur des lots distincts de même taille que le cas envisagé, je proposerais de détecter au moins 80 % des lots portant la relation visée, avec au plus 5 % de fausses alertes pour chaque famille d’imitations qui l’ignore. Ces taux portent sur des lots, et non sur la proportion de paires bien classées. Il faudrait assez d’ouvrages indépendants pour borner ces taux avec une précision utile. Aucun de ces taux n’est ici un résultat. En l’absence de témoins adaptés, ou en cas d’échec, arrêter avant le Voynich.

**Ce qui ferait avancer la recherche.** Un gain qui dépasse le seuil fixé sur des lots réservés, qui se retrouve sans dépendre d’un seul cahier et qui résiste aux imitations retenues justifierait de privilégier une relation entre l’ordre du texte et le dessin. Il faudrait la confirmer sur de nouvelles observations. Même un auteur qui invente du texte peut suivre la couleur qu’il voit. La réussite ne prouverait donc ni langue, ni intention, ni sens d’un mot.

**Ce qui ferait abandonner la piste.** Si l’on peut exclure, avec des contrôles sensibles, un gain aussi grand que celui annoncé, on abandonne cette prédiction spécifique. Si la marge d’incertitude reste trop large, on suspend le jugement. Les données présentes ne permettent pas de trancher l’existence d’un message en général.

## Reproduire l’inventaire

À partir d’une copie du [dépôt à la révision de référence](https://github.com/alxbouchard/voynich-research/tree/718162ac949b85c81b750e18c725ccce730adf2b), lancer ces deux commandes depuis ce dossier avec Python 3.10 ou plus récent. Le premier script contrôle les empreintes SHA-256 des quatre entrées. Les deux scripts écrivent leurs résultats à côté d’eux, sans accès réseau.

```sh
python3 inventaire.py /chemin/vers/voynich-research
python3 repartitions.py
```

- [Inventaire des 119 pages](inventaire_119.csv) et [21 paires candidates pour la question limitée](paires_candidates.csv), avec liens vers les images de Yale. Ces fichiers révèlent les réponses.
- [Effectifs](effectifs.json) et [énumération conditionnelle](repartitions.json).
- Les entrées sont les métadonnées et types de lignes de [ZL](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/ZL3b-n.txt) et [IT](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/voynich_20261028/data/IT2a-n.txt), le [relevé de couleurs](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-09-mots-et-couleurs/COULEURS.json) et la [table des images](https://github.com/alxbouchard/voynich-research/blob/718162ac949b85c81b750e18c725ccce730adf2b/research/2026-12-15-feuilles-et-ombelles/resultats/yale.csv).
- Les scripts reproduisent seulement l’étude de faisabilité. Les contrôles sur livres lisibles restent à constituer. La proposition n’est pas un protocole préenregistré.
