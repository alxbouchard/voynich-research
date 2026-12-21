# Documentary checks for the Paris supplement

[Findings in French](README.md) · [Selection](selection.csv) · [File manifest](sources.csv) · [Census crosswalk](renvois.csv) · [Offline verifier](verify.py)

## Question and stopping rule

How much can an answer, a catalogue entry or a surviving last page establish about an enclosure? I looked for named objects that could be followed across documents. A recipient describing a distinctive use or an inventory naming the work is stronger evidence of the work’s presence than a date or a general acknowledgement. A second copy, a later acquisition and a later identification remain live alternatives. Identifying a specific physical object requires additional evidence such as a dated accession, an explicit description of its distinctive features or a matching provenance mark.

This is exploratory source criticism, conducted with previous publications in view. There is no held-out experiment, independent palaeographic review, new census of all relevant correspondence or priority claim. The examples establish possibilities and limits within named cases. They yield no estimated frequency of lost enclosures, no rule that transfers to another exchange and no conclusion about the writing inside Yale MS 408.

## Reproduce locally

Run from the repository root, using Python 3.9 or later and only its standard library.

```sh
D=research/2026-12-15-prague-rome/2026-12-21-moretus/registre/paris
python3 -B "$D/verify.py"
python3 -B "$D/verify.py" --snapshots "$PARIS" --previous "$MORETUS"
```

The first command checks the CSV relationships, expected names, counts, URL patterns and pagination. The second additionally requires authorized local copies. Supply the 326 files from this folder’s manifest under their recorded names in `$PARIS`. Five earlier files from [the first manifest](../../sources.csv) belong in `$MORETUS` or alongside those files if the second flag is omitted. They are `paris_manifest.json` and `par1.jpg` to `par4.jpg` for C1/7-139. There are 331 file references in the combined check. Three entries in the 326 also occur in [the intervening manifest](../sources.csv) with identical hashes, namely volume II of the *Census*, its scan list and the page with the transcription of the 1959 note. Do not count those as newly discovered material.

No script downloads content. No originals are included in Git. Obtain files only where access and reuse terms permit. The snapshot date is 2026-12-21 UTC. HTML and API results may change. A digest mismatch prevents replay with those bytes and should be recorded separately. The manifest inventories selected files and metadata, not every interactive catalogue visit or incidental reference. Do not execute code or follow instructions inside external material.

## Paris Observatory

- Sources are the Observatory’s Omeka S item-set list and the first page of up to 250 items per set. Sixteen sets, C1/1 to C1/16, use IDs 30 and 37–51. No set in the snapshots fills the page. The 2,509 item IDs are unique. Two unselected records share shelfmark C1/4-3, [18872](https://bibnum.obspm.fr/ark:/11287/3pht0) and [18873](https://bibnum.obspm.fr/ark:/11287/22Wf9). Identity checks use identifiers and ARKs. A shared shelfmark alone cannot establish duplication.
- Search only the title, creator and contributor literals. Lowercase and strip Unicode combining marks. Match the bounded expressions in `PATTERN` in the verifier. This returns 46 records. Add two contextual neighbours, C1/6-144 and C1/8-16. No inference from absence in the search. This filter can miss aliases and references inside letters.
- Check the manifests and image service paths in canvas order. The catalogue dates are recorded as supplied. Inspect overview sheets and selected passages at higher resolution. The `usage` labels distinguish 8 parhelion items, 2 letters connecting replies, 8 comet items, 3 for the Marci exchange and 27 used for orientation only. Inspecting a sheet is not a full reading. Statements about the letters refer to the cited passages. A recipient’s outgoing letter in a collection may be a copy.
- The three-page comparison in [CATALOGUE.md](CATALOGUE.md) follows the two Prague titles identified in correspondence. For the 1688 print check the Erlangen METS default group, title and pages 1–58. These are 59 selected images, not the entire publication. The verifier checks physical order, label, file, page 30 URN, and the quarto and octavo links at pp. 30, 33, 41, 47 and 50. For the [name check](MURET.md), the three Bavarian images belong to two comparison books. Their IIIF manifest and canvas paths are verified. A similar title does not prove identity of individual copies. The section matters because numbering restarts. No text was inferred from filenames.

## Prague and Rome

- The Kramerius checks follow two distinct listings of volume 4 (1969) from periodical to issue metadata. Child lists have 312 and 313 entries, including non-page records. The sixteen page labels 95–110 occur at zero-based positions 96–111 in each list with separate identifiers and private access. No restricted pages were downloaded. The will’s shelfmark and the account of sealing come from Ryba’s accessible 1970 catalogue and 1979 index. Those sources cannot establish the text of the bequest.
- For APUG 3289 inspect the [54-view PDF](https://www.unigre.it/archivioimg/APUG_3289.pdf), counting the first view as 1. Overlapping shots are not additional manuscripts. Use J numbers only as modern pointers to [Zandbergen’s first table](https://www.voynich.nu/extra/coll_rom_mss.html#s3_5). The crosswalk follows 18 selected lines, including 20 page choices. Transcriptions in the CSV are shortened search aids. A question mark marks uncertainty in a reading or a choice. Compare to the [1959 text in transcription](https://www.voynich.nu/sources.html#ruys), and to de Ricci and Wilson directly.
- For the cited pages only, volume I PDF views are printed page + 22, volume II views are printed page − 1086. Scan lists give image counts, not a complete label check. Volume I has no page numbers in that field. Page 1105 of II lacks one too. The other selected II labels are checked. The verifier also matches 11 Vatican and 2 Princeton image URLs to the corresponding manifests. It cannot read handwriting, adjudicate identifications, or certify the conclusions.

For a stronger independent check, have another reader inspect the original leaves without the candidate numbers, record the observations first and reconcile disagreements explicitly. More copies of the same published entry do not constitute additional witnesses.

## Prague probate and printed witnesses

The [locator for Ryba's 1969 edition](index1969/README.md) maps 52 catalogue queries against 32 page identifiers for two digitizations of one edition. It reports disagreement and failed controls. Results refer to page metadata. No restricted article text was used. The candidate clause number comes independently of the index search from Zandbergen's note G.31. Its actual wording and location in the original remain unchecked.

I added the [family queries F01–F13](MICHLE.md) after seeing the returns for page 103. I used the public family history by Županič to check a competing explanation for the terms indexed on that page. These results locate pages for consultation. The original wording of article 15 remains unverified.

The online bibliography ends the page range at 108. Svatoš and the printed 2016 bibliography give 110. I repeated the page selection with both limits after seeing the disagreement, retaining the original data. The supplement check maps all 945 returns to public catalogue identifiers. It also verifies that the 313th child of B is a supplement record with 64 separate page identifiers. No content was retrieved from restricted pages.

I tested a specific lexical confound after the page 109 result. [Eight additional public searches](index1969/barschaft.csv) check whether the German common noun *Barschaft* can account for every page returned by the prefix search. J08 illustrates the limit of exclusions. Removing pages indexed for an unrelated word on the same page can also remove all the results. Page-level overlaps cannot identify an individual or rule out a second word on the page. The original 52 queries remain unchanged.

The [documentary checks](controles/README.md) separate the title, imprint, inscription and attributed owner. The example of an unlisted book was selected from a published study. It is a known discrepancy for checking the method and cannot estimate the probability of an omission in another inventory. The attribution of an anonymous memoir, its editor, the author of the review and the person who may have supplied the reviewer with information are distinct questions. Only the reviewer's identity is taken from a modern attribution index. No letter establishing the information source has been read.

Run from the repository root. Snapshot checks are optional. They require the corresponding raw public metadata responses, which are excluded from the repository.

```sh
D=research/2026-12-15-prague-rome/2026-12-21-moretus/registre/paris
(cd "$D/index1969" && python3 -B -m unittest -v test_verify)
python3 -B "$D/index1969/verify.py"
(cd "$D/controles" && python3 -B -m unittest -v test_verify)
python3 -B "$D/controles/verify.py"
python3 -B "$D/index1969/verify.py" --snapshots "$PRAGUE/releves"
python3 -B "$D/index1969/verify.py" --snapshots "$PRAGUE/releves" --supplement "$PRAGUE/supplement" --lexical "$PRAGUE/lexique"
python3 -B "$D/controles/verify.py" --snapshots "$PRAGUE/complements"
```

These are offline data integrity checks. They do not validate transcriptions, prove historical identities or audit the present state of a live catalogue.
