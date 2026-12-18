# Topspin · Review the two-night association

[Return to the evidence](README.md)

## Check the saved evidence

From the repository root, use Python 3.13. Installing the [requirements](requirements.txt) needs network access. The verification runs offline.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python verify.py
```

Expect 546 trial orbits, agreement on scores and control counts, and four pairs in the unshifted field. The verifier checks [input hashes](SHA256SUMS) and uses saved maps.

## Files and measurements

[Six reported positions](data/positions.csv) · [Scores for 18 exposures](measurements.csv) · [Methods, files and reproduction](METHODS.md) · [Sources and credit](CREDIT.md)

The March 20 check in visit 24344 uses an exposure omitted from every fit. It contributes neither a seventh position nor a third night.

## Tests and caveats

* **Chance pairing.** Two unrelated objects with similar rates could produce the same fit. In a [local motion comparison](REVIEW.md), four of 60 pairs passed. Shifting the second night gave a match in 10 of 10,000 trials. These small samples cannot establish the probability of a chance pairing.
* **Colour.** The reported magnitudes imply r−i ≈ −0.5, an unusually blue color that needs independent photometry. COIAS photometry near the detection limit may err by several tenths of a magnitude.
* **Precovery on 16 and 22 March.** These nights used the z broadband and NB0921 narrowband filters. Artificial sources at magnitude 25.5 reach S/N 5 in 78 of 100 trials on 16 March and 9 of 65 on 22 March. The best 16 March orbit predicts S/N 3.86 on 22 March, and the reverse test gives 4.67. Both fall below the conventional threshold of five, and I had inspected both dates before.
* **25 March.** Three usable NB0921 exposures give S/N 1.93; artificial sources at magnitude 25.5 reach S/N 5 in 4 of 80 trials.
* **Orbit.** The two leading trial orbits disagree on whether the object approaches or recedes from the Sun. A deep sequence on another date would separate them.

## Rebuild the figure

The [figure script](guide/plot.py) reads [injection results](injections.json). For each date it selects magnitude 25.5 and divides recoveries at signal-to-noise five by valid trials.

```sh
python -I guide/plot.py /tmp/review.png
```
