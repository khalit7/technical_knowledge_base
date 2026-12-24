# Image credits

| File | Title | Author | Licence | Source |
|---|---|---|---|---|
| `docling_pipeline.webp` | Figure 1: Sketch of Docling's default processing pipeline | Christoph Auer, Maksym Lysak, Ahmed Nassar et al. (IBM Research), Docling Technical Report, arXiv 2408.09869 v5 | CC BY 4.0 | https://arxiv.org/html/2408.09869v5/Pipeline.png (abstract: https://arxiv.org/abs/2408.09869) |
| `page_digital.webp`, `page_scan.webp`, `table3.webp` | Page 5 and its Table 3 of "Common Carotid Intima Media Thickness and Ankle-Brachial Pressure Index Correlate with Local but Not Global Atheroma Burden" | Weir-McCall, Khan, Lambert, Adamson, Gardner, Gandy, Ramkumar, Belch, Struthers, Rauchhaus, Morris, Houston, PLOS ONE 9(6): e99190, 2014 | CC BY 4.0 | https://doi.org/10.1371/journal.pone.0099190 (PMC4059661) |

The three were drawn from the PDF by `src/runs/feature.py`. Changes: scaled down; `page_scan.webp` was turned, blurred and given noise by `src/runs/pages.py` to look like a scan.

Converted from the 1200 by 420 PNG with `cwebp -q 80 -resize 900 0` (17 KB). Not used: DocLayNet's figures (arXiv non-exclusive licence) and the Docling report's Figure 2 (it reproduces author e-mail addresses).
