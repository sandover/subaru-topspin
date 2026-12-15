# Topspin · Could two Subaru reports trace one distant object?

**Brandon Harvey · 14 December 2026 · Proposed association for independent review**

I propose that **H397677 and H397687**, two short sequences of positions that Subaru Hyper Suprime-Cam recorded on 18 and 20 March 2015, belong to one object beyond Neptune. One bound orbit fits all six reported positions to 0.12″ root mean square error, using the rounded MPC positions. Sampling possible distances and velocities gives fits at every distance from 38 to 50 au, with the same residuals. Two nights leave the eccentricity unconstrained.

**Only two nights supply astrometry.** The leading alternative is two unrelated objects moving at similar rates. Four of 60 local pairs passed the rate screen. [Visit 24344](measurements.csv) tests the March 20 track and contributes to the picture. It adds no position to the orbit.

![Subaru images shift-and-stacked along one trial orbit, with bright centers on 18 and 20 March and weaker light on 16 and 22 March](topspin.png)

[View without rings](unmarked.png) · Image data © NAOJ / HSC Collaboration. Scores are matched-filter signal-to-noise ratios with a median-absolute-deviation noise estimate. These scores are not probabilities. The figure stacks along one trial orbit, so its S/N values differ from the exact-orbit values in the table below.

[Download fit positions](astrometry/primary.psv) · [Check the evidence](REVIEW.md) · [Plan a follow-up](FOLLOWUP.md)

## Independent verification

Use Python 3.13 from the repository root. After installation the check runs offline.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python verify.py
```

About six seconds. Look for 546 trial orbits, agreement on the scores and control counts, and four pairs in the unshifted field. The replay uses saved maps. Timings come from one local run. The check verifies [input hashes](SHA256SUMS) and leaves the original detector measurements untouched.

[Six reported positions](data/positions.csv) · [Scores for 18 exposures](measurements.csv) · [Methods, files and reproduction](METHODS.md) · [Sources and credit](CREDIT.md)

## Linkage

The six-position fit is the linkage test. Refitting the remeasured image centers gives 0.078″ rms ([validation](validation/results.json)).

I also fitted a linear track to each night's three reported exposures. The orbit comes from these same positions, so the rate agreement (arcseconds per hour) checks only the reported astrometry.

| UTC night | MPC report | Predicted west / north | Measured west / north | Orbit S/N | Controls as high |
|---|---|---:|---:|---:|---:|
| 18 March | H397677 | 2.52 / 1.19 | 2.56 / 1.12 | 8.82 | 1 of 673 |
| 20 March | H397687 | 2.47 / 1.19 | 2.47 / 1.24 | 6.58 | 3 of 571 |

Visit **24344** falls between the second and third reported exposures on 20 March, and I held it out of every fit. The track from the other three exposures predicts S/N 4.93 there, with 2 of 516 nearby positions as high. I had seen this image in earlier work, so the held-out frame is not a blind test.

## Tests and caveats

* **Chance pairing.** Two unrelated objects with similar rates could produce the same fit. In a [local motion comparison](REVIEW.md), four of 60 pairs passed. Shifting the second night gave a match in 10 of 10,000 trials. These small samples cannot establish the probability of a chance pairing.
* **Colour.** The reported magnitudes imply r−i ≈ −0.5, an unusually blue color that needs independent photometry. COIAS photometry near the detection limit may err by several tenths of a magnitude.
* **Precovery on 16 and 22 March.** These nights used the z broadband and NB0921 narrowband filters. Artificial sources at magnitude 25.5 reach S/N 5 in 78 of 100 trials on 16 March and 9 of 65 on 22 March. The best 16 March orbit predicts S/N 3.86 on 22 March, and the reverse test gives 4.67. Both fall below the conventional threshold of five, and I had inspected both dates before.
* **25 March.** Three usable NB0921 exposures give S/N 1.93; artificial sources at magnitude 25.5 reach S/N 5 in 4 of 80 trials.
* **Orbit.** The two leading trial orbits disagree on whether the object approaches or recedes from the Sun. A deep sequence on another date would separate them.

## Credit and status

The Subaru team took the images. Seitaro Urakawa's COIAS program submitted both tracklets to the Minor Planet Center. I proposed the link and ran the orbit, image and catalog tests, using OpenAI Codex for archive searches, software, analysis and writing.

On 14 December 2026 the [MPC](data/mpc.json) listed all six measurements as isolated. No nominal orbit among [52,951 in the MPC Distant and Unusual files](data/catalog.json) passes within half a degree, though an uncertain orbit or an earlier report could still explain these observations. Topspin is a working name; discovery status and priority remain open.

## Credit and reuse

Please [cite Brandon Harvey](CITATION.cff) for the proposed link between H397677 and H397687 and the tests on March 16 and 22. Credit the original observers, reporting teams and data providers separately.

© 2026 Brandon Harvey. I license my code under [MIT](LICENSE) and my original text, figures and tables under [CC BY 4.0](LICENSE-CC-BY-4.0.txt). When sharing that content, credit me, link to [this repository](https://github.com/sandover/subaru-topspin) and the [license](https://creativecommons.org/licenses/by/4.0/), and indicate any changes. Third-party images, catalog records and other source materials retain their own terms.
