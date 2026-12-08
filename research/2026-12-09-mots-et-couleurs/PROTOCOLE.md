# Protocole — les mots d'une page annoncent-ils les couleurs de sa plante ?

9 décembre 2026. Rédigé et commité avant tout calcul reliant le texte aux couleurs. Les couleurs ont déjà été mesurées et six pages regardées pour vérifier le détecteur ; aucun lien avec le texte n'a été calculé.

## Idée

Un herbier médiéval décrit souvent la plante dessinée, et la couleur de la fleur est un trait courant de ces descriptions. Si le texte du Voynich parle de la plante de sa page, certains mots devraient être plus fréquents sur les pages dont la plante porte du bleu, ou du rouge.

## Trait du dessin, mesuré sans jugement

`couleurs.py` compte les pixels de peinture bleue et rouge sur l'image Yale de chaque page (900 px de large, marges écartées).

- **BLEU** : au moins 0,03 % des pixels de la page.
- **ROUGE** : au moins 0,10 % des pixels de la page.

Ces seuils sont fixés ici. Le rouge couvre aussi les racines et tiges brun-rouge.

## Pages et texte

Pages d'herbier (`$I=H`) ayant une image à elles seules : 120 pages. Les dépliants f90, f94v et f95 sont exclus. Texte : mots des paragraphes, transcription ZL ; Takahashi en vérification.

## Mesure

Un classifieur bayésien naïf sur la présence des mots (mots présents sur au moins 5 pages d'ajustement) prédit le trait d'une page à partir de son texte. Les quatre pages d'un même bifeuillet sont toujours retirées ensemble de l'ajustement. La mesure est le gain moyen, en bits par page, par rapport à la simple fréquence du trait.

## Hasard de référence

Deux façons de redistribuer le trait entre pages, 2 000 tirages chacune :

1. à l'intérieur de chaque cahier et de chaque langue de Currier ;
2. à l'intérieur de chaque bifeuillet (contrôle strict : même moment d'écriture et de peinture).

**Lien retenu** pour un trait seulement si la probabilité est inférieure à 0,025 dans les deux redistributions (deux traits testés, seuil global 5 %), dans ZL, et si IT donne un gain de même signe.

## Contrôles

- **Le dispositif voit-il un lien réel ?** Même classifieur pour prédire la langue de Currier d'une page, qui dépend du texte par définition.
- **Puissance.** Un mot fictif est ajouté aux pages portant le trait avec une probabilité p1, aux autres avec p0. Trois niveaux : (0,6 ; 0,1), (0,4 ; 0,1), (0,3 ; 0,05). On compte combien de fois sur 40 le lien est détecté.

## Limites connues avant calcul

- La couleur peut avoir été posée par une autre main que celle du texte, plus tard.
- Un texte peut décrire une plante sans nommer sa couleur.
- Un lien positif montrerait une dépendance entre mots et dessin, pas le sens des mots.

## Addendum, après le premier résultat sur le bleu

Le classifieur global a peu de puissance : un mot fictif présent sur 60 % des pages bleues et 10 % des autres n'est détecté que 10 fois sur 40. Une seconde mesure est ajoutée, écrite après avoir vu ce résultat et avant tout calcul mot par mot.

**Mesure mot par mot** (`lien_mot.py`). Pour chaque mot présent sur au moins 5 pages, test exact de Fisher unilatéral entre « le mot est sur la page » et « la page porte le trait ». La statistique est la plus petite probabilité obtenue parmi tous les mots. Elle est comparée à la même statistique après redistribution du trait, 2 000 fois, selon les deux mêmes hasards de référence. Cela tient compte du nombre de mots essayés.

Même règle de décision : lien retenu si la probabilité est inférieure à 0,025 dans les deux redistributions pour ZL, avec le même mot en tête dans IT. Même simulation de puissance, 100 essais par niveau.
