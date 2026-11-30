# NakedPak native Illustrator master — verified 30 November 2026

Open **NakedPak_Recovered_Artwork_Master_v02_2.ai** in this folder. This is a native document created, saved, closed and reopened by Adobe Illustrator 2026 on this Mac. It is not the earlier PDF renamed as AI.

Exact path:
`source://workspace/output/illustrator-master-v01-recovered/NakedPak_Recovered_Artwork_Master_v02_2.ai`

## Verified contents

- 28 named artboards and corresponding direction layers.
- 216 named source-asset groups in study-round sublayers, with source paths and SHA-256 provenance notes.
- 159 standalone embedded raster masters/renders and 57 editable vector constructions.
- 177 embedded native raster objects in total: the 159 standalone assets plus 18 photographs inside vector constructions.
- 6,590 native path items, 560 live label text frames, and zero external placed items or unembedded raster objects.
- All 216 assets retain their native content and bounds through save/reopen; the original open `Untitled-1` document was preserved.
- All 28 PDF-compatible artboard pages render; every asset ID is present. Source-file hashes, artboard dimensions and per-asset content checks pass.

Typography within the recovered vector constructions is outlined and editable as paths. The generated board labels remain live Arial text. Photographed/rendered lettering remains part of its image. Original texture-bearing renders accompany their clean editable constructions.

## Audit scope

The original 200 assets, source files, manifest entries and placements remain unchanged. The available-source audit recovered 10 omitted authored assets: two R2 pack schematics, six v07/v09 duotone constructions and two early yellow-mailer flats. Six matching textured raster companions preserve the original procedural appearance of the duotone studies. These 16 additions extend the existing archival/shared boards 26–28. No direction was redesigned.

See [audit-v02/AUDIT_REPORT.md](audit-v02/AUDIT_REPORT.md) for all source chains, additions, exclusions and checks. [manifest-v03.json](manifest-v03.json) is the final 216-asset manifest. [SOURCE_GAPS_v03.md](SOURCE_GAPS_v03.md) retains the unavailable-archive scope note. Newer source archives remain unavailable; this is the completed native master of the audited available collection, not a claim that those archives were recovered.

## Reproducible build and verification

`Build_NakedPak_Master_v02.jsx` resolves every source from this exact project folder, regardless of where Illustrator starts. It uses `manifest-v03.json`, stages SVG 1.1 image references, imports vectors through a destination layer, preserves their source viewport and stacking, embeds rasters, saves to a new filename and reopens that file. It never saves/closes a pre-existing user document. Existing output filenames and report folders cause a fresh numbered filename.

The original manifest grid is translated as a whole by −3350,+4332 points to fit Illustrator's native canvas; all relative artwork geometry, board sizes and placement remain unchanged except the documented extensions to boards 26–28.

Successful native reports are in `NakedPak_Recovered_Artwork_Master_v02_2_reports/`: `assembly-report.json`, `reopen-report.json`, `COMPLETE.json`, `independent-verification.json`, and rendered visual QA. Earlier failed probe/build reports are retained for diagnosis; only the file named above is the completed master.

File size: 738,997,710 bytes.

SHA-256: `26e27192d51c8d318888e00f9f2a8d218ce6104a568645431f5320d8176e4638`
