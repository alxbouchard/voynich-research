# Qu’est-ce qui reste interchangeable ?

**Diagnostic de l’étude 159, ajouté après les scores.** La [mesure primaire](https://github.com/alxbouchard/voynich-research/commit/45f129068127bc9457406d576f496a0db4eac361) donne 32 à 38 tours sur 41 selon la préparation. Un dispositif sans message passe aussi cette épreuve. Nous connaissons ces résultats. Le diagnostic ne les corrige pas et n’est pas une réplication.

## Question, décisions et faisabilité

1. Abandonner toute prétention à restituer l’ordre exact d’un tour grâce à ce score seul dès que deux suites circulaires véritablement distinctes des mêmes groupes donnent **exactement** les mêmes deux sommes. Une simple rotation ne compte pas.
2. Si notre construction ne trouve qu’une suite sur un tour, conclure uniquement que cette construction n’y démontre aucune ambiguïté. Il faudrait pour prouver l’unicité exclure toutes les autres permutations admissibles. Un bon score d’orientation ne suffit jamais à privilégier une interprétation du contenu.
3. Nous disposons des groupes entiers et des deux règles de lecture. Avant de calculer les bornes sur le manuscrit, demander l’égalité avec un dénombrement exhaustif sur de petites suites artificielles comportant boucles, répétitions, extrémités identiques, solutions uniques et multiples. Vérifier une construction explicite par comparaison des inventaires, des raccords avant et arrière et de l’équivalence par rotation. Au moindre désaccord, arrêter le dénombrement sur le livre et documenter l’erreur.

## Ce que nous conservons

Pour les quatre préparations déjà définies, fixer le premier et le dernier champ du fichier, les positions de tous les champs incertains et, dans chaque suite lisible contiguë, le premier et le dernier groupe. Garder le multiensemble des groupes entiers de chaque suite ainsi que le nombre de passages orientés entre chaque paire de signatures (premier et dernier caractère du groupe). On conserve donc simultanément les raccords du sens donné et du sens inverse, y compris le raccord de fermeture. Une contrainte sur les seuls raccords directs serait insuffisante. Aucun réapprentissage.

Compter les chemins des signatures à transitions imposées, puis attribuer les groupes intérieurs aux places de leur signature en déduisant les répétitions exactes. Donner le nombre de suites ancrées, **original inclus**. Pour minorer le nombre circulaire, une rotation ramenant au même ancrage doit au minimum remettre le premier et le dernier champ à leur place. Diviser par la plus petite de leurs multiplicités dans le tour, arrondir vers le haut. Publier les effectifs sur tous les tours et séparément sur ceux où la décision est unanime en faveur de l’ordre édité. Aucun seuil de significativité.

Chercher aussi un témoin concret sur chaque tour par tirages déterministes de chemins et d’affectations. Retenir à titre d’illustration celui qui détruit le plus de voisinages de groupes entiers, après décompte des répétitions. Ne jamais le présenter comme un cas typique, un maximum prouvé, une seconde transcription ou un faux historique. L’étude porte sur les suites de groupes normalisés. La place physique disponible, la ponctuation implicite et les traces d’encre ne sont pas imposées aux réarrangements.
