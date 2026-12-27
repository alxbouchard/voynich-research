# Round 20 · Does the pipe fill the pool or empty it?

**Decision.** Stop before any new examination of the Voynich. The two series recovered 3/5 and 2/5 of the true descriptions. Both accepted the very same reversed connection when the true description was missing. This failure concerns a procedure for reading hydraulic arrangements. It is not evidence for or against a particular town, purpose or language.

## Question and prior exposure

The [two proposals in issue 65](https://github.com/alxbouchard/voynich-research/issues/65#issuecomment-8104447677) concern the identification of baths at Petriolo. They helped motivate the study, as did a previously known Voynich illustration. Neither Petriolo nor that illustration is an unseen control. The [prior round](https://github.com/alxbouchard/voynich-research/tree/fd3470101f97248be2953c75b204710ff9971118/research/2026-12-26-round-19) had insufficient long, unambiguous water paths for the proposed endpoint prediction. This round instead asks whether an anonymous plan and four short descriptions suffice to identify a facility through one characteristic hydraulic relation and a separate feature of use or operation. A count of vessels and people serves as the baseline. The deliberately missing answer tests the risk of forcing an identification.

## What the historical evidence supports

The [source-by-source assessment](PETRIOLO.md) and [sixteen comparisons](GRILLE.md) include navigation links and page numbers. The researcher knew both proposed models before checking them. A contemporary name and an earlier arrangement cannot be joined just because their attributes are compatible.

| Claim | Status and reason |
|---|---|
| Water from Petrioli and Ferro reaches Militum | Supported by [Baverio n278](https://archive.org/details/consiliamedica00bavegoog/page/n278/mode/1up) and [n275](https://archive.org/details/consiliamedica00bavegoog/page/n275/mode/1up). No particular number of visible pipes follows. Reversing both arrivals into departures only would contradict this passage. |
| Rodolfo's covered bath discharges to a less hot, uncovered bath | Supported by [Savonarola, 23r](https://archive.org/details/bub_gb_J610q6q8nE0C/page/n74/mode/1up). A separate pair occurs at the three showers, continuing onto [23v](https://archive.org/details/bub_gb_J610q6q8nE0C/page/n75/mode/1up). |
| A. Covered bath = Militum, outlet = another unnamed bath | Both identifications and the additional outflow from Militum are undetermined. A description of the water's composition is not a unique place name. |
| B. Covered bath = Ferro, open bath = Militum | Both identities are undetermined. Ferro → Militum is attested in Baverio. That it is the same transfer described by Savonarola remains undetermined. The 1457 vault over Ferro makes the suggestion possible without identifying Rodolfo. |
| Continuity of the installation and normal flow in 1457 | Undetermined. [Bartolo's account](https://archive.org/details/bollettinosenes02artigoog/page/n274/mode/1up) reports an exceptional flood. Loss of water, especially at Ferro, had already been [reported in 1439](https://books.openedition.org/efr/310#ftn133). That report supplies neither a calibrated flow nor a unique cause. |

Pinelli's attribution to Rodolfo refers back to Savonarola. The mild preparatory bath described by Bacci is difficult to reconcile with a single continuously very hot pool. Unchanged identity and conditions are unproved. The [1716 description](https://archive.org/details/bub_gb_p1OHCqD7ZpcC/page/n25/mode/1up) separates three uses of a partitioned hall and describes supply to several baths. Room order does not give serial water flow. A 1447 house near Ferro, the tax lease in 1458 and two mentions of a person called Bindo do not identify the necessary hydraulic connection. A dated record identifying the covered bath and its ordinary outlet, or stating the roof and normal outlet of Militum at the relevant time, would discriminate better.

## Sampling and the limits of the validation

[Protocol](PROTOCOLE.md), local Git commit 88c8321 before the survey, [worked historical example](PETRIOLO.md) at 50bc9cf, [fixed choices](fiches.json), scripts and image hashes at 746c26a before randomization, [permutation](tirage.json) at 2d028c5 before the readings, [readings](lectures.json) at 8a031ae before tallying. Git history records local ordering. Nothing was publicly preregistered. The facilitator saw the answer key. There was no independent audit of which cases to admit. No cases were dropped or replaced after randomization.

The convenience search found ten assessable **plans**, not ten comparable medieval narrative scenes. The [site register](TEMOINS.md) distinguishes figure, text and evidence of the reference state. Selection was by normalized country, locality and figure among eligible cases examined, one card per installation, grouping details and phases. Correcting a mismatch between headings and figure captions changed the working list before it was locked. Seven sites share Bouet's graphical conventions. Site-specific physical evidence was used where available, sometimes as reported by the same author who redrew the plan. Barèges uses a contemporary legend. These standards are external to the readers. They are not ten independent documentary lineages. See [sampling limitations](TRI.md). The validation requested for transfer to a figurative manuscript was therefore unavailable even apart from the numerical failure.

The [input table](sources.csv) gives URLs and SHA-256 fingerprints. [Masking code](cartes.py) crops and covers inscriptions, preserves orientation and aspect, converts to greyscale, and fits each card on a 1500 × 1260 canvas. Where a second view is shown, it depicts the same site. Original arrows, surviving line weight, printing style, resolution and crop geometry may affect results. No hydraulic signs were added. Figures are not redistributed.

## Trial procedure

Each positive card used a correct description, two similar real alternatives and a constructed alternative reversing a documented direction. The latter retained or borrowed a plausible secondary feature. Five cards replaced the correct option with another real alternative. All 40 texts shown were in French. The real descriptions may recur. No reader saw any other card, the key, the quota or the other reader. Python 3.13.12 random.Random(2026122620) sampled five indices without replacement, permuted choices within each site, then permuted the ten lots. No redraw.

Two series, Azur and Ocre, comprise **twenty separately initialized agent contexts** of the same model, one per card and series. No human reader or independent model family. [Instructions](LECTEURS.md) were fixed before assigning cases. First turn, view the anonymous PNG only and record observations and uncertainty without any answers. Second turn in the same context, receive the four texts with no further tools. Choose A–D only with a distinctive link and an independently supported operating or access feature, no contradiction and a unique match. Abstain explicitly (X) if the decisive direction is ambiguous. Record the explanations without voting, retrying, or recoding a noncompliant choice. No reader reported prior recognition. This does not establish absence from training data. A correct choice counts as returned, even if the explanation is debatable.

The baseline uses view counts and text counts fixed in [fiches.json](fiches.json). For each dimension available in the view and all four answers, add |x−y| / max(x, y, 1). Split a point equally between all minimum-distance options. All person counts are zero. In present-card order the correct credits were 1/4, 1/4, 1/2, 1/4 and 1/2. Their sum is 7/4. No extra point is awarded for withholding an answer on a missing card. No population-level significance claim was planned or is made.

## Decision and failure analysis

| Gate | Required from each series | Azur | Ocre |
|---|---:|---:|---:|
| Recovery with correct option present | ≥ 4/5 | 3/5 | 2/5 |
| Strict improvement over counts | > 1.75/5 | Yes | Yes |
| Abstention when missing | 5/5 | 4/5 | 4/5 |
| Constructed options selected | 0/10 | 1/10 | 1/10 |

Both series matched Taposiris Magna and Chassenon. Both plans include explicit arrows. Only Azur selected the correct option at Bliesbruck. The small arrow on the oblique drain is easy to miss. Both series abstained at Stahl and Khenchela. The two failures on missing descriptions occurred on the same installation and are also the two selections of an inversion. **Do not count these as four independent errors.** Nine of ten decisions agreed, including the same false attribution at Wasserliesch (L08). Each explanation says the water direction is unclear, then accepts a filling pipe because of the transverse connection and opposite entrance. [Bouet §§1286–1287](https://books.openedition.org/editionscnrs/47227#para-1286) describes the cold pool's outlet entering the sewer near its base. The 6.88% gradient is that of the sewer in the room. The [1987 report](https://doi.org/10.11588/tz.1987.1.107569) was identified by metadata but its original pages were not retrieved.

**Post hoc diagnostic.** The overlap of word sets divided by their union was calculated for each of the six pairs of options per card. The largest overlap in each positive lot is the pair containing the correct and the reversed descriptions. These five maxima (0.348–0.564) exceed every negative maximum (0.216–0.282). Knowing the quota would let a reader with all texts sort this particular set into present and missing lots without a single image. It does not select the right direction. The readers were isolated and their actual use of this cue is unknown. No credit was changed. This diagnostic was not prespecified. It cautions against interpreting the numerical gain as an effect of visual understanding.

## Reproduction

Run these commands from this directory. Only the optional rebuilding of image cards requires 11 authorized source files and Pillow 12.2.0. The archived observations cannot be recreated by deterministic code. Rescoring them and creating new blinded observations are distinct tasks.

```sh
python3 -B verifier.py
python3 -B test_evaluer.py
python3 -B evaluer.py
python3 -B tirer.py | diff -u tirage.json -
python3 -B audit_textes.py | diff -u audit_textes.csv -
```

For the optional image step see [SOURCES.md](SOURCES.md). Any further replication should use fresh sites, independent readers, equally close competing text pairs in both types of lot, and material comparable in medium. The exposed examples cannot be made unseen by shuffling them. No new Voynich scan, score or site attribution was produced.
