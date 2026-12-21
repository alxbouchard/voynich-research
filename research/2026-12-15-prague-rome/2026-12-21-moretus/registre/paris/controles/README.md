# Vérifier les repères bibliographiques

**21 décembre 2026, UTC** · [Le legs](../TESTAMENT.md) · [La vente](../MAISONS.md) · [Les livres de Löw](../LOW.md) · [La recension de Leipzig](../BALBIN.md)

Les tables répondent à deux questions précises. Un exemplaire décrit par une étude peut-il être reconnu aujourd’hui à partir de sa cote et de sa marque de propriété ? Peut-on dater une lettre particulière à partir d’une notice collective ? La [première vérification](../LOW.md) aboutit pour une des deux cotes. La [seconde](../BALBIN.md) montre le risque de prendre la période d’un dossier pour la date d’une lettre.

| Table | Unité et vérification |
|---|---|
| [livres.csv](livres.csv) | Quatre fiches STT, Bibliothèque nationale tchèque. Les champs SYS et MARC 001 diffèrent. La cote est en 910. Le millésime de l’édition vient de 260 ou 264. Les champs 561 sont comptés par occurrence, le nom vient de 981. Une cellule vide indique une information non relevée dans ces champs. Le millésime 1684 de L1 appartient à la marque. |
| [pieces.csv](pieces.csv) | Onze PDF et cinq images de pages, dont seuls les passages cités servent ici de preuves. P08 à P12 sont des JPEG de consultation d’un même livre. Les liens mènent aux pages publiques, les empreintes portent sur les images alors reçues. Le site peut changer de résolution. Un changement d’octets demande une nouvelle comparaison. |
| [maisons.csv](maisons.csv) | Neuf recherches Kramerius, 31 résultats avec recoupements, 28 identifiants distincts. M01 à M07 concernent les maisons. M08 et M09 contrôlent le chapitre tchèque de Smolka. La page 730 de ce chapitre et celle d’un autre livre de M01 portent des identifiants distincts. |
| [michle.csv](michle.csv) | Treize recherches tchèques au sujet du [moulin de la famille](../MICHLE.md), vingt résultats, douze identifiants distincts. F01 identifie l’ouvrage de 2001. F02 à F07 explorent le catalogue. F08 à F13 se limitent à cet ouvrage. Les résultats comprennent des identifiants déjà présents dans d’autres tables. |
| [kalliope.csv](kalliope.csv) | Douze recherches SRU, 26 résultats avec recoupements. Les recherches sans résultat sont conservées. K04 indique cinq notices pour trois dates. K05, K07 et K10 retrouvent la même cote LBr. 189. K12 concerne les deux homonymes de 1743. |
| [notices.csv](notices.csv) | Les 24 identifiants Kalliope distincts. Chaque ligne conserve la première date encodée, une éventuelle borne de fin, la cote, le titre de la notice et un lien permanent. Deux notices sur la même date ne comptent pas nécessairement pour deux lettres. |

## Lire les résultats négatifs

Les noms sont interrogés dans le [catalogue collectif Kalliope](https://kalliope-verbund.info/en/standards/sru.html) en suivant la [syntaxe CQL](https://kalliope-verbund.info/en/standards/cql.html). Les URL de la table conservent l’expression complète, la version 1.2, le schéma MODS 3.7 et la taille de la réponse. Le signe double d’égalité ne garantit pas la désambiguïsation du nom. Vérifier la personne, ses dates et la cote. Le retour vide K03 doit être rapproché du [sommaire Richter, annexe VI](https://d-nb.info/1000908763/04). Une recherche dans cet index peut manquer une correspondance publiée.

Les recherches tchèques des séries M et F utilisent les métadonnées que le moteur rend publiquement. Les pages 13 de Čarek et 730 de Smolka sont signalées en accès restreint. Aucun texte de ces pages n’a été récupéré. Le guide de [l’édition de Ryba](../index1969/README.md) est un contrôle séparé.

## Rejouer les vérifications

Dans ce répertoire, avec Python 3.9 ou version ultérieure, sans bibliothèque supplémentaire ni appel réseau.

```sh
python3 -B verify.py
python3 -B -m unittest -v test_verify
python3 -B verify.py --snapshots /chemin/vers/complements
```

Les deux premières commandes utilisent les tables seules et des cas synthétiques, dont des erreurs introduites exprès. La dernière commande suppose les 34 réponses publiques d’origine, K01.xml à K12.xml, M01.json à M09.json et F01.json à F13.json. Elles restent hors du dépôt. L’outil contrôle les empreintes avant lecture puis reconstitue les identifiants et, pour les notices allemandes, les champs du tableau. Il contrôle aussi les paramètres renvoyés par Kramerius. Une nouvelle requête peut renvoyer une durée de recherche ou une indexation différente. Les fichiers modifiés ne sont pas acceptés comme clichés d’origine.

Le programme ne télécharge ni ne vérifie le contenu des seize documents P01 à P16. Il vérifie la structure de leur relevé et les champs bibliographiques recopiés des fiches STT. Pour contrôler le fond, ouvrir les sources et les cotes indiquées. Aucune copie de page de session n’est publiée.
