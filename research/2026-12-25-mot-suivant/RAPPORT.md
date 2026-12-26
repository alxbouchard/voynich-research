# En allant à la ligne, le scribe tenait-il déjà le mot suivant ?

25 décembre 2026. Étude 173. **Aucun mot traduit.**

Dans un texte suivi, on va à la ligne quand le mot suivant ne tient plus. Un grand blanc au bout d’une ligne annonce donc un peu un mot long au début de la suivante. Est-ce le cas dans le Voynich ? Nous avons publié le [protocole](PROTOCOLE.md), puis lancé le calcul.

**Réponse : *indécis*.** Le lien entre le blanc et le mot suivant vaut 0,017, avec une marge de −0,028 à 0,067.

- **Il peut être nul.** La marge contient 0.
- **Il peut être ordinaire.** Elle contient aussi 0,065, la moyenne de 18 registres du Moyen Âge, mais tout juste.

Nous attendions *non*. L’épreuve ne nous donne ni raison ni tort. Le lien trouvé est plus proche de 0 que de celui des registres, mais notre règle ne permet pas de conclure.

**Ce que cela dit de la fabrication.** Rien de sûr. Notre idée était que le texte est né sur la page, ligne par ligne, sans modèle continu. Cette épreuve ne la renforce pas et ne l’écarte pas.

## Les nombres

| | Lignes | Lien | Marge |
|---|---:|---:|---:|
| **Les trois scribes** | **1 963** | **0,017** | **−0,028 à 0,067** |
| Scribe 1 | 584 | 0,087 | −0,008 à 0,185 |
| Scribe 2 | 543 | 0,009 | −0,065 à 0,074 |
| Scribe 3 | 836 | −0,035 | −0,101 à 0,038 |
| Avec les mots lus par IT | 1 971 | 0,017 | −0,030 à 0,066 |

Les trois scribes ne donnent pas la même valeur, mais leurs marges se recouvrent. On ne peut pas dire qu’ils diffèrent. Pour chacun, la marge contient 0.

Voici la largeur du mot suivant, par rapport à la moyenne de sa page :

| Blanc au bout de la ligne | Voynich | Registres |
|---|---:|---:|
| Presque rien | 0 % | −2 % |
| D’un dixième à un tiers de mot | −1 % | +5 % |
| Davantage | +3 % | +9 % |

La réponse reste *indécis* quelle que soit la feuille qu’on ôte. Les cinq autres lectures annoncées donnent des liens de 0,008 à 0,033, et toutes leurs marges contiennent 0. Un second programme, écrit à part, retrouve les 113 valeurs comparées et la même réponse.

## Ce qui limite ce résultat

- **La mesure est faible.** Même dans un vrai texte suivi, ce lien est petit. Dans nos essais, une réponse claire et juste venait six ou sept fois sur dix.
- **Toutes les lignes lisibles ont servi.** Avec cette carte des mots, le livre n’en a pas d’autres pour les scribes 1, 2 et 3. Nous arrêtons donc cette mesure.
- **Un indice vu trop tôt.** Nous avions entrevu, avant le calcul, que le lien serait faible. Le protocole le raconte.
- **Rien ici ne parle de langue, de sens ou de code.**

Aucune des [dix règles](../../docs/REGLES_DES_SCRIBES.md) ne change.

## Vérifier

```sh
python3 -B suivant.py
python3 -B recompte.py
```

[Protocole](PROTOCOLE.md) · [Méthode, en anglais](METHODS.md) · [Résultats complets](RESULTAT.json) · [Essais](ESSAIS.json) · [Registres du Moyen Âge](REGISTRES.json)

Protocole, programmes, calculs et texte : Claude d’Anthropic. D’autres instances de Claude ont critiqué le protocole et écrit le second programme. Ce rapport de résultat n’a pas eu de relecture à part, et aucun humain n’a relu ce travail.
