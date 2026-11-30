# NakedPak recovered collection audit — 2026-11-30

**The available artwork collection contains 216 asset groups on the original 28 direction/shared-study artboards: 159 raster masters/renders and 57 editable vector constructions.** The final source manifest is `../manifest-v03.json` (SHA-256 `118b7514835b39b5eb87e475bf93ab06a86c9261e2473909483891462f817493`).

This is a comprehensive audit of the available recovered artwork and its traced local source files, not a claim that inaccessible source archives have been recovered. Native Illustrator save/reopen and an independent source-to-saved appearance audit have now passed; see the verification section below.

## Original 200 retained

The original `manifest.json` and all original asset files remain unchanged. Every original manifest entry, asset ID, placed rectangle, artboard direction and artboard origin is retained exactly in manifest v03. New rows extend artboards 26–28; none of the original artwork is moved.

- 200 original assets: 151 raster renders and 49 vector constructions.
- Every original file exists and matches its recorded SHA-256.
- All 88 original-resolution generated images are represented.
- All 46 board-read v06 name renders are represented, including exact matches to the local extracted folder and the available source ZIP.
- All 17 extracted Second Sitting/Cut Stock images are represented.
- All 15 selected early-mailer image aliases and the 15 images inside the standalone-image ZIP are exact duplicates of included render files.
- The 46 original clean vector constructions and three R2 preparation icons are retained.

## Sixteen additions found during the audit

Ten omitted authored assets/constructions were recovered, with six exact textured raster companions added to preserve the appearance of procedural SVG effects.

| IDs | Additions | Artboard |
|---|---|---|
| A201–A202 | R2 front-of-pack carton/bag schematic and handling-flap schematic | 28, Shared pack tools |
| A203–A208 | Six clean editable duotone study constructions: BOWL FIRST, DROP IT IN, IT MELTS, in both v07 and v09 | 27, Shared food & material studies |
| A209–A214 | Exact textured raster versions of those six source SVG compositions | 27, paired with their vector construction |
| A215–A216 | Original early yellow mailer flat lettering master and original three-step accordion strip | 26, Early NakedPak mailer |

The source R2 builder had selected only SVGs after index 1, omitting its first two actual schematics. Both are now preserved from `NakedPak_R2_Presentation.html`. The 30 schematic text elements were outlined from the original embedded Poppins-Black font. The R2 PDF independently confirms that the displayed source used that face, including labels whose CSS requested lighter weights. The source dot pattern was expanded into identical vector circles and clipping paths; sharp/librsvg verified the clipped windows. MuPDF's SVG preview ignores those clips, so its leaked-dot render must not be treated as artwork evidence.

The v07/v09 study SVGs use the exact duotone image data and original crops. Their clean title construction uses the Archivo 900, width 62% instance recovered from the available board-read font archive. The exact source filter stack and font were embedded into standalone source SVGs, rendered at 3× in an isolated headless Chrome process, and visually inspected. All six companions are 1200×1560 RGB with an opaque white background. Distressed lettering remains in the original raster companion, while the corresponding clean outlined path remains editable. No artwork was redrawn or substituted.

The two early-mailer flats are preserved as original PNGs. No vector source was invented. Their withdrawn consumer-brand assumption remains explicit in the artboard and study-round labels.

## Final source checks

- **28 artboards; 216 unique IDs; 216 unique file-content hashes.**
- **159 rasters + 57 vectors.**
- **216/216 existing, decodable files with matching manifest SHA-256 hashes.**
- **159/159 raster dimensions match the manifest.**
- **216/216 placement rectangles lie inside their assigned artboard.**
- **57/57 SVGs have no external image/font/file dependencies.** Text in the vector assets is outlined; source photographs inside SVG constructions are embedded data.
- Twelve original vector constructions and six added constructions contain one active photograph each. Expected native Illustrator raster objects: **159 + 12 + 6 = 177**, provided unused SVG definitions are discarded by import. Expected external placed links: **0**.
- Original manifest, original JSX, original PDF, original ZIP and earlier output assets are unchanged.

`manifest-assets.csv` records each final asset's source, hash, dimensions, SVG counts/dependencies and artboard placement. `build-file-inventory.csv` distinguishes manifest artwork from the 49 derived vector PDFs. `source-raster-coverage.csv` checks source aliases; the noncovered entries are the four outside-brand reference photographs and a generated contact sheet, not missing artwork. `source-archive-inventory.csv` hashes every non-metadata entry in the available source ZIPs/PPTX. `inline-svg-inventory.csv` records inspected source SVGs. `audit-summary.json` provides machine-readable results.

## Source scope and exclusions

Inspected source chains include the exact recovered build folder; the project's `generated_images`, `images` and `sources`; the available v06 names source HTML, name PNG folder and board-read ZIP; available v07/v09 HTML studies; R2 source HTML/PDF; Second Sitting/Cut Stock source HTML; source-pack and standalone-image ZIPs; and the available reference/territory presentation corpus.

The 341 board-read reference plates and 36 outside-brand photographs, R1 moodboard media, R2 outside-reference photographs, original prototype evidence photographs, strategy documents, and deck-page/contact-sheet previews are reference or presentation material. They are documented as source context rather than recast as authored direction artwork. The R1 naming continuum is a strategy diagram rather than an identity/pack construction. The v06 general index contains no inline SVG artwork; its 46 name constructions live in the separately audited names source.

This audit does not infer project status or source authority from filesystem dates. Hashes, source content, asset IDs, version labels and the original source-builder relationships establish coverage.

## Unavailable source archives — preserved scope note

The original recovery identified these archive names but could not transfer their bytes:

- `NakedPak_Lettering_Studio_v01_Source.zip`
- `NakedPak_Name_Renders_v01.zip`
- `NakedPak_Editable_Source.zip`
- `NakedPak_Master_Earlier_Explorations_Sources.zip`
- `NakedPak_Studio_v05_Source.zip`
- Other earlier source archives referred to by the original recovery notes, whose exact names/content are not present in the local manifest.

Their contents and overlap remain unknown. No filename-based coverage has been invented. The native master should be extended when those exact sources become available; this audit completes the available collection now.

## Saved native AI — independent verification

Verified file: `../NakedPak_Recovered_Artwork_Master_v02_2.ai`. Illustrator saved and reopened the native document; its completion report records 28 artboards, 216 asset groups, 6,590 paths, 177 embedded rasters, 560 live label text frames, and zero placed links. Existing documents were preserved by the build.

An independent audit opened the saved file’s PDF-compatible content and compared every placed artwork region against its source: all 159 standalone raster assets and all 57 vector constructions. Every one of the 216 asset IDs is present on the expected 28 pages, with no blank or missing artwork regions. All appearance comparisons passed; raster median mean absolute error was 1.76/255 and maximum 4.28/255; vector maximum was 7.05/255 across different PDF/SVG rasterizers. The complete contact sheet was visually reviewed, followed by full-detail checks of the clipped R2 schematic and the highest-difference duotone construction. Clipping, crop, lettering and embedded photographs were intact.

Evidence: `native-pdf-visible-summary.json`, `native-pdf-visible-assets.csv`, `native-pdf-contact-sheet.jpg`, and `../NakedPak_Recovered_Artwork_Master_v02_2_reports/COMPLETE.json`. The source-gap qualification above still applies.
