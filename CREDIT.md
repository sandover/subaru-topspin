# Observers, reports and credit

The Subaru team obtained the images, and Seitaro Urakawa's COIAS program submitted both tracklets to the Minor Planet Center. I propose the association of the two reports and tested its predictions in archival images. The object has no official designation in the records I checked. The repository's publication date fixes when I made the proposal and says nothing about who first saw the object or first linked the reports.

## Observations and reports

Image data and derived views: **NAOJ / HSC Collaboration**. The Hyper Suprime-Cam Subaru Strategic Program observed the COSMOS field with the Subaru Telescope on Maunakea, which the National Astronomical Observatory of Japan operates. I acknowledge the cultural significance of Maunakea to the Native Hawaiian community. See the [HSC acknowledgments](https://hsc-release.mtk.nao.ac.jp/doc/index.php/acknowledging-hsc__pdr3/) and [Aihara et al. (2022), PASJ 74(2), 247–272, the third data release](https://doi.org/10.1093/pasj/psab122).

| Subaru date | Report | MPC submission, 11 January 2025 (UTC) |
|---|---|---|
| 18 March 2015 | H397677 | 23:40:12.000 |
| 20 March 2015 | H397687 | 23:48:28.001 |

The [six MPC records](data/mpc.json) carry Subaru station T09 and program code 4. The [MPC program table](https://minorplanetcenter.net/iau/lists/ProgramCodes.txt) assigns that code to S. Urakawa, and [Subaru names Urakawa as the COIAS team representative](https://subarutelescope.org/en/news/topics/2024/05/09/3400.html). The program code does not say which individuals measured the positions. On 14 December 2026 the MPC listed all six measurements in the Isolated Tracklet File.

## Prior identifications

- [Marielle R. Eduardo and colleagues](https://asroc.org.tw/asroc2020/docu/asroc2020_program_book.pdf#page=34) reported ten COSMOS candidates in 2020, and a [2021 thesis record](https://ir.lib.ncu.edu.tw/handle/987654321/84897) describes a larger sample. The abstracts I found give no dated positions, so I could not test identity. I consider this the most important possible overlap.
- [Terai et al.](https://arxiv.org/abs/1704.05941) observed known objects on the same dates. The eight relevant nominal orbits miss these positions by at least 16.6 degrees ([catalog comparison](data/catalog.json)).
- The 12 December 2026 snapshots of the MPC [Distant](https://minorplanetcenter.net/iau/MPCORB/Distant.txt) and [Unusual](https://minorplanetcenter.net/iau/MPCORB/Unusual.txt) files contain 52,951 distinct designations. No nominal orbit comes within half a degree on either date. The closest on both dates, 2015 FC562, misses by about 53 arcminutes. A poorly constrained orbit could evade this screen. The archived results record file hashes, not the full catalogs.
- The [OrbitSift v5 supplement](https://arxiv.org/abs/2611.14330v5) contains 3,316 measurements, none on either observing date. [data/cerati-v5.json](data/cerati-v5.json) holds that comparison, made with [validation/compare.py](validation/compare.py). The supplement covers only part of the OrbitSift search: [Section III.6 of version 4](https://arxiv.org/html/2611.14330v4#S3.SS6) describes a search of Subaru reports whose matches were not all published, so an overlap remains possible.

A dated position table that links either tracklet to a known object would change this record. An earlier public association would change the priority assessment even if the orbit holds.
