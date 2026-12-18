# Topspin · Could two Subaru reports trace one distant object?

**Brandon Harvey · 14 December 2026 · Proposed association for independent review**

**Six positions from March 18 and 20, 2015, fit one orbit with a root mean square error of 0.12″.** The two Subaru reports, H397677 and H397687, could also describe unrelated objects with similar apparent motion. Four of 60 nearby pairs passed the same rate comparison.

Fits from 38 to 50 astronomical units give essentially the same errors. The orbital eccentricity remains uncertain. A deep sequence on a third night would help distinguish the paths.

[Download fit positions](astrometry/primary.psv) · [Check the evidence](REVIEW.md) · [Plan a follow-up](FOLLOWUP.md)

![Subaru images shift-and-stacked along one trial orbit, with bright centers on 18 and 20 March and weaker light on 16 and 22 March](topspin.png)

[View without rings](unmarked.png) · Image data © NAOJ / HSC Collaboration. Scores are matched-filter signal-to-noise ratios with a median-absolute-deviation noise estimate. These scores are not probabilities. The figure stacks along one trial orbit, so its S/N values differ from the exact-orbit values in the table below.

## Linkage

The linkage test uses [six reported positions](data/positions.csv). Refitting the remeasured image centers gives 0.078″ rms ([validation](validation/results.json)).

I also fitted a linear track to each night's three reported exposures. The orbit comes from these same positions, so the rate agreement (arcseconds per hour) checks only the reported astrometry.

| UTC night | MPC report | Predicted west / north | Measured west / north | Orbit S/N | Controls as high |
|---|---|---:|---:|---:|---:|
| 18 March | H397677 | 2.52 / 1.19 | 2.56 / 1.12 | 8.82 | 1 of 673 |
| 20 March | H397687 | 2.47 / 1.19 | 2.47 / 1.24 | 6.58 | 3 of 571 |

Visit **24344** falls between the second and third reported exposures on 20 March, and I held it out of every fit. The track from the other three exposures predicts S/N 4.93 there, with 2 of 516 nearby positions as high. I had seen this image in earlier work, so the held-out frame is not a blind test.

## Tests and caveats

**No extra night passed the image tests.** Using March 16 to predict March 22 gave a signal-to-noise ratio of 3.86. The reverse test gave 4.67. Both fall below five. I had already inspected both dates.

![At magnitude 25.5 the recovery counts are 78 of 100, 9 of 65 and 4 of 80 on March 16, 22 and 25.](guide/result.png)

[Figure data and code](REPLAY.md#rebuild-the-figure)

The [artificial-source trials](injections.json) show why a weak result on March 25 says little about whether the object was there. The filters and observing conditions differ. [See the chance-pair and color checks](REPLAY.md#tests-and-caveats).

## Independent verification

Run `python verify.py` after [installing the requirements](REPLAY.md#check-the-saved-evidence).

The replay tests 546 trial orbits against saved maps. [Repeat the image measurements](METHODS.md) to check those maps.

## Credit and status

The Subaru team took the images. Seitaro Urakawa's COIAS program submitted both tracklets to the Minor Planet Center. I proposed the link and ran the orbit, image and catalog tests, using OpenAI Codex for archive searches, software, analysis and writing.

On 14 December 2026 the [MPC](data/mpc.json) listed all six measurements as isolated. No nominal orbit among [52,951 in the MPC Distant and Unusual files](data/catalog.json) passes within half a degree, though an uncertain orbit or an earlier report could still explain these observations. Topspin is a working name; discovery status and priority remain open.

## Credit and reuse

Please [cite Brandon Harvey](CITATION.cff) for the proposed link between H397677 and H397687 and the tests on March 16 and 22. Credit the original observers, reporting teams and data providers separately.

© 2026 Brandon Harvey. I license my code under [MIT](LICENSE) and my original text, figures and tables under [CC BY 4.0](LICENSE-CC-BY-4.0.txt). When sharing that content, credit me, link to [this repository](https://github.com/sandover/subaru-topspin) and the [license](https://creativecommons.org/licenses/by/4.0/), and indicate any changes. Third-party images, catalog records and other source materials retain their own terms.
