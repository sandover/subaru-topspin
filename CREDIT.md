# Who observed and reported Topspin?

**The Subaru team obtained the images. Seitaro Urakawa’s program submitted both trails.** Brandon Harvey proposes the association of the two reports and tested the predictions in archival images. Topspin has no official designation in the records we checked. A publication timestamp documents this analysis. It cannot establish who first saw the object or joined the reports.

## Observations and reports

Image data and derived views credit **NAOJ / HSC Collaboration**. The Hyper Suprime-Cam Subaru Strategic Program observed the COSMOS field with the Subaru Telescope on Maunakea. The National Astronomical Observatory of Japan operates Subaru. We acknowledge the cultural significance of Maunakea to the Native Hawaiian community. See [HSC acknowledgments](https://hsc-release.mtk.nao.ac.jp/doc/index.php/acknowledging-hsc__pdr3/) and [Aihara et al., third data release](https://doi.org/10.1093/pasj/psab122).

| Subaru date | Report | MPC submission on January 11, 2025 (UTC) |
|---|---|---|
| March 18, 2015 | H397677 | 23:40:12.000 |
| March 20, 2015 | H397687 | 23:48:28.001 |

The [six MPC records](data/mpc.json) carry Subaru station T09 and program code 4. The [MPC program table](https://minorplanetcenter.net/iau/lists/ProgramCodes.txt) names S. Urakawa. [Subaru identifies Urakawa as COIAS team representative](https://subarutelescope.org/en/news/topics/2024/05/09/3400.html). The program code cannot tell us which individuals measured the points. The MPC listed all six measurements in the isolated file on December 14, 2026.

## Could someone already know the object?

- [Eduardo and colleagues](https://asroc.org.tw/asroc2020/docu/asroc2020_program_book.pdf#page=34) reported ten COSMOS candidates in 2020. The [2021 thesis record](https://ir.lib.ncu.edu.tw/handle/987654321/84897) describes a larger sample. The available abstracts lack the dated positions we need for an identity check. This remains an important possible overlap.
- [Terai et al.](https://arxiv.org/abs/1704.05941) observed known objects on the same dates. The eight relevant nominal orbits miss these positions by at least 59,799 arcseconds. [Catalog comparison](data/catalog.json)
- The December 12 snapshots of MPC [Distant](https://minorplanetcenter.net/iau/MPCORB/Distant.txt) and [Unusual](https://minorplanetcenter.net/iau/MPCORB/Unusual.txt) contain 52,951 distinct designations together. No nominal path came within half a degree on either date. The closest joint candidate, 2015 FC562, missed by about 53 arcminutes on both dates. Poorly constrained orbits can evade this screen. The archived results include file hashes, not the full catalogs.
- The [OrbitSift v5 supplement](https://arxiv.org/abs/2611.14330v5) contains 3,316 measurements. None falls on either observing date. The tables cover only part of the search. [Section III.6 of version 4](https://arxiv.org/html/2611.14330v4#S3.SS6) describes a search involving Subaru reports that did not publish all of its matches. An overlap remains possible. [Results](data/cerati-v5.json) · [Comparison code](validation/compare.py)

A dated position table that links either trail to a known object would change this record. An earlier public association would change the priority assessment even if the orbit holds.
