# Sources, repères et reproduction des cartes

Consultation les 26–27 décembre 2026 UTC. La date du dossier et des lectures est le 26 décembre en heure de l'Est. [sources.csv](sources.csv) consigne 140 références techniques, dont 11 fichiers graphiques utilisés pour fabriquer les dix cartes. [complements.csv](complements.csv) donne 20 autres repères, dont huit numérisations consultées avant le round. Les adresses de consultation d'Internet Archive identifient une vue, pas une promesse de télécharger à nouveau les mêmes octets. Les 160 entrées comprennent des notices, des fichiers de repérage, des pages et des illustrations. Il n'y a pas 160 validations. Les pages HTML et les dérivés d'images en ligne peuvent changer.

## Retrouver les documents des dix cas

| Sites et figures | Publication et attribution | Fichiers utilisés par le script |
|---|---|---|
| 01, 02, 06, 07, 08, 09 et 10 | Alain Bouet, *Les latrines dans les provinces gauloises, germaniques et alpines*, CNRS Éditions, 2009, [catalogue des structures assurées](https://books.openedition.org/editionscnrs/47227). Fig. 274, 278, 257, 141, 201–202, 148 et 133. Les auteurs des plans antérieurs sont indiqués aux lignes des fichiers et dans [TEMOINS.md](TEMOINS.md). | ga142.jpg, ga146.jpg, ga125.jpg, ga9.jpg, ga69.jpg, ga70.jpg, ga16.jpg et ga1.jpg |
| 03 | Yvon Thébert, *Thermes romains d'Afrique du Nord et leur contexte méditerranéen*, École française de Rome, 2003, [pl. LXXI.3](https://books.openedition.org/efr/2189) et [§§13–17](https://books.openedition.org/efr/2174#para-13). Reprise de Stéphane Gsell et Henri Graillot, [1893, planche VIII et p. 513–515](https://www.persee.fr/doc/mefr_0223-4874_1893_num_13_1_6108). | theb71.jpg |
| 04 | Joachim Le Bomin, Julie Marchand et Matthieu Vanpeene, [*Se baigner à l'aube de la conquête arabo-musulmane*](https://journals.openedition.org/bifao/3785?lang=fr), BIFAO, 2019, pl. 3 à gauche. Plan des vestiges pl. 2, fig. 16 et §§47–48 pour le contrôle. | eg3.jpg |
| 05 | [Plan d'août 1687, BnF](https://gallica.bnf.fr/ark:/12148/btv1b6937193v), reproduction dans Jean-Christophe Sanchez, [*Deux plans des bains de Barèges (1687 et 1721)*](https://journals.openedition.org/hms/7641), 2023, fig. 1 et §8. Seule la version 1687 est testée. | bareges1.jpg |

**Vérification du cas de Wasserliesch après la notation.** Le plan et les mesures ont été lus chez [Bouet, §§1283–1290](https://books.openedition.org/editionscnrs/47227#para-1283). Les §§1286–1287 décrivent la vidange de la piscine froide vers l'égout qui reçoit aussi d'autres eaux. La cote de 5 cm est la hauteur du débouché au-dessus du fond du collecteur. La pente de 6,88 % est celle de l'égout dans la salle, pas celle du tuyau. On ne peut pas déduire le sens du seul angle entre les traits. Le texte attribue explicitement la fonction de vidange à ce raccord.

Le [rapport de Binsfeld et al.](https://doi.org/10.11588/tz.1987.1.107569), *Trierer Zeitschrift* 50, 1987, pp. 337–428, est identifié par [DataCite](https://api.datacite.org/dois/10.11588/tz.1987.1.107569) et [OpenAlex](https://openalex.org/W6922315366). Les pp. 413–418, notamment 414 et 416, sont celles que **cite Bouet**. L'accès automatisé de Heidelberg a présenté un contrôle de navigation. Je n'ai pas obtenu les pages du rapport. La citation et le dessin repris par Bouet ont une origine commune. Un plan original montrant un second tuyau à la même place ou une légende donnant une fonction différente justifierait un réexamen transparent du témoin, sans substitution dans la série actuelle.

## Témoignages italiens

Le tableau [PETRIOLO.md](PETRIOLO.md) identifie les passages et précise le degré de preuve. Les références n sont des numéros d'image, pas des folios. Les imprimés comprennent les consultations de [Baverio](https://archive.org/details/consiliamedica00bavegoog/page/n278/mode/1up), le recueil de [1553](https://archive.org/details/bub_gb_J610q6q8nE0C/page/n74/mode/1up) qui transmet notamment Savonarola et réédite Baverio, [Bacci](https://archive.org/details/bub_gb_CqJX8PEl4AEC/page/n264/mode/1up), [Pinelli](https://archive.org/details/bub_gb_p1OHCqD7ZpcC/page/n21/mode/1up) et l'édition de la [lettre de Bartolo](https://archive.org/details/bollettinosenes02artigoog/page/n274/mode/1up). Les fichiers OCR ont aidé au repérage. Les lectures importantes ont été confrontées aux images. Les références aux registres de Sienne passent par [Didier Boisseuil, 2002](https://books.openedition.org/efr/310#para-100). Aucune consultation physique ou édition diplomatique nouvelle n'est revendiquée.

## Reconstituer le contrôle visuel

Le code fonctionne hors réseau. Ouvrir les onze liens des lignes dont le rôle est « carte » dans [sources.csv](sources.csv) et conserver les fichiers autorisés sous les noms indiqués. Ils doivent rester en dehors du dépôt. Les noms de fichiers web sont parfois les mêmes sur deux portails différents. Ne pas substituer deux images sur la seule foi d'un titre. Le programme contrôle les empreintes. En cas d'écart, noter la date et la variante et conserver l'ancienne référence.

Depuis le dossier du round avec Python 3.13.12 et Pillow 12.2.0, remplacer les chemins d'exemple par les répertoires locaux. La sortie doit être un dossier de travail neuf.

```sh
python3 -B cartes.py /chemin/vers/les/onze/sources /chemin/vers/les/cartes
python3 -B verifier.py --cartes /chemin/vers/les/cartes
```

Les chemins de [cartes.py](cartes.py) reprennent la numérotation documentaire 01–10. Les lecteurs voyaient seulement des fichiers L01 à L10 renommés dans l'ordre de [tirage.json](tirage.json), hors de ce dossier. Pour le lot L08, la source est le témoin 02. La liste [images.sha256](images.sha256) désigne les PNG anonymisés avant renommage. Un autre décodeur JPEG ou une autre version du moteur PNG peut créer des octets différents. Les résultats numériques, le tirage et les données des lecteurs sont contrôlables hors ligne sans ces fichiers.

## Crédits et portée

Les pages des éditeurs distinguent les conditions des textes et celles des figures. Consulter chaque notice et les conditions des collections d'origine. Ce dossier distribue les liens, empreintes, descriptions originales, rectangles de masquage, décisions et calculs. Il ne redistribue ni les plans, ni les originaux numérisés, ni de logiciel tiers. Le premier travail documentaire, la rédaction des options et l'analyse ont été effectués avec l'assistant d'OpenAI. Les réponses anonymisées proviennent de vingt contextes d'agents sans partage de l'historique de cette enquête. Elles ne constituent pas un avis de vingt archéologues.
