# Round 13 · Le texte peut-il révéler un détail caché du dessin ?

22 décembre 2026 UTC · [English summary](SUMMARY_EN.md) · [Méthode et reproduction](METHODS_EN.md) · [Sources](ORIGINS.md) · [Protocole](PROTOCOL.md) · [Seuil figé](FREEZE.md) · [Décision pour les agents](decision.json)

**J’arrête cette méthode avant le Voynich.** Elle échoue sur des descriptions dont nous connaissons le sens et réussit sur une imitation commandée par la couleur. Le Round 13 ne dit donc pas si le manuscrit contient un message. Aucun score de prédiction n’a été calculé sur son texte.

## Deux phrases qui suffisent à montrer la limite

> La feuille est bleue ici. La racine est rose ici.
>
> La feuille est rose ici. La racine est bleue ici.

Où est le bleu ? Un lecteur francophone donne deux réponses opposées. Après retrait de la ponctuation, les deux textes ont **les mêmes mots et les mêmes couples de mots voisins, avec les mêmes effectifs**. « Est » précède chaque couleur et « ici » la suit. Mon lecteur ne garde que ces deux inventaires. Il ne peut départager les phrases, quel que soit le seuil. Le [contrôle exact](audit.py) vérifie cette propriété en français et sur les phrases anglaises employées dans les simulations. Elles sont originales.

L’erreur inverse est possible. Dans une ligne de huit marques, on peut échanger deux marques selon la couleur du dessin. Une fois la règle apprise sur d’autres dessins, le lecteur retrouve la couleur. Une telle suite transporte bien une information binaire. La réussite ne suffit à établir ni une langue, ni une intention descriptive, ni le sens d’un mot.

## L’épreuve que j’avais annoncée

La [discussion sur les ressemblances entre pages](https://github.com/alxbouchard/voynich-research/issues/42#issuecomment-7933096402) a motivé une question vérifiable de l’extérieur. D’abord, quel organe porte le bleu, la feuille ou la racine, lorsque les deux textes emploient les deux couleurs ? Ensuite, question plus faible, laquelle des deux pages dépasse une quantité fixée de bleu ? Un lien avec la couleur d’une page peut passer entièrement par le vocabulaire.

Le programme reçoit des identifiants opaques dans l’ordre du texte. Chaque lot simulé contient 21 décisions, pondérées sur 18 unités en sept groupes. Le programme apprend sur six groupes et choisit une page par paire dans le septième. Les sept groupes passent à tour de rôle. Le lecteur combine les fréquences de mots et celles des couples voisins. On le compare au hasard, aux mots seuls, à la position et aux longueurs, puis aux mêmes pages remaniées 16 fois avec réapprentissage.

Pour retenir un lot, il fallait au moins 70 % de bonnes réponses, une avance d’au moins 10 points sur le meilleur témoin et une avance positive après chaque retrait de groupe. Le seuil complémentaire de 4,6875 points fixé sur la construction est moins exigeant. Il fallait détecter au moins 80 % des lots **dans chaque cas positif requis** et au plus 5 % dans chaque famille négative, bornes unilatérales exactes à 95 % comprises. [Choix de méthode](DESIGN.md) · [Calcul des seuils](results/threshold.json)

## Ce qui s’est passé sur les lots réservés

![En présence d’une mention explicite, les réponses correctes passent de 85,2 % à 84,0 % après remaniement. Seuls 9 lots sur 1 000 franchissent tous les critères.](validation-fr.png)

| Contrôle positif requis | Choix corrects | Après remaniement | Lots détectés | Intervalle à 95 % du taux de détection |
|---|---:|---:|---:|---:|
| Relation directe, même contexte | 100 % | 49,96 % | 999/1 000 | 99,44–100 % |
| Formulations et contextes variés | 81,18 % | 49,79 % | 766/1 000 | 73,85–79,19 % |
| Couleur de la fleur donnée explicitement | 85,22 % | 83,98 % | 9/1 000 | 0,41–1,70 % |

**Le chiffre 9 mesure le nombre de lots qui passent toute l’épreuve.** Sur 954 lots sur 1 000, le lecteur reconnaît pourtant au moins 70 % des bonnes pages avec mention explicite. Le remaniement lui conserve la plupart des indices. Il ne pouvait échanger que des mots intérieurs de même longueur, ligne par ligne. Dans deux des trois formulations, ni le terme de couleur ni « flower » ne peuvent changer de place. Dans la troisième, la couleur peut changer de place avec « long ». Après mesure supplémentaire, le couple reste intact à sa place dans **560 120 des 672 000 versions remaniées** (83,35 %). Ces répétitions représentent 42 000 pages, chacune remaniée 16 fois. [Décompte rétrospectif](results/retention.csv)

Pour la relation variée, les couples seuls réussissent tous les choix sur ce générateur. Leur combinaison prévue avec les mots isolés fait moins bien. La rédaction, la position de la phrase et le reste de la page varient ensemble. On ne peut pas attribuer la baisse à un seul facteur. Choisir les couples seuls maintenant exploiterait les réponses déjà vues. La règle et le verdict restent ceux du protocole.

Les cinq familles négatives réservées donnent **0 alerte sur 1 000 chacune**. La borne supérieure unilatérale à 95 % reste de 0,30 % par famille. La construction avait donné une alerte sur 200 pour les formules. Le contrôle de position est instructif. Le texte seul réussit 84,84 % des choix, la disposition seule 84,68 %. Aucun lot ne franchit toute l’épreuve. Enfin, l’imitation pilotée par l’image passe 1 000 fois sur 1 000. Une seconde imitation, simple renommage de la relation directe, reproduit exactement ses neuf mesures sur tous les lots. Ces jumeaux ne sont pas des répétitions indépendantes.

La catégorie où seule la couleur change, à contexte identique, donne 100 % de bonnes réponses avec les mots seuls et 0 lot détecté sur 1 000. Un résultat négatif pour un apport de l’ordre peut donc coexister avec une information parfaitement récupérable.

Les 12 000 lignes de la réserve correspondent à 11 000 tirages distincts. Les 2 400 lignes de construction en représentent 2 200. Ce sont des simulations de mécanismes précis, avec de courtes phrases dans des fonds artificiels. Les bornes concernent ces mécanismes. [Toutes les familles](results/reserved_summary.csv) · [Lots individuels](results/reserved.csv) · [Construction](results/development_summary.csv) · [Exemples](controls/examples.csv)

## Les vrais livres illustrés

L’inventaire de treize archives fournit 615 associations admissibles de notices et d’images dans trois séries. Le rapprochement respecte le volume, le statut rouge et deux statuts de bleu opposés. Il privilégie les pages proches puis les longueurs voisines. Aucune notice n’est choisie parce qu’elle parle du bleu. Les 57 paires retenues n’utilisent aucune page deux fois. Les ouvrages imprimés sont des épreuves descriptives. Rien ne garantit que le détail choisi soit toujours décrit.

| Série | Choix et groupes | Texte ordonné | Mots seuls | Remanié | Avance sur le meilleur témoin |
|---|---:|---:|---:|---:|---:|
| [Reed](https://www.gutenberg.org/ebooks/45676) · préparation | 15 et 7 | 60,00 % | 60,00 % | 61,67 % | −1,67 pt |
| [Curtis](https://www.gutenberg.org/ebooks/17198) · neuf volumes examinés | 21 et 5 | 28,57 % | 28,57 % | 31,85 % | −21,43 pts |
| [Step](https://www.gutenberg.org/ebooks/59035) · transfert | 21 et 7 | 47,22 % | 52,78 % | 48,96 % | −5,56 pts |

Seul Step reproduit la taille et la pondération prévues. Ses dix choix justes sur 21 valent 8,5 sur 18 après pondération. Ses groupes sont artificiels. Curtis conserve les volumes entiers et Reed est incomplet. En retirant un groupe et en refaisant l’apprentissage, l’avance varie de −7,69 à +2,40 points chez Reed, de −43,33 à −6,25 chez Curtis et de −23,33 à 0 chez Step. Ces plages mesurent la sensibilité au retrait, sans donner d’intervalle de confiance sur une population de livres.

**La réponse tirée de l’image est elle-même fragile.** Le vocabulaire comporte une forme explicite de bleu dans 52 notices. Le filtre d’image franchit son seuil dans 23 de ces 52 cas, et dans 53 autres notices sans ce mot. Avant le comptage des pixels, j’avais classé 25 notices comme décrivant directement une fleur bleue. Seules 15 franchissent le seuil. Un seul analyste a établi ces catégories. Il s’agit d’une discordance entre deux mesures, sans vérité botanique arbitrée.

- [Reed, page 150](https://www.gutenberg.org/cache/epub/45676/pg45676-images.html#Page_150) décrit du bleu ciel et du bleu pâle. L’image montre des teintes très claires. Le filtre compte **0 pixel bleu sur 98 592** après recadrage et masque. La page 151 dépasse le seuil. Le lecteur choisit 150. Le critère d’image attribue donc une erreur à cette réponse, même si le texte parle bien de bleu.
- Chez [Curtis, planche 156](https://www.gutenberg.org/cache/epub/19123/pg19123-images.html#Coreopsis_Verticillata_Whorled_Coreopsis), la notice évoque une teinture de tissu. Chez [Step, achillée](https://www.gutenberg.org/cache/epub/59035/pg59035-images.html#Yarrow_or_Milfoil_Achillea_millefolium), elle rapporte un usage légendaire. Aucun des deux passages ne contient les trois formes recherchées. Le lecteur se trompe sur la paire 156/157 et réussit sur 34/36, même après remaniement. Ces exemples choisis après mesure illustrent ce qu’une question sur une couleur peut manquer.

Le supplément favorable ne retient que les paires où la mention explicite désigne la bonne page et manque chez sa partenaire. Chez Reed, 6/6 sont justes, y compris après mélange et avec les mots seuls. Le score pondéré sur six paires atteint 33,33 % chez Curtis et 30 % chez Step. Ce tri connaît la réponse. Il ne constitue aucune validation supplémentaire.

[Inventaire des exclusions](results/eligibility.csv) · [Couverture](results/coverage.csv) · [Paires](results/matching.csv) · [Résultats](results/printed_summary.csv) · [Choix individuels](results/printed_choices.csv) · [Retraits](results/printed_refits.csv) · [Contexte des mentions](controls/TEXT_FIRST.md)

## Où s’arrête le Round 13

L’[inventaire préalable](docs/PROPOSITION.md) utilisait des métadonnées de transcription et d’anciennes mesures d’image. La question forte ne dispose que d’une seule paire candidate sur un même bifeuillet, avant même de vérifier une inversion entre organes. La question de présence fournit au plus 21 paires sur 18 bifeuillets. Ces effectifs ne sont pas des essais sur le texte. Aucune couleur du Voynich n’a été prédite.

Pour rouvrir sérieusement la question, il faudrait des descriptions et des dessins dont on puisse établir indépendamment quel détail du dessin est vraiment exprimé, avec des exemples qui inversent cette relation à vocabulaire constant. Il faudrait aussi vérifier que le remaniement détruit effectivement cette relation, et disposer de séries indépendantes en nombre suffisant. Un nouveau seuil sur ces mêmes observations ne créerait aucun de ces éléments.

Le protocole a été fixé dans le dépôt avant les mesures. La réserve est désormais ouverte. Le calcul a été refait à partir des archives locales et les seize fichiers de résultats sont identiques octet par octet sur la même machine. Les deux implémentations et la relecture sont du même auteur. [Vérification rapide et reproduction complète](METHODS_EN.md#reproduction)
