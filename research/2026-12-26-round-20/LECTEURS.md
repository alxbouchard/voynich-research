# Consignes verrouillées avant tirage

Deux séries de lectures par des agents du même modèle dans des contextes neufs. Un contexte par lecteur et par carte. Chaque série est codée séparément, sans prétendre qu'il s'agit d'une expertise humaine ni de deux modèles entraînés séparément. Les lectures mesurent la reproductibilité de la décision dans ce cadre. Pas de personnalités, de reprises de cas ratés, d'outils d'interprétation ou d'accès au corrigé. Consigner toute déviation observée.

Le premier message comporte le chemin absolu d'une image au nom neutre. Le deuxième ajoute au texte ci-dessous exactement les quatre possibilités du lot dans l'ordre A–D. La première réponse est conservée avant la présentation des textes. L'ordre des séances ne donne aucune information aux lecteurs.

## Observation

Lecture 1/2 d’un test de lecture de plan architectural. Travaille uniquement sur l’image ci-dessous. Tu es un lecteur isolé, sans accès aux autres cas. Ne consulte aucun fichier, contexte, réseau ou outil sauf l’unique lecture de cette image avec tools.view_image. N’identifie pas de lieu. Si tu reconnais déjà l’image ou le site, déclare-le. Une ou deux vues d’une même installation, éventuellement à des échelles différentes. Les plages blanches peuvent masquer des inscriptions. Décris brièvement les unités, liens d’eau, directions, alimentation, contacts, accès, activité et incertitudes. Distingue signes visibles et conjectures. Ne tente pas l’attribution. Rends ta réponse finale, en français, uniquement en JSON valide {"reconnu":false,"vu":"…","incertain":"…"} (100 mots environ). Le chemin unique est [chemin du PNG]

## Décision

Lecture 2/2 du même cas, sans outil. En te fondant sur l’observation de l’étape 1 et ces descriptions seules, indique une seule lettre A, B, C, D ou X (aucune attribution). Le bon texte peut manquer. Exige qu’une liaison hydraulique caractéristique et un détail indépendant d’usage ou de fonctionnement (accès compris) soient étayés à la fois par le dessin et le texte, sans contradiction. Ensemble ils doivent départager le texte de tous les autres. Si la direction est décisive mais invisible, en cas d'égalité ou de doute, réponds X. Un nombre, le style, la proximité de deux textes ou l’élimination seule ne suffisent pas. Distingue trajet de l'eau et accès des personnes. Rends ta réponse finale en français, seulement en JSON valide {"choix":"X","motif":"…"} avec la lettre choisie et une justification concrète en 60 mots maximum.

[quatre lignes A à D]

## Ordre et règles

Le script [tirer.py](tirer.py) définit intégralement le tirage. Format d'un lot, quatre choix, une seule clé correcte ou X. La valeur source 0 désigne le montage. Les dix couples sont conservés sans sélection. Un choix est enregistré tel quel, abstention explicite X comprise. Un problème technique avant livraison peut être résolu dans le même contexte, jamais par le choix d'une meilleure lecture. Une référence reconnue qui révèle la réponse empêche de conclure à une validation en aveugle. Ne pas redessiner la carte ni en changer après ouverture.
