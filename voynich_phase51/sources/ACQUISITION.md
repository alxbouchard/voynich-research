# IE-CoR : acquisition primaire pour une calibration distincte

Le dépôt des éditeurs est fixé au commit `dd1ebc997bc38c824fb18a1ef234bbf2c229420b`, release CLDF `v1.2.1`. Quinze fichiers ont été récupérés et vérifiés par taille et SHA de blob Git ; leurs SHA-256 figurent dans `RECEIPTS.json`. Aucune source amont n'a été modifiée et aucun entraînement n'a été lancé par cette acquisition.

Références : [dépôt fixé](https://github.com/lexibank/iecor/tree/dd1ebc997bc38c824fb18a1ef234bbf2c229420b), [release](https://github.com/lexibank/iecor/releases/tag/v1.2.1), [article Scientific Data 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12405575/), [notice Gothic](https://iecor.clld.org/languages/gothic), [notice Old Icelandic](https://iecor.clld.org/languages/oldicelandic). Les deux langues sélectionnées sont attribuées à Matthew Boutilier (Author_ID 73) dans les métadonnées du dépôt. Les données sont sous CC-BY-4.0.

L'inventaire `IECOR_AVAILABILITY.json` est une lecture des tables de cette version. Il contient les 82 paires de IDs cognats partagés entre Gothic 303 et Old Icelandic 302. Il n'encode aucune clé apprise. Il conserve les limites et les trois groupes de formes vieux-islandaises partageant la même représentation phonémique.

Les fichiers nécessaires à l'expérience sont `cldf/forms.csv`, `cldf/cognates.csv`, `cldf/languages.csv`, et les métadonnées décrivant leurs champs. Les classes détaillées, emprunts et références sont également conservés pour justifier les annotations de vérité. `Phonemic` contient la transcription phonémique source; `Phonemic_Segments` sa segmentation CLDF. `phon_form`/`Segments` sont le niveau phonétique, distinct. `Form` reste orthographique/translittéré et ne doit pas être pris pour l'IPA.

Toutes les 293 entrées des deux langues possèdent les deux niveaux phonétiques. Le gothique possède 123 graphies natives et 24 caractères distincts; le vieux-islandais offre 170 entrées correspondant à 167 chaînes phonémiques distinctes. Le code de préparation devra décider explicitement s'il utilise les chaînes sources ou la segmentation CLDF, ainsi que sa politique de longueur, d'accents, de durée et de collisions. Aucun filtrage n'a été effectué ici.

Les colonnes Source des formes sont vides dans cet export. Les 82 classes cognates partagées ont chacune des références dans `cognatesets.csv`; les correspondances sélectionnées sont marquées expert et non douteuses. Aucun ensemble sélectionné n'est listé dans `loans.csv`. La présence de bibliographie ne transforme pas les annotations en certitudes historiques absolues.

Il s'agit de listes lexicales, pas de passages suivis. Une concaténation éventuelle est un contrôle construit. Les données ne sont pas celles de Luo TACL 2021 et ne permettent pas de revendiquer une reproduction de son chiffre A@10.

Note de récupération : l'API GitHub de fichiers renvoie un contenu vide pour `forms.csv`, supérieur à 1 Mo. L'API de blob au SHA exact fournit le contenu complet. Pour `sources.bib`, le retour texte n'était pas identique au blob; la lecture avec `encoding=base64` a rétabli les octets exacts, ensuite vérifiés. Cette différence n'affecte aucun fichier archivé final.
