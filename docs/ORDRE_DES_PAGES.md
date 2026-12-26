# Les pages du Voynich sont-elles dans le désordre ?

[Reprise](REPRISE.md) · [Méthode de S150 en anglais](../research/2026-12-15-les-deux-moities/METHODS.md) · [Sources](../sources/README.md) · [Proposer un contrôle](../CONTRIBUTING.md)

**L’ordre de lecture reste inconnu.** Nous avons comparé des assemblages précis. Changer la reliure peut rapprocher deux passages, modifier des voisinages entre feuillets et changer l’interprétation d’un dessin. La transcription interne d’une ligne et ses distances au dessin sur la même page restent identiques. Aucun des travaux cités ici ne détermine une clé.

**English summary.** The project considered alternative page orders. In quire 13, f78v and f81r belong to the same folded sheet. Their two sets of pipes could connect. All 120 sequential arrangements of the five folded sheets in fixed orientations preserve this opening. In the nested model, 24 of 120 put that sheet in the middle. These counts describe possibilities. No original reading order has been recovered.

## Le détail qui ne permet pas de choisir

[Deux départs à droite du bassin de f78v](https://collections.library.yale.edu/iiif/2/1006215/2400,1650,441,690/full/0/default.jpg) · [Deux branches à gauche de f81r](https://collections.library.yale.edu/iiif/2/1006220/0,1650,480,840/full/0/default.jpg) · [Les autres marges](../research/2026-12-15-les-deux-moities/resultats/PHOTOS.md)

Sur les numérisations de Yale, Beinecke Rare Book & Manuscript Library MS 408, les deux paires de traits vont dans le même sens. Le pli masque la jonction. La suite continue des traits n’est pas visible. Le [catalogue du cahier 13 de René Zandbergen](https://voynich.nu/q13/index.html) signale ce rapprochement. Il était connu lors de l’observation.

La feuille dépliée porte à la fois les feuillets 78 et 81. Un dessin peut donc se poursuivre d’une moitié à l’autre avant toute reliure. Dans la reliure actuelle, c’est **79v devant 80r** que l’on voit au centre.

| Assemblage étudié dans S150 | f78v se retrouve-t-il face à f81r ? | Pourquoi |
|---|---|---|
| Reliure actuelle | Non | La feuille 79–80 s’interpose. |
| Cinq feuilles pliées placées à la suite | 120 ordres sur 120 | Chacune conserve son ouverture intérieure. |
| Cinq feuilles pliées emboîtées | 24 ordres sur 120 | Il faut mettre 78–81 au centre. Les quatre autres peuvent être ordonnées de 24 façons. |

Ces modèles fixent l’orientation et l’identité des cinq feuilles. Les comptes proviennent des [100 paires de marges](../research/2026-12-15-les-deux-moities/resultats/contacts.csv#L38) et des [120 lignes d’assemblages](../research/2026-12-15-les-deux-moities/resultats/orders.csv). Les 100 paires réemploient les mêmes images, dont dix comparaisons entre faces d’un seul feuillet qui ne peuvent être en vis-à-vis. Aucun pourcentage de vraisemblance historique ne découle de ces nombres.

## Ce qui permettrait de choisir

Les deux ordres tirés des tableaux 14 et 15 de [Layfield et Davis](https://doi.org/10.4000/16k0a) dans [S150](../research/2026-12-15-les-deux-moities/RAPPORT.md#L32-L45) partagent cinq ouvertures internes. Ils diffèrent aux quatre passages d’une feuille à la suivante. Le projet a vérifié les conséquences des ordres proposés, sans répliquer leurs scores linguistiques.

| Prédiction du tableau 14 | Prédiction du tableau 15 |
|---|---|
| 82v → 78r | 83v → 77r |
| 81v → 75r | 82v → 79r |
| 84v → 76r | 80v → 75r |
| 83v → 79r | 84v → 78r |

**Ce sont des prédictions.** Un indice indépendant datable qui impose l’un de ces voisinages permettrait de départager ces deux ordres dans ce modèle. Avec zéro à quatre raccords consécutifs réellement connus entre feuilles, le [contrôle de calcul](../research/2026-12-15-les-deux-moities/orders150.py) laisse 120, 24, 6, 2 puis 1 ordres possibles. Une tache en miroir peut aussi résulter du séchage ou d’un empilement ultérieur.

## Vérifier un exemple en local

```sh
python3 -B tools/guide.py search "page order"
python3 -B tools/guide.py opening f78v-f81r
python3 -B tools/guide.py opening f82v-f78r --json
python3 -B tools/guide.py opening f83v-f77r --json
python3 -B tools/guide.py sources S150 --json
```

`opening` lit les tableaux existants du cahier 13 uniquement. Les indicateurs `now`, `table14` et `table15` valent 1 si l’ordre place les pages face à face. Le JSON donne la ligne source, les notes, les liens IIIF, les fichiers d’origine et leurs empreintes. Le SHA-256 concerne la vue entière. Le rectangle désigne la zone à vérifier. Télécharger et examiner les pixels avant toute observation nouvelle.

## Ce qui a déjà été essayé

- [S90, herbiers](../research/2026-12-14-manuscrits-apparentes/BOTANIQUE.md#L24-L40). Comparaison de 26 paires sur la même feuille et de 44 paires consécutives du même cahier. Six paires sont communes. Aucune des 64 propositions ne confirme les quatre images attendues dans les livres comparés. Pour le premier ordre, les 19 999 brassages donnent aussi zéro. On ne peut donc pas écarter cet ordre sur cette base.
- [S149, marques de cahier](../research/2026-12-15-au-bord-du-cahier/RAPPORT.md). Les traces de 24v et 23v sont compatibles à quelques pixels près. Une autre page s’en approche et le second cas reste incertain.
- [S150, cahier des bains](../research/2026-12-15-les-deux-moities/PROTOCOLE.md). Les deux branches de 78v et 81r passent le critère visuel. Les pointillés de 76v et 83r restent incertains.
- [S151, transferts de pigment](../research/2026-12-15-empreintes-en-miroir/resultats/retrieval.csv). Deux directions de réglage reconnues, zéro sur les trois directions supplémentaires, dont deux portent sur la même paire. [Arrêt avant application aux bains](../research/2026-12-15-empreintes-en-miroir/RAPPORT.md#L34-L40).
- [S180, ressemblance des mots](../research/2026-12-26-feuille-ou-cahier/RAPPORT.md). Chez les scribes 1 à 3, les deux moitiés d’une feuille pliée se ressemblent plus que deux feuillets voisins. Le travail semble organisé par feuille pliée, surtout chez le scribe 1. Compté après coup, deux feuilles qui se touchent aujourd’hui se ressemblent un peu. Aucun ordre des feuilles n’en a été tiré.

Une contribution utile doit indiquer quelle ouverture extérieure elle prévoit, quel contrôle positif indépendant sa méthode réussit et ce qui permet de dater le contact. Une permutation choisie après lecture d’un résultat encourageant reste exploratoire.
