# Round 11 · Prédictions avant ouverture des contrastes

20 décembre 2026 UTC. Après [le partage](DESIGN.md) et une exploration des seuls cahiers A, C, H. Les mesures nouvelles portent exclusivement sur le contenu ASCII des deux fichiers IVTFF du dépôt. Les versions et les restrictions sont dans [le dossier des sources](ORIGINS.md). Tout calcul sur le livre est interne à ce projet. La séparation par cahiers protège contre le réglage sur le nouveau score. Les observations antérieures, en particulier l’absence initiale et l’enrichissement brut de yk et yt, sont publiques. Les fréquences connues ne sont pas des prédictions nouvelles.

## Trois possibilités

Le premier groupe après une interruption sur une ligne de continuation pourrait suivre les fréquences intérieures, en écartant les débuts k, t, p, f. Il pourrait adopter l’allure d’une nouvelle ligne, avec la même exclusion. La troisième hypothèse est une préférence propre à la reprise. Les caractères EVA y et s (hors sh) l’annonceraient volontiers et q la défavoriserait. Elle prédit des différences entre des variantes qui seraient toutes compatibles avec l’exclusion connue.

Dans les trois cahiers pilotes, parmi les options y/o suivies de k ou t et d’au moins une lettre, les reprises donnent 12 y contre 7 o en ZL, 14 contre 10 en IT. À l’intérieur, les comptes y/o sont 79/253 et 89/302. Dans les options y/o/qo, un seul qo à la reprise dans chaque version. Ces nombres dépendent du type de groupe. Le plan porte sur un contraste beaucoup plus étroit.

## Unités

Lire seulement les adresses numériques P0. Conserver le panneau, le cahier Q, le bifeuillet QB, la section I, le groupe Currier L et la main H indiqués dans les textes. Respecter le changement local de H. Compter séparément les ouvertures de paragraphe (<%>), les morceaux de même ligne (=P0) et les interruptions mal alignées (<~>). La balise <->, même répétée, indique une interruption selon la transcription. Les signes de ponctuation du fichier et les positions de balises sont des décisions éditoriales. Aucun espace ne prouve une frontière linguistique.

Hors inventaire, retenir les emplacements des P0 de continuation de type +, * ou @. Enlever les commentaires sans déplacer les voisins. Le point est un espace assuré. Une virgule est un espace incertain qui bloque le départ d’un candidat et bloque aussi le groupe à sa gauche. Une lecture douteuse, une ligature, un chiffre ou toute autre forme hors a-z bloque le groupe. Pour une reprise D après <-> ou un espace ordinaire M après un point, exiger le voisin gauche entier lisible a-z, sans sauter de champ. Pour un début de ligne L, aucun voisin gauche. Conserver les passages de milieu et fin de ligne. Les tests de variantes demandent un groupe Currier A ou B, une section et une main connus. Les deux éditions s’évaluent séparément, jamais en additionnant leurs observations.

## Deux questions de graphie

Pour une suite R qui commence par k ou t et se prolonge par au moins une autre lettre jusqu’à la fin du groupe, comparer uniquement des R strictement identiques. Omettre les strates sans les deux positions. R est une fin graphique définie à l’avance, sans présumer une racine. Conditionner sur toutes les options énoncées, sans exiger que chacune soit attestée dans la strate.

1. **Y.** Après interruption D et en position intérieure M, parmi yR et oR seulement, la part de yR est-elle plus élevée à D ? Même nombre de caractères dans chaque comparaison. Apparier sur R, cahier, L, H, I, dernier groupe de ligne ou non et présence ou absence de y à la fin du groupe précédent. Cela neutralise notamment une partie du lien entre la finale précédente et le choix de la suite. Les formes nues k/t et celles en qo sont déjà exclues des deux côtés.
2. **Q.** Dans les groupes de début de ligne L et de reprise D, parmi yR, oR et qoR, la part de qoR est-elle plus basse à D ? Apparier sur R, cahier, L (Currier), H, I, dernier de ligne ou non. Cette mesure porte sur la part de qo dans les trois variantes. Une différence ne suffit pas à prouver un remplacement, ni une suppression de q devant o.

Support compté sans connaître les choix à comparer dans les autres cahiers. Y a 48/62 reprises admissibles avec comparateur dans ZL/IT et Q en a 45/49. Les nombres décrivent la sélection et ne renseignent pas sur la puissance.

Dans une strate, donner le poids ab/(a+b) à la différence de taux, avec a et b les effectifs des deux positions. Moyenne sur les strates pondérées. Sens prévu positif pour Y (D moins M) et pour Q (L moins D). Probabilité conditionnelle exacte unilatérale par convolution des lois hypergéométriques de chaque strate, conditionnée sur les marges. Hypothèse d’échangeabilité dans les strates. Cette hypothèse peut échouer notamment en cas de répétitions. Donner l’effet après retrait de chaque cahier et de chaque suite R, ainsi que le nombre de cahiers avec chaque signe.

Pour retenir **chacun** de ces contrastes, exiger dans les deux éditions au moins 35 reprises, 15 R et 6 cahiers, un écart pondéré d’au moins 15 points, une probabilité au plus 0,01 (deux contrastes), un écart restant positif après chaque retrait et une direction positive sur une majorité stricte des cahiers non nuls, dont au moins quatre positifs. Les tableaux restreints à un même bifeuillet, à un même panneau, les premières interruptions seulement, les positions intérieures éloignées, les deux groupes Currier, k et t, le retrait des virgules sur toute la ligne et les deux éditions sur des emplacements communs sont des diagnostics de fragilité. Ils ne peuvent sauver un échec. Donner aussi le contraste Q sur les seuls oR et qoR. Pas de test d’équivalence en cas d’insuffisance.

## Test d’emplacement masqué

Prendre les lignes de continuation portant exactement une interruption <-> et aucune <~>. Transformer celle-ci en point avant calcul des poids. Garder les emplacements devant un groupe lisible précédé d’un autre groupe lisible, mêmes conditions de virgule, qui ne commence pas par k, t, p ou f. Le vrai site doit être admissible et il doit demeurer au moins un leurre dans la même ligne. Les cahiers d’évaluation contiennent 270/322 lignes sélectionnables dans ZL/IT. Aucune ligne d’apprentissage n’est réutilisée. Le nombre d’interruptions est fourni. Le classement ne prétend pas reconnaître les lignes sans interruption.

Au rang j de l’espace, de 1 à m−1 pour m champs (virgules incluses), utiliser le quintile entier inférieur de 5(j−1)/(m−1) avec poids 0,30 / 0,85 / 1,65 / 1,45 / 1,05. Multiplier par 0,65 pour une longueur droite de 1 ou 2, 0,8 pour 3, 1 pour 4 ou 5, 1,4 pour 6 ou 7 et 1,3 au-delà. Multiplier encore par 1,15 après n ou y, 0,8 après l ou r et 1 sinon. Ce socle commun B inclut donc position, longueur, finale gauche et exclusion connue. Les facteurs sont des nombres ronds choisis sur les cahiers pilotes. Tous les modèles normalisent leurs poids dans la ligne.

| Début du groupe à droite | B | L, allure de début de ligne | D, reprise proposée |
|---|---:|---:|---:|
| q | 1 | 1,4 | 0,35 |
| d | 1 | 1,2 | 1 |
| s hors sh | 1 | 2 | 3 |
| y hors yk et yt | 1 | 6 | 3 |
| yk ou yt | 1 | 2 | 3 |
| o hors ok et ot | 1 | 2 | 1 |
| ok ou ot | 1 | 1 | 1 |
| ch ou sh | 1 | 0,5 | 1 |
| ckh, cth, cph ou cfh | 1 | 0,2 | 1 |
| Autres | 1 | 0,25 | 1 |

Un quatrième modèle H fait la moyenne des facteurs B et L avant normalisation. La règle D ne consulte aucun autre caractère de droite. Les facteurs de L suivent grossièrement les rapports ligne/intérieur du pilote. L et H sont deux concurrents limités. Conserver les scores d’une référence uniforme après exclusion. Les modèles additionnels où D perd son facteur q ou ses facteurs y/s indiquent d’où vient le gain, sans remplacer D.

Critère principal de localisation. Sur au moins 200 lignes et 7 cahiers par transcription, D doit gagner en moyenne au minimum 0,02 bit par ligne de log-probabilité sur **chacun** de B, L et H. Exiger chaque gain strictement positif après chaque retrait d’un cahier, et davantage de premières places qu’avec B. Égalité de poids en tête départagée par le site le plus à gauche pour chaque modèle, fournir aussi les crédits fractionnaires. Comparer la réussite à 1/n pour n candidats. Afficher le nombre de bonnes réponses et les échecs. Une règle qui classe un peu mieux peut encore échouer sur la plupart des lignes. Vérifier séparément les lignes sans virgule et les positions communes aux deux éditions. Afficher le diagnostic en retirant les sites finaux et les premiers espaces, et sur les lignes de plusieurs interruptions traitables. Aucune substitution de mesure après les résultats.

## Témoins et arrêt

Les contrôles sont de nouveaux tirages de positions et de chaînes ASCII, sans donnée extérieure. Un contrôle positif fort se justifie pour les petits effectifs. Les effets modérés restent une limite. Chaque test a sa propre porte. Dans chacune des deux éditions, simuler 1 000 séries par mécanisme à effectifs fixes. Publier tous les comptes avant de juger les tests correspondants. Pour chaque test, exiger au moins 800 décisions positives sur 1 000 sous l’effet fort et au plus 50 sur 1 000 dans chaque témoin négatif. Un effet modéré, sans critère de succès, documente la sensibilité. Les témoins calibrent la décision quand la structure fournie est correcte, ils ne prouvent pas la cause de la structure.

- Variantes. Réutiliser seulement les effectifs masqués et les identifiants des strates. Les préfixes des deux bras sont remplacés. Sous le nul, probabilité de l’option cible variable par R, cahier et contexte, identique à l’intérieur d’une strate. La présence d’une finale y et les taux propres aux cahiers peuvent donc modifier la fréquence. Autre nul avec effet partagé par bifeuillet. Tester aussi un contraste inverse, un écart positif modéré de 0,15 et un écart fort de 0,40. Base entre 0,13 et 0,45. Les autres options respectent la famille écrite. Conserver les déséquilibres d’effectifs. Vérifier le calcul exact sur de petits cas énumérés.
- Emplacement. Employer exclusivement les patrons de lignes des cahiers pilotes, rééchantillonnés pour atteindre les effectifs de chaque cahier d’évaluation. Masquer leur interruption puis placer un marqueur selon B, L, H, D ou une version modérée à mi-chemin entre B et D. Ajouter un nul hétérogène qui change de règle parmi B, L et H par cahier. Les choix positifs et négatifs ont tous la même exclusion de k/t/p/f. Vérifier le masquage et les marges en cas de virgule, lecture douteuse et vrai site devenu unique.
- Toute analyse en échec à la calibration s’arrête avant son score historique. Les autres analyses conservent leurs propres critères. Ne régler aucun seuil sur les cahiers d’évaluation. Les inventaires descriptifs de position et les exceptions connues sont séparés de ces tests. Les règles sélectionnées décrivent uniquement les graphies et les balises, sans implication sur la langue, la valeur d’un groupe ou l’intention des scribes.
