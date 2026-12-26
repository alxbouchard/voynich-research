# Round 19 · Où aboutit le filet d’eau ?

**Le test s’arrête avant le Voynich.** Je voulais savoir si le milieu d’un trait permet de deviner ce qu’il rejoint mieux que sa position et son orientation. Parmi les 122 illustrations thermales de quatre manuscrits, six contacts assez longs et nets correspondent à quatre épisodes distincts. Aucune des quatre séries ne donne, à cette échelle, un trajet assez long et sûr jusqu’à une tête. Dans le livre de validation, les deux seuls candidats pour une tête sont des stries de pluie près de couvre-chefs. **Aucune prédiction historique n’a été faite. La convention reste indéterminée.**

26 décembre 2026 · [Protocole initial](PROTOCOLE.md) · [Méthode en anglais](METHODS_EN.md) · [Sources et crédits](SOURCES.md) · [Résultats chiffrés](resultats.json) · [Discussion nº 65](https://github.com/alxbouchard/voynich-research/issues/65)

## Ce qui se vérifie sur les images

**Une cascade compte trois fois si l’on compte les images.** Ouvrir [la Morgan, 21r](https://ica.themorgan.org/manuscript/page/20/77063), [Valence, 22r](https://weblioteca.uv.es/cgi/view.pl?source=uv_ms_0838&div=47) et [le Rossiano, 37r](https://digi.vatlib.it/view/MSS_Ross.379/0077). Chaque fois, la chute centrale passe entre les groupes de personnages et rejoint l’eau où se trouvent des barques. C’est le même épisode de Trituli. Les trois autres épisodes retenus montrent un autre contact avec un plan d’eau à [Petra](https://ica.themorgan.org/manuscript/page/8/77063), une paire de sorties vers une étendue commune à [Valence, 29r](https://weblioteca.uv.es/cgi/view.pl?source=uv_ms_0838&div=61) et un filet atteignant un récipient à [Bulla](https://digi.vatlib.it/view/MSS_Ott.lat.2110/0049).

**La distance manque précisément là où le geste est clair.** Dans les détails de la Morgan, on peut retenir favorablement environ [18 pixels](https://ica.themorgan.org/manuscript/page/10/77063), [21 pixels](https://ica.themorgan.org/manuscript/page/11/77063) et [4 pixels](https://ica.themorgan.org/manuscript/page/33/77063) entre une cruche et une tête. Dans le dernier cas, le bord paraît déjà toucher les cheveux. Cacher les deux bouts laisserait au mieux neuf pixels sur le plus long des trois. Il en fallait au moins seize. Même en gardant les trois, il manquerait encore une deuxième scène pour un récipient et deux pour une autre cible.

## Pourquoi le test s’arrête

Les [583 vues de départ](vues.csv) comprennent 149 vues des quatre livres de bains, les 224 vues du [livre de santé de Vienne](LIVRE_RESERVE.md) et 210 vues techniques. Elles incluent les limites de série, le texte et les pages vides. Le tri sur planches puis l’examen de détails ont donné [145 fiches](lectures.csv), dont 77 exclusions explicites. Les vues sans fiche n’ont donné aucun candidat consigné. Un détail peut avoir échappé au tri. Les [886 fichiers d’images](images.csv) incluent agrandissements, détails et versos.

| Groupe de scènes, copies regroupées | Tête | Récipient | Bain ou plan d’eau | Autre contact |
|---|---:|---:|---:|---:|
| Minimum fixé **dans chaque groupe** | 2 | 2 | 2 | 2 |
| Bains de Pouzzoles, 122 illustrations | 0 | 1 | 3 | 0 |
| Vienne, 206 miniatures | 0 | 2 | 0 | 2 |
| Bains, en acceptant aussi les trajets courts | 3 | 1 | 3 | 0 |
| Vienne, en acceptant aussi les trajets courts | 0 | 5 | 0 | 2 |

Le minimum exige huit scènes **réparties entre les quatre réponses**. La [borne favorable](SENSIBILITE.md) donne à chaque cas litigieux toutes ses interprétations documentées, puis en choisit une au plus par scène. À Pouzzoles il faudrait accepter au minimum trois lectures douteuses et, à ce minimum, deux trajets courts. À Vienne, quatre lectures douteuses sont indispensables. Elles comprennent W118 et W183 pour les têtes, W168 et W181 pour l’eau. Écarter les stries de pluie rend cette couverture impossible.

**Un second obstacle subsiste.** Pour vérifier qu’un bon résultat ne tient pas à la disposition de l’image, il fallait pouvoir échanger les réponses de cinq paires de scènes comparables, soit au moins 32 répartitions distinctes. Même en gardant les copies et en oubliant la contrainte de position, chaque livre thermal n’a qu’un type de contact net. Vienne donne au plus deux paires différentes, donc quatre répartitions en tout. Ce plafond suffit à arrêter le test.

## Ce que révèlent les textes lisibles

Deux observations sont apparues pendant le dépouillement. Elles expliquent un piège possible de la lecture des images.

- **Un nom peut désigner le soin.** Dans le texte de Bulla, *lauare caput* évoque le lavage de la tête. Dans l’illustration de l’Ottoboniano, le premier contact du jet est le col d’un récipient. J’ai relevé *caput* neuf fois dans huit des 35 poèmes latins de Valence. Les six occurrences dans cinq des seize poèmes du Vatican se retrouvent aux mêmes vers à Valence. Ce sont des versions apparentées. [Voir le détail des lectures et des incertitudes](LATIN.md).
- **Une scène peut changer de côté en gardant sa fonction.** À Tripergula, le texte distingue un espace pour les vêtements et un pour le bain. Dans [trois versions](tripergula.csv), le bain est à droite, dans [la quatrième](https://digi.vatlib.it/view/MSS_Ross.379/0061) il est à gauche. Les quatre montrent la séparation. Il s’agit d’un exemple retrouvé après lecture, dont on ignore la rareté. Deux espaces voisins ne suffisent donc pas à reconnaître deux bassins.

La [grille proposée pour comparer les installations](GRILLE.md) précise quand on peut compter les bassins, tracer une liaison, l’orienter, reconnaître sa construction, identifier le contact, décrire l’accès ou documenter un usage. Elle distingue une information indéterminée d’une absence vérifiable. La [comparaison antérieure de trois passages d’Ugolino](https://github.com/alxbouchard/voynich-research/issues/65#issuecomment-8101059701) reste compatible avec plusieurs lieux.

## Deux contrôles supplémentaires

Dans les [dessins de machines](CONTROLE_TECHNIQUE.md), six contacts nets sur six à Cambridge et cinq sur six à Munich rejoignent des récipients ou des réservoirs. La seule autre cible nette à Munich est [une roue, vue 63](https://www.digitale-sammlungen.de/en/view/bsb00110814?page=63). Le contraste manque et le nombre de répartitions possibles plafonne à deux.

Le [contrôle du calcul](CONTROLE_CALCUL.md) donne un avertissement utile. J’ai créé deux livres fictifs et placé un indice qui donne exactement la bonne réponse. Avec quatre réponses possibles, le gain de 75 points dépasse le seuil de 50. Avec deux réponses possibles, la géométrie seule trouve déjà 12 cas sur 16. Le modèle enrichi trouve les 16. Son gain de 25 points **égale** le seuil à dépasser. Le contrôle positif binaire a donc échoué, malgré ses 16 bonnes réponses. Les deux versions sans indice échouent comme prévu. Une deuxième implémentation reproduit ces résultats. Aucune de ces simulations ne valide l’extraction des traits sur parchemin.

## Reproduire et corriger

La commande suivante fonctionne depuis la racine du dépôt avec Python 3.9 ou plus récent, sans accès au réseau ni dépendance supplémentaire.

```sh
python3 -B research/2026-12-26-round-19/verifier.py
```

Le [vérificateur](verifier.py) contrôle les empreintes des fichiers du dossier, relie les tables, vérifie les distances, refait les calculs de couverture par deux méthodes et rejoue les quatre essais construits. Les [vérifications facultatives des originaux](METHODS_EN.md#reproduction) nécessitent les fichiers de bibliothèque. Une concordance informatique ne remplace pas une relecture indépendante.

**Décision.** Je n’ai préparé aucune carte masquée, entraîné aucun modèle historique ni évalué les onze faces illustrées potentielles du Voynich pour ce test. Les feuilles doubles 75/84 et 78/81 avaient motivé la question et étaient exclues. Pour rouvrir cette piste, il faudrait documenter des contacts suffisants et variés dans deux traditions, vérifier que les échanges sont réalisables et obtenir une relecture indépendante. Aucune conclusion sur le sens du texte, la fonction des bains ou l’identité d’un lieu ne découle de cet arrêt.
