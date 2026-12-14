# Reproduce Topspin

## Offline replay

Run from the repository root with Python 3.11 or later. The replay needs no archive account or network after dependency installation.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python replay.py
```

The replay rebuilds [546 paths](forecast.json) from [six positions](data/positions.csv), projects them onto five sets of derived image maps, repeats the controls and redraws the figure in a temporary directory. It checks the sky coordinates to 0.0000001 degree and the numerical scores to rounding tolerance. It checks control counts exactly. To keep a fresh figure and tables, run these commands in a working copy.

```sh
python predict.py
python measure.py
python controls.py
python picture.py
```

The files named marchDD.npz contain float32 maps of filtered light and weights plus celestial coordinate headers. The offline test starts after background removal. The archive test below starts from the calibrated image pixels.

## What the orbit fit measures

Each trial starts from the same six reported positions. We sample observer ranges from 34 to 51.75 au at quarter-au intervals and initial radial speeds from −0.003 to +0.003 au per day at 0.0005 steps. We iterate small transverse corrections to position and velocity, accounting for the time light takes to reach Subaru. We retain bound forward examples. The radial_sample field uses thousandths of an au per day. The state vectors use equatorial barycentric au and au/day at MJD 57099.39486761087 TDB.

[Observer vectors](data/observer.json) give the first six observation times followed by the [18 FITS midpoints](data/visits.json). We added the T09 observatory displacement to Earth's location from JPL DE440s. We approximate Solar System gravity with one mass at the barycenter. This short arc cannot establish a unique orbit. The grid samples plausible paths without assigning odds to them.

## Which images support the association?

We exclude masked pixels except source detection flags. At each pixel we subtract the median of at least three usable same-filter reference images from other dates. We match the source profile to the seeing and its motion over the exposure. We require half the profile weight to survive in at least three exposures. The median absolute deviation of the filtered light sets the noise scale. Neighboring pixels share noise.

[The main test](scores.json) selects a path on March 16 and evaluates it on March 22, then swaps dates. The illustration uses the maximum sum across both dates divided by √2. Its score of 6.14 describes a retrospective search. The individual nights still fall below five. Earlier searches informed the choice of dates and the forward model. We also explored a backward fit that linked these reports to January 2017. Its predictions missed the March 16 and 22 peaks.

[The controls](controls.json) use 612 nearby March 16 patches and 338 March 22 patches with full grid coverage. All 338 of the 206,856 pairings that match the combined score reuse one March 16 patch. Requiring a high score on both nights gives two matches to the best weaker-night score. These overlapping patches cannot measure the chance of a false association across the original survey.

[The separate motion check](validation/results.json) uses only the three reported visits per night to adjust each track near the median grid forecast. It compares motion with a stationary point and reversed motion. A fit to the six remeasured centers with range and radial velocity near a 39.89 au example gives a 0.078″ root-mean-square miss. This model predicts light in visit 24344 at 4.70 noise units. The March 20 fit alone gives 4.93. We had seen the image in previous work. This is a fit exclusion, not a blind observation.

## Start from the Subaru images

Use the [Subaru PDR3 archive](https://hsc-release.mtk.nao.ac.jp/doc/index.php/data-access__pdr3/) with a registered account. Upload [cutouts.txt](data/cutouts.txt) in order, including its header. Request Deep and UltraDeep revised single-visit warps, image, mask and variance. Keep the archive layout with row numbers 2–6. The original download also contained unrelated rows after these five. The programs ignore those rows. Run in a fresh copy since the reduction overwrites derived maps.

```sh
python predict.py
python measure.py /path/to/warps.tar
python controls.py
python picture.py
python inject.py /path/to/warps.tar
python validation/validate.py /path/to/warps.tar
```

The visit table records image hashes, exposure times, seeing and flux scales. [Artificial sources](injections.json) test sensitivity at known locations on nearby sky. They cannot establish a survey discovery rate. [Measurements](measurements.csv) gives forecast coordinates and scores. Only [positions.csv](data/positions.csv) supplies astrometry to the initial orbit fit.
