# Protocole · Feuilles volantes, ou cahier déjà assemblé ?

26 décembre 2026. Publié **avant** d’avoir pesé un seul feuillet contre ses vrais compagnons. [Programme](feuille_ou_cahier.py) · [Second programme](recompte.py) · [Essais](ESSAIS.json) · [Méthode, en anglais](METHODS.md) · [Étude 179, d’où vient la question](../2026-12-26-page-tournee/RAPPORT.md)

## La question

Un cahier est fait de feuilles de parchemin pliées en deux et glissées l’une dans l’autre. Chaque feuille porte donc deux feuillets, souvent éloignés dans le livre. Dans le premier cahier, par exemple, les feuillets 1 et 8 sont les deux moitiés d’une même feuille.

- **Le scribe écrivait feuille par feuille.** Il finissait une feuille avant d’en prendre une autre. Les feuillets 1 et 8 ont alors été écrits à la suite.
- **Le cahier était déjà assemblé.** Il suivait l’ordre du livre : 1, 2, 3… Il n’arrivait au 8 que bien plus tard.

Les études [178](../2026-12-25-paragraphe/RAPPORT.md) et [179](../2026-12-26-page-tournee/RAPPORT.md) ont montré que les lignes proches se ressemblent, et qu’une bonne part de cette ressemblance passe du recto au verso. Elle peut donc nous dire quels feuillets ont été écrits à la suite.

## La balance

On prend un feuillet. D’un côté, l’autre moitié de sa feuille. De l’autre, ses voisins dans le livre : le feuillet d’avant et celui d’après, qui sont sur d’autres feuilles. **Auxquels ressemble-t-il le plus ?**

- **Les feuillets.** Il y en a 48, sur 24 feuilles : 24 du scribe 1 (plantes), 12 du scribe 2 (4 de plantes, 8 de bains) et 12 du scribe 3 (étoiles). Des deux côtés de la balance, c’est le même scribe et la même sorte de page. Au milieu du cahier, l’autre moitié est aussi le voisin : ces feuillets-là ne sont pas pesés.
- **Ressembler**, c’est avoir en commun des paires de signes. Une paire rare compte un peu plus.
- **Le repère**, ce sont les autres feuilles : même scribe, même sorte de page, même place dans le paragraphe. La valeur 1 veut dire « autant que ces feuilles-là ».
- **L’étalon**, c’est le recto et le verso d’un même feuillet. Il dit combien se ressemblent deux pages du même morceau de parchemin.

## Les réponses possibles

| La balance penche vers | La ressemblance passe le pli pour plus de la moitié | Réponse |
|---|---|---|
| l’autre moitié, sûrement | sûrement | **feuille par feuille** |
| l’autre moitié, sûrement | on ne sait pas, ou non | **la feuille l’emporte** |
| les voisins, sûrement | peu importe | **cahier assemblé** |
| ni l’un ni l’autre, sûrement | peu importe | ***indécis*** |

« Sûrement » veut dire au-delà de la marge à 95 %, trouvée en retirant une feuille pliée à la fois, et dans les deux transcriptions, ZL et IT. « Pour plus de la moitié » se compte avec l’étalon : si le recto et le verso se ressemblent 10 % de plus que le repère, les deux moitiés de la feuille doivent le faire de plus de 5 %.

**La réponse principale est celle des trois scribes réunis.** On donne ensuite celle de chacun, moins sûre. Une seconde lecture est plus stricte. Elle prend une page seule, contre celle du même côté de la feuille ouverte, et contre celle qui lui fait face dans le livre.

## L’épreuve sait-elle répondre ?

Oui, dans les deux sens. Nous avons fabriqué des livres dont nous connaissons la façon de faire, dans les mêmes pages. Une main inventée y écrit, avec des habitudes qui changent peu à peu. En moyenne, son recto et son verso se ressemblent autant que ceux du manuscrit.

| Façon de faire | Livres | Feuille par feuille | La feuille l’emporte | Cahier assemblé | Indécis |
|---|---:|---:|---:|---:|---:|
| Une feuille entière, avec les mêmes habitudes, puis une autre | 40 | 40 | 0 | 0 | 0 |
| Une feuille pliée en petit livret, puis une autre | 120 | 91 | 28 | 0 | 1 |
| La même façon, en suivant l’ordre du livre | 40 | 15 | 5 | 0 | 20 |
| Une feuille à plat, un côté puis l’autre, puis une autre | 40 | 40 | 0 | 0 | 0 |
| Un cahier assemblé, à trois allures | 120 | 0 | 0 | 114 | 6 |
| Un cahier assemblé, dont les feuilles ont été mélangées ensuite | 40 | 0 | 0 | 32 | 8 |
| Des cahiers assemblés, défaits, puis dispersés dans tout le livre | 80 | 0 | 24 | 0 | 56 |
| Des habitudes qui changent à chaque feuillet | 40 | 0 | 2 | 0 | 38 |
| Un style par cahier | 40 | 0 | 0 | 5 | 35 |
| Des habitudes qui ne changent jamais | 40 | 0 | 0 | 0 | 40 |
| Quatre livres connus, versés feuille par feuille | 160 | 37 | 65 | 0 | 58 |
| Les mêmes, versés dans l’ordre du livre | 160 | 0 | 0 | 81 | 79 |

Les quatre livres connus sont Pline, *Macer floridus* et les recettes de Dresde et de Munich.

**Ce qu’elle voit bien.** Elle n’a jamais pris une façon de faire pour l’autre. Et des cahiers défaits puis dispersés ne donnent jamais la réponse « feuille par feuille ».

**Ce qu’elle voit mal.** Un scribe qui prend les feuilles une à une, mais dans l’ordre du livre, la laisse souvent indécise. Et elle ne dira pas si la feuille était à plat ou pliée pendant l’écriture. Un essai préparatoire ne l’a reconnu que 13 à 23 fois sur 40. Nous ne posons donc pas cette question.

## Deux témoins

- **Les mots battus.** Les vrais mots des scribes changent de page au hasard. La balance reste droite : 1,001 en moyenne. Elle penche 2 fois sur 40.
- **Les faux compagnons.** Ce sont les vrais feuillets, mais chacun reçoit des compagnons tirés au sort, qui ne sont ni l’autre moitié ni des voisins. La balance reste droite : 0,998 dans ZL et 0,999 dans IT. Elle penche 1 fois sur 80.

## Ce que chaque réponse voudra dire

- **Feuille par feuille.** La feuille était l’unité de travail. Trois causes sont possibles : on écrivait avant d’assembler le cahier, plusieurs personnes se partageaient les feuilles, ou chaque feuille avait son sujet. L’épreuve ne les sépare pas.
- **La feuille l’emporte.** C’est la même chose, mais on ne pourra pas écarter des cahiers écrits assemblés, puis défaits et dispersés.
- **Cahier assemblé.** Le scribe écrivait dans l’ordre du livre, ou presque. L’idée des feuilles isolées reculerait. D’ordinaire, au Moyen Âge, on formait le cahier [avant d’écrire](https://nottingham.ac.uk/manuscriptsandspecialcollections/researchguidance/medievalbooks/quires.aspx). Quelques copistes écrivaient pourtant sur des feuilles [encore dépliées](https://dbnl.org/tekst/_boe031196001_01/_boe031196001_01_0021.php). Nous n’avons lu de ces deux pages que des extraits.
- **Indécis.** Nous le dirons, sans pencher.

Aucune de ces réponses ne traduit un mot. Aucune ne donne l’ordre des feuilles.

## Ce que nous attendons

**« Feuille par feuille ».** Ce ne sera pas une surprise : la [proposition 41](https://github.com/alxbouchard/voynich-research/pull/41) l’a déjà entrevu. Elle a compté les mots communs, sans protocole publié d’avance. Les deux moitiés d’une feuille en partagent plus que deux pages qui se font face, et plus que deux feuillets voisins. L’épreuve d’aujourd’hui n’est donc pas indépendante : ce sont les mêmes pages. Elle ajoute une règle fixée d’avance, une autre mesure, une comparaison directe et des livres dont on connaît la façon de faire.

## Déjà vus

- Toutes ces pages ont servi à d’autres questions. L’étude 179 a comparé chaque recto à son verso.
- [Layfield et Davis](https://doi.org/10.4000/16k0a) ont proposé en octobre 2026 que le manuscrit soit fait de feuilles isolées, reliées ensuite dans le mauvais ordre. Nous n’en avons lu que des extraits. [Une critique](https://www.voynich.ninja/archive/index.php/thread-5911.html), lue en extrait aussi, dit que le résultat tient surtout aux cahiers de plantes.
- Nos travaux sur [l’ordre des pages](../../docs/ORDRE_DES_PAGES.md) n’ont pas trouvé l’ordre d’origine.
- Les réglages viennent de l’étude 179. Pour préparer cette épreuve, nous avons regardé trois choses dans le manuscrit : la ressemblance du recto et du verso, celle de feuillets du même cahier qui ne sont ni moitiés ni voisins, et celle de feuillets de cahiers différents.

**Pas encore calculé**, avec cette balance : la ressemblance de deux moitiés d’une feuille, celle de deux feuillets voisins, celle de deux pages qui se font face.

## La suite

Le second programme relit lui-même les transcriptions et refait toutes les pesées autrement. S’il trouve d’autres nombres, nous chercherons l’erreur avant de publier. Les deux ont déjà donné les mêmes nombres sur trois faux textes, où tous les mots du manuscrit avaient été remplacés. Nous publierons le résultat quel qu’il soit.

Protocole, programmes et textes : Claude d’Anthropic, assistant IA. Il a écrit seul les deux programmes, et personne d’autre ne les a relus. Tout changement ultérieur sera signalé ici.
