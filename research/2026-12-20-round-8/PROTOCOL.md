# Round 8 · Peut-on repérer la retouche du premier mot ?

**Engagement initial du 20 décembre 2026 (UTC)**. Point de départ [Round 7](../2026-12-20-round-7/README.md) à la révision `4ddcea598c2ee03773de39fd784a147361d1916f`. La [fiche 25](https://github.com/alxbouchard/voynich-research/issues/25#issuecomment-7880266746) décrit le travail public de [Valery35](https://github.com/Valery35/voynich-structure-research/tree/08ec5582907584e69182be08ebf238582b5ca529), les contrôles antérieurs et les corrections. Le nouveau test porte sur une trace de fabrication dans de la prose simulée. La décision du Round 7 sur la traduction reste en vigueur.

## Ce qui a été vu

Les totaux de répétitions, les adresses et un exemple sont connus. Le prototype de faisabilité a donné [44 paires](inventory.csv), dont une exclue à cause de [l'étude 107](../2026-12-14-messages-en-double/RAPPORT.md). Les 43 paires restantes représentent 33 triplets, 61 lignes et 17 bifolios. Elles ont déjà été inventoriées et ne sont pas un échantillon historique vierge. Les longueurs, les lacunes, les fréquences de mots, les différences de main et le recouvrement des éditions servent à définir des témoins. Aucun score des flancs du manuscrit n'a été calculé pour ce test. La nouvelle évaluation aveugle porte sur les **livres synthétiques**.

[ASTRA 502](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/blocks.py#L25-L33) copie quatre mots et modifie le premier. Le [décompte des voisins](https://github.com/Valery35/voynich-structure-research/blob/08ec5582907584e69182be08ebf238582b5ca529/experiments/501-503/phase502/extra.py#L4-L21) distingue identiques et différents. La [retouche](../2026-12-19-fabrication/fabriquer3.py#L13-L37) peut conserver une partie du début du mot. La prédiction nouvelle concerne la longueur qui subsiste entre deux formes différentes. Le protocole S139 cherchait des effets de distance et de recombinaison [dans une même page](../2026-12-15-atelier-de-copie/RAPPORT.md).

## Définition fixée avant les simulations

* ZL3b-n et IT2a-n, indices de main et de feuille selon les métadonnées, groupe B et lignes P numérotées comme dans [l'inventaire](inventory.py). Une fenêtre doit être complète dans la ligne, avec trois mots consécutifs et un mot de chaque côté. Une lacune ou un mot incertain rompt la fenêtre. Dans les deux lectures exiger les mêmes trois mots aux mêmes adresses de lignes, avec même attribution. Les positions peuvent varier. Exclure une occurrence ambiguë (plusieurs fenêtres du même triplet sur une ligne dans l'une des lectures), tous les appariements sur un même bifolio et partout le type `otedy qokedy qokedy`.
* Retirer uniquement le préfixe optionnel ayant une correspondance intégrale avec `(qo|o)?([ktl][a-z]+)`. Garder le groupe 2, sinon la forme entière. Segmenter de gauche à droite par première expression applicable dans `cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|[a-z]`. Ce sont des unités de comptage. Si les deux formes obtenues sont égales, leur donner zéro. Sinon diviser la longueur du début commun en unités par la longueur en unités du mot le plus court.
* Pour chaque paire, soustraire la ressemblance des deux voisins de droite de celle des deux voisins de gauche. Moyenne par triplet, puis moyenne entre triplets à poids égaux. Calculer séparément pour les deux lectures. L'unique statistique de décision est le plus petit des deux scores, noté S. Arrondir chaque score final à 12 décimales avant comparaison. Le scoreur ne voit ni graine ni mécanisme ni position de copie. Un second programme doit retrouver les décomptes et les scores à 10⁻¹⁰ près.
* La double transcription mesure la sensibilité éditoriale d'un même livre. Les paires ont des lignes communes. L'unité de validation est le livre entier. Les quatre familles sont appariées par graine. Aucun test binomial sur 43 paires.

## Témoins et réalisme

Les quatre scénarios partagent le gabarit B et un modèle de fond ajusté à des propriétés marginales du corpus. Nouvelle implémentation locale, sans exécution du code tiers. Les sorties ne sont pas une réplique bit à bit des simulations de 502.

1. `first` réutilise un bloc de quatre mots avec retouche du premier par conservation partielle du début et prolongation stochastique. C'est le témoin positif.
2. `independent` reprend la même suite de trois mots. Le voisin précédent est tiré selon le contexte, sans dérivation du premier mot source.
3. `formula` réutilise des formules de trois mots dans des contextes distincts, sans filiation du mot précédent.
4. `last` inverse le côté retouché. Il contrôle le sens attendu de l'asymétrie.

Le plan d'évaluation de 200 graines neuves et 800 identifiants masqués est déjà [engagé](plan.sha256). Il est gardé localement par un autre agent, sans validation externe. La clé ne sera ouverte qu'après enregistrement des prédictions et de leur empreinte. Les programmes et le seuil numérique seront figés avant le premier livre d'évaluation. Le script de notation travaille sur les seules lectures, sous les mêmes noms et formats. Ni le plan ni les prédictions ne seront remplacés. Un incident informatique documenté peut être corrigé uniquement sans lecture des résultats partiels.

**Réglage séparé.** Les pilotes servent uniquement à rapprocher les propriétés générales des témoins de celles du corpus. Ne pas afficher les scores des pilotes. Archiver leurs paramètres et leurs diagnostics, y compris les échecs. Une fois le générateur fixé, produire 100 nouveaux livres de développement par famille. Fixer le seuil au maximum de zéro et des trois 97ᵉ valeurs croissantes de S parmi les 100 livres de chaque famille concurrente séparément. Exiger ensuite S strictement supérieur au seuil. Le plafond des faux positifs sur l'évaluation reste inchangé. Aucun ajustement après ce développement.

**Comparabilité minimale**, à contrôler par famille sur les 100 livres de développement puis sur les 200 livres d'évaluation. Reproduire exactement le nombre de lignes, les nombres d'emplacements et les masques de lacunes ZL et IT. Cibles arrondies à partir des contraintes connues, fixées ici avant génération.

| Diagnostic | Intervalle pour la médiane de chaque famille |
|---|---|
| Paires entre bifolios, types communs, bifolios représentés | 28 à 60, 21 à 47, 11 à 20 |
| Occurrences de triplets répétés dans B, par lecture, sans exigence de voisins | 158 à 276 |
| Longueur moyenne des mots en caractères EVA par lecture | 4,5 à 5,8 |
| Part des formes avec préfixe parmi les formes admissibles, par lecture | 0,65 à 0,83 |
| Différence de présence du préfixe après n et l en proportion, par lecture | 0,25 à 0,55 |
| Fréquence de qo initial, toutes formes, par lecture | 0,12 à 0,24 |
| Longueur moyenne main 3 moins main 2, par lecture | 0,05 à 0,60 |
| Part des triplets lisibles de la première lecture également présents à la même ligne dans l'autre, multiplicité plafonnée à l'intersection | 0,67 à 0,87 |

Au moins 90 % de chaque famille doivent fournir 15 types, 20 paires et 8 bifolios ou plus. Tout livre moins fourni compte comme non détecté. Aucun livre n'est remplacé ou écarté. Si une médiane sort de la plage, si le soutien minimal manque ou si un livre est sans score, suspendre toute inférence. Ces contrôles ne couvrent pas toutes les contraintes du manuscrit. Signaler aussi les écarts de distribution, notamment les types répétés plus de deux fois.

## Décision

* Sur les lots neufs, exiger au moins **160/200** détections du positif et au plus **10/200** dans **chacun** des trois autres procédés. Vérifier également une médiane positive dans les deux lectures du premier et négative dans les deux lectures du dernier. Publier les taux, les intervalles de Wilson à 95 % par famille et les diagnostics. Toute défaillance bloque le calcul des scores sur le Voynich. Ne pas modifier le critère pour sauver un résultat proche.
* Si tout passe, appliquer une fois au manuscrit. Privilégier la variante spécifique uniquement si les deux scores dépassent le seuil, tombent chacun dans les 95 % centraux des positifs de la lecture correspondante et restent positifs dans les deux lectures après retrait de chaque cahier représenté. Si les deux scores sont sous leur centile 2,5 positif et dans les 95 % centraux d'au moins une même famille concurrente, abandonner ce réglage précis. Sinon s'abstenir. Quantiles par interpolation linéaire au rang (n−1)p. Une suppression sans support ne peut établir la robustesse.
* Le résultat ne donnera le sens d'aucun mot. Une épreuve réussie ne distinguerait que des procédés spécifiés sur des textes de contrôle. L'absence de lot fourni par un tiers et les passages historiques déjà ouverts demeurent des limites. Un échec impose l'arrêt de cette expérience, avec publication de la raison.

Les transcriptions sont créditées à René Zandbergen, Gabriel Landini, Takeshi Takahashi et aux contributeurs de leurs en-têtes. [Sources du projet](../../NOTICE.md). Les lettres EVA désignent les graphies transcrites.
