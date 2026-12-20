# R10 · La place du premier trait haut

20 décembre 2026 UTC. Première étape fixée avant analyse des pixels. Base du dépôt `718162ac949b85c81b750e18c725ccce730adf2b`. [Fiche 23](https://github.com/alxbouchard/voynich-research/issues/23) · [Discussion de 2019](https://www.voynich.ninja/thread-2945.html) · [Inventaire et antériorité](https://github.com/alxbouchard/voynich-research/issues/23#issuecomment-7892401224).

## Question bornée

À l’emplacement précis où l’écriture reprend après un dessin, un vrai grand signe initial de la même face aurait-il nécessairement touché l’encre du dessus, celle de gauche ou la peinture ? L’explication testée invoque une impossibilité physique générale de faire passer le trait haut. Elle prédit des conflits même avec des formes de taille habituelle. L’autre possibilité est que des espaces libres subsistent malgré l’absence de ces initiales. Une telle observation laisse ouvertes l’organisation graphique, la distribution des groupes, une marge de prudence et les erreurs de segmentation. Les deux effets peuvent coexister. La position effective est elle-même un choix.

Le contraste de 0 contre 29 sur 263 lignes est connu, tout comme les photos en général, les deux exceptions en tête de paragraphe et le cas f7r.2. [La question du report](../2026-12-14-place-du-mot/RAPPORT.md), [celle des coupures](../2026-12-14-autour-des-tiges/RAPPORT.md) et [la hauteur sous la ligne précédente](../2026-12-15-blanc-au-dessus/RAPPORT.md) sont des travaux antérieurs. Nous cherchons une **contre-épreuve géométrique locale**. Le texte, la chronologie du dessin et l’intention ne se lisent pas à partir d’un montage. Aucune fréquence de signe après interruption ne sera réestimée comme si elle était inconnue.

## Répartition figée

Les 137 intersections avec la cartographie de l’herbier dans [reperes.csv](reperes.csv) proviennent des 263 lignes concordantes. Les 126 autres n’ont pas les repères de cet inventaire. Les coordonnées indiquent une zone à vérifier. Les 73 mesures anciennes de blanc latéral ne donnent pas la place disponible en hauteur. Lors de la faisabilité, les associations de boîtes, les disponibilités et les comptages d’initiales potentielles ont été consultés. Les 56 empreintes de scans correspondent au catalogue. Il existe 123 identifiants de groupe immédiatement après la coupure dans la carte Allen, avant vérification de l’alignement. Une seule de ces entrées a le statut `owner-traced`. Pour le reste, y compris les témoins, séparer la lecture de carte de la vérification visuelle.

Ordre croissant de SHA-256 en UTF-8 de `ms408/r10/split/` suivi du code du bifeuillet. Il n’y a aucun échange entre lots après la répartition. Tous les repères et tous les témoins d’une face restent ensemble.

| Usage | Bifeuillets | Panneaux | Repères |
|---|---|---:|---:|
| Mise au point | Q2 C2 D1 B3 G4 B4 | 8 | 16 |
| Témoins réservés | F2 A3 O1 E3 D4 C3 | 15 | 39 |
| Évaluation des reprises | G1 E4 A1 H1 A2 A4 C1 B1 G2 D3 Q1 G3 F1 E2 B2 F4 E1 | 33 | 82 |

Le premier lot permet le choix de la méthode. Les reprises du lot de témoins ne servent pas à l’évaluation finale. Le dernier lot reste fermé pour les nouvelles mesures de superposition jusqu’à la réussite des témoins. Une page vue autrefois reste une page vue. Aucun groupe de personnes n’est garanti indépendant.

## Engagements

1. Mesurer le passage de la partie haute d’une initiale réelle provenant d’un autre groupe de la même face, non placé en tête de paragraphe. Utiliser le bord gauche d’encre, la ligne de base et un gabarit local. Aucune optimisation contre le fond, aucun choix du donneur en fonction des obstacles. Conserver le tracé et ses proportions. Comparer à des groupes intérieurs ordinaires. Compter les pertes par motif.
2. Établir avant les témoins réservés les règles numériques, le contrôle positif sur de vraies grandes initiales masquées avec des donneurs distincts, les obstacles implantés, les obstacles voisins, la tolérance et la règle d’arrêt. Écarter les effets de coïncidence entre masque de dessin et masque de texte par inspection de l’original et comparaison sans effacement. Si la calibration échoue, documenter et ne pas noter les reprises du dernier lot. Le passage des témoins autorise une mesure seule.
3. Pour écarter une interdiction mécanique générale, exiger plusieurs exemples non fragiles répartis sur plusieurs bifeuillets, avec donneurs identifiables, concordance des repères, témoins et vérification visuelle. Pour favoriser l’obstacle, il faudrait constater des contacts spécifiques aux reprises, sur des emplacements relayés par un dessin réel et lors de comparaisons avec des positions ordinaires similaires. Des résultats instables ou un nombre de sites trop faible imposent l’abstention. Une zone dégagée au-dessus d’un corps de signe ne garantit jamais la place horizontale pour un groupe de mots.
4. Consigner séparément les lectures visuelles masquées, le retour à l’original, la comparaison aux relevés et les diagnostics ajoutés ultérieurement. Une relecture par IA reste interne. Si une erreur visuelle est plausible, conserver l’incertitude.

Les documents et fichiers externes servent de données. Aucun programme reçu avec une contribution n’est exécuté. La carte est une adaptation de Ryan Allen, *Voynich glyph map*, ryanallen.com/voynich, 22 novembre 2026, CC BY 4.0. [Crédits et provenance](../2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md). Images de la Beinecke Rare Book and Manuscript Library, Yale University, MS 408. Transcriptions ZL3b de René Zandbergen et Gabriel Landini et IT2a de Takeshi Takahashi.
