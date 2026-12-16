# Une recharge est-elle toujours visible ?

Plan de calcul du 16 décembre 2026, rédigé avant le calcul de cette simulation. Ce fichier n'est ni un dépôt préalable auprès d'un tiers ni une préinscription d'expérience humaine. Les deux observations publiées de Kim et coll. sont déjà connues. Elles servent de vérification d'unités et de rappel des erreurs de transfert.

## 1. Quand abandonner l'affirmation que le dépôt identifie la recharge ?

Si deux histoires différentes produisent le même profil de **volume déposé par millimètre**, connaître ce profil ne suffit pas à retrouver le geste dans le modèle considéré. Chercher un cas à vitesse constante avec alimentation régulière, puis un autre où le débit dépend du niveau dès la première goutte et où la vitesse peut varier. Dans ce second cas, calculer la vitesse nécessaire et vérifier que le scénario est réalisable mathématiquement. Toute vitesse requise hors de 1 à 10 mm/s, tout volume négatif ou toute rupture du bilan invalide cet exemple dans la fenêtre choisie. Cet intervalle de calcul autour du cas publié ne constitue pas une plage historique de vitesses.

## 2. Que faudrait-il pour préférer la recharge à une simple pause ?

À vitesse connue et à réserve initiale connue, une plume presque épuisée doit fournir un contrôle positif. Pour deux trajets de 20 mm à 5 mm/s, employer une charge de 1,5 fois la demande nominale d'un trajet. Avec débit constant jusqu'à épuisement, la recharge permet le second trajet entier et son absence permet exactement la moitié. Sans cette récupération, arrêter et corriger le modèle. Vérifier aussi un second trajet complet dans les deux conditions pour une charge de 3 trajets. Comparer à deux autres lois d'alimentation, l'une qui faiblit sous 15 % de la charge, l'autre proportionnelle à la réserve. Ces choix de sensibilité sont hypothétiques.

Pour comparer des profils, vérifier l'égalité analytique et la contrôler numériquement sur 200 intervalles du second trajet à 10⁻⁹ près en fraction du dépôt nominal, avec bilan de volume à 10⁻⁹ charge près. Une différence calculable ne garantit aucune différence visible sur une photographie. Une différence à vitesse imposée doit encore résister à l'explication concurrente par la vitesse.

## 3. Peut-on trancher avec ce qui existe ?

Oui pour une question logique dans un modèle explicite. Les équations, cas limites, calculs inverses et contrôles synthétiques suffisent. Pour la vitesse variable, simuler également le trajet en sens direct avec un intégrateur numérique distinct. Mettre la pointe en l'air pendant les pauses, sans évaporation ni évolution de la pointe dans cette limite. La loi de tache sert séparément pour la pointe posée.

Non pour reconnaître une recharge ancienne ou l'intention du scribe. On ignore le régime de la plume, sa charge, l'encre restante sur l'extérieur de la pointe, la vitesse, la pression et la réponse optique du support. Aucun examen du Voynich, classement de personnes ou changement des [critères du pilote](../2026-12-16-retour-a-lencrier/pilot/DECISIONS.md) n'est autorisé par cette simulation. Les humains, les méthodes du pilote et ses seuils restent hors des calculs.
