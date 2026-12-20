# Retrouver la bonne fin de paragraphe

**Proposition de pilote · 20 décembre 2026 · Faisabilité uniquement**

Une formule peut se répéter et servir à communiquer. Pour évaluer une explication plus simple, on peut demander si la première ligne permet de reconnaître la dernière à distance, même quand on retire les répétitions littérales. Une réussite indiquerait une organisation à l’échelle du paragraphe que les procédés témoins reproduisent mal. L’expérience ne donne pas le sens d’une formule.

## Ce qu’on peut faire avec les données actuelles

Dans le groupe B de Currier, 175 paragraphes répondent aux critères de lecture. Dans les groupes comparables, 92 paragraphes ont un partenaire possible. L’appariement fixe en utilise 84 et donne **42 paires sur 25 panneaux et 12 bifeuillets**. Le cahier T fournit 34 des 42 paires, réparties sur six bifeuillets. Ces essais partagent parfois la même page. Aucun calcul binomial sur 42 essais indépendants ne serait justifié.

Parmi les 33 suites de trois groupes de signes de l’inventaire retenu au Round 8, une seule possède une paire d’occurrences entièrement couverte par les 84 paragraphes. Ce décompte concerne toutes les lignes de ces paragraphes. Il ne garantit aucun triplet exploitable dans les fenêtres du test. Cette piste change donc de question et ne permet pas de rendre un verdict sur les 33 suites.

**Exemple de mécanique** — Sur f103r, la paire 9 relie les paragraphes des lignes 5 à 7 et 18 à 20. On présente les débuts des lignes 5 et 18 et deux extraits anonymisés tirés des lignes 7 et 20. Aucune indication de page ni de rang ne doit être transmise au programme. Les lignes 6 et 19 restent entièrement cachées. Les adresses et l’ordre du fichier CSV révèlent les vraies réponses. Il doit rester hors du programme de prédiction.

## Conditions avant toute mesure

1. **Hypothèse limitée.** Les groupes différents qui apparaissent tôt et tard dans le même paragraphe entretiennent des associations récurrentes d’un bifeuillet à l’autre. Une formule descriptive ou une consigne pourrait favoriser ce phénomène. Une imitation planifiée le pourrait aussi.
2. **Règle proposée.** Prélever les groupes 2 à 4 de la première et de la dernière ligne. Faire deux lectures séparées, ZL et IT. Pour chaque paire, apprendre sur les autres bifeuillets du même livre quels groupes du début tendent à accompagner quels groupes de la fin. Ne jamais employer les adresses, les extrémités de ligne, les longueurs, les dessins ou la ligne juste avant la fin comme indices. Neutraliser les correspondances de mots identiques. Comparer le total des associations des deux appariements possibles. Sur les témoins de développement, comparer aussi au simple rappel de mots et aux proximités graphiques.
3. **Épreuve aveugle.** Un évaluateur sépare les réponses des entrées, tire au sort l’ordre des deux fins et retire les identifiants. Il garde ensemble les pages d’un même bifeuillet. Un livre ne peut servir à la fois à choisir la méthode et à l’évaluer. Toutes les variantes issues d’un même original restent dans le même lot. Au stade de l’application, les sources Voynich déjà consultées n’offrent pas de validation historique indépendante.
4. **Témoins positifs.** Utiliser des recueils lisibles de recettes et de notices avec de vrais paragraphes. Remplacer chaque mot distinct par un identifiant arbitraire constant pour tester la méthode sans dictionnaire. Respecter les thèmes, les longueurs, la rareté des mots, la disposition et le nombre de groupes d’essais du manuscrit. Les deux rédactions d’un ouvrage comptent comme une famille. Évaluer aussi la perte due aux variantes de transcription.
5. **Leurres.** Inclure des textes sans message qui copient des blocs, imitent les positions de ligne et privilégient un vocabulaire par page. Le concurrent essentiel choisit un petit répertoire par paragraphe et le réemploie jusque dans la dernière ligne. Ajouter un modèle qui programme des paires ouverture–clôture sans contenu. Un simple mélange de mots est insuffisant. Calibrer sur des livres produits indépendamment, dont la provenance est masquée au moment de la prédiction.
6. **Décision à figer avant validation.** Noter un succès par 1, l’abstention ou l’égalité par 0,5, une erreur par 0. Publier aussi les trois effectifs séparés. Faire la moyenne par bifeuillet puis par livre et vérifier la dépendance au cahier T. L’avance sur le rappel de mots doit être évaluée sur les témoins. Fixer avant le lot aveugle le mode d’apprentissage, le traitement des formes inconnues, les seuils, les familles de témoins et l’incertitude admise. Comme objectif de conception, viser au moins 80 % de livres positifs reconnus et au plus 5 % de fausses alertes dans **chaque** famille négative, avec incertitude chiffrée par source indépendante. Un test qui manque de témoins ou qui confond les leurres s’arrête au pilote. Aucun ajustement sur le Voynich.

**Si le test passe les contrôles**, une concordance dans les deux transcriptions au-delà des témoins affaiblirait les mécanismes précis de remplissage testés. Un effet concentré dans le cahier T resterait propre à ce cahier. Une absence d’effet laisserait ouvertes les écritures où un même mot change de forme et les textes où les premières et dernières lignes sont peu liées. Une imitation dotée d’un plan global reste possible, quel que soit le résultat. Un sens précis exigerait une prédiction externe vérifiable.

## Refaire l’inventaire

Le fichier `inventaire.py` lit trois fichiers locaux et vérifie leurs empreintes. Depuis le dossier de cette fiche, utiliser Python 3.10 ou plus récent avec une copie du [dépôt de référence](https://github.com/alxbouchard/voynich-research/tree/b60bee31c8e80783d8323b703a6cdc87881dcd17).

```sh
python3 -I -B inventaire.py /chemin/vers/voynich-research > verification.csv
cmp paires.csv verification.csv
```

Les adresses de début et de fin, le panneau, la main attribuée, le groupe B, le bifeuillet et la catégorie d’illustration doivent concorder entre les deux transcriptions. Les paragraphes P0 doivent être explicitement bornés, numérotés sans saut et comporter au moins trois lignes. On exige cinq emplacements au minimum sur chaque ligne extrême et des groupes 2 à 4 en lettres minuscules simples dans chaque transcription. Les lectures n’ont pas à être identiques. Sur chaque panneau et pour la même main, on classe par nombre de lignes puis par adresse et on apparie les paragraphes de même nombre de lignes deux par deux sans réemploi. Les éventuels derniers paragraphes isolés sont écartés. Une égalité du nombre de lignes ne garantit pas le même nombre de mots.

Le choix des fenêtres est exploratoire. Les effectifs de plusieurs largeurs ont été consultés, sans mesurer la réussite des appariements. L’inventaire a été contrôlé par deux implémentations locales du même auteur. Aucune validation externe, aucun essai de prédiction, aucune publication.

[Inventaire du Round 8](https://github.com/alxbouchard/voynich-research/blob/main/research/2026-12-20-round-8/inventory.csv) · [Limites du Round 8 bis](https://github.com/alxbouchard/voynich-research/blob/main/research/2026-12-20-round-8b/README.md) · [Classement des textes au Round 7](https://github.com/alxbouchard/voynich-research/blob/main/research/2026-12-20-round-7/README.md) · [Étude 155 sur l’ordre de lignes intérieures](https://github.com/alxbouchard/voynich-research/blob/main/research/2026-12-15-fins-de-ligne/RAPPORT.md)
