# R4b: yarn set (caveat 10), yarn-on-yarn friction (caveat 11), twist multiplier (caveat 13)

Status 2026-12-09. Cut short by the coordinator: caveats 10 and 11 are only partly researched, caveat 13 is researched to a usable level. Nothing was downloaded into the sources folder (no legal copy could be fetched; see "Could not get"). No repository file was edited except this note.

## Caveat 13: twist multiplier alpha_e (TPI = alpha_e sqrt(Ne))

Conversions (checked by hand): alpha_e = twist per metre x sqrt(tex) / 956.7. Rieter short-staple manual (via search snippet, not read in full): alpha_m = alpha_e x 30.3, alpha_e = alpha_m x 0.033.

| Source | Page / location | Value | Conditions |
|---|---|---|---|
| Sitotaw and Subramanian, Adv. Mater. Sci. Eng. 2016, 5628387 (open access, CC-BY) | Abstract, Sec. 2-3 (read from an Internet Archive copy of the HTML; the tables are images, not read) | alpha_e 3.6, 4.2, 4.8 (900, 1050, 1200 turns/m) | 40 Ne carded cotton ring yarn; single jersey and 1x1 rib, circular machine, dry relaxed. Loop length falls and tightness factor rises as alpha_e rises (Conclusion). These are the levels tested, NOT a recommended range. |
| Hasani et al. 2014, J. Fashion Technol. Textile Eng. 2:1, 1000107 (in Auxetic Work folder) | p. 2, Table 3 | 568 tpm S, 609 tpm Z; alpha_tex 2658 / 2850 = alpha_e 2.78 / 2.98 (computed here) | 27 Ne cotton/polyester ring yarn, plain single jersey, 24 gauge. Blend, not pure cotton. |
| Uster threshold quoted in R. Rao slide deck (secondary; slideshare "Guidelines for selection of yarn part 2") | slide text | knitting if alpha_e below 3.7 (combed) or 3.9 (carded) | Secondary, unverified; already cited in yarn_defaults.py. |
| Scribd document "Yarn characteristics" (author unknown) | n/a | cotton combed knitting 3.4-3.6; carded knitting 3.8-4.0 | UNVERIFIED, do not cite. |
| Presentation (search snippet) | n/a | hosiery yarn twist about 12-15 % below warp yarn | Secondary. |
| Rieter spinning documentation (search snippet) | n/a | alpha_e 3.4 for a 50/50 cotton/PES Ne 40 knitting yarn | Worked example, blend. |
| Tyagi 2010 Part II (in claude folder) | p. 2 | tex twist factor 33.56-38.36, i.e. alpha_e about 3.5-4.0 | WOVEN fabrics (14.7 tex); not knitting; context only. |
| Spencer, Knitting Technology | text search of spencer.txt for "twist multiplier / factor / tpi" | nothing found | The extracted text may be incomplete. |

Recommendation: alpha_e = 3.5 for carded ring-spun cotton knitting yarn, range 3.2-4.0 (below the Uster 3.9 carded threshold; inside the measured knitting yarns 2.8-3.0 (blend) and 3.6-4.8 (Sitotaw)). The current placeholder 3.2 sits at the low end; 3.5 gives Ne 12: 12.1 TPI. The value rests on the Uster threshold (secondary) and the Sitotaw/Hasani yarns; it is a judgement, not a measurement. Best resolution: K supplies the real yarn TPI (task 76).

Code change (recommended, not made): scripts/yarn_model/yarn_defaults.py, `TWIST_MULT = 3.5`, comment: "alpha_e 3.5: knitting cotton ring yarn, range 3.2-4.0; below the Uster knitting/weaving threshold 3.9 carded / 3.7 combed (secondary, Rao slides); Sitotaw and Subramanian 2016 knitted carded cotton at 3.6-4.8; Hasani 2014 knitted cotton/PES at 2.8-3.0. Placeholder until the real TPI is entered." Effect on the free radius is small (Neckar law, mu rises slowly with twist); rerun test_packing after the change.

## Caveat 11: yarn-on-yarn friction

| Source | Value | Conditions |
|---|---|---|
| J. Natural Fibers (DOAJ record 4b2f452b..., "Dec 2022"; abstract via search snippet only, article not read; K's DOI 10.1080/15440478.2021.1875349 was NOT confirmed to be this record) | mu 0.32 compact, 0.36 ring, 0.45 OE after finishing; 0.35 / 0.40 / 0.52 after dyeing | cotton yarns unravelled after wet processing; own apparatus, not D3412 |
| Hobbs and Ridge, J. Strain Analysis (Imperial, spiral.imperial.ac.uk) | D3412 analysis can differ by up to 40 % in mu | rope yarns; abstract level only |
| ASTM D3412 | boundary friction over a specified length; poor between-laboratory precision | standard text paywalled, not read |

Recommendation (provisional): keep mu 0.5 as the upper value; the measured ring-spun cotton figures are 0.36-0.40 (abstract level). Suggested sensitivity range 0.35-0.5, central 0.4 if K accepts the measured value over the fibre-fibre fit. Not verified: load dependence (Howell's law) and crossed-yarn versus parallel; no source found. Code change: none until the article is read; if adopted, `mu=0.4` in yarn_defaults.py with the comment "ring-spun cotton yarn-on-yarn 0.36-0.40 (J. Natural Fibers, abstract level), Xiong 2026 fibre fit 0.5 kept as upper bound".

## Caveat 10: yarn set (ref_scale 0.4)

Search found no source measuring curvature retained by yarn unravelled from relaxed cotton knits. Leads only: Postle and Munden 1967, J. Text. Inst. (dry relaxed loop configuration), not obtained; Spencer p. 281 dry/wet/fully relaxed constants (already used). Recommendation: no change; 0.4 stays an estimate resting on J. Text. Inst. 1954 stress relaxation (30-50 % per day, abstract) and Nasir 2013 (qualitative). Suggested sensitivity range 0.2-0.6. Mark as UNSOURCED magnitude.

## Could not get

- Sitotaw and Subramanian 2016 PDF: downloads.hindawi.com and Wiley blocked (Cloudflare 403); Internet Archive PDF copy was a blank placeholder. Read only an archived HTML text (tables missing). Not saved to the claude folder.
- Rieter Manual of Spinning Vol. 1 (twist coefficient section): the short-staple manual PDF exceeded the fetch size limit.
- J. Natural Fibers yarn friction article, ASTM D3412 text, Hobbs and Ridge full text.

## NOT DONE (to resume later)

- Caveat 10: Postle and Munden 1967; KES-FB2 bending hysteresis 2HB of cotton yarn; bending stress relaxation; dry vs wet relaxation set; unravelled-yarn crimp measurements.
- Caveat 11: Lindberg and Gralen, Gupta, Ajayi, Roeder, Chattopadhyay; Howell exponent n for cotton; crossed versus parallel yarns; finish and sizing; confirm the DOI above.
- Caveat 13: Rieter Manual Vol. 1 and Lord's Handbook of Yarn Production twist multiplier tables; Cotton Inc. ISP 1006 "Cotton Spun Yarns for Knit and Woven Fabrics" (found in search, cottoninc.com PDF, not read: likely the best source for knitting alpha_e).

## Continuation 2026-12-09 night

Only this note was edited. One PDF saved to the claude folder (see Q2); SOURCES.md NOT yet updated (the coordinator should add the entry).

### Q1. Twist multiplier (caveat 13)
- Cotton Incorporated ISP 1006 "Cotton Spun Yarns for Knit and Woven Fabrics" (cottoninc.com, free) was fetched and its text read (12 pages). It gives NO numeric twist multiplier. Only qualitative statements: combed yarns can be spun with lower twist than carded (text near "Combed yarns can also be spun with lower twist levels"); filling yarns have lower twist than warp; "Cotton-spun yarns for knitting ... need no sizing and less twist ... softer yarn and fabric", torque/liveliness to be minimal (section "Yarn requirements" / knit fabrics, last pages; page number not confirmed in the text layer).
- Cotton Inc. TRI 2006 "Yarn Requirements for Knitting" (read, 10 pages): no twist multiplier value either; only says the twist needed is a purchasing issue.
- Cotton Inc. TRI 2002 (already in the claude folder) tested ring-spun twist multiples 3.0, 3.5, 4.0 (search snippet of the abstract; skew falls with lower torque): these are tested levels, not a recommendation.
- NPTEL (Das) FAQ pages found by search contain no hosiery value. Slide-deck claims (Uster 3.7 combed / 3.9 carded thresholds; hosiery twist 12-15 % below warp; "less twist for hosiery") remain SECONDARY. No primary page giving 3.2-3.6 for hosiery cotton was found.
- Recommendation: unchanged from above: alpha_e 3.5, range 3.2-4.0, judgement not measurement; primary sources support only "less twist than weaving yarn". Best fix remains K's real TPI (task 76).

### Q2. Yarn-on-yarn friction (caveat 11)
- NEW, MEASURED, open access: Ute (Bedez Ute), Tekstil ve Konfeksiyon 26(1), 2016, 55-63, "A Comparative Study Between the Dynamic Friction Characteristics of Compact and Siro Yarns". Saved: claude folder, "Ute's A Comparative Study Between the Dynamic Friction Characteristics of Compact and Siro Yarns.pdf" [claude folder]. Method (p. 58): CTT tester, ASTM D3108/D3412 formulas, yarn in contact with itself, 3 turns, 35 degree apex angle (twisted-strand), 100 m/min, constant input tension (value not found in the text). Cotton ring-spun yarns (twist factor alpha_e given in Table 2, values not read). Result, Tables 6 and 7 (pp. 60-61): mu_YY (yarn-yarn, DYNAMIC) ring 0.181 (mean over counts), compact 0.183, siro 0.182; by count Ne 20 0.17, Ne 30 0.19, Ne 40 0.18 (the ordering in the Table 7 text layer is partly garbled: read with care). Yarn-metal 0.15-0.31 for comparison. Finer yarns tend to higher friction; review part of the paper says mu rises with twist factor and with surface roughness, and that load (input tension) changes the value; no Howell exponent given.
- Contrast: J. Natural Fibers abstract (0.36 ring, 0.40 after dyeing; unravelled from fabric, own apparatus; from the earlier note) and Xiong fit 0.5. Dynamic sliding at 100 m/min with a 35 degree twisted-strand (about 5 turns of 3) gives 0.18; static/boundary and wet-processed yarns give 0.36-0.40. The 2x spread is itself the uncertainty (Hobbs and Ridge: formula choice alone up to 40 %).
- DOI 10.1080/15440478.2021.1875349: could not be confirmed as the DOAJ record; no open citing source with numbers found. Capstan-vs-twist load dependence (Howell F = a N^n): no cotton-yarn n found.
- Recommendation: mu = 0.4 central (0.18 dynamic lower bound, 0.5 upper); the project mu is a static-stick (Coulomb) value, so use the higher measured static-type values (0.36-0.40) rather than 0.18; range 0.2-0.5. Magnitude choice remains a judgement; mark UNSOURCED beyond "within the measured 0.18-0.52".

### Q3. Yarn set (caveat 10)
- Search found only fabric-level KES context (2HB and 2HG5 are measures of inter-yarn / inter-fibre friction; 100 % cotton shows the largest 2HB among cotton/PLA knits; residual curvature RB is a separate KES measure): none gives yarn-level 2HB/B or the share of loop curvature that stays after dry relaxation. Postle and Munden 1967 not reachable through any open citing source. The tubitak KES paper (aj.tubitak.gov.tr, muh-27-3-4-0205-13) could not be fetched (DNS failure) and was not read.
- Recommendation: no source found; keep ref_scale (yarn set) 0.4 as an estimate, sensitivity 0.2-0.6, UNSOURCED magnitude. Lead for next time: Ucar 2000 (already used) for fabric curvature after dry relaxation; KES 2HB/B ratio of cotton yarns (Kawabata-type data), Postle and Munden 1967.

### NOT DONE (continuation 2026-12-09 night)
- Q1: Rieter manuals, Uster/LMW, primary page for hosiery alpha_e; Ute 2016 Table 2 twist factors not read.
- Q2: input tension of Ute's test; Howell exponent n for cotton; DOI 10.1080/15440478.2021.1875349 numbers; SOURCES.md entry for Ute 2016.
- Q3: Postle and Munden 1967; KES yarn-level 2HB/B; tubitak KES paper (fetch failed); unravelled-yarn crimp data.
