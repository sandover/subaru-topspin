# Topspin · One distant object in two Subaru reports?

**Brandon Harvey · 14 December 2026 · Proposed association for independent review**

I propose that **H397677 and H397687** trace the same small body beyond Neptune. Subaru photographed the moving points two nights apart in March 2015. Their motion fits a family of forward orbits. Two fainter signals favor examples near 40 times Earth's distance from the Sun. The observations leave the shape of the orbit uncertain.

![Subaru images aligned on one trial orbit, with bright centers on March 18 and 20 and weaker light on March 16 and 22](topspin.png)

Image data © NAOJ / HSC Collaboration. I combined exposures along the same trial path in all five panels. A score measures excess light in units of local noise. It does not give the probability of a discovery.

[Six original positions](data/positions.csv) · [Scores for 18 exposures](measurements.csv) · [Reproduce the analysis](METHODS.md) · [Sources and credit](CREDIT.md)

## What connects the two reports?

An object on this path should move west and slightly north. I fitted a short track separately to each night's three reported images, starting near the predicted positions. The table gives motion in arcseconds per hour. One arcsecond spans 1/3,600 of a degree.

| UTC night | MPC report | Predicted west / north | Measured west / north | Moving score | Fixed score |
|---|---|---:|---:|---:|---:|
| March 18 | H397677 | 2.52 / 1.19 | 2.56 / 1.12 | 11.07 | 2.61 |
| March 20 | H397687 | 2.47 / 1.19 | 2.47 / 1.24 | 7.74 | 1.86 |

A seventh exposure, Subaru visit **24344**, falls between two of the March 20 measurements. I left it out of the motion fit. The three other exposures predict light there with a score of 4.93. Only two of 516 nearby comparison positions score as high. This checks motion on March 20. It adds no observing night. The [validation fit](validation/results.json) uses a different background filter from the figure.

## What could break the link?

Two unrelated moving objects can have similar apparent speeds. The six positions helped select the pair, so agreement on those dates alone cannot establish identity.

* **March 16 and 22.** Of 546 trial paths through the original reports, the path that scores highest on March 16 predicts a score of 3.86 on March 22. Reversing the test gives 4.67 on March 16. Both fall below my threshold of five. I had already inspected these dates. I count neither as a confirmed return.
* **March 25.** Three usable exposures give 1.93. The search recovers only 4 of 80 artificial sources at magnitude 25.5 in this filter. A faint object could escape detection.
* **Longer baseline.** The two leading paths disagree about whether the body approaches or recedes from the Sun. By May 17 their predictions differ by 26.6 arcseconds. Neither location shows a convincing return. A deep sequence on another date that shows the predicted motion would help distinguish the paths. A conflicting identification for either original report could overturn the proposal.

## What this record claims

The Subaru team took the images. Seitaro Urakawa’s program submitted the measurements to the Minor Planet Center. My contribution is the proposed link, the orbit tests and the search for other sightings. I used OpenAI Codex for archive searches, software, analysis and writing.

The [Minor Planet Center response](data/mpc.json) on December 14 lists all six measurements as isolated. I found no match among [52,951 nominal catalog orbits](data/catalog.json). An uncertain orbit or an earlier report could still explain these observations. **Topspin is a working name. Discovery status and priority remain open.** This record documents the proposal and invites independent checks.
