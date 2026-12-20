# Rupture aux retours à la ligne, banc de 10 contraintes pour générateurs, et trois contrôles négatifs

Auteur : Thiago Campos (GitHub `mucoucah`). 20 décembre 2026 (CT).

**Aucun déchiffrement, aucune traduction, aucune clé ni identification de langue n’est revendiqué.**

## Question et verdict

- **Question.** L’association entre la fin d’un mot et le début du suivant survit-elle au retour à la ligne dans ZL3b, et un générateur sans message peut-il satisfaire dix contraintes mesurées de ZL3b à la fois ?
- **Verdict.** L’association tombe à β_BREAK = 0,02 au retour à la ligne (réplication indépendante et complémentaire de la question de l’issue #21) ; aucun des 7 mécanismes de départ ni des 3 hybrides sans message plus forts n’obtient 10 PASS ; les trois contrôles ciblés (lois de conservation, éviction de mémoire de travail, descendants des graphies ambiguës) sont négatifs. Détails et limites dans `REPORT.md`.

## Contenu

| Fichier | Contenu |
|---|---|
| `REPORT.md` | Rapport complet (français et anglais), note de méthode et liste de ce qui a été écarté |
| `REPRODUCTION.md` | Commandes de reproduction et état de vérification |
| `src/` | Scripts portables (Python 3.12, numpy) |
| `results_reference/` | Sorties de référence des exécutions d’origine |
| `PORT_DIFF.txt` | Lignes modifiées pour rendre les scripts portables |
| `LICENSE` | MIT License with No-Claude / No-Anthropic Restriction (MIT-NC) pour ce dossier |

`results_reference/exp3_results.json` est la sortie d’origine de l’expérience n° 3 dont les chemins locaux du champ `sources` ont été remplacés par `<VOYNICH_DATA_DIR>/...` ; le reste est identique.

## Données

Aucune transcription n’est jointe. Les scripts lisent des copies locales :

| Fichier | Source | SHA-256 |
|---|---|---|
| ZL3b-n.txt | `voynich_20261028/data/ZL3b-n.txt` dans ce dépôt ; https://www.voynich.nu/data/ZL3b-n.txt | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| IT2a-n.txt | `voynich_20261028/data/IT2a-n.txt` dans ce dépôt ; https://www.voynich.nu/data/IT2a-n.txt | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| vnu_VT0e-n.txt | https://www.voynich.nu/data/VT0e-n.txt | `e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426` |
| vnu_RF1b-er.txt | https://www.voynich.nu/data/RF1b-er.txt | `eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2` |

## Archive complète

Le journal des 212 tours, les audits du vérificateur et les rapports de la phase pivot sont publiés dans https://github.com/mucoucah/voynich-falsification-relay.

## Outils IA

Travail orchestré par Grok Bot, avec GPT-6.3 Astra (codex), Gemini 4 Neon et Gemini 4 Carbon (agy), Claude Opus 5.5 High (agy, réserve) et Claude Opus (claude). Voir `REPORT.md`.

## Licence

Le contenu de ce dossier est proposé sous `LICENSE` (MIT-NC, licence MIT dérivée avec une restriction No-Claude / No-Anthropic, Copyright (c) 2026 Thiago Campos).
