# Documents and uploads

Open [the document hub](https://jalulia.github.io/nkdpk/hub/) to browse PDF, HTML and presentation originals. The image selection workflow remains in [the master image library](https://jalulia.github.io/nkdpk/library/).

## Uploading

Open the private owner shortcut or choose **Owner access** and enter the document-hub key or existing visual-boards editing key. Remembered owner access is reused only for owner actions. Every upload has its own title, optional version, source date and notes; the upload timestamp is recorded separately by the server.

Choose or drop files, check each row, then choose **Upload to hub**. This explicitly publishes successfully completed files to the shared hub. Supported extensions are `.pdf`, `.html`, `.htm`, `.ppt`, `.pptx`, `.ppsx`, `.potx`, `.odp` and `.key`. The server limit is 50 MiB per file. HTML should be self-contained: companion folders and local linked assets are not uploaded. A new version is a new file; the previous version remains available until explicitly archived.

Uploads run sequentially. Each file receives a signed storage upload URL, transfers directly to storage, then completes server verification before it becomes public. Failed rows keep their metadata for retry while the tab stays open. The upload queue is not persisted across reloads.

**Permanently archive** removes an uploaded document from the public hub. There is no restore control, and uploading identical bytes cannot reintroduce an archived file. Source-archive entries supplied by `catalog.json` have no archive button; their archive policy is managed separately.

## Preview and access

PDFs open directly. Presentation files download in their original formats. HTML is fetched without credentials, given a restrictive content security policy, and rendered through a temporary HTML Blob in an iframe with `sandbox="allow-scripts"`, without `allow-same-origin`. Source-supplied base elements are removed and a base URL pointing to the hosted original is inserted, so archived HTML can load its companion images and styles. Uploaded single-file HTML still needs its assets embedded or publicly hosted. The Blob is revoked when the preview closes. This supports HTML rendering even when the hosting service serves an original as plain text. Previews receive no editor credentials and cannot submit forms, make data requests, or embed further frames. Public visitors can browse and download active documents; uploads and archival require an owner session.

The static `catalog.json` is `{ "documents": [...] }`, using the same public document shape as the service. Entries merge with service documents by ID. Static entries retain their original URLs and display **Source archive** instead of implying a new upload date. A missing static catalog is treated as an empty archive; failure of one source still allows the other source to display.

Service: `https://ycolvxmvcmxfnuicgfay.supabase.co/functions/v1/nkdpk-hub`.

- Public `GET /`; authenticated `GET /owner` includes archived and pending uploads.
- Authenticated `POST /upload-url`, signed `PUT`, then authenticated `POST /complete`.
- Authenticated `POST /{id}/archive` permanently archives an uploaded document.
- `GET /file/{id}` serves active originals; `?download=1` requests download.
- Hub owner unlock uses `POST /unlock`; legacy board owner unlock uses the existing boards service.

Hub credentials use `nkdpk.hub.browser.editor.v1` in local storage and `nkdpk.hub.editor.v1` in session storage. Existing board access keys and sessions use `nkdpk.browser.editor.v1` and `nkdpk.boards.editor.v1`; hub unlock never overwrites them. A private `#edit=` fragment is removed immediately and requires the owner to choose **Unlock uploads**. Never commit or share an owner shortcut, key, or session token.
