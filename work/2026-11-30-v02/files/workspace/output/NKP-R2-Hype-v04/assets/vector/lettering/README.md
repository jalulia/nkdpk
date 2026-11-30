# NakedPak R2 lettering originals

Four original Bézier wordmarks, built as filled paths with editable nodes. No font outline or generated raster is used in the wordmarks. All versions retained.

Current import aliases:
- `quiet-gosh.svg` → `01-gosh-soft-v02.svg`
- `loud-gosh.svg` → `02-gosh-loud-v03.svg`
- `secret-ssc.svg` → `03-secret-supper-club-v03.svg`
- `club-ssc.svg` → `04-secret-supper-club-v03.svg`

Use each SVG's viewBox when importing. Black fill is `#111111`; substitute one ink color. Do not stretch the mark nonuniformly. Each letter has a named path ID. The raster directory contains 1400px Quick Look review proofs with white padding, not editable originals. `small-size-proof-v03.png` is a 200px-wide readability check per mark.

Independent critique prompted two rounds of refinement. Current remaining limits: all four need optical proof at actual print size; Secret's fine serifs need minimum-size testing; Club's broad slabs retain a retro association and should be judged in the contemporary food composition, not treated as solved simply because it is custom. No naming clearance or final brand approval is implied.

Reproduce construction in this order: `build_lettering.py`, `nkp_refine_lettering.py`, `nkp_refine_lettering2.py`, `nkp_refine_lettering3.py`. These create the numbered stages and current aliases.
