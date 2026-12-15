# Check the evidence

[Primary fit](astrometry/primary.psv) · [Original positions](astrometry/original.psv) · [Original 80-column records](astrometry/original.obs) · [Follow-up](FOLLOWUP.md)

For an independent orbit calculation, read the primary table as pipe-separated text. Run `python check_tables.py` to compare times, station codes and angles with the fit inputs and original 80-column records. The [ADES](https://docs.minorplanetcenter.net/mpc-ops-docs/observations/ades-format/) pipe-separated rows give UTC, observatory code and decimal degrees. A common local label groups the proposed object. The original records preserve the individual report IDs. Each file stands alone. Combining overlapping files would double-count observations.

**Independent format check.** I parsed each file in `astrometry/*.psv` with Project Pluto’s [adestest](https://github.com/Bill-Gray/lunar/tree/110ab53d46e3e5f1952318360e7bb01cb4884674). From that source tree, run `make adestest`, then pass one PSV file to the executable. Observation counts, labels and stations matched. Times agreed within one millisecond and coordinates within 0.000000011 degrees after conversion. This checks the reader. An independent orbit solution would also test the dynamics and weighting.

These are analysis exports. They omit submission metadata and uncertainty weights. UNK leaves the reference catalog unspecified in this simplified export. Extra digits preserve the input coordinates through conversion. They do not measure precision. Different weights, observatory models and gravitational forces can change the fit.

## Which positions enter the fit?

The [six positions](data/positions.csv) on March 18 and 20 make up both the original and primary files. The other dates supply [scores at predicted coordinates](measurements.csv). Treating those predictions as measured positions would bias an orbit fit. [Methods](METHODS.md) explain the stacks, the artificial trails and the replay from archive pixels.

## Could two different sources have similar motion?

I selected Subaru T09 CCD reports from the December 14 MPC isolated file within 1° per coordinate of RA 151.18°, Dec +2.97°. I required at least three positions under one ID spanning 30 minutes or more on a night and fitted a straight path with speed at most 6″ per hour. [The resulting table](data/neighbors.csv) gives the mean time in hours from March day zero UTC, offsets east and north in arcseconds and rates in arcseconds per hour.

Ten sequences on March 18 and six on March 20 give 60 combinations. I required the rate connecting their centers to agree with both nightly rates within 0.5″ per hour. Four pairs passed, including H397677 and H397687.

I shifted the whole March 20 field 10,000 times, sampling uniformly in area between 60″ and 600″ from its true position. **Ten shifts produced a match.** This diagnostic preserves the observed motions but changes field overlap. It ignores brightness, missing reports and the larger search that selected this pair. It tests a simple rate screen, not the full orbit fit. It cannot establish a false discovery probability.

Run `python neighbors.py` for the saved sample. To rebuild it, run `python neighbors.py itf.txt.gz` in a scratch copy with the original MPC file, SHA-256 `01de61bd942e33db486d2d48e7502a7e285c197aeec3008eb26b7bf9bb166c0a`.
