# Sources, crédits et accès aux ressources

## Dossier de documentation partagé

[Documentation de recherche sur Google Drive](https://drive.google.com/drive/folders/1bHdug2Ng5kM1uNuCQiDq9LqFK9kDE2hm?usp=sharing), dossier fourni par Alex. Le [catalogue filtrable](https://docs.google.com/spreadsheets/d/1WkTmqKtmMefAdOCzk-jrXB_nlGRB61rrqXzjY0KlGt4/edit) et le [registre versionné](../sources/README.md) donnent les fichiers, les empreintes et les modalités de vérification au 16 décembre 2026. Ils distinguent les copies sur Drive, les liens vers les fournisseurs d’origine et les pièces encore absentes.

Les manifestes de chaque phase contiennent les versions, les SHA-256, les commits et le niveau d'accès effectivement obtenu. Cette page est un point d'entrée ; une référence ne signifie pas que tous ses résultats ont été reproduits.

## Manuscrit et transcriptions

- [Yale, collection numérique MS 408](https://collections.library.yale.edu/catalog/2002046).
- [Manifeste IIIF officiel Yale](https://collections.library.yale.edu/manifests/2002046).
- [René Zandbergen, transcriptions et conventions](https://voynich.nu/transcr.html).
- [Répertoire des données IVTFF](https://voynich.nu/data/).
- [Rapport McCrone, analyse des matériaux de 2009](https://library.yale.edu/sites/default/files/2026-06/voynich_analysis.pdf).
- [Zyats, Hodgins et Barabe, résumé de communication de conservation, 2012](https://cool.culturalheritage.org/coolaic/sg/bpg/annual/v31/bpga31-15.pdf). Il s'agit d'un résumé d'une page.

Transcriptions principales : ZL3b-n et IT2a-n. Les en-têtes et crédits d'origine sont conservés. Les deux sources transcrivent le même objet. Les filtres diffèrent selon les expériences.

## Imagerie multispectrale

- [Lisa Fagin Davis, présentation de la mise à disposition des images, 2024](https://manuscriptroadtrip.wordpress.com/2024/09/08/multispectral-imaging-and-the-voynich-manuscript/).
- [Dossier public des ressources multispectrales](https://drive.google.com/drive/folders/1mNQGKQDSCR4M_c2M2JrsU5soghvYwMig).

Crédit : **The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology** ; **Beinecke Rare Book & Manuscript Library MS 408**, avec le folio concerné.

L'acquisition de ressources réalisée pour ce projet comprend les 213 vues JPEG Yale, le fac-similé PDF de 214 pages (page de catalogue comprise), 25 JPEG multispectraux traités, un TIFF traité de f116v, six JPEG en couleur naturelle et une sélection de 25 TIFF bruts. Ces derniers comprennent 22 captures de f116v et trois de f1r. Il ne s'agit pas de l'intégralité des captures brutes publiques.

La phase 17 utilise les 22 captures de f116v. Ses transformations améliorent le contraste relatif ; elles ne constituent pas une calibration de réflectance ni une identification chimique des encres.

## Méthodes et programmes étudiés

- Michael A. Greshko, [The Naibbe cipher](https://doi.org/10.1080/01611194.2025.2566408). Code et matériel de contrôle attribués dans les phases concernées.
- Torsten Timm et Andreas Schinner, [A possible generating algorithm of the Voynich manuscript](https://doi.org/10.1080/01611194.2019.1596999). Un échantillon public est utilisé ; cela ne reproduit pas toutes les variantes du générateur.
- Fabio Tamburini, [article Frontiers in AI](https://doi.org/10.3389/frai.2025.1581129) et [CSA_OptMatcher](https://github.com/ftamburin/CSA_OptMatcher), [EditDistanceWild](https://github.com/ftamburin/EditDistanceWild). Adaptation et corrections CPU documentées en phase 13.
- [Scott Schechter, voynich-decoded](https://github.com/scott-schechter/voynich-decoded/tree/71f2f3c91e9113d285ab21e024f1dd70c1f43c44). Audit des phases 11 et 12 sur ce commit figé.
- [ZFD](https://github.com/denoflore/ZFD/tree/3f030a9293b8db15dc2c7b0d0e7c703e71711f62). Audit de phase 11 ; les conditions de redistribution du code et des traductions sont distinctes.
- [Rozanova et Temerev, prépublication 2608.17096](https://arxiv.org/abs/2608.17096). Tests connexes en phase 7, sans réplication intégrale revendiquée.
- [Zhang et Sheng, prépublication 2610.34499](https://arxiv.org/abs/2610.34499). Résumé consulté dans les travaux antérieurs ; protocole complet et code non reproduits dans ce projet.

## Marginalia et comparaisons historiques

- [Koen Gheuens, discussion des formes de f116v, 2023](https://herculeaf.wordpress.com/2023/08/28/f116v-most-likely-readings-based-on-glyph-shapes/).
- Peter Murray Jones et Lea T. Olsan, [Performative Rituals for Conception and Childbirth in England, 900-1500](https://doi.org/10.1353/bhm.2015.0076), [texte intégral](https://pmc.ncbi.nlm.nih.gov/articles/PMC4696514/). La formule de la figure 1 est une analogie de genre, pas un texte clair assuré du Voynich.

## Gestes du scribe, 14 décembre 2026

[Sources, versions et attributions de l’étude 89](../research/2026-12-14-gestes-du-scribe/SOURCES.md) · [Manifeste des 106 fichiers](../research/2026-12-14-gestes-du-scribe/sources.csv) · [Coordonnées des exemples](../research/2026-12-14-gestes-du-scribe/exemples.csv) · [Empreintes des détails IIIF](../research/2026-12-14-gestes-du-scribe/regions.csv)

Les contrôles emploient des trajectoires d’Omniglot, les clichés de Yale et du projet Lazarus, la carte de Ryan Allen, les transcriptions ZL et IT, des textes latins et italiens, et les appariements de PEN. Les trajectoires sont enregistrées. Les changements d’encre et les interruptions sont simulés.

## Vérifications des 12 et 13 décembre

- [Photographies de Yale](https://collections.library.yale.edu/catalog/2002046), [détails et cadrages](../research/2026-12-12-unites-de-lecture/lectures/cartes/regions.csv) et [registre des 93 panneaux](../research/2026-12-12-unites-de-lecture/images/SOURCES.json).
- [AI-MUSE, E42 S.r.l.](https://ai-muse.eu/voynich/), [Tiltman](https://www.voynich.net/reeds/docs/tiltman.txt), [interlinéaire](https://voynich.nu/data/beta/LSI_ivtff_0d.txt). Les [empreintes et critères d’alignement](../research/2026-12-12-unites-de-lecture/lectures/METHODS.md) séparent observations manuelles, OCR et conversions de la même transcription.
- [*Lapidario* d’Alphonse X](https://www.cervantesvirtual.com/obra/lapidario--0/). Les [rangs vérifiés](../research/2026-12-12-unites-de-lecture/images/lapidaire/RAPPORT.md) concernent le texte édité. Le rapprochement avec les légendes a un [précédent en 2016](https://voynichattacks.wordpress.com/2016/10/13/alfonso-xs-lapidario-stones-stars-and-colours/).
- [Étalonnage des transpositions](../research/2026-12-12-unites-de-lecture/grille/etalonnage/checks.json) et [passages de Celse et d’Artusi](../research/2026-12-12-unites-de-lecture/grille/etalonnage/messages.csv).

## Études 90 à 101 du 14 décembre 2026

- [Catalogues de la comparaison des livres](../research/2026-12-14-manuscrits-apparentes/catalogues) et [métadonnées](../research/2026-12-14-manuscrits-apparentes/catalogues/documents.csv). Les 2 567 fichiers d’images incluent notamment les collections de Purdue, Yale, Oxford, Londres, Florence et du Vatican. Le modèle figé est DINOv2-S/14 de Meta.
- [Inventaire complémentaire de 413 fichiers](../research/2026-12-14-alphabet-de-ligne/SOURCES.csv) et [mode d’emploi](../research/2026-12-14-alphabet-de-ligne/REPRODUCTION.md). Les collections se recouvrent. Les effectifs ne s’additionnent pas pour compter les feuillets. Les photos de Yale et les tuiles du [Voyager de Jason Davies](https://www.jasondavies.com/voynich/) demandent des recalages distincts.
- [Bystroushaak et RemoteFox](https://github.com/Bystroushaak/lets_crack_voynich/tree/ff89720e94f0ff67c9a0e892654843b65585467e) pour les pistes des études 98–101 et les relevés de [f57v](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/data/f57v_prstence.tsv) et [f66r](https://github.com/Bystroushaak/lets_crack_voynich/blob/ff89720e94f0ff67c9a0e892654843b65585467e/data/f66r_sloupce.tsv). [James Tauber](https://voynich.jtauber.com/posts/bpe-structural-probe/) pour les regroupements fréquents et les [tables contrôlées](../research/2026-12-14-autour-des-tiges/TAUBER.json). L’emploi des relevés ne constitue pas une réplication générale de ces travaux.
- Les [témoins de lecture de la note](../research/2026-12-14-petite-note-f66r/METHODS.md) détaillent les éditions et contributions de CREMMA Medieval et CREMMA Medii Aevi. Les textes comparés comprennent aussi les [deux rédactions du Viandier](../research/2026-12-14-mots-entre-deux-livres/PROTOCOLE.md), les [données manuscrites CFRAMUZ](../research/2026-12-14-place-du-mot/METHODS.md) et les [trois textes de contrôle pour l’entropie](../research/2026-12-14-deux-bits/resultats/01-bits/sources.json).

## Études 102 à 108 du 14 décembre 2026

- [Témoin Z408](../research/2026-12-14-rotation-des-signes/resultats/01-temoins/sources.json) et [trois transcriptions et détails de f76v](../research/2026-12-14-rotation-des-signes/resultats/03-f76v/sources.json).
- [Reproductions des témoins de Munich et de f68v2](../research/2026-12-14-rose-des-vents/resultats/02-yale/sources.json) et [calendriers transcrits par Erik Drigsdahl](../research/2026-12-14-calendrier-syllabique/resultats/01-calendriers/inputs.csv).
- [Index des 2 691 chaînes normalisées](../research/2026-12-14-codes-et-passages/resultats/01-references/register.csv) et [procédure pour les références et les ajouts](../research/2026-12-14-codes-et-passages/METHODS.md).
- [Correspondance chiffrée étudiée par Daniel Bourdeau](https://cyphersolver.com/visconti1446.html) et [seize versions Git](../research/2026-12-14-messages-en-double/SOURCES.csv). Voir également les [reconstitutions de clés de Florence](https://doi.org/10.60600/YU/XKVOWE).
- [Michael Greshko, Naibbe](https://www.michaelgreshko.com/naibbe-cipher), [programme de référence](../voynich_20261028/controls/naibbe_cv_vc_reuse.py), [contrôles et empreintes](../research/2026-12-14-tables-inconnues/resultats/01-temoins/pins.json).

## Conservation des gros fichiers

Les fichiers source volumineux restent dans les dossiers et archives de ressources déjà livrés séparément. Les inventaires présents dans ce dépôt donnent leurs noms, tailles, empreintes et provenance. Les liens temporaires signés de transfert, les identifiants d'authentification et les outils internes de transfert ne font pas partie du dépôt.

## Études 109 à 112 du 14 décembre 2026

- [Dépêches milanaises et note éditoriale de dbourdeau](../research/2026-12-14-remplissage/RAPPORT.md), [table des faces exposée par Deborah Houlding et tables de Ptolémée](../research/2026-12-14-degres-et-astres/PROTOCOLE.md).
- [END, The Sky](https://end.rito.one/solved/sky.html), test 2, pour le rapprochement initial. [Zandbergen](https://voynich.nu/q20/index.html) pour la description du cahier et le total de 324 marques. [Photographies de Yale](../research/2026-12-14-rouge-et-lune/resultats/01-sources/images.csv) et [détails contrôlés](../research/2026-12-14-rouge-et-lune/verification.tsv).
- [Denys le Petit](https://www.ccel.org/ccel/pearse/morefathers/files/dionysius_exiguus_easter_01.htm), [Bède](https://www.uecf.net/books/bede-on-the-nature-of-things/chapter4.html) et [USNO](https://aa.usno.navy.mil/faq/jewish) pour les conventions de calcul du calendrier.
- [Alcuin](https://www.thelatinlibrary.com/alcuin/rhetorica.shtml) et [Thomas d’Aquin](https://www.thelatinlibrary.com/aquinas/q1.2.shtml), version The Latin Library collectée par CLTK. [Origine et transformation des coordonnées de Ryan Allen](../research/2026-12-14-deux-voix/METHODS.md).

## Études 113 à 115 du 14 décembre 2026

- [END, proposition astronomique](https://end.rito.one/solved/sky.html), [inventaire des positions](https://end.rito.one/solved/data/all_299_figures.json) et [table locale de Prague](https://end.rito.one/solved/data/prague_view.json). [Photos et lectures](../research/2026-12-14-cinq-figures/PHOTOS.md) et [détails d’éclipses](../research/2026-12-14-eclipse-et-legende/details.tsv) de Beinecke MS 408, Yale University Library.
- Moon Phases Table courtesy of Fred Espenak, www.Astropixels.com. [Calculs et tables](../research/2026-12-14-cinq-figures/sources.tsv) avec Astronomy Engine 2.1.19, [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/), [catalogues d’éclipses de la NASA, Fred Espenak et Jean Meeus](../research/2026-12-14-eclipse-et-legende/sources.tsv).
- [Macer, édition transcrite](../research/2026-11-18-opcheor-paralleles/latin/SOURCE.md) et [six images du MS.458, Wellcome Collection](../research/2026-12-14-herbier-en-vers/images.tsv). [Relevés et limites](../research/2026-12-14-herbier-en-vers/TEMOIN.md), [collation des cinq transcriptions](../research/2026-12-14-herbier-en-vers/resultats/06-collation/pairs.csv).

## Études 116 à 118 du 14 décembre 2026

- The Walters Art Museum, [W.73, f. 8r](https://www.thedigitalwalters.org/Data/WaltersManuscripts/W73/data/W.73/sap/W73_000017_sap.jpg), [texte castillan](https://filosofia.org/aut/001/secreto3.htm), [sources et empreintes](../research/2026-12-14-roue-des-qualites/sources.tsv).
- [Aldhelm, préface](https://theriddleages.bham.ac.uk/riddles/post/aldhelm-preface/), University of Birmingham, et [Sedulius](https://www.thelatinlibrary.com/sedulius.solis.html). [Éditions et contrôles](../research/2026-12-14-double-acrostiche/METHODS.md).
- [Hauer et Kondrak](https://aclanthology.org/Q16-1006/), [entretien dans Moment](https://momentmag.com/is-this-mysterious-language-hebrew/) et [discussion de Zandbergen](https://www.voynich.nu/misc/misc_01.html). [MiDRASH, BAV Ott.lat.2911, f. 113r](https://mssearch.midrash.eu/#ms=Ott.lat.2911&canvas=https%3A%2F%2Fdigi.vatlib.it%2Fiiif%2FMSS_Ott.lat.2911%2Fcanvas%2Fp0233). Open Scriptures Hebrew Bible et Sefaria, Maïmonide, Torat Emet 363. [Attributions et conditions](../research/2026-12-14-cle-hebraique/METHODS.md) et [inventaire avec vues de Yale](../research/2026-12-14-cle-hebraique/sources.csv).

## Études 119 et 120 des 14 et 15 décembre 2026

- [Rainer Hannig, Voynich-Hebräisch](https://www.rainer-hannig.com/voynich/), pp. 17–18 et 55. [Crédits et données de positionnement](../research/2026-12-14-barre-du-scribe/CREDITS.md), 83 fichiers de Yale et carte de Ryan Allen sous CC BY 4.0.
- [Hauer et Kondrak, section 5.3](https://aclanthology.org/Q16-1006.pdf#page=9), éditions IVTFF et textes hébreux de contrôle. [Références de l’étude 120](../research/2026-12-14-ordre-des-signes/SOURCES.md) et [quinze photographies de détail](../research/2026-12-14-ordre-des-signes/photos.csv).

## Études 121 et 122 du 15 décembre 2026

- [Hauer et Kondrak, p. 84](https://aclanthology.org/Q16-1006.pdf#page=10), Open Scriptures, Sefaria et éditions du manuscrit. [Fichiers et empreintes](../research/2026-12-15-cinq-mots/sources.csv).
- Skylar Knapp et Zora, [Voynich vs. scripture](https://github.com/sknapp1991/voynich-vs-scripture/tree/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb). Résultats et notes sous CC BY 4.0 selon les conditions du dépôt. Les simulations sont rejouées par une implémentation indépendante. Versions eBible, transcriptions IVTFF et scans de Yale. [Sources et empreintes](../research/2026-12-15-marques-doubles/sources.csv).

## Études 123 et 124 du 15 décembre 2026

[Knapp et Zora, tour 20](https://github.com/sknapp1991/voynich-vs-scripture/blob/3400038e63a4ce1f84e470e0969b9e9b8abfcdeb/NOTES.md#L235-L240). [Provenance et liens des contrôles](../research/2026-12-15-place-de-daiin/METHODS.md) de Celse, du Liber de coquina, de la Vulgate et du texte simulé. [Reddy et Knight, 2011](https://aclanthology.org/W11-1511/) et [Hauer et Kondrak, 2016](https://aclanthology.org/Q16-1006/). [Archive de Sravana Reddy](https://github.com/sravanareddy/deciphervoynich/tree/643b881b2937bae8193814d8ff5d6e99a48bf7c5), [empreintes des quatre fichiers](../research/2026-12-15-lettres-repetees/resultats/author_sources.csv), [transcriptions et détails des photos de Yale](../research/2026-12-15-lettres-repetees/METHODS.md).

## Étude 125 du 15 décembre 2026

[Code de Hauer et Kondrak, 2016](https://github.com/bmhauer/hk-langid/tree/e86ef47f79fef9a68438260436050a37e29d4c45), [SeedLing, Emerson et al., 2014](https://aclanthology.org/W14-2211/), [archive de Hauer et al., 2021](https://doi.org/10.5281/zenodo.4819086). Les [sources techniques](../research/2026-12-15-profils-de-repetition/METHODS.md) donnent les liens vers les archives et les empreintes. Les [éditions historiques](../research/2026-12-15-profils-de-repetition/resultats/books.csv) proviennent de Sefaria. Voir aussi la [question soulevée par René Zandbergen](https://voynich.nu/misc/misc_01.html).

## Étude 126 du 15 décembre 2026

[Neuf éditions supplémentaires de Sefaria](../research/2026-12-15-la-lettre-double/resultats/sources.csv), [transcriptions de Reddy et Knight](../research/2026-12-15-lettres-repetees/resultats/author_sources.csv), [table de Claston](https://www.voynich.nu/img/extra/v101a.jpg), [scans de Yale et références IVTFF](../research/2026-12-15-la-lettre-double/RAPPORT.md).

## Étude 127 du 15 décembre 2026

[Dix éditions de Sefaria](../research/2026-12-15-ordre-des-mots/editions.csv) dont neuf retenues, [quatorze références filtrées](../research/2026-12-15-ordre-des-mots/resultats/reference.csv), [transcription de Reddy et Knight](../research/2026-12-15-lettres-repetees/resultats/author_sources.csv). La [méthode](../research/2026-12-15-ordre-des-mots/METHODS.md) précise les différences avec la recherche de clé de 2016.

## Étude 128 du 15 décembre 2026

[Exemple de f108v à Yale](https://collections.library.yale.edu/iiif/2/1006265/535,123,1966,326/full/0/default.jpg), [quatre fichiers Reddy et Knight](../research/2026-12-15-lettres-repetees/resultats/author_sources.csv), IT et ZL. [Les dix lectures et les témoins chiffrés](../research/2026-12-15-signes-au-choix/METHODS.md) détaillent les recouvrements et la provenance des textes.

## Étude 129 du 15 décembre 2026

[*Tacuinum sanitatis*](https://medimanus.chs.harvard.edu/app/en/pharmantica/tacuinum_sanitatis), [Dorveaux chez Wellcome](https://wellcomecollection.org/works/qbfergkx), [Satyrion de l’imprimé latin](https://archive.org/download/BIUSante_pharma_res011020/page/n439_w1000.jpg), [*Macer*](../research/2026-11-18-opcheor-paralleles/latin/SOURCE.md), IT et ZL. [Sources, fenêtres et empreintes](../research/2026-12-15-formule-des-simples/METHODS.md).

## Étude 130 du 15 décembre 2026

[Lectures ATA et dossier des trois lieux](../research/2026-12-15-lecture-orak/RAPPORT.md), [éditions d’Okun, Tosun et Şimşek](../research/2026-12-15-lecture-orak/README130.md), [Özcan 2023](https://doi.org/10.32925/tday.2023.99), scans de Yale MS 408, carte de Ryan Allen, IT et ZL.

## Étude 131 du 15 décembre 2026

[Registre des photographies](../research/2026-12-15-encre-seule/inventory.csv), [source Allen](../research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/README.md), [Omniglot](https://github.com/brendenlake/omniglot/tree/057f034baf2ecb8530bc5710e5a23584d2a519cc), [détails et observations antérieures](../research/2026-12-15-encre-seule/RAPPORT.md).

## Étude 132 du 15 décembre 2026

[Showerhead, dépôt figé](https://github.com/dapmeupfam/voynich-lossy-generator/tree/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b), [versions et opérations réalisées](../research/2026-12-15-racines-et-table/METHODS.md), [scans de Yale](../research/2026-12-15-encre-seule/inventory.csv), [correction des probabilités simulées](https://doi.org/10.2202/1544-6115.1585).

## Étude 133 du 15 décembre 2026

[Torsten Timm, sources du générateur](https://github.com/TorstenTimm/SelfCitationTextgenerator/tree/a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7), [Gaskell et Bowern](https://ceur-ws.org/Vol-3313/paper4.pdf), [jeu de données](https://github.com/danielgaskell/voynich/tree/d076a7d081f35098fa405928239595afd2e75927), [versions et comparaisons](../research/2026-12-15-sens-de-copie/METHODS.md).

## Étude 134 du 15 décembre 2026

[J. K. Petersen, 2019](https://voynichportal.com/2019/04/19/maximizing-the-minims/), [Ryan Allen](https://ryanallen.com/voynich/glyph-map.html), [photos de Yale et empreintes](../research/2026-12-15-encre-seule/inventory.csv), [mesures](../research/2026-12-15-retour-de-plume/METHODS.md).

## Étude 135 du 15 décembre 2026

[Données de départ de l’étude 132](../research/2026-12-15-racines-et-table/resultats/middle_strata.csv), [critère choisi après observation](../research/2026-12-15-place-restante/PROTOCOLE.md) et [borne par permutation commune](../research/2026-12-15-place-restante/METHODS.md).

## Étude 136 du 15 décembre 2026

[Proposition originale](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/paper/voynich_lossy_generator.tex#L419-L440), [lectures CD, FG et GC](../research/2026-12-14-alphabet-de-ligne/SOURCES.csv), [détails Yale](../research/2026-12-15-deux-lectures/photos.csv) et [conventions](https://www.voynich.nu/extra/sp_transcr.html).

## Étude 137 du 15 décembre 2026

[Hypothèse de l’auteur](https://github.com/dapmeupfam/voynich-lossy-generator/blob/b07cd8d53b0ff0d60c830cd00723dfcbdd48620b/paper/voynich_lossy_generator.tex#L460-L472), [registre des propositions](../research/2026-11-18-noms-dans-les-notices/registre/GUIDE.md), [15 détails et vues de Yale](../research/2026-12-15-concept-et-rangee/photos.csv), [f9v selon Zandbergen](https://www.voynich.nu/q02/index.html) et [morphologie de la pensée sauvage](https://abiris.snv.jussieu.fr/herbier/Pensee_sauvage.html).

## Étude 138 du 15 décembre 2026

[Catalogue Purdue](https://tulip.hort.purdue.edu/herbalimages/index.php), [192 références illustrées](../research/2026-12-15-feuilles-et-ombelles/resultats/sources.csv), [Yale](../research/2026-12-15-feuilles-et-ombelles/resultats/yale.csv), [morphologie des stipules](https://plants.ces.ncsu.edu/plants/viola-tricolor/), [mandragore et légende](https://wellcomecollection.org/works/z4gfpapq).

## Étude 139 du 15 décembre 2026

[Extraits d’invention](../research/2026-12-15-atelier-de-copie/resultats/extraits.csv) de la transcription IT, [registre des faces](../research/2026-12-15-atelier-de-copie/resultats/faces.csv), [transcriptions IT et ZL](../voynich_20261028/data), [partition antérieure](../research/2026-12-12-initiales-masquees/resultats/01-inventaire/split.json).

## Étude 140 du 15 décembre 2026

[Deux lectures](../voynich_20261028/data) et [texte de contrôle de Pline](../voynich_20261028/controls/input/nathist_book16.txt), [portée des segments](../research/2026-12-15-dictee-des-blancs/resultats/segments.csv).

## Étude 141 du 15 décembre 2026

[Inventaire des 261 unités](../research/2026-11-18-paires-ingredients/notices/NOTE.md). Le [rapport](../research/2026-12-15-fin-des-recettes/RAPPORT.md) sépare les exemples historiques de Durham et Cambridge de l’exemple d’Oxford non identifié.

## Étude 142 du 15 décembre 2026

Les poids reportés dans le [tableau](../research/2026-12-15-poudres-et-mesures/poids.csv) proviennent des clichés des bibliothèques de l’Université de Pennsylvanie et de l’Université de Heidelberg. Les [méthodes](../research/2026-12-15-poudres-et-mesures/METHODS.md) décrivent les limites de cette lecture et le contrôle du folio de Yale.

## Étude 143 du 15 décembre 2026

[Notices et signes](../research/2026-12-15-astres-et-humeurs/sources.csv) · [Comparaisons historiques](../research/2026-12-15-astres-et-humeurs/comparaisons.csv) · [Catalogues, travaux, comptes et limites](../research/2026-12-15-astres-et-humeurs/HISTOIRE.md). Les annotations astrologiques sont des lectures de travail.

## Étude 144 du 15 décembre 2026

[Détails des images](../research/2026-12-15-main-et-encre/PHOTOS.md) · [Sources et crédits](../research/2026-12-15-main-et-encre/METHODS.md) · [Lisa Fagin Davis, conférence de 2022](https://ceur-ws.org/Vol-3313/keynote2.pdf).

## Étude 145 du 15 décembre 2026

[Crédits et sources](../research/2026-12-15-lettres-abregees/METHODS.md) · [BDD sur Zenodo](https://zenodo.org/records/16735498) · [Davis, section 5.1](https://ceur-ws.org/Vol-3313/keynote2.pdf#page=7) · [Scans et lignes](../research/2026-12-15-lettres-abregees/PHOTOS.md).

## Étude 146 du 15 décembre 2026

[Sources et accès](../research/2026-12-15-blanc-au-dessus/METHODS.md) · [Yale MS 408, 21 pages](../research/2026-12-15-blanc-au-dessus/resultats/pages.csv) · [Carte de Ryan Allen](https://ryanallen.com/voynich/glyph-map.html) · [Discussion Pelling et Hungerink](https://ciphermysteries.com/2020/08/29/the-mystery-of-the-single-leg-gallows) · [Davis, section 5.1](https://ceur-ws.org/Vol-3313/keynote2.pdf#page=7).

## Étude 147 du 15 décembre 2026

[Sources et accès](../research/2026-12-15-contrepartie/METHODS.md) · [Photographies de Yale](../research/2026-12-15-contrepartie/resultats/photographs.csv) · [Carte de Ryan Allen](https://ryanallen.com/voynich/glyph-map.html) · [Davis, section 5.1](https://ceur-ws.org/Vol-3313/keynote2.pdf#page=7) · [Pelling sur la suite ech](https://ciphermysteries.com/2026/12/02/the-voynich-manuscript-and-avoiding-eva-ech).

## Étude 148 du 15 décembre 2026

[Accès aux clichés](../research/2026-12-15-reclames/METHODS.md) · [IRHT](https://lemo.irht.cnrs.fr/45/enjeux-scientifiques.htm) · [Munich, Cgm 730](https://kdih.badw.de/datenbank/handschrift/87/1/8) · [Yale, MS 408](../research/2026-12-15-reclames/resultats/yale.csv) · [Zandbergen](https://www.voynich.nu/descr.html) · [Davis](https://manuscriptroadtrip.wordpress.com/2025/01/19/voynich-codicology/).

## Étude 149 du 15 décembre 2026

[Stolfi sur 8v](https://ic.unicamp.br/~stolfi/voynich/Notes/040/html/f8v.htm) · [Notice sur 24v](https://simoneresearch.com/research/voynich/explorer/f24v/?w=f24v.3.w3) · [Discussion sur le 46v](https://ciphermysteries.com/2009/03/23/glen-claston-on-binding) · [Photographies et empreintes](../research/2026-12-15-au-bord-du-cahier/resultats/sources.csv).

## Étude 150 du 15 décembre 2026

[Zandbergen](https://www.voynich.nu/q13/index.html) · [Pelling](https://ciphermysteries.com/2009/06/18/q13-and-voynich-balneology-sources) · [Layfield et Davis](https://doi.org/10.4000/16k0a) · [Photos, relevés, lectures et sources](../research/2026-12-15-les-deux-moities/METHODS.md).

## Étude 151 du 15 décembre 2026

[Jorge Stolfi, observation publiée en 2025](https://www.voynich.ninja/showthread.php?mode=threaded&pid=71368&tid=4955) · [111 clichés de Yale](../research/2026-12-15-empreintes-en-miroir/resultats/sources.csv) · [Procédure et seuils](../research/2026-12-15-empreintes-en-miroir/METHODS.md).

## Étude 152 du 15 décembre 2026

[René Zandbergen, description du 78v](https://www.voynich.nu/q13/index.html#f78v) · [Scans](../research/2026-12-15-entre-les-lignes/resultats/pages.csv) · [Éditions et carte](../research/2026-12-15-entre-les-lignes/METHODS.md).

## Étude 153 du 15 décembre 2026

[Deux transcriptions, rapprochements antérieurs, exemple de renvoi à Leyde et clichés des deux pages](../research/2026-12-15-dix-figures/METHODS.md) · [Macer latin et attribution](../research/2026-11-18-opcheor-paralleles/latin/SOURCE.md) · [Coûts et fiscalité, Booton et Park](../research/2026-12-15-astres-et-humeurs/HISTOIRE.md).

## Étude 154 du 15 décembre 2026

[Éditions, clichés, repérage spatial et figure XX de Raban Maur](../research/2026-12-15-le-compte-des-lignes/METHODS.md) · [Reg. lat. 124, f. 27v](https://digi.vatlib.it/view/MSS_Reg.lat.124/0062) · [Folio 28r](https://digi.vatlib.it/view/MSS_Reg.lat.124/0063) · [Sources de l’animation](../research/2026-12-15-le-compte-des-lignes/film/README.md).

## Étude 155 du 15 décembre 2026

[PR 7, marceloadryao](https://github.com/alxbouchard/voynich-research/pull/7) · [Version lue](https://github.com/marceloadryao/voynich-research/tree/5b9e144456b4824b73abcdbbaae1c030723c4e9e/research/2026-12-14-distributional-grammar-audit) · [Données et méthode](../research/2026-12-15-fins-de-ligne/METHODS.md).

## Études 156 et 157 du 15 décembre 2026

[Project Voynich, état étudié](https://github.com/MisterQokedy/project-voynich/tree/43e5e04d2db3498185b21b2667a50c82856d7b90) · [Comparaison E.3](https://github.com/MisterQokedy/project-voynich/blob/43e5e04d2db3498185b21b2667a50c82856d7b90/paper/src/appendix.md#L757-L767) · [Périmètre de la réplication](../research/2026-12-15-formes-et-legendes/METHODS.md) · [Géométrie des figures](../research/2026-12-14-degres-et-astres/resultats/01-tables/blocks.csv) · [Lectures](../research/2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv) · [Détail de f72v3, Yale](https://collections.library.yale.edu/iiif/2/1006204/1080,1260,960,1130/full/90/default.jpg).

[Marci à Kircher, MS 408A, recto](https://collections.library.yale.edu/iiif/2/1170955/full/1500,/0/default.jpg) · [Catalogue de Yale, supplément A](https://pre1600ms.beinecke.library.yale.edu/docs/pre1600.ms408.HTM) · [Correspondance](https://www.voynich.nu/letters.html) · [Wiegers sur les livres de plomb](https://doi.org/10.1111/1467-9809.12908) · [Pièces et limites des rapprochements](../research/2026-12-15-deux-couronnes/LIVRE_ET_INTERPRETE.md).
