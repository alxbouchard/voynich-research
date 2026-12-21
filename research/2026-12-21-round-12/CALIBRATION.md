# Verification sur les livres artificiels

**Admission du test fixe.** Les 14 000 essais de validation suivent les 3 500 essais de travail. Le [seuil de 67,5 %](FREEZE.txt) a ete consigne au commit f526585 avant ce lot. Il s'applique a la plus faible des quatre moyennes de transfert. Le score n'est qu'une condition du [protocole](PROTOCOL.md). [Comptes](results/fresh.json) et [registre individuel](results/fresh.csv). Les deux lectures d'un meme livre sont toujours evaluees ensemble.

| Mecanisme simule | Appels sur 1 000 | Sans support suffisant | Condition |
|---|---:|---:|---|
| Preference forte commune | 986 | 0 | au moins 800 |
| Preference intermediaire | 139 | 0 | sensibilite |
| Preference faible | 1 | 0 | sensibilite |
| Forte et lectures appauvries | 943 | 10 | sensibilite |
| Neutre avec blocs | 0 | 0 | au plus 50 |
| Choix de X avec suite habituelle | 0 | 0 | au plus 50 |
| Habitudes propres a chaque cahier | 39 | 0 | au plus 50 |
| Formules locales | 0 | 0 | au plus 50 |
| Main et bifeuillet | 0 | 0 | au plus 50 |
| Distance a la fin par palier | 0 | 0 | au plus 50 |
| Distance a la fin progressive | 0 | 0 | au plus 50 |
| Echanges des places par blocs | 12 | 0 | au plus 50 |
| Choix de X, lectures appauvries | 0 | 16 | au plus 50 |
| Effet de fin, lectures appauvries | 2 | 17 | au plus 50 |

Les jeux de taille insuffisante apres changement de segmentation sont des non-detections. Ils restent au denominateur. Les detections dans les trois lignes de sensibilite ne constituent pas des erreurs.

Le concurrent le plus trompeur est la regle locale tiree separement dans chaque cahier. Ses 39 appels sur 1 000 donnent un intervalle de Wilson a 95 % d'environ 2,9 a 5,3 %. Le critere etait un nombre observe d'appels. Aucune garantie d'un risque historique inferieur a 5 % ne suit de ce comptage.

Une version simplifiee utilisant uniquement la direction des deux transferts et le seuil sur les lignes de meme longueur accepterait 657 des 1 000 jeux ou seule la distance a la fin par palier compte. La procedure complete les rejette tous. Plusieurs garde-fous different entre ces deux procedures. Cette comparaison ne mesure pas la contribution isolee d'un seul garde-fou.

Le banc retrouve l'effet fort injecte. Il laisse echapper la plupart des effets intermediaires. La sensibilite observee depend de l'alphabet artificiel, de la force choisie et des mecanismes simules. Une absence de detection dans le livre ne prouverait pas une absence d'effet.

Le comptage du registre par [un autre programme](audit_banks.py) retrouve les 17 500 jeux, le seuil, les 986 detections fortes et les 39 appels du pire concurrent. C'est un controle interne. Au moment de cette decision, les quatre classements historiques et le score du manuscrit ne sont pas encore calcules.
