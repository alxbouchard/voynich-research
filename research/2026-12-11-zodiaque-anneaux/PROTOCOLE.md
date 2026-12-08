# Protocole — zodiaque : l'étiquette dépend-elle de la place ou de l'aspect de la figure ?

11 décembre 2026. Rédigé et commité avant tout calcul sur la forme des étiquettes. Seul le nombre d'étiquettes par anneau et par page a été compté.

## Test A : anneau intérieur contre le reste

Chaque page du zodiaque porte ses figures sur deux ou trois anneaux. L'anneau de chaque étiquette vient des commentaires du transcripteur dans le fichier Zandbergen–Landini (`zodiaque.py`). Sur les 12 pages, 108 étiquettes sont sur l'anneau intérieur et 190 ailleurs ; l'étiquette de l'étoile centrale de f70v2 est exclue.

Même méthode que l'étude du 10 décembre : pour chaque étiquette lisible, son premier mot, ses débuts et ses fins de 1 à 3 signes EVA ; unité gardée si au moins 5 étiquettes la portent ; test exact de Fisher bilatéral par unité ; la statistique est la plus petite probabilité parmi les unités, comparée à 5 000 redistributions de l'anneau entre les étiquettes d'une même page. Mesure secondaire : longueur en signes.

Sur f72r1, l'anneau intérieur est aussi celui des figures dans un tonneau, d'après le transcripteur. Ce sous-cas est rapporté à part, sans entrer dans la décision.

## Test B : figure vêtue contre figure nue

Défini dans un addendum, après examen des images et avant tout calcul sur les étiquettes.

## Décision

Deux tests : lien retenu pour l'un d'eux si sa probabilité est inférieure à 0,025.

## Puissance

Unité fictive portée par une part p1 des étiquettes de la sorte la moins nombreuse et p0 des autres : (40 % ; 5 %), (25 % ; 5 %), (15 % ; 3 %). 200 essais par niveau.

## Limites connues avant calcul

- Une seule transcription : Takahashi n'a pas les commentaires d'anneau. La vérification se limite à traiter les espaces incertains comme joints.
- L'anneau intérieur offre moins de place : une différence de longueur peut venir de la mise en page.
- Le projet a déjà étudié la position de `oteos` sur ces anneaux ; ces pages ne sont pas neuves pour lui.

## Addendum : test B, figure vêtue contre figure nue

Rédigé et commité après le test A et après examen des images, avant tout relevé systématique et tout calcul sur les étiquettes de ce test.

**Pages.** Les cinq diagrammes où des figures vêtues et nues se côtoient : Poissons (f70v2), Bélier sombre (f70v1), Bélier clair (f71r), Taureau clair (f71v), Taureau sombre (f72r1). 89 figures étiquetées.

**Relevé.** Deux lecteurs IA séparés reçoivent uniquement des vues des diagrammes (ensemble et quatre quarts agrandis). Ils ne reçoivent ni transcription ni étiquette, et ne connaissent pas l'hypothèse. Pour chaque anneau, ils listent les figures dans le sens horaire avec leur position d'horloge et notent **vêtue** (un vêtement couvre le torse) ou **nue**, ou incertain. Une coiffe seule ne compte pas comme vêtement.

**Appariement.** Dans chaque anneau, les figures relevées et les étiquettes de ZL sont rangées par position d'horloge et appariées dans l'ordre. Un anneau dont le nombre de figures relevées diffère du nombre d'étiquettes est écarté pour ce lecteur.

**Données retenues.** Seules les figures sur lesquelles les deux lecteurs s'accordent. Le taux d'accord est rapporté.

**Mesure et décision.** Comme le test A : redistribution à l'intérieur de chaque page, seuil 0,025. Avec moins de 90 étiquettes, la puissance attendue est faible ; elle est mesurée par la même simulation.

**Limites.** Les lecteurs sont des IA du même modèle, pas des experts indépendants. L'appariement par ordre d'horloge peut décaler une étiquette vers la figure voisine.
