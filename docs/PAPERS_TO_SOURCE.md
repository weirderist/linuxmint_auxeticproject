# Papers we could not read (for K to source) - 2026-12-09

If you get one, put the PDF into `Auxetic Work\claude` as `<First author>'s <Title>.pdf`; the next Claude instance reads it and updates SOURCES.md.
Details marked "check" are from memory or a citing paper: verify the exact title when you find it.

## Most useful now (they feed open caveats)

| # | Paper | Why we need it | Caveat |
|---|---|---|---|
| 1 | Yarn-on-yarn friction of ring-spun cotton (measured 0.36-0.40), *J. Natural Fibers*, doi:10.1080/15440478.2021.1875349 (paywalled) | Replace the inferred friction 0.5 (fibre-on-fibre) with a measured yarn-on-yarn value | 11 |
| 2 | "Effect of twist multiplier on single jersey and 1x1 rib knitted fabrics loop length, loop shape and tightness factors", *Advances in Materials Science and Engineering* 2016, doi:10.1155/2016/5628387 (OPEN ACCESS; the publisher blocks automated downloads: a browser download works) | Source for the twist multiplier (placeholder 3.2) | 13 |
| 3 | Meredith, R. (1945), "The tensile behaviour of raw cotton and other textile fibres", *J. Textile Institute* 36, T107 (check) | Primary source for the 1 % elastic limit of cotton (we only have a secondary table) | 12 |
| 4 | "Relaxation of stress in stretched cellulose fibres", *J. Textile Institute Transactions* 45(6), 1954, doi:10.1080/19447027.1954.10807250 (only the abstract was read) | Basis of the yarn set 0.4 | 10 |
| 5 | Postle & Munden, dry-relaxed knitted-loop configuration, *J. Textile Institute* 1967 (check; cited by Ucar 2000 Part 1 for the worsted bending rigidity 1.2e-2 gf cm^2) | Second measured knitting-yarn bending rigidity, to check the bend 0.11 scaling | 9 |
| 6 | Kurbak & Ekmen (2008), *Textile Research Journal* 78(3): geometrical model of the widthwise curling of plain knitted fabrics (check) | Curl of jersey edges (only cited qualitatively so far) | 1, 4 |
| 7b | "Bending rigidity of yarns using beam method on a two-support configuration", *Indian J. Fibre Text. Res.* 45(1), 40-48 (2020) (Heriot-Watt research portal; ICAR krishi repository record 563895; NISCAIR open access, PDF not found by Claude) | Abstract: the two-support beam method gives values at least 1.6 x the KES-FB-2 pure-bending tester, with high scatter for spun yarns. Ucar 2000 measured our bend 0.11 basis with a two-support method, so 0.11 may be high: we need the paper's numbers | 9 |
| 7 | Behera, Sardana, Verma (2001), *Indian J. Fibre Text. Res.* 26, 280-286 (a clean PDF: our text extraction garbled the units of Table 3) | Flexural rigidity of a 21.6 tex cotton ring yarn: a second check of bend 0.11 | 9 |

## Background (already used through secondary sources)

| # | Paper | Status |
|---|---|---|
| 8 | Munden, D. L. (1959), "The geometry and dimensional properties of plain-knit fabrics", *J. Textile Institute* 50, T448 | Paywalled; used through Spencer's *Knitting Technology* |
| 9 | Peirce, F. T. (1937), "The geometry of cloth structure", *J. Textile Institute* 28, T45; Peirce (1947), *Textile Research Journal* 17, 123 | Paywalled; loop geometry used through later texts |
| 10 | Breen, House, Wozny (1994), *Textile Research Journal* 64(11) 663-685 | Paywalled; their SIGGRAPH 94 paper (same model) is in the claude folder |
| 11 | Eldessouki & Ibrahim (2014) (as listed in SOURCES.md) | Paywalled |
| 12 | Neckar & Das (2018), *Theory of Structure and Mechanics of Yarns* (book); Neckar & Das (2019), *J. Textile Institute*, doi:10.1080/00405000.2019.1611524 | Book / login only; used through Das's NPTEL lectures (claude folder) |
| 13 | Kharkova et al. (2011), Engineering for Rural Development, Jelgava (free; the server timed out) | No longer used (old yarn modulus); low priority |
| 14 | Ozmen (1990), thesis | Not online; cited by Baser 2021 (claude folder) |
| 15 | ASTM D2256 (yarn tensile test standard) | Paid standard; only the method behind Xiong 2026's data |
| 16 | Nocedal & Wright (2006), *Numerical Optimization*, 2nd ed. | Book; standard numerical methods |
| 17 | R. Rao, "Guidelines for selection of yarn, part 2" (slide deck) and a study of 16 tex carded ring cotton knitted at twist multipliers 3.2-4.4 (title not recorded) | Secondary; #2 above would replace them |

## Added 2026-12-10 (temporary instance: the "could not get" lists of docs/research/R1-R5)

| # | Paper | Why we need it | Caveat |
|---|---|---|---|
| 18 | Li, Ferguson, Schneider, Langlois, Zorin, Panozzo, Jiang, Kaufman (2020), "Incremental Potential Contact", *ACM TOG* 39(4) 49 (free author copy on the authors' pages; our automated download gave an invalid file) | Precedent for the smoothed static friction (our 0.01 R smoothing) | 14 |
| 19 | Crassous (2023), "Discrete-element-method model for frictional fibers", *Phys. Rev. E* 107, 025003 (check) | The rod + frictional contact model behind Faulconnier 2026 and Crassous 2024, which we compare our edge-holding result with | 1, 3 |
| 20 | Ajayi (1992), fabric friction measurement (Text. Res. J., check the title) | A measured fabric-on-surface friction, for the table under the piece (now frictionless, no source) | 7 |
| 21 | Gupta, Park and Oh (2006), *Text. Res. J.* 76, 478 (check); Ghane et al. (2008/2009), *Fibres Text. East. Eur.* 16, 30 and 17, 51 (open access, check) | Measured bending rigidity of spun yarns: a second check of bend 0.11 | 9 |
| 22 | Sitotaw and Subramanian (2016), loop length / twist (Hindawi; blocked to automated fetches, same journal as #2) | Twist multiplier effect on loop shape (twist multiplier placeholder) | 13 |
| 23 | Shimamoto et al. (2025), "Topological defect propagation to classify knitted fabrics", arXiv:2506.22369 (free; not yet fetched) | Laddering topology, cited by Faulconnier; background for the cut-edge question | 1 |
| 24 | OBTAINED 2026-12-12 (full text + figures via the publisher page; see SOURCES.md). Anas, Awais et al. (2022), "Investigating the Thermo-Physiological Comfort Properties of Weft-Knitted Smart Structures Having a Negative Poisson's Ratio", *Adv. Mater. Sci. Eng.* 2022, 1896634, doi:10.1155/2022/1896634 (open access CC BY; Hindawi/Wiley block automated downloads: please save it from a browser) | BENCHMARK (K 2026-12-12: "use already available results"): auxetic weft knits made of COTTON (also polyester, acrylic, nylon) on a Shima Seiki flat machine with measured nu; would give a cotton benchmark for the replication | knit structures not yet seen 2026-12-12: an automated download gave only a Cloudflare check page (5.5 kB), not the paper: K to download it in a browser. |
| 25 | Abbas, Umair, Awais, Nawab, Khan, Hussain (2024), "In situ energy absorption and negative Poisson's ratio behaviors of 3D weft knitted auxetic fabrics under variant measurements", *J. Ind. Textiles*, doi:10.1177/15280837241295733 (open access CC BY-NC; SAGE blocks automated downloads) | BENCHMARK: reports nu about -0.3 to -0.4 for COTTON knits (search snippet only, not read) | may use tuck stitches, which the model cannot build |
| 26 | Rant, Pavko-Cuden (2013), "Foldable Links-Links Knitted Structures with Auxetic Potential", *Tekstilec* 56(3), 190-197, doi:10.14502/tekstilec.2013.56.190-197 (open access; tekstilec.si refused the connection) | BENCHMARK: knit/purl (links-links) foldable structures, loop ratio and fibre content varied | Slovenian with English abstract |
| 27 | Anas 2022 equations (1)-(3) and the Figure 10 caption: they are IMAGES on the publisher page; the saved full-text .txt lost them and the PDF download is refused (403). K: open https://doi.org/10.1155/2022/1896634 in a browser and save the PDF into Auxetic Work\claude | How Anas defines lateral / axial strain and nu (REPORT_NOTES 6.30: engineering secant ASSUMED) | 6.30 |
| 28 | Kilic, Sülar (2012), "Frictional properties of cotton-Tencel yarns spun in different spinning systems", *Text. Res. J.* 82, doi:10.1177/0040517511429610 (paywalled) | Measured YARN-TO-YARN friction of 100 % cotton ring / compact yarns: would replace the fibre-fibre mu 0.5 (PARAMETER_TABLE item 6) | friction |
| 29 | Luan, West, DenHartog, McCord (2020), "Auxetic deformation of the weft-knitted Miura-ori fold", *Text. Res. J.* 90(5-6), 617-630 (paywalled) | A knitted Miura auxetic benchmark with simulated + measured strain-force curves (REPORT_NOTES 6.27) | benchmark |
| 30 | Smith, Wootton, Evans (1999), Exp. Mech. 39, 356-362, doi:10.1007/BF02329817 (paywalled) | Poisson's function of nonlinear materials: the definitions (REPORT_NOTES 6.30) | method |
| 31 | Kawabata (1980) KES-FB manual or any source stating the KES-FB1 tensile chuck gap | Hu 2011's gauge (REPORT_NOTES 6.24: 5 cm commonly quoted, unsourced) | jaw depth |
