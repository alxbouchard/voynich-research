# R15 · Sources, credits and access

**Retrieved on 22 December 2026.** The [file register](data/manifest.csv) is the primary source inventory. For every candidate it records the source ID, collection, acquisition status, local filename, bytes, SHA-256, public URL, shelfmark or title, supplied date when captured, credit and description. A blank field indicates information absent from this register. Consult the original record for full attribution. The [inventory](data/inventory.csv) lists each of the 106 successfully retrieved records whether or not it yielded a passage. No shelfmark count is a claim about independent historical trials.

The public package contains the project’s code, decisions, compact numerical features, metadata, location references and commentary. Complete transcriptions, scans, source XML, Word files, full reading cards and fonts are excluded. The originating institutions and contributors retain their respective rights. Read the current record and terms for any further use. See [reconstruction instructions](METHODS_EN.md#optional-reconstruction-from-the-historical-transcriptions).

## G · CoReMA, University of Graz

[Cooking Recipes of the Middle Ages](https://gams.uni-graz.at/context:corema) · [Annotation guidelines](https://gams.uni-graz.at/o:corema.semanticdec) · [Index used to find the sources](https://gams.uni-graz.at/corema/data/results/recipeindex.json?v=2026-10-09.2)

GAMS, ZIM-ACDH, Universität Graz. Project principal Helmut W. Klug. Individual manuscript and editorial credits appear in the source headers and register, including Astrid Böhm. The 29 XML files were retrieved from the corresponding TEI_SOURCE records. Fifteen had instruction elements. The strict sample contains B3, Wo1, Wo3, Wo7, Wo9 and Wo10. B2 and Wo8 were reserved for development. Comparable items include culinary material, providing a check beyond medical recipes. The selection cannot establish a medical genre.

The files record language-model involvement in their editorial histories. This does not identify exactly which decisions were automated for each selected entry. Title keys and structural annotations are fallible. See, for example, [Berlin Ms. germ. qu. 1023, B3](https://gams.uni-graz.at/o:corema.b3.recipes/TEI_SOURCE). The project transforms instruction runs into case-folded local equality counts, recording comparisons and aggregate results. The source header distinguishes [CC BY 4.0 text](https://creativecommons.org/licenses/by/4.0/) from facsimile terms. No facsimiles are included.

## C1 and C2 · Cambridge University Library and partner colleges

[Curious Cures project summary](https://www.lib.cam.ac.uk/stories/curious-cures-completed) · [Earlier collection article](https://stories.libraries.cam.ac.uk/curious-cures/) · [Emmanuel College 95](https://cudl.lib.cam.ac.uk/view/MS-EMMANUEL-COLLEGE-00095/1)

Curious Cures in Cambridge Libraries, Cambridge University Library and participating institutions, Wellcome, James Freeman and the contributors identified by each record. C1 takes the 26 shelfmarks identified through the project article. C2 adds Dd.3.52, Gg.5.35, Gonville and Caius 336/725 and Emmanuel 95. The survey covers these records only. Two selected TEI endpoints returned HTTP 500 on repeated attempts, `MS-JESUS-Q-D-00001` and `MS-MAGDALENE-PEPYS-00911`. We drew no inference about their actual contents.

The 28 accessible files include catalogue descriptions and embedded transcripts. The 111 item-level notes matching transcription language are search hits. They are not 111 eligible sequences. The two machine-readable series taken forward are documented below.

- [University Library MS Add. 9308](https://medieval.lib.cam.ac.uk/catalogue/University%20Library/MS-ADD-09308) · [TEI record](https://services.cudl.lib.cam.ac.uk/v1/metadata/tei/MS-ADD-09308/). The record dates the book to the late 14th or early 15th century. Body text and folio breaks give the locators. The English sample search was restricted to 1r–89r. Of 242 candidate segments, the parser retained 208, excluding 14 charms, four list segments, three uncertain conditions or subjects, seven ambiguous extents or headings and six unclear starts. The 51 “Also” cues in this region are leads. Other cues are explicit in [english.py](english.py). For the rose oil example see [18r](https://cudl.lib.cam.ac.uk/view/MS-ADD-09308/49) and [18v](https://cudl.lib.cam.ac.uk/view/MS-ADD-09308/50). At [42v](https://cudl.lib.cam.ac.uk/view/MS-ADD-09308/98) the proposed next plaster was understood by both readers as a continuation. Neither reader confirmed a new alternative there. The viewer links use TEI surface numbers. The observations were made from transcription, without new visual inspection.
- [University Library MS Add. 2994](https://medieval.lib.cam.ac.uk/catalogue/University%20Library/MS-ADD-02994) · [TEI record](https://services.cudl.lib.cam.ac.uk/v1/metadata/tei/MS-ADD-02994/). A catalogue note in `msItem` 24.2 contains 15 entries at ff. 205v–206v. The initial division after the thirteenth entry treated different terms for gout or bone pain as an N candidate. The catalogue explicitly raises synonymy and both readers marked the comparison U. Its one matched set is excluded from the strict evaluation. [All adjacent pairs](results/add2994_all.csv) use overlapping entries and leave only the focal pair and matching phrases out of the local background. The N proposal and the other automatic groupings remain visible as hypotheses.

Cambridge headers distinguish downloaded images, metadata and other content. Add. 9308 includes [CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/), [CC BY-NC-ND 3.0](https://creativecommons.org/licenses/by-nc-nd/3.0/) and a separate CC BY-NC 4.0 statement. Do not infer a single license for the entire collection. The package links back to the records.

## F · Folger Shakespeare Library

[Recipe book list and individual credits](https://folgerpedia.folger.edu/Recipe_books_at_the_Folger_Shakespeare_Library) · [Collection background](https://folgerpedia.folger.edu/About_our_recipe_books)

Credit the Folger Shakespeare Library, individual collections, transcribers, students, docents, Shakespeare’s World volunteers and EMROC participants as indicated in the records. The individual credits in the register are abbreviated. No blanket reuse license is implied.

The page yielded 51 DOCX references, including one invitation without a file and a repeated link for Y.d.77. We took 49 unique files. Only the text stream in `word/document.xml` was parsed. Eleven books yielded 63 heading-pattern hits. Of those, 60 supplied candidate ranges. Three were an index entry, an item with an uncertain preceding boundary and multiple uses, and a narrative observation. Nine volumes supplied matched candidates. Seven remained in the strict evaluation, E.a.1, E.a.5, V.a.425, V.a.452, V.a.619, V.b.363 and W.a.283. This later group includes 18th-century material. A DOCX paragraph is frequently a line. It does not automatically correspond to one recipe or to a physical manuscript paragraph.

## Inspiration and earlier positions

[Oxford, Bodleian Library, Rawlinson c. 299, f. 3v, discussed in Medical History](https://www.cambridge.org/core/journals/medical-history/article/evidence-for-the-continued-use-of-medieval-medical-prescriptions-in-the-sixteenth-century-a-fifteenthcentury-remedy-book-and-its-later-owner/95663D54A46819495D78EE9BF7FC88EA) suggested the question and was excluded from testing. No separate documentary test of the Oxford example is claimed.

The [planning note](planning/PROPOSITION.md) and [location count](planning/positions.csv) adapt the earlier project studies 112 and 146 and the [Ryan Allen glyph map](https://ryanallen.com/voynich/glyph-map.html), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), for a count of eligible positions. See [original project credits and methods](https://github.com/alxbouchard/voynich-research/blob/5f08d2096800fe3383b8330820c34da81a54c4ab/research/2026-12-22-conventions/METHODS.md). Beinecke Rare Book and Manuscript Library, Yale University, MS 408. The optional [inventory code](planning/inventaire.py) checks three pinned earlier files at the [PR 45 revision](https://github.com/alxbouchard/voynich-research/tree/5f08d2096800fe3383b8330820c34da81a54c4ab). The statistical replay does not depend on that checkout.

## Discovery record

Page hashes document the files used to discover the sample. These pages can change independently of the scoring data. They are unnecessary for the offline verification. The TEI and DOCX hashes in the [manifest](data/manifest.csv) pin the actual extraction inputs.

| Resource | SHA-256 |
|---|---|
| Graz index linked above | `39f33c118958aa6cf6cb88036d4b9d313decffc29bbddb280bab587c61697580` |
| [Graz guidelines TEI](https://gams.uni-graz.at/o:corema.semanticdec/TEI_SOURCE) | `f8a1e6dd08c7ebfc0745bd401f8175787ee034178afaea2db6261f34f5aa58b3` |
| Cambridge completion article | `7547da472012393a9a4852c2348d56e0f651b9528c958b80f976a0f62c2ef83b` |
| Cambridge earlier article | `a17f0dcc623ba273ad5e7c38f366f5aa387b1cbce29946e5a9c173bc8eb01bbc` |
| Folger recipe book list | `ce5a1df582d1c2c8fcc55531fbf6ce4ad3d574742d74da093882764db89e4231` |
