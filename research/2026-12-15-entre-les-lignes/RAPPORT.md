# Un signe qui passe entre deux mots

**On peut montrer ce cas sur la photographie. La méthode essayée ici n’est pas assez sensible pour dire si le geste se répète systématiquement.** Elle s’arrête à 663 détections sur 1 000 quand le déplacement est connu. Il en fallait 800.

[Voir les deux lignes en 78v](https://collections.library.yale.edu/iiif/2/1006215/1490,2360,1185,430/full/0/default.jpg) · [32 contrôles sur d’autres pages](resultats/review.csv) · [Protocole avant mesure](PROTOCOLE.md) · [Méthode et sources](METHODS.md)

## Regarder la ligne du dessus

Vers la droite du [détail de Yale](https://collections.library.yale.edu/iiif/2/1006215/1490,2360,1185,430/full/0/default.jpg), une forme haute monte dans le blanc entre deux groupes. [René Zandbergen, notice de 78v](https://www.voynich.nu/q13/index.html#f78v), signalait déjà le phénomène et la difficulté d'en établir l'intention.

| Lieu | Lettres conventionnelles EVA |
|---|---|
| 78v.25, fin | `sheckhedy` puis `or.ol.sham` |
| 78v.26 | `qokaiin.or.sheedy.otain.ol.shedy.sol.fchedy.otaldy` |

La lettre haute est le `f` de `fchedy`. Les [lignes ZL](../../voynich_20261028/data/ZL3b-n.txt#L4465) signalent l'intrusion. [IT](../../voynich_20261028/data/IT2a-n.txt#L2919) garde une séparation ordinaire. Sur le cliché entier, selon la [carte de Ryan Allen](https://ryanallen.com/voynich/glyph-map.html), le groupe de gauche de la ligne supérieure finit en x = 2 254, celui de droite commence en x = 2 308. Le centre de la boîte du `f` est à 2 263. L’axe tombe bien dans ces 54 pixels, près du bord gauche. Rien n'impose de traduire les groupes pour vérifier cette disposition.

## Le geste peut-il être prévu ailleurs ?

J'ai retiré la feuille portant les feuillets 78 et 81. J'ai cherché si les signes hauts s'alignent avec les petits blancs entre groupes de la ligne du dessus davantage qu'avec ceux du dessous. Chaque position est comparée à deux positions décalées à gauche et à droite. Le [premier test de place disponible](../2026-12-15-blanc-au-dessus/RAPPORT.md) portait sur une marge très différente, créée par la fin d'un paragraphe court.

Parmi les [2 923 lignes centrales examinées](resultats/lines.csv), 686 autorisent un examen des deux lignes voisines et 402 fournissent au moins un signe haut exploitable. Il [reste](resultats/flow.csv) **831 positions sur 76 faces et 33 bifeuillets**. Les 148 cas non localisés avec une lecture concordante et les 1 106 sans voisinage documenté des deux côtés restent exclus. La sélection favorise les longues lignes et l'intérieur du bloc. Sur les 831, on compte 561 `k`, 258 `t`, sept `p` et cinq `f`. Il serait imprudent d'en tirer une règle particulière pour `f`.

- **Les photographies.** Sur des exemples tranchés choisis à l'avance, 31 des 32 [lectures masquées](lecture.csv) concordent avec les positions attendues. Pour [le cas 8, en 19v](https://collections.library.yale.edu/iiif/2/1006111/1483,1143,394,350/full/0/default.jpg), j'ai noté une séparation étroite en dessous là où la carte n'indiquait pas de blanc. J'ai laissé le désaccord. Il s'agit d'un contrôle interne sur les cas les plus faciles.
- **Le geste simulé.** J'ai donné au scribe simulé sept façons de décaler une ligne entière. En moyenne sur une ligne sur quatre, il choisit celle qui place le plus de lettres hautes sous les blancs. Sur les autres lignes il choisit au hasard. On conserve les mêmes espacements et on échange aléatoirement le haut et le bas à l'échelle de chaque bifeuillet avant d'introduire le geste.
- **Le verdict de la calibration.** Sur 1 000 essais par situation, le programme annonce un alignement vers le haut 663 fois lorsqu'il existe, 7 fois en l'absence de préférence, 0 fois avec une préférence vers le bas et 6 fois lorsqu'on favorise les deux côtés ensemble. [Résultats complets](resultats/controls.csv).

**La comparaison statistique sur les positions originales n'a donc pas été lancée.** On manquerait environ un tiers des gestes du modèle testé. Ni la répétition systématique de ce geste ni son absence ne sont établies. Les quatre conditions simulées ne donnent pas des probabilités d'intention des scribes.
