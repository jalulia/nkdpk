#!/usr/bin/env python3
"""Snapshot available NakedPak work and build a hash-indexed, browsable image catalog.

python3 tools/build_library.py --workspace /path/to/NakedPak
Requires Pillow and PyMuPDF. Source dates are never inferred from filesystem times.
The archive date labels ingestion, not authorship. Large PDFs/ZIPs go to a release.
"""
import argparse
import hashlib
import io
import json
import os
import re
from collections import Counter
from pathlib import Path
from urllib.parse import quote

import fitz
from PIL import Image, ImageOps

REPO = Path(__file__).resolve().parents[1]
VERSION = '2026-11-30-v01'
DATE = '2026-11-30'
RELEASE = 'https://github.com/jalulia/nkdpk/releases/download/archive-' + VERSION + '/'
LIB = REPO / 'library'
ARCHIVE = REPO / 'work' / VERSION
IMAGE_EXTS = {'.png', '.jpg', '.jpeg', '.webp', '.svg'}
TEXT_EXTS = {'.json', '.csv', '.md', '.txt', '.py', '.jsx', '.js', '.cjs', '.html', '.css', '.mjs'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def slug_title(path):
    return re.sub(r'[-_]+', ' ', path.stem).strip()


def relative(path):
    return os.path.relpath(path, LIB).replace(os.sep, '/')


def jpg(image, path, size):
    image = ImageOps.exif_transpose(image).convert('RGBA')
    image.thumbnail((size, size), Image.Resampling.LANCZOS)
    white = Image.new('RGB', image.size, 'white')
    white.paste(image, mask=image.getchannel('A'))
    path.parent.mkdir(parents=True, exist_ok=True)
    white.save(path, 'JPEG', quality=92, optimize=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--mindgut', type=Path, default=Path.home() / 'Mindgut')
    parser.add_argument('--downloads', type=Path, default=Path.home() / 'Downloads')
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    home = Path.home()
    recovered = workspace / 'output/illustrator-master-v01-recovered'
    roots = {'workspace': workspace, 'mindgut': args.mindgut, 'downloads': args.downloads}
    for directory in [ARCHIVE, LIB / 'thumbs', LIB / 'previews']:
        directory.mkdir(parents=True, exist_ok=True)

    def source_key(path):
        for key, root in roots.items():
            try:
                return key + '/' + path.relative_to(root).as_posix()
            except ValueError:
                pass
        return 'external/' + path.name

    def redact(text):
        for key, root in sorted(roots.items(), key=lambda x: len(str(x[1])), reverse=True):
            text = text.replace(str(root), 'source://' + key)
        text = text.replace(str(home), 'source://user-home')
        return text

    candidates = []
    def add_tree(base):
        if base.exists():
            candidates.extend(p for p in base.rglob('*') if p.is_file())

    for name in ['NKP-R2-Hype-v04', 'pdf', 'reference-reset-v04', 'round2-four-directions-v01',
                 'illustrator-master-v02-compatible']:
        add_tree(workspace / 'output' / name)
    add_tree(recovered)
    for name in ['NakedPak_Miso_Mushroom_Art_Direction.pdf', 'NakedPak_15_Standalone_Images.zip', 'image-manifest.json']:
        candidates.append(workspace / 'output' / name)
    for name in ['NAMING_CORRECTION.md', 'review-log.md', 'build_deck.py', 'prototype.pdf']:
        candidates.append(workspace / name)
    candidates.extend(workspace.glob('prototype-*.jpeg'))
    add_tree(workspace / 'sources')
    add_tree(workspace / 'generated_images')
    add_tree(workspace / 'images')
    add_tree(args.mindgut / 'NakedPak')
    study = args.mindgut / 'sandbox/nkdpk_study'
    for name in ['v06_index.html','v06_board.json','v06_names.html','v06_names.json','v07_index.html',
                 'v07_board.json','names_sheet_1.jpg','names_sheet_2.jpg','brief.md']:
        candidates.append(study / name)
    add_tree(study / 'names_png')
    for pattern in ['NKP-ID-R1-visual-references-appendix-v*.pdf',
                    'NKP-NAM-R1-visual-story-and-names-v02*',
                    'NakedPak_R1_Presentation*', 'NakedPak_Second_Sitting_and_Cut_Stock.html']:
        candidates.extend(args.downloads.glob(pattern))

    def include(path):
        if not path.is_file() or path.name.startswith(('.', '~')) or path.suffix.lower() in {'.tmp', '.pyc'}:
            return False
        if any(part in {'private', '__pycache__', '.git', 'node_modules'} or part.endswith('_reports') for part in path.parts):
            return False
        if 'Import_Probe' in path.name or path.name.startswith('Probe_'):
            return False
        # Review pass images are derivative QA; the draft PDF and critique retain the version.
        if 'review' in path.parts and path.suffix.lower() in IMAGE_EXTS:
            return False
        return True

    paths = sorted({p for p in candidates if include(p)},
                   key=lambda p: (0 if p.is_relative_to(recovered) else 1, source_key(p)))
    inventory, by_source, by_hash = [], {}, {}
    # Existing repository binaries can be reused without publishing another copy.
    for path in sorted((REPO / 'assets').rglob('*')):
        if path.is_file() and path.suffix.lower() in IMAGE_EXTS and '/thumbs/' not in str(path):
            by_hash.setdefault(digest(path.read_bytes()), path)
    release_names = {}
    for path in paths:
        data = path.read_bytes()  # One immutable byte snapshot for hashing and copy.
        sha = digest(data)
        key = source_key(path)
        rec = {'source': key, 'filename': path.name, 'sha256': sha, 'size': len(data),
               'archivedDate': DATE, 'sourceDate': None, 'dateBasis': 'Unknown; no filesystem date used'}
        tokens = re.findall(r'(?i)(?<![a-z0-9])(?:v\d+|r\d+)(?![a-z0-9])', key)
        rec['versionTokens'] = list(dict.fromkeys(tokens))
        if '/2026-11-24-board-read-v09/' in key or ('/nkdpk_study/v0' in key):
            rec.update(sourceDate='2026-11-24', dateBasis='Visible date in source presentation')
        elif '/NKP-R2-Hype-v04/' in key:
            rec.update(sourceDate=DATE, dateBasis='Package source audit explicitly dated 30 Nov 2026')
        elif key.startswith('downloads/NKP-NAM-R1-visual-story-and-names-v02') or 'NKP-ID-R1-visual-references-appendix-v03' in key:
            rec.update(sourceDate='2026-11-24', dateBasis='Visible source presentation date')
        if (path.suffix.lower() in {'.pdf', '.zip', '.ai'} and len(data) >= 10_000_000) or len(data) >= 90_000_000:
            filename = path.name
            if filename in release_names and release_names[filename] != sha:
                filename = path.stem + '-' + sha[:8] + path.suffix
            release_names[filename] = sha
            rec.update(status='pending-large-file', releaseFilename=filename, destination=RELEASE + quote(filename))
        else:
            dest = ARCHIVE / 'files' / key
            # Loose aliases are represented by the canonical bytes already saved.
            is_loose = key.startswith(('workspace/generated_images/', 'workspace/images/')) or '/names_png/' in key
            if is_loose and sha in by_hash:
                dest = by_hash[sha]
                rec['status'] = 'duplicate'
            else:
                captured = data
                if path.suffix.lower() in TEXT_EXTS:
                    try:
                        captured = redact(data.decode('utf-8')).encode('utf-8')
                    except UnicodeDecodeError:
                        pass
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(captured)
                rec['status'] = 'archived'
                if captured != data:
                    rec['redaction'] = 'User-specific absolute source roots replaced with source:// labels.'
                    rec['archivedSha256'] = digest(captured)
            rec['destination'] = dest.relative_to(REPO).as_posix()
            by_hash.setdefault(sha, dest)
        inventory.append(rec)
        by_source[path] = rec

    manifest = json.loads((recovered / 'manifest-v03.json').read_text())
    catalog, assets_by_hash = [], {}
    preview_errors = []
    def add_asset(path, **meta):
        if not path.exists():
            preview_errors.append({'source': source_key(path), 'error': 'source missing'})
            return
        sha = digest(path.read_bytes())
        alias = source_key(path) if not path.is_relative_to(REPO) else 'github/' + path.relative_to(REPO).as_posix()
        if sha in assets_by_hash:
            asset = assets_by_hash[sha]
            if alias not in asset['aliases']:
                asset['aliases'].append(alias)
            return asset
        rec = by_source.get(path)
        original = REPO / rec['destination'] if rec and not rec['destination'].startswith('https:') else path
        if path.is_relative_to(REPO):
            original = path
        asset = {'id': meta.pop('id', 'IMG-' + sha[:12].upper()), 'title': slug_title(path),
                 'direction': 'Other studies', 'round': 'Unversioned source',
                 'type': 'vector' if path.suffix.lower() == '.svg' else 'raster',
                 'status': 'study', 'date': None, 'dateBasis': 'Creation date unknown',
                 'sha256': sha, 'aliases': [alias], 'original': relative(original)}
        image_source = meta.pop('image_source', path)
        asset.update(meta)
        try:
            if image_source.suffix.lower() == '.svg':
                doc = fitz.open(image_source)
                page = doc[0]
                scale = min(1600 / page.rect.width, 1600 / page.rect.height)
                pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
                image = Image.open(io.BytesIO(pix.tobytes('png')))
            else:
                image = Image.open(image_source)
            asset['width'], asset['height'] = image.size
            name = asset['id'] + '.jpg'
            jpg(image.copy(), LIB / 'thumbs' / name, 480)
            jpg(image.copy(), LIB / 'previews' / name, 1600)
            asset['thumbnail'] = 'thumbs/' + name
            asset['preview'] = 'previews/' + name
        except Exception as exc:
            preview_errors.append({'id': asset['id'], 'source': alias, 'error': str(exc)})
            # The exact SVG remains usable in the browser even if the rasterizer fails.
            asset['thumbnail'] = relative(original)
            asset['preview'] = relative(original)
        catalog.append(asset)
        assets_by_hash[sha] = asset
        return asset

    for board in manifest['artboards']:
        for entry in board['assets']:
            path = recovered / entry['file']
            preview = recovered / 'audit-v02/svg-reference-renders' / (entry['id'] + '.png')
            info = dict(id=entry['id'], title=entry['label'], direction=entry['direction'], round=entry['round'],
                        type=entry['type'], notes=entry.get('notes', ''),
                        status='archive' if 'early nakedpak' in entry['direction'].lower() else 'study')
            if info['status'] == 'archive':
                info['notes'] = 'Historical concept: NakedPak consumer-brand premise withdrawn. ' + info['notes']
            if 'Board-read v06' in entry['round'] or 'Board-read v07' in entry['round'] or 'Board-read v09' in entry['round']:
                info.update(date='2026-11-24', dateBasis='Dated source presentation; recovery audited 2026-11-30')
            if preview.exists():
                info['image_source'] = preview
            add_asset(path, **info)

    # Other preserved images, excluding audit composites and preview copies.
    for path in paths:
        if path.suffix.lower() not in IMAGE_EXTS:
            continue
        if path.is_relative_to(recovered) and not path.is_relative_to(recovered / 'assets'):
            continue
        key = source_key(path)
        if '/assets/raster/lettering/' in key:
            continue  # Same lettering appears as selectable original SVG.
        meta = {}
        if path.is_relative_to(recovered):
            meta.update(direction='Earlier recovered assets', round='Earlier recovered source versions', status='archive')
        elif '/NKP-R2-Hype-v04/' in key:
            meta.update(direction='Hype v04', round='R2 Hype v04', date=DATE,
                        dateBasis='Source audit explicitly dated 30 Nov 2026')
            if path.suffix == '.svg':
                match = workspace / 'output/NKP-R2-Hype-v04/assets/raster/lettering' / (path.name + '.png')
                if match.exists():
                    meta['image_source'] = match
            if path.name.startswith('ref-'):
                meta.update(direction='Outside references', status='reference')
            elif path.name.startswith('original-'):
                meta.update(direction='Product prototypes', status='reference', date=None, dateBasis='Original photograph date unknown')
            elif 'gosh' in path.name:
                meta['direction'] = 'Gosh'
            elif 'supper' in path.name or 'ssc' in path.name:
                meta['direction'] = 'Secret Supper Club'
        elif path.name.startswith('prototype-'):
            meta.update(direction='Product prototypes', round='Client supplied product photographs', status='reference')
        elif path.parent.name == 'sources':
            meta.update(direction='Outside references', round='Source references', status='reference')
        elif path.name.startswith('names_sheet'):
            meta.update(direction='Naming overview', round='Board-read v06', date='2026-11-24', dateBasis='Source presentation date')
        add_asset(path, **meta)

    # Existing repository plates retain their source captions and URLs.
    pin_path = REPO / '07-presentations/2026-11-24-board-read-v06/manifest.json'
    pins = json.loads(pin_path.read_text())
    pin_lookup = {p['num']: p for p in pins['pins']}
    for path in sorted((REPO / 'assets').rglob('*')):
        if not path.is_file() or path.suffix.lower() not in IMAGE_EXTS or '/thumbs/' in str(path):
            continue
        meta = dict(status='reference', direction='Outside references', round='Reference library')
        if '/plates/' in str(path):
            pin = pin_lookup.get(path.stem, {})
            meta.update(title=pin.get('title') or ('Reference ' + path.stem), round='Board-read reference plates',
                        sourceUrl=pin.get('pin_url', ''), date=pins.get('captured'), dateBasis='Reference capture date; artwork creation date unknown')
        elif '/names-v06/' in str(path):
            meta.update(status='study', direction='Naming studies', round='Board-read v06', date='2026-11-24', dateBasis='Dated presentation')
        elif '/ways-in/product/' in str(path):
            meta.update(direction='Product prototypes', round='Ways In source photographs', date=None, dateBasis='Original photograph date unknown')
        elif '/ways-in/' in str(path):
            meta.update(round='Ways In references', date='2026-11-25', dateBasis='Reference capture date; artwork creation date unknown')
        add_asset(path, **meta)

    # Add all exact aliases after cataloging, including loose generated-image paths.
    for path, rec in by_source.items():
        if rec['sha256'] in assets_by_hash:
            asset = assets_by_hash[rec['sha256']]
            if rec['source'] not in asset['aliases']:
                asset['aliases'].append(rec['source'])

    result = {'version': VERSION, 'date': DATE, 'title': 'NakedPak master image library',
              'dateNote': 'Collection date is ingestion. Per-piece dates state their evidence; unknown dates are not guessed.',
              'coverage': 'Available local work and existing GitHub image assets. Unavailable Library archives are documented in source gaps.',
              'assets': catalog, 'previewErrors': preview_errors}
    (LIB / 'catalog.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    stats = {'sourceFiles': len(inventory), 'catalogImages': len(catalog),
             'statuses': dict(Counter(x['status'] for x in inventory)), 'previewErrors': len(preview_errors),
             'archivedBytes': sum(x['size'] for x in inventory if x['status'] == 'archived'),
             'releaseBytes': sum(x['size'] for x in inventory if x['status'] == 'pending-large-file')}
    inventory_doc = {'version': VERSION, 'date': DATE, 'dateBasis': 'Archive ingestion date, not file creation date',
                     'sourceRoots': {'workspace': 'NakedPak project workspace', 'mindgut': 'Mindgut project sources', 'downloads': 'Selected NakedPak downloads'},
                     'exclusions': ['Private source inputs and private/ folders', 'Caches and transfer/session files', 'Illustrator probes and run logs', 'Derivative review screenshot passes'],
                     'stats': stats, 'files': inventory}
    (ARCHIVE / 'inventory.json').write_text(json.dumps(inventory_doc, indent=2, ensure_ascii=False) + '\n')
    readme = '# Available-work snapshot — 2026-11-30 v01\n\n'
    readme += 'This dated snapshot preserves the available local work and its original version names. The date is the archive date; it does not establish when undated artwork was made.\n\n'
    readme += f"The image library contains {len(catalog)} unique images, including all 216 audited A-series assets. Exact duplicates share one selectable record and retain their source aliases.\n\n"
    readme += 'Original image bytes are preserved. Text copies replace personal absolute source roots with `source://` labels; `inventory.json` records both original and archived hashes when this redaction changed bytes. HTML and source-package relative asset paths are retained.\n\n'
    readme += 'PDF/ZIP files of 10 MB or more are stored with the accompanying GitHub release; the inventory records their exact names, hashes, size, and URL. `pending-large-file` means the upload still needs verification.\n\n'
    readme += 'The recovered master remains an available-source collection: the source-gap records preserve the named Library packages that could not be recovered. Earlier yellow NakedPak consumer-mailer concepts remain historical and are labeled in the image library. Inclusion is not approval.\n\n'
    readme += '[Browse the master image library](../../library/) · [Full source inventory](inventory.json)\n'
    readme += '\n## Presentation and source files\n\nCalendar dates below come from source content. “Undated” does not mean recent. Release links become usable when the pending uploads are verified.\n\n'
    readme += '| File | Source date | Delivery |\n| --- | --- | --- |\n'
    for record in sorted(inventory, key=lambda r: r['source']):
        name = record['filename']
        source = record['source']
        if Path(name).suffix.lower() not in {'.pdf', '.pptx', '.ai', '.zip'} or '/artboards/' in source:
            continue
        target = record['destination']
        if not target.startswith('https:'):
            target = os.path.relpath(REPO / target, ARCHIVE).replace(os.sep, '/')
        state = 'Release upload pending' if record['status'] == 'pending-large-file' else 'Archived file'
        readme += f"| [{name}]({quote(target, safe=':/')}) | {record['sourceDate'] or 'Undated'} | {state} |\n"
    (ARCHIVE / 'README.md').write_text(readme)
    print(json.dumps(stats, indent=2))
    if preview_errors:
        print(json.dumps(preview_errors, indent=2))


if __name__ == '__main__':
    main()
