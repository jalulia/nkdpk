# Master image library

Open [the library](https://jalulia.github.io/nkdpk/library/).

1. Search or filter the collection. Open a preview to inspect a piece, or follow **Open original** for its source file.
2. Check pieces, then open **Selection**. Move them earlier or later and add discussion notes.
3. Use **Export selection** to save the order, notes, source IDs and hashes. Send that JSON back with your feedback; it identifies the exact pieces to assemble or revise.
4. Use **Make PDF** and choose **Save as PDF**, landscape, with browser headers and footers turned off. The PDF contains the selected sequence, one piece per page, with continuation pages for long notes.

Selections are saved in this browser only. Export a JSON copy to move them to another browser or device. Import validates source hashes before replacing the current selection. A selection is a discussion aid, not a design approval.

## Versions and dates

The catalog version identifies the collection snapshot. Source dates use explicit filename or document evidence; an unknown source date remains unknown. The November 30 archive date does not imply that every piece was created that day. Earlier and withdrawn concepts remain selectable with archive labels.

`catalog.json` records source hashes, original paths, aliases and date evidence. Thumbnail and preview images are browsing derivatives; original files retain their source bytes. The audit and known recovery gaps live in the [dated work archive](../work/).

## Local preview

From the repository root, run `python3 -m http.server 8765 --bind 127.0.0.1`, then open `http://127.0.0.1:8765/library/`. ES modules and catalog loading require HTTP rather than opening the HTML file directly.

## Checks

Run `node --test tests/library.test.mjs` for selection ordering, filtering, JSON round trips and source-hash checks. Browser QA should cover search, filtering, selection persistence, reordering, notes, import/export and landscape PDF output at desktop and mobile widths.

## Permanent archive

The November 30 selection of 126 pieces is recorded in `data/library-archive.json`. Those IDs, hashes and source aliases are removed from the public catalog during every build. Historical files remain in dated source snapshots. Importing an old selection cannot bring hidden pieces back.

[Documents & uploads](../hub/) accepts PDFs, HTML studies and presentation files through owner access.
