# NakedPak recovered artwork collection v01

200 placed assets across 28 direction and shared-study artboards: 151 embedded raster renders and 49 vector studies. This is an incomplete recovery, not the requested final all-work native Illustrator master. See SOURCE_GAPS.md for the source packages that remain inaccessible.

## Files

- NakedPak_Recovered_Artwork_Master_v01.pdf: one page per direction, embedded images, vector paths, optional-content layers, and direction bookmarks. Open all pages in Illustrator to import them as artboards. Import behavior has not been verified in Illustrator in this session.
- Build_NakedPak_Master.jsx: builds a new native AI directly from the organized source assets. It creates named artboards, direction layers, round sublayers, and one named group per asset. Labels are locked; artwork stays editable. Images are embedded. It chooses a new filename if the target already exists.
- manifest.json: placement, direction, source path, SHA-256, and study-round data for every asset.
- assets/vectors: recovered, outlined SVG constructions, plus the three original R2 preparation icons.
- assets/renders: original-resolution available raster files. Embedded lettering inside a rendered image remains raster.
- NakedPak_New_Chat_Prompt.md: the requested prompt for a second design chat.

## Build the native Illustrator file

Unzip the build package, keeping its folder structure. In Illustrator choose **File → Scripts → Other Script**, then select **Build_NakedPak_Master.jsx**. The script saves **NakedPak_Recovered_Artwork_Master_v01.ai** beside itself and writes Illustrator_build_log.txt. Leave Illustrator running until its completion dialog appears. The full collection may take several minutes to import.

The script has passed a JavaScript syntax check but could not be executed in Illustrator here. The application is installed; launch and automation did not succeed in this environment. No native .ai has been produced or claimed.

## Scope and fidelity

The current four direction renders, earlier type-and-pack sheets, local November round-two renders, the Second Sitting and Cut Stock presentation images, 46 board-read v06 name renders, their 46 matching vector constructions, and three R2 preparation icons are included. The early yellow NakedPak mailer is kept on a labeled archive artboard because its consumer-brand premise was withdrawn. Shared food, portion, and material studies have their own artboard. Historical and rejected iterations are preserved; inclusion is not a recommendation.

The board-read v06 studies are existing font-based constructions. They are not newly drawn bespoke logotypes. Their font outlines were recovered from the fonts embedded in the source HTML; curved lettering, background photo crops, and ruled-paper patterns were converted to portable vector geometry. Procedural paper grain and distress remain in the paired original raster, while the companion vectors expose the clean editable construction. Some v06 studies intentionally incorporate reference photographs; those photographs remain raster within the vector construction.

The latest custom Lettering Studio v01 source and several earlier archive packages are not included because source transfer failed. This package should be extended when those exact sources become available, rather than treated as complete.

## Checks completed

All 28 PDF pages rendered. All 200 assets fit within their artboards. The master contains vector drawing operators as well as embedded image objects. SVG text was outlined so editing the supplied vector constructions does not require installing their fonts. The placement manifest records original source provenance and hashes. Final native-AI import and save require the Illustrator run described above.
