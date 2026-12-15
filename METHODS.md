# Methods and reproduction

## Files

Each script runs from the repository root and writes one output there. The offline replay needs only the files in `data/`. The other scripts need the Subaru PDR3 warps described under "Reproduction from the Subaru images".

| Script | Output | Needs the archive |
|---|---|---|
| `predict.py` | [forecast.json](forecast.json): 546 ranging orbits and their sky positions at all 18 exposures | No |
| `measure.py` | [scores.json](scores.json): matched-filter S/N on each night for the trial orbits | No (uses the npz maps) |
| `controls.py` | [controls.json](controls.json): patch-pairing controls for 16 and 22 March | No |
| `picture.py` | [topspin.png](topspin.png) and [measurements.csv](measurements.csv) | No |
| `replay.py` | Reruns the four scripts above in a temporary directory and checks the results | No |
| `inject.py` | [injections.json](injections.json): artificial-source recovery | Yes |
| `validation/validate.py` | [validation/results.json](validation/results.json): per-night track fits, held-out frame, six-position refit | Yes |
| `validation/compare.py` | [data/cerati-v5.json](data/cerati-v5.json): comparison with the OrbitSift catalog (printed to standard output) | No (needs the arXiv source) |

The `data/` folder holds the inputs:

* `positions.csv`: the six MPC positions, the only astrometry in the orbit fit.
* `mpc.json`: the MPC observation-status response from 14 December 2026.
* `observer.json`: barycentric observer vectors for station T09.
* `visits.json`: hashes, midpoints, exposure times, seeing and flux scales for the 18 exposures.
* `catalog.json`: the screen against MPC Distant and Unusual orbits.
* `cerati-v5.json`: the comparison with the OrbitSift catalog supplement (arXiv:2611.14330v5).
* `cutouts.txt`: the PDR3 cutout request.
* `marchDD.npz`: five files of float32 background-subtracted, matched-filtered maps, weights and WCS headers, 7.6 MB in total, derived from HSC PDR3 data.

I made `observer.json`, `catalog.json` and `mpc.json` with tools outside this repository, so those files can be checked but not rebuilt here.

## Offline replay

Use Python 3.11 or later. After you install the dependencies, the replay needs no archive account or network.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python replay.py
```

The replay checks the sky positions in `forecast.json` to 1e-7 degree, the scores in `scores.json` to rounding tolerance, and the counts in `controls.json` exactly. It does not check `measurements.csv`, `injections.json` or `validation/results.json`. To keep fresh outputs, run the four scripts in a working copy:

```sh
python predict.py
python measure.py
python controls.py
python picture.py
```

## Orbit fit

I used statistical ranging on the six reported positions. The grid samples topocentric distance from 34 to 51.75 au in 0.25 au steps and radial velocity from −0.003 to +0.003 au/day in 0.0005 au/day steps. At each node I iterate the transverse position and velocity to fit the positions, correcting for light travel time, and keep bound orbits. The `radial_sample` field gives radial velocity in units of 0.001 au/day. State vectors are equatorial, barycentric, in au and au/day at MJD 57099.39486761087 TDB.

The 546 retained orbits span 38 to 50 au and all fit the six positions to 0.121–0.123″ rms. Eccentricity ranges from 0.01 to 0.9996, perihelion from 0.6 to 42 au and inclination from 8° to 89°. The grid assigns no relative likelihood to these orbits.

`observer.json` lists the six report times followed by the 18 exposure midpoints. I added the T09 topocentric offset to the geocenter from JPL DE440s. The propagation treats Solar System gravity as a single mass at the barycenter.

## Image scores

I mask flagged pixels, except source-detection flags. At each pixel I subtract the median of at least three usable same-filter reference images from other dates. I then convolve with the seeing profile, trailed by the motion during the exposure, and require half the profile weight to survive in at least three exposures. The noise scale is 1.4826 times the median absolute deviation of the filtered map. Neighboring pixels share noise, so S/N values do not follow Gaussian tail probabilities, and the threshold of five is a convention with no calibrated false-alarm rate. A night's score is the sum of its exposure scores divided by the square root of their number.

`scores.json` uses trial orbit 68, the orbit with the highest combined 16 and 22 March score. That combined score is (4.82 + 3.86)/√2 = 6.14. It comes from a retrospective search, and earlier searches informed the choice of dates and the forward model, so it carries look-elsewhere freedom. The `cross` entries select an orbit on one date and evaluate it on the other.

## Controls

* **Single-night controls** (`controls` and `as_high` in `scores.json` and `validation/results.json`) shift the forecast to nearby sky positions on one night and count positions that score at least as high. Counts differ by night and test because each position needs complete coverage in every exposure.
* **Patch-pairing controls** (`controls.json`) pair 612 nearby patches on 16 March with 338 on 22 March, giving 206,856 pairs, and search each pair over the full orbit grid. All 338 pairs that reach the combined score of 6.14 share one 16 March patch. Requiring both nights to reach the best weaker-night score, 3.92, leaves two pairs, again sharing one 16 March patch. These overlapping patches test this field only and cannot give a false-association rate for the survey.

## Per-night tracks and the held-out frame

`validation/validate.py` fits a linear track to the three reported exposures on each night, starting from the median grid forecast, and compares it with a stationary source and with reversed motion. Its scores use a different background filter from the figure. Visit 24344, between the second and third reported exposures on 20 March, is excluded from every fit. The 20 March track predicts S/N 4.93 there, with 2 of 516 controls as high. A refit of all six remeasured centers, with distance and radial velocity near the 39.89 au trial, gives 0.078″ rms and predicts S/N 4.70 at visit 24344, with 3 of 516 controls as high. I had seen the image in earlier work. In [measurements.csv](measurements.csv) each row identifies its original report, membership in the primary orbit fit and whether it contributes at the center of the displayed stack. The forecast columns are predictions in degrees. Visit 24344 contributes to the displayed stack and stays out of the orbit fit.

I have not estimated the chance that an unrelated object of similar brightness falls inside the predicted 20 March region.

## Reproduction from the Subaru images

Use the [Subaru PDR3 archive](https://hsc-release.mtk.nao.ac.jp/doc/index.php/data-access__pdr3/) with a registered account. Upload [cutouts.txt](data/cutouts.txt) unchanged, header included. Request Deep and UltraDeep revised single-visit warps, with image, mask and variance planes. The scripts expect the archive's own layout, in which the five cutout rows appear as rows 2 to 6; they ignore any other rows. The reduction overwrites the npz maps, so run it in a fresh copy.

```sh
python predict.py
python measure.py /path/to/warps.tar
python controls.py
python picture.py
python inject.py /path/to/warps.tar
python validation/validate.py /path/to/warps.tar
```

`inject.py` plants artificial trails at known positions on nearby sky to measure sensitivity in these images; a survey detection efficiency would need a wider test.
