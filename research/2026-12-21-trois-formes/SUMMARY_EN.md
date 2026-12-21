# After n, the o form accounts for most of the difference

**R7-oqo | MS 408 | 21 December 2026 UTC** | [French report](README.md) | [Procedure](METHODS_EN.md) | [Credits and sources](ORIGINS.md)

At [f116r.15](observed/sites.csv#L941-L942), `daiin.okeedy` and `al.keedy` occur a few places apart. At f80v.27 the order reverses, `pshol.kain` comes before `oltaiin.okain`. The dots mark group boundaries in the transcription. The words *after* and *before* here refer to the order of characters in the files.

A [reader's follow-up in issue 25](https://github.com/alxbouchard/voynich-research/issues/25#issuecomment-7887906534) suggested splitting the pooled Round 7 result into `o` and `qo`. **All four reported differences reproduce to a tenth of a percentage point.** This is a recount of a known observation. The additional conditional comparison below uses an internal calibration.

## What changes

Consider a string R starting with k, t or l, followed by at least one more letter. Match R, oR and qoR on the same panel and the exact same R. Compare the preceding group's final n versus l within a line, excluding the last group. No phonetic, morphological or semantic role is assumed.

| Reading | After n, counts R / oR / qoR | After l, same order | Adjusted oR gap | Adjusted qoR gap | Combined |
|---|---:|---:|---:|---:|---:|
| ZL | 2 / 187 / 54 | 93 / 70 / 58 | +42.03 pp | -2.69 pp | +39.34 pp |
| IT | 3 / 185 / 52 | 80 / 69 / 59 | +41.12 pp | -6.52 pp | +34.60 pp |

Each matched comparison has weight `a*b/(a+b)` for its n and l counts a and b. The combined contrast is positive on all 13 contributing sheets in both readings. The o contrast is positive on 12 and 13. The qo contrast is negative on seven, positive on five and tied on one in both. In a restricted, retrospective intersection of 50 matched cells with strict local agreement, the o gap is +35.77 pp and the qo gap is -21.97 pp. Selection matters.

At f111v.48 both readings contain `cheykaiin.tain`. At f113r.32, `okaiin` follows both endings. Beyond the matched cases, the full internal lists contain **40/781 and 42/793 bare forms after n**. This is a preference with exceptions.

## A more demanding question

Among oR and qoR alone, does the share of oR reliably increase after n? After rematching, the adjusted increases are +20.57 pp and +22.37 pp. Each stays positive when any one sheet, quire, initial family or exact R is left out. Only 9/12 and 8/12 sheets with nonzero contributions agree, with one additional tie in each reading. Both one-sided sign tails exceed the preset 0.05 limit (0.0730 and 0.1938). A strong shared conditional rule remains unestablished. A weaker or uneven association is still possible. The same manuscript underlies both readings.

## What the 239 model reproduces

We independently implemented the published B-only simulation steps for three versions, with twelve known seeds per version. All selected numerical checks matched. Under the unadjusted 501 procedure, the manuscript's ZL oR and qoR gaps are +41.06 and +0.61 pp. The model with blocks averages +38.94 and +0.07 pp. It reaches +39.01 pp combined against ZL +41.68. **It learns those three frequencies by preceding final**. Conditioning alone yields +38.81 and +0.74 pp. Adding the blocks mainly increases the count of repeated three-group occurrences from 21.25 to 239.42.

Projecting the 501 mask onto the 1,837 Round 7 lines gives +41.74 and -2.74 pp in ZL, against +39.59 and -1.50 pp on average with blocks. The observed 132 matched cells compare with 35 to 59 in simulations. No simulated book has the earlier minimum of 100 sites per arm. We abstain from a formal model verdict.

A retrospective check accounts for most of this coverage difference. On the projected list, the number of panel and R combinations seen twice or more is 254 versus 95.67. Randomly allocating the same inventories to compatible slots within quires already predicts 247.76 versus 92.49. The raw discrepancy is weak evidence for a special copying operation.

[All examples](review/CAS.txt) | [Estimates](observed/estimates.csv) | [Simulations](benchmark/raw.csv) | [Projection](benchmark/projected.csv) | [Frequency accounting](frequency/decomposition.csv)

The data identify a local written pattern in the selected Currier B lines. They cannot tell us whether someone added a sign, selected a different form, or whether grouping in transcription contributed to the effect. There is no verified word meaning, language or historical writing mechanism here.
