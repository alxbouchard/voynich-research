# Five unlocated clues in 72 groups

[French report](RAPPORT.md) · [Protocol](PROTOCOLE.md) · [Additional matched control](ETALON.md) · [Source inventory](sources.csv)

## Scope

The [2016 article](https://aclanthology.org/Q16-1006.pdf#page=10) mentions Hebrew outputs from a unigram run. It does not publish alignment coordinates or assert that its first-line experiment shares that run's key. The printed forms were checked visually, omitting only the shin dot in the fifth example. The [2018 wording](https://momentmag.com/is-this-mysterious-language-hebrew/) and the four 27-form partial keys come from [study 118](../2026-12-14-cle-hebraique/METHODS.md). This tests necessary conditions of a literal shared reading. It neither re-runs their optimizer nor estimates the language. The designation of `*` as a character is consistent with [Reddy and Knight `2](https://aclanthology.org/W11-1511.pdf#page=2). The precise preprocessing of the 72 groups remains unknown.

## Counting

Use each word as an unordered multiset. Every clue happens to contain different letters, and no two clues have equal multisets. A group with a repeated visible sign cannot encode one of them under any fixed single-valued substitution. A position is one whitespace or explicit delimiter rank in the input table, numbered from one. Parse the numbered records of `voynich.now` per study 118, trim the terminal commas of f1r.18, and test the bracket options registered in the protocol. CD uses paragraph or paragraph-tail records, splitting at dots, commas and layout interruptions. For the 72-group diagnostic f1r both files agree if the initial group of line four is `2OM`.

1. In [solve121.py](solve121.py), enumerate placements by classes of equal bags. Assign letters to every new visible sign of a candidate group by permuting the remaining letters. Only assignments consistent across clues survive. For an injection, the value of a previously used sign cannot be recycled by another one. For free holes, a missing sign may be any residual letter, including one already used by a visible sign elsewhere. Each completion is counted once on visible signs, never once per invented sign name. Distinct positional choices of a repeated class use a falling factorial on its multiplicity. In the diagnostic allowing homophones only one witness is required. The projection to the 2018 keys uses only the injective convention.
2. In [certificate121.py](certificate121.py), try the groups for the five clues in the order 3, 4, 2, 5, 1. For every sign form a binary vector of memberships in the chosen groups. The multiset of these vectors must equal that for the corresponding Hebrew letters. Equality is sufficient by pairing equal vectors. There are two permutations within one pair of identical letter profiles. Each assignment of bags to clues fixes the groups reached by a complete local key. Different bag assignments therefore cannot repeat a key in the injective, no-hole case. [Audit](resultats/audit.csv) on all twenty literal and clean rows. Free holes are checked separately by the brute force small cases.
3. Report a rank only if all positional choices agree on it. A partial prediction in unseen groups must have **every** observed sign mapped in all solutions with the same resulting letter bag. Skip unreadable groups, taught bags, and repeated cipher bags. No language model, word lookup or prior spelling preference is used. A tally of word bags does not include letter order.
4. [check121.py](check121.py) exhausts all tables on 70 small inputs under six settings, including a repeated ambiguous bag whose two occurrences must occupy different ranks. Thirty planted examples and thirty contradictions check the actual hypergraph. The 2018 extension assumes unchanged input symbols across studies. In the main literal case the disagreement on `9` is sufficient.

## Controls and data

For each complete block, CPython's `random.Random` is seeded by `1211512-book-index` with `book` equal to `Deot` or `Gen`, one-based index. Draw eligible locations without replacement in listed length order, then a random permutation of 22 letters and an anagram per word. The true tuple is never submitted to the solver. False hints use a randomly chosen position in the list and one token of another complete block whose letter bag is absent. [control121.py](control121.py) reports the 140 eligible blocks, [three omissions](resultats/skipped.json), and positions inside each 144-word block. The first 14,400 words of Genesis were previously available as lexical material. The [additional matched placements](plant121.py) replace five same-length groups independently under the seed `1211512/plant/book/index`. They re-use the texts and preserve naturally occurring duplicates, so rates are descriptive. The false word in the additional control is synthetic. No hypothesis tests on independent trials are claimed. Inspection of the Voynich pages predates this protocol.

The [WLC](https://github.com/openscriptures/morphhb/tree/db6c5c9b46b8f39346f10915ddb1a70dcd429901) text is public domain with Open Scriptures morphology under CC BY 4.0. The [Mishneh Torah, Human Dispositions](https://www.sefaria.org/Mishneh_Torah%2C_Human_Dispositions.4?lang=bi) edition Torat Emet 363 is identified as CC BY-NC by Sefaria. Remove small tags, Hebrew points and cantillation per the expression in the script, retain textual content and collapse final forms. Extract Hebrew letter runs, separately per section for Deot, per word for WLC. No edition, scan or PDF is redistributed. Study 118 pins the Currier files. [IVTFF](https://www.voynich.nu/transcr.html) credits include P. Currier, M. D'Imperio, R. Zandbergen, G. Landini, T. Takahashi, G. Claston and contributors.

## Reproduction

From a clean working copy with CPython 3.14.6 and assertions on, set `HEBREU` to the directory containing `voynich.now`, `oshb.zip` and `deot.json` from [sources.csv](sources.csv). Set `PLACE_91` to the folder containing `CD2a-n.txt`. The checked-in keys of study 118 are an input. Yale captures and GC are for the separate [visual review](PHOTOS.md). The following regenerates the complete tables in place without downloads.

```sh
set -e
for step in check121 control121 plant121 herbal121 certificate121
do
    python3 -B "$step.py"
done
```
