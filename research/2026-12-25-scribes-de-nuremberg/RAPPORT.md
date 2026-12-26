# Suffit-il de remplir des lignes de prose pour faire apparaître nos règles ?

25 décembre 2026. Étude 169. **Aucun mot traduit.** Cette épreuve compare des façons d’écrire. Elle ne dit pas si le Voynich porte un message.

Quatre de nos [dix règles](../../docs/REGLES_DES_SCRIBES.md) touchent la ligne du Voynich :

- la fin d’un mot oriente le début du suivant, mais ce **lien** s’arrête quand on change de ligne (règle 3) ;
- certains signes ouvrent la ligne (4), d’autres la ferment (5) ;
- deux lignes de suite évitent de s’ouvrir par le même signe (6).

Est-ce simplement ce qui arrive quand un scribe écrit un texte ordinaire, et passe à la ligne quand la place manque ?

Nous avons cherché la réponse chez six scribes de Nuremberg. Entre 1408 et 1423, à l’époque du parchemin du Voynich, ils écrivaient en allemand, dans des registres, le courrier de la ville. Nous avons publié le [protocole](PROTOCOLE.md), puis ouvert trois de ces registres. Un programme y a compté les mêmes choses que dans le Voynich, sur 30 000 lignes.

**Réponse : non, pour les règles 3, 4 et 6.** Chez ces scribes, remplir des lignes de prose n’a pas suffi.

- Le lien entre deux mots passe à la ligne suivante, un peu affaibli.
- Les signes qui préfèrent le début de la ligne n’ouvrent que 2 lignes sur 100, contre 44 à 57 dans le Voynich.
- Deux lignes de suite s’ouvrent par le même signe aussi souvent que par hasard, et même un peu plus.

**Pour la règle 5, nous ne concluons pas.** Un seul signe noté est réservé au bout des lignes : le trait qui annonce la suite d’un mot coupé. Il ne ferme que 2 lignes sur 100. Mais leurs bouts de ligne se reconnaissent quand même un peu, et toutes les formes de lettres ne sont pas notées ([détail](#ce-qui-limite-ce-résultat)).

**Trois autres règles se retrouvent chez eux.** Chaque signe a sa place dans le mot (1), la fin d’un mot oriente le suivant (2), et des signes à part ouvrent le paragraphe (7). Des scribes ordinaires peuvent donc les suivre. On ne sait pas si la cause est la même.

**Ce que cela dit du Voynich.** Remplir des lignes de prose ne suffit pas à produire ses règles 3, 4 et 6. Il faut donc autre chose : par exemple les habitudes d’un autre bureau ou d’une autre langue, un texte composé ligne par ligne, comme des vers, ou un geste fait au bord de la ligne. Cette épreuve ne choisit pas.

**Un petit jeu pour le voir.** On prend le premier mot d’une ligne et un mot du milieu. On ne montre que leur premier signe. Peut-on deviner lequel ouvrait la ligne ? À Nuremberg, le programme gagne 52 à 54 fois sur 100, presque comme au hasard. Dans le Voynich, 69 à 81 fois. (La première ligne des paragraphes ne compte pas.)

## Les réponses

Nous appelons ces scribes N1, N2, N6, N7, N8 et N9. N9 a écrit 45 de ces lignes sur 100, et nous n’avions jamais lu ce scribe. Sa réponse passe donc en premier. Pour lire le tableau :

- Plus le nombre est grand, plus la règle est marquée. Zéro ou moins : pas de règle.
- La **limite** est la moitié du plus petit nombre du Voynich. Nettement au-dessus : *retrouvée* (en gras). Nettement au-dessous : *non retrouvée*, ce qui ne veut pas dire « jamais ». Trop près pour trancher : *indécise*.
- **La règle 3 se lit à l’envers.** Elle dit que le lien s’arrête, donc un grand nombre la contredit. Sa limite est celle de la 2.
- Un **favori** est un signe au moins deux fois plus fréquent à une place qu’ailleurs, chez les autres scribes. À Nuremberg, un paragraphe est un courrier.

| Règle | Voynich | N9 | Les six | Limite |
|---|---:|---:|---:|---:|
| 1. Place des signes dans le mot | 33 à 39 | **24** | **24** | 17 |
| 2. Lien entre deux mots | 10 à 15 | **11** | **10** | 5 |
| 3. Lien d’une ligne à l’autre (à l’envers) | −1 à 1 | 9 | 9 | 5 |
| 4. Favoris au début de la ligne | 23 à 43 | 1 | 1 | 12 |
| 5. Favoris au bout de la ligne | 12 à 30 | 3 | 2 | 6 |
| 6. Même début de ligne évité | 22 à 59 | −5 | −5 | 11 |
| 7. Favoris au début du paragraphe | 78 à 81 | **91** | **93** | 39 |
| 8. Favoris en première ligne | 15 à 20 | 13 | 14 | – |

Le [protocole](PROTOCOLE.md#comment-on-compte) explique chaque compte. Les règles 9 et 10 n’ont pas été comptées.

**Un par un, les six scribes ne se contredisent jamais.** Les seules réponses *indécises* viennent de ceux qui ont trop peu de lignes : N6 pour la règle 3 ; N8, N2 et N6 pour la 6. Dans chaque registre pris seul, les six réunis donnent les mêmes réponses. Un par un, quelques-unes y deviennent *indécises* ([détail](METHODS.md#added-after-the-result)).

**La règle 8 dépend de la mesure**, comme prévu. L’écart vaut presque celui du Voynich. Mais il vient d’une formule du courrier et des majuscules : sans les mots *als*, *vns* et *rats*, il passe de 14 à 5, et sans majuscules non plus, à 0 (compté après coup). Et les favoris n’y sont que 2 fois plus fréquents en première ligne qu’ailleurs, contre 12 à 16 fois dans le Voynich. Une autre mesure, qui lit tous les signes, donne pourtant autant : 37, contre 35 à 38.

## Comment ils finissaient leurs lignes

Ces comptes éclairent la réponse, ils ne décident rien. Les deux premiers ont été faits après coup.

- **Un trait réservé au bout.** Il annonce la suite d’un mot coupé : `ge=`, puis le reste en dessous. On le lit 493 fois au bout des lignes, dont 408 chez N9, et une seule fois à l’intérieur. Chez N9, ce trait ou *etc.* ferme 7 lignes sur 100. Dans le Voynich, `m` et `g` en ferment 13 à 30, et on les trouve aussi à l’intérieur.
- **Presque plus de ponctuation.** À l’intérieur, une barre ou un point suit 9 mots sur 100. Au bout des lignes, 2 sur 100. Le bout de la ligne en tenait peut-être lieu.
- **Un bord droit, presque sans signe réservé.** N9 arrête 87 lignes sur 100 presque au même endroit que leurs voisines. Les cinq autres, 56 à 71. Sans rien ajuster, les mêmes mots en donneraient 41 à 43. Dans le Voynich, 75 à 82 ([étude 165](../2026-12-23-place-a-droite/RAPPORT.md), compte semblable).
- **Un peu plus d’abréviations.** 19 lignes sur 100 finissent par une abréviation, contre 16 mots sur 100 à l’intérieur. Chez N1, 19 et 12.

## Ce que nous avions annoncé

**Ces réponses ne sont pas une surprise.** Un premier registre, déjà ouvert, les donnait. L’épreuve les confirme sur d’autres pages, avec deux scribes de plus, N8 et N9. Les cinq conditions fixées d’avance sont remplies.

**Trois choses ne se sont pas passées comme prévu.**

- **Règle 5.** Le protocole ne permettait qu’une phrase : « aucun signe noté n’est réservé au bout de la ligne ». Elle est fausse, puisque le trait l’est. Nous n’avons donc pas de conclusion pour cette règle.
- **Règle 8.** Il disait que l’écart disparaît sans majuscules ni abréviations. C’est inexact : il faut aussi écrire de la même façon les deux formes du *s*.
- **Les deux programmes.** Ils devaient trouver les mêmes nombres. Ils lisent autrement neuf courriers sur 2 428, et 90 nombres sur 216 diffèrent, de 0,26 au plus. Aucune réponse ne change ([détail, en anglais](METHODS.md#results)).

## Ce qui limite ce résultat

- **La règle 5 reste ouverte.** Au petit jeu, avec le dernier signe des mots, le programme gagne 54 fois sur 100, et 60 fois avec la ponctuation. Dans le Voynich, 55, 58 et 65 fois, selon le scribe. Le bout des lignes de Nuremberg se reconnaît donc aussi, surtout par ce qui y manque : les petits mots, la barre et le point. De plus, si l’on juge N9 sur ses propres pages, traits compris, sa réponse devient *indécise* (compté après coup). Enfin, la longue queue de certains *n* finaux n’est pas notée. Elle semble plus fréquente au bout des lignes du premier registre.
- **Les règles 2 et 3 dépendent en partie de formules répétées.** Avec des mots jamais vus côte à côte, le lien passe de 10 à 7 dans la ligne, et de 9 à 5 d’une ligne à l’autre. La réponse des six serait alors *indécise* pour la règle 3. Celle de N9 ne changerait pas. Dans le Voynich, le premier lien reste entre 9 et 14, et le second reste nul (compté après coup).
- **C’est un seul bureau, une seule langue, des brouillons de courrier.** D’autres scribes avaient peut-être leurs habitudes de ligne.
- **Les listes sont restées de côté**, comme prévu, avec les adresses et les notes : une ligne sur quatre. Or *Item* y ouvre la ligne 98 fois sur 99. Une liste pourrait donc montrer la règle 4.
- **De vrais textes suivent certaines de ces règles.** Avec le même programme, un poème latin montre la 3 et la 4, et la *Divine Comédie* de Dante la 3 et la 6. Pour la 5, cela dépend de la mesure.
- **La règle 7 est ici une formule.** 82 courriers sur 100 s’ouvrent par une forme de *lieber* (cher) ou de *gnediger* (gracieux). Dans le Voynich, aucun mot n’ouvre autant de paragraphes.

Aucune règle n’a encore sa [quatrième preuve](../../docs/REGLES_DES_SCRIBES.md#aucune-règle-na-encore-ses-quatre-preuves), qui demande d’écarter toutes les autres explications.

## Vérifier

Il faut d’abord télécharger [`labels.zip`](https://doi.org/10.5281/zenodo.13881575) (262 Mo). Puis, depuis le dossier de cette étude, en remplaçant `labels.zip` par le chemin du fichier :

```sh
python3 -B epreuve.py --livres-fermes labels.zip
python3 -B recompte.py --livres 3,4,5 labels.zip
python3 -B complements.py --livres-fermes labels.zip
python3 -B apres_coup.py --verifier labels.zip
```

Une dizaine de minutes en tout, sans rien installer. [Protocole](PROTOCOLE.md) · [Méthode, en anglais](METHODS.md) · [Résultats complets](RESULTAT.json) · [Essais dont on connaît la réponse](ETALONNAGE.json) · [Comptes ajoutés après coup](APRES_COUP.json)

Transcription : Martin Mayr et ses collègues, *Nuremberg Letterbooks*, [licence CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). D’autres ont comparé avant nous les lignes du Voynich à celles de vrais manuscrits ([crédits](METHODS.md#earlier-comparisons-with-real-scribes)).

Protocole, programmes, calculs et texte : Claude d’Anthropic, à la demande du responsable du dépôt. D’autres instances de Claude ont cherché des erreurs avant et après le calcul. Aucun lecteur humain indépendant n’a relu ce travail.
