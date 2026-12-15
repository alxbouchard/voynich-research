# 149 · Can one displacement account for two contacts?

[French results](RAPPORT.md) · [Decision plan](PROTOCOLE.md) · [Secondary plan](APRES.md) · [Input points](points.csv) · [Files and hashes](resultats/sources.csv)

The candidates come from notes crediting R. Zandbergen in 1999. [Stolfi on f8v](https://ic.unicamp.br/~stolfi/voynich/Notes/040/html/f8v.htm) and the [secondary f24v reference](https://simoneresearch.com/research/voynich/explorer/f24v/?w=f24v.3.w3) predate this experiment. The photographs were previously reviewed. These are conditional, exploratory measurements by one AI reader. Candidate selection, genuine leaves, pen direction, inking sequence and dates cannot be validated by internal agreement. Both photos of a detail represent one object. The seven early gathering numbers are foils for shape, not random draws or historically equiprobable origins.

## Images

Source manuscript, Beinecke Rare Book and Manuscript Library, Yale University, MS 408. The [quire 1](https://www.voynich.nu/q01/index.html) and [quire 3](https://www.voynich.nu/q03/index.html) catalogues distinguish the scans designated 2014 (Y, [Yale Digital Collections](https://collections.library.yale.edu/catalog/2002046)) and 2004 (D, [Jason Davies, Voynich Voyager](https://www.jasondavies.com/voynich/)). We use those labels. There is no independent camera calibration. The original photographs are linked, not distributed here. Use the exact full file, not a rescaled web preview.

The ten Y detail names refer to the [148 rectangles](../2026-12-15-reclames/resultats/details.csv) and [source inventory](../2026-12-15-reclames/resultats/yale.csv). For each D image, the nine 256 px tiles in the manifest are ordered by row and column at zoom level 5. In both cases the coordinates of the analyzed crop are x, y, width, height. Origin is top left of the source or tile pyramid, x to the right, y down. Preview tiles were used only for navigation. The 46 files in the manifest cover the numerical test. The comparison to f46v in the report is qualitative, with separate links.

## Geometry

All x,y coordinates in `points.csv` are local to a crop in full source pixels. The two columns `other_lx,other_rx` are at y offsets −15 (D −23) from the ends of the top pair or +15 (D +23) from the starts of the lower pair. Empty cells identify unscored slopes. The first and last centers were chosen visually, with inspection of grayscale contrasts after blurs (radii 6 and 0.85). These are not automatically segmented pen endpoints. `inspection.csv` lists values at each point for audit. The loop on the 2 is represented by its lower corner, the 6 by its curved bottom and the 7 by the bottom of its hooked downstroke. Such alternatives reduce certainty in the spoof comparison.

Let A, B be the left and right upper points, C, D the lower ones. The registered prediction for D is B + C − A. The residual is D − C − (B − A). Its Euclidean length is compared with 3, 6, 9 source pixels on series Y (D thresholds multiplied by 1.5). In `controls.csv` the top and bottom fields instead denote the first and second view of a known feature. The 15 px perturbation is always applied to the x coordinate of D. In a second model the upper points are extrapolated down a common integer gap, using dx/dy separately for each stroke but the same gap in both. The change in angle uses the absolute difference of arctangents of these slopes in degrees. See [all 258 settings](resultats/offsets.csv), including the two marks of D crossed in both directions. D is a second observation of the same material, not an independent test set.

The [secondary analysis](APRES.md) was designed after observing the failed contact at f8v. A local straight edge between median drop positions at the mean x coordinate of each flank is intersected with the extrapolated stroke. `edge.csv` lists distances, interquartile ranges and median gray drops. For f24v the positive check moves the start point back along the same measured line. This changes the search window, not the projected line. Strong drops at a lower ink trace can defeat edge estimation even without triggering a warning flag. The alternative displacement boxes are exact, deterministic one-point sensitivity ranges on integer grids, not confidence intervals.

## Reproduction

Python 3 and the standard library suffice to replay the geometry and render the figure, from this directory, without photos.

```sh
python3 -B join149.py
python3 -B show149.py
```

For the full reproduction, Pillow 12.2 was used. Save the `.jpg` files in an input directory named by the environment variable `YALE`, and the `.webp` files in `CHECK149`, using the base names in the column `local` in [sources.csv](resultats/sources.csv). Check SHA-256 on each. Specify an external output directory for private crop and point inspection. Only derived tables and a vector schematic are produced here.

```sh
export YALE=/path/to/yale-jpegs
export CHECK149=/path/to/tiles
export BOARDS=/path/to/external/diagnostics
python3 -B join149.py
python3 -B edge149.py
python3 -B show149.py
python3 -B verify149.py
```

The last command checks output integrity. A clean replay including the source photographs verifies reproducibility from the hand-entered points, not the historical interpretation or independent agreement with the point choices.
