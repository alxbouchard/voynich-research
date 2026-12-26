# 175 · Le premier mot d’une ligne est-il tiré de celui du dessus ?

25 décembre 2026. **Aucun mot traduit.** [Protocole publié avant le calcul](PROTOCOLE.md) · [Résultat](RESULTAT.json) · [Programme](dessus.py) · [Méthode, en anglais](METHODS.md) · [ZL, IT, scribes, feuilles : voir la page des règles](../../docs/REGLES_DES_SCRIBES.md)

**Réponse : *non*, comme prévu.** En allant à la ligne, les scribes 1, 2 et 3 ne reprenaient pas le premier mot du dessus pour n’en changer que le début. L’ordre des débuts de ligne vient d’ailleurs.

## L’idée

D’une ligne à la suivante, on passe de `o` à `q` plus souvent que de `q` à `o` ([règle 11](../../docs/REGLES_DES_SCRIBES.md#11-les-débuts-de-ligne-se-suivent-dans-un-ordre)). Un geste simple l’aurait expliqué : reprendre le premier mot du dessus et n’en changer que le début. `okeey` serait devenu `qokeey`. Alors le reste, `keey`, passerait d’une ligne à l’autre.

## Ce que nous avons compté

Nous avons lu 925 passages d’une ligne à la suivante, tous dans le sens habituel. Sur 100 passages, le reste du mot vient du dessus :

| | Sur 100 |
|---|---:|
| Si le geste créait tout l’ordre | 22 |
| Limite fixée d’avance | 8 |
| **Ce que nous trouvons** | **3** (de 1 à 5) |

Plus simple encore : le reste est exactement le même dans **20 passages**. Le hasard en donne 16. Si le geste créait tout l’ordre, il y en aurait environ 230, ou 130 si le scribe retouchait encore un reste sur deux. Et de `o` à `q`, comme dans l’exemple, c’est 3 fois sur 118. Le hasard en donne 3.

**Ce *non* est solide.** Aucun des 20 000 tirages n’atteint la limite, et aucune feuille ne le change à elle seule. Le second programme retrouve les 532 valeurs. Mais la réponse vaut pour les trois scribes réunis. Le scribe 2, pris seul, laisserait un petit doute : 4 sur 100, de 0 à 8, quand il lui en faudrait au moins 25.

## D’où viennent ces 3 passages sur 100 ?

Sans doute pas du geste.

- **Dans l’autre sens, il y en a autant** : 5 sur 100, de 3 à 7. Un geste qui crée l’ordre laisserait plus de traces dans le sens habituel.
- **La ressemblance s’efface avec la distance** : 4 sur 100 avec la ligne juste au-dessus, 3 à deux lignes, 1 à trois, 2 à quatre, 0 à cinq (compté après coup, tous sens réunis).

C’est plutôt un **air de famille** entre lignes proches, déjà vu dans les études [171](../2026-12-25-ligne-par-ligne/RAPPORT.md) et [174](../2026-12-25-ordre-des-debuts/METHODS.md#added-after-seeing-the-answer) : elles emploient des mots un peu semblables.

## Ce que cela dit du travail des scribes

En général, le premier mot du dessus ne servait pas de modèle à celui de la ligne suivante. Deux explications restent pour l’ordre des débuts :

- une habitude apprise, pour varier les débuts ;
- un contenu placé en tête, comme dans une liste.

Un autre geste fait à partir de la ligne du dessus n’est pas exclu. Mais le plus simple ne marche pas.

## Ce que cela ne dit pas

- **Ni langue, ni sens, ni code.**
- **Que ce geste n’a jamais existé.** Il a pu être rare. Au mieux, il ferait un quart de l’ordre.
- **Que le scribe ne copiait rien.** Il a pu partir d’un autre mot, ou en changer bien plus que le début. Avec le mot le plus proche de toute la ligne du dessus, on trouve 7 sur 100, de 5 à 9. L’air de famille peut suffire à l’expliquer, mais nous ne l’avons pas éprouvé.
- **Que chaque scribe est une personne.** Les cinq « mains » viennent de Lisa Fagin Davis. Nous ne les avons pas prouvées.

**À savoir.** L’[étude 167](../2026-12-24-signe-ajoute/RAPPORT.md) avait déjà compté une partie de ces mots, sans rien voir. Nous l’avions oublié en proposant cette épreuve. Le protocole le dit, et l’épreuve laisse ces mots de côté.

## La suite

Toutes les lignes lisibles des scribes 1, 2 et 3 ont servi. On arrête cette mesure ([décision](../../docs/PISTES.md)).

Calculs et rédaction : Claude d’Anthropic, assistant IA, à la demande du responsable du dépôt. Il a écrit seul les deux programmes. Aucun lecteur indépendant ne les a relus.
