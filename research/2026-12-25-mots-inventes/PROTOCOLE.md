# Protocole · Les mots sont-ils inventés au fil de la plume ?

25 décembre 2026. Publié **avant** d’ouvrir les feuilles fermées. [Programme](inventer.py) · [Second programme](recompte.py) · [Essais](ESSAIS.json) · [Méthode, en anglais](METHODS.md) · [La recette, étude 176](../2026-12-25-recette/RAPPORT.md)

## La question

La recette de l’étude 176 retrouve la plupart des onze règles avec quelques gestes simples. Mais elle prend ses mots dans le manuscrit. C’est son plus gros trou. D’où viennent les mots ? Trois réponses sont possibles.

- Le scribe les **recopie**, un peu plus haut dans la page.
- Il les **connaît**, comme nous connaissons les mots de notre langue.
- Il les **invente** en écrivant, signe après signe.

## La main qui invente

Notre scribe imaginaire ne connaît aucun mot. En écrivant, il retient trois choses : ses deux derniers signes, et si le mot a déjà une grande lettre (`p`, `t`, `k`, `f`, seules ou dans `cph`, `cth`, `ckh`, `cfh`). Le signe suivant vient par habitude. S’arrêter est aussi une habitude.

Les deux signes viennent de l’[étude 80](../2026-12-21-formation-des-mots/RAPPORT.md) : c’est ce qui prédit le mieux les mots nouveaux. La grande lettre vient des feuilles d’étude. Sans elle, le programme écrit quatre à cinq fois trop de mots à deux grandes lettres.

## Les ciseaux

Dans une page, on coupe les mots et on échange leurs fins, mais seulement là où la main retient la même chose. Ainsi `okal` et `chokar` deviennent `okar` et `chokal`. La fausse page a autant de mots, et chaque suite de signes que la main peut connaître y revient exactement autant de fois. **Seuls les mots entiers ont changé.**

- Si les mots naissent signe après signe, rien ne se voit : la fausse page a autant de mots différents que la vraie.
- S’ils sont recopiés ou connus, la vraie page se répète davantage. Les ciseaux cassent ces répétitions, et le nombre de mots différents monte.

Voici de combien il monte. Tous les textes sont versés dans les mêmes pages, celles des feuilles d’étude des scribes 1 et 2.

| Texte | En comptant page par page | En comptant tout ensemble |
|---|---:|---:|
| **Voynich, feuilles d’étude** | **0,0 et −0,2 %** | **0,5 et 4,6 %** |
| Livres inventés signe après signe | 0,1 et 0,0 | 0,1 et −0,1 |
| Les mêmes, dix mots sur cent recopiés dans la page | 3,1 et 3,2 | 4,0 et 4,1 |
| Prose latine (Pline) | 4,0 et 10,3 | 26 et 30 |
| La même, chaque lettre écrite avec deux signes | 3,1 et 6,2 | 25 et 27 |
| Poème latin (*Macer floridus*) | 4,9 et 10,1 | 48 et 56 |
| Poème italien (Dante) | 2,2 et 5,5 | 19 et 25 |
| Latin chiffré par le Naibbe | 2,0 et 4,8 | 3 et 3 |
| Programme de Timm et Schinner, qui recopie en changeant | −1,2 et 1,1 | 14 et 15 |
| Notre programme de copie, [étude 79](../2026-12-19-fabrication/RAPPORT.md), pages A | 2,5 et 3,6 | 7 et 7 |

## Feuilles d’étude, feuilles fermées

Tout a été réglé sur les feuilles d’étude de l’étude 176 : 13 du scribe 1 et 6 du scribe 2. **Restent fermées** pour ces mesures : leurs 14 et 6 autres feuilles, et les 8 du scribe 3. On ne compte que les mots placés à l’intérieur des lignes ordinaires. Une réponse doit être la même dans les deux transcriptions, ZL et IT. Sinon, c’est *indécis*.

## Épreuve A · Recopie-t-il les mots de sa page ?

On écrit 100 faux livres avec les habitudes de chaque feuille, puis 100 autres où dix mots sur cent sont recopiés tels quels, plus haut dans la page. On compte page par page.

- ***Non*** : au plus 5 des 100 livres qui recopient montrent aussi peu de répétitions que le manuscrit.
- ***Oui*** : au plus 5 en montrent autant.
- ***Indécis*** : dans les autres cas.

Sur des livres dont on connaît la réponse, l’épreuve dit *non* 100 fois sur 100 quand rien n’est recopié, et *oui* 100 fois sur 100 quand vingt mots sur cent le sont.

## Épreuve B · Connaît-il ses mots ?

On compte tout ensemble. La référence est celui des trois textes en langue (Pline, Macer, Dante) qui se répète le moins.

- ***Non*** : les ciseaux ajoutent sûrement moins de la moitié de ce qu’ils ajoutent à ce texte.
- ***Oui*** : sûrement plus de la moitié.
- ***Indécis*** : dans les autres cas. « Sûrement » veut dire à deux écarts-types près, mesurés sur les 100 livres inventés.

## Épreuve C · La recette peut-elle inventer tous ses mots ?

Mêmes gestes et mêmes sept nombres que dans l’étude 176. Mais les mots sont inventés, et les habitudes viennent **d’autres feuilles** que celles qu’on écrit. Un témoin fait tout pareil, sauf qu’il prend des mots entiers sur ces autres feuilles.

- **Les règles.** *Oui* si, chez chaque scribe, la recette qui invente perd au plus une règle par rapport au témoin. *Non* si elle en perd trois ou plus chez l’un d’eux. *Indécis* sinon. La règle 10 n’est pas refaite.
- **Le vocabulaire.** Cinq comptes par scribe : mots différents, part des mots écrits une seule fois, part du texte faite de mots qui existent sur d’autres feuilles, même part parmi les mots différents, poids des dix mots les plus fréquents. Un compte est **semblable** s’il tombe à moins de 15 % de celui du manuscrit. *Oui* à partir de 12 comptes semblables sur 15, *non* jusqu’à 7, *indécis* entre les deux.

Sur les feuilles d’étude, inventer ne perd aucune règle, et 10 comptes sur 10 sont semblables. Le témoin qui emprunte ses mots n’en a que 5. Une main qui ne retient qu’un signe en a 8.

## Épreuve D · Ce que cette main ne sait pas faire

Dans le manuscrit, les mots voisins se ressemblent. Sur les feuilles d’étude, à deux lignes de distance au plus, il y a environ 28 % de paires de mots identiques de plus que dans les fausses pages, et 13 à 16 % de paires à un signe près. Notre main ne connaît pas cet **écho**.

- ***Oui***, l’écho existe : au plus 5 fausses pages sur 100 ont autant de paires, pour les identiques comme pour les presque pareilles.
- ***Non*** : dans les autres cas.

Recopier tel quel un mot tout proche ne suffirait pas. Avec cinq mots recopiés sur cent, les paires identiques montent de 19 à 24 %, les paires à un signe près ne montent pas.

## Ce que nous attendons

- **A** : *non* chez les scribes 1 et 2. Chez le scribe 3, nous ne savons pas : il répète plus souvent que les autres le mot qu’il vient d’écrire (étude 176).
- **B** : *non* chez les trois.
- **C** : *oui* pour les règles, *oui* pour le vocabulaire.
- **D** : *oui* chez les trois.

Avant de commencer, nous avions annoncé que beaucoup de mots inventés n’existeraient pas dans le manuscrit. Les feuilles d’étude disent déjà le contraire.

## Ce que la réponse ne dira pas

- **Que le texte n’a pas de sens.** Le Naibbe est un vrai chiffre, qui cache du latin en coupant ses mots en petits morceaux. À l’épreuve B, il répond *non* lui aussi. Ce que B peut écarter, c’est un texte où chaque mot s’écrit toujours de la même façon, en clair ou lettre par lettre, et qui se répète comme ces trois-là.
- **Qu’il n’y a aucune copie.** A ne voit que les mots recopiés tels quels. Un scribe qui recopie en changeant un signe lui échappe : avec le programme de Timm et Schinner, A répond *non*. C’est B qui le voit, trois fois sur quatre.
- **D’où viennent les habitudes.** La main les apprend dans le manuscrit. Pourquoi `o` appelle `k`, nous ne le savons pas.
- **Qu’une main qui marche est celle des scribes.** Une table ou une roue bien réglée pourrait faire pareil.

## Déjà vus

- Toutes ces pages ont servi à d’autres questions. Les études [79](../2026-12-19-fabrication/RAPPORT.md), [80](../2026-12-21-formation-des-mots/RAPPORT.md) et [82](../2026-12-30-formes-uniques/RAPPORT.md) ont compté le vocabulaire du livre entier, feuilles fermées comprises. L’étude 80 y a choisi la mémoire de deux signes. L’étude 176 y a compté les voisins identiques.
- Écrire du faux Voynich signe après signe n’est pas une idée nouvelle. [Christophe Parisel](https://arxiv.org/abs/2604.25979) l’a fait en avril 2026, aussi avec deux signes de mémoire et pour une autre question. Nous n’en avons lu que des extraits. Nous n’avons pas trouvé l’épreuve des ciseaux ailleurs, ce qui ne prouve pas qu’elle soit neuve.

**Pas encore calculé** : les ciseaux, l’écho et la recette qui invente sur les feuilles fermées et chez le scribe 3.

## La suite

Le second programme relit lui-même les transcriptions et coupe les mots autrement. Il refait A, B et D, et compte le vocabulaire du manuscrit. Il ne refait pas les livres de la recette, ni les textes connus. S’il trouve d’autres nombres, nous chercherons l’erreur avant de publier. Nous publierons le résultat quel qu’il soit.

Les deux programmes ont déjà tourné en entier sur deux faux manuscrits. Avec des mots inventés partout : A *non*, B *non*, C *oui* et *oui*, D *non*. Avec du latin et un mot sur cinq recopié : A *oui*, B *oui*, vocabulaire *non*.

Protocole, programmes et textes : Claude d’Anthropic, assistant IA. Il a écrit seul les deux programmes, et personne d’autre ne les a relus. Tout changement ultérieur sera signalé ici.
