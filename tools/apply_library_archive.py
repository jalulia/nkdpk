#!/usr/bin/env python3
"""Add immutable source updates and enforce permanent library archive decisions."""
import argparse, copy, hashlib, io, json, os, re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
import fitz
from PIL import Image, ImageOps

REPO = Path(__file__).resolve().parents[1]
IMAGE_EXTS = {'.png', '.jpg', '.jpeg', '.webp', '.svg'}
TEXT_EXTS = {'.json', '.csv', '.md', '.txt', '.py', '.jsx', '.js', '.cjs', '.html', '.css', '.mjs'}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def archive_match(asset, policy):
    """Renaming or recopying a piece must not reintroduce archived work."""
    for record in policy.get('entries', []):
        if asset.get('id') == record['id']:
            return 'id'
        if asset.get('sha256') == record['sha256']:
            return 'sha256'
        if set(asset.get('aliases', [])).intersection(record.get('aliases', [])):
            return 'alias'
    return None

def apply_policy(assets, policy):
    visible, archived = [], []
    for asset in assets:
        (archived if archive_match(asset, policy) else visible).append(asset)
    return visible, archived

def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')

def candidate_paths(workspace, mindgut, downloads):
    paths = []
    def tree(base):
        if base.exists():
            paths.extend(p for p in base.rglob('*') if p.is_file())
    for name in ['NKP-R2-Hype-v04', 'pdf', 'reference-reset-v04', 'round2-four-directions-v01', 'illustrator-master-v02-compatible', 'illustrator-master-v01-recovered']:
        tree(workspace / 'output' / name)
    paths.extend(workspace / 'output' / n for n in ['NakedPak_Miso_Mushroom_Art_Direction.pdf', 'NakedPak_15_Standalone_Images.zip', 'image-manifest.json'])
    paths.extend(workspace / n for n in ['NAMING_CORRECTION.md', 'review-log.md', 'build_deck.py', 'prototype.pdf'])
    paths.extend(workspace.glob('prototype-*.jpeg'))
    for name in ['sources', 'generated_images', 'images']:
        tree(workspace / name)
    tree(mindgut / 'NakedPak')
    study = mindgut / 'sandbox/nkdpk_study'
    paths.extend(study / n for n in ['v06_index.html', 'v06_board.json', 'v06_names.html', 'v06_names.json', 'v07_index.html', 'v07_board.json', 'names_sheet_1.jpg', 'names_sheet_2.jpg', 'brief.md'])
    tree(study / 'names_png')
    for pattern in ['NKP-ID-R1-visual-references-appendix-v*.pdf', 'NKP-NAM-R1-visual-story-and-names-v02*', 'NakedPak_R1_Presentation*', 'NakedPak_Second_Sitting_and_Cut_Stock.html']:
        paths.extend(downloads.glob(pattern))
    def include(path):
        if not path.is_file() or path.name.startswith(('.', '~')) or path.suffix.lower() in {'.tmp', '.pyc'}:
            return False
        if any(part in {'private', '__pycache__', '.git', 'node_modules'} or part.endswith('_reports') for part in path.parts):
            return False
        if 'Import_Probe' in path.name or path.name.startswith('Probe_'):
            return False
        return not ('review' in path.parts and path.suffix.lower() in IMAGE_EXTS)
    return sorted({p for p in paths if include(p)})

def make_preview(path, identifier):
    if path.suffix.lower() == '.svg':
        page = fitz.open(path)[0]
        factor = min(1600 / page.rect.width, 1600 / page.rect.height)
        image = Image.open(io.BytesIO(page.get_pixmap(matrix=fitz.Matrix(factor, factor), alpha=False).tobytes('png')))
    else:
        image = Image.open(path)
    image = ImageOps.exif_transpose(image).convert('RGBA')
    for folder, size in [('thumbs', 480), ('previews', 1600)]:
        reduced = image.copy()
        reduced.thumbnail((size, size), Image.Resampling.LANCZOS)
        white = Image.new('RGB', reduced.size, 'white')
        white.paste(reduced, mask=reduced.getchannel('A'))
        out = REPO / 'library' / folder / (identifier + '.jpg')
        out.parent.mkdir(parents=True, exist_ok=True)
        if not out.exists():
            white.save(out, 'JPEG', quality=92, optimize=True)
    return image.size

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--mindgut', type=Path, default=Path.home() / 'Mindgut')
    parser.add_argument('--downloads', type=Path, default=Path.home() / 'Downloads')
    parser.add_argument('--version', required=True, help='A new immutable YYYY-MM-DD-vNN snapshot')
    parser.add_argument('--base-version', default='2026-11-30-v01')
    args = parser.parse_args()
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}-v\d+', args.version):
        parser.error('--version must be YYYY-MM-DD-vNN')
    snapshot = REPO / 'work' / args.version
    if (snapshot / 'inventory.json').exists():
        parser.error('Snapshot exists. Use a new version; frozen snapshots cannot be overwritten.')
    started = datetime.now(timezone.utc).isoformat()
    date = args.version[:10]
    policy_path = REPO / 'data/library-archive.json'
    policy = json.loads(policy_path.read_text())
    policy_hash = digest(policy_path.read_bytes())
    base = REPO / 'work' / args.base_version
    previous_inventory = json.loads((base / 'inventory.json').read_text())
    full_path = snapshot / 'provenance/catalog-before-archive.json'
    if not full_path.exists():
        older_full = base / 'catalog-all.json'
        if not older_full.exists():
            parser.error('Provide provenance/catalog-before-archive.json or a base catalog-all.json')
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_bytes(older_full.read_bytes())
    full_catalog = json.loads(full_path.read_text())
    assets = copy.deepcopy(full_catalog['assets'])
    by_hash = {a['sha256']: a for a in assets}
    by_alias = {alias: a for a in assets for alias in a.get('aliases', [])}
    previous_files = {}
    for old in sorted((REPO / 'work').glob('*/inventory.json')):
        if old.parent.name <= args.base_version:
            previous_files.update({r['source']: r for r in json.loads(old.read_text()).get('files', [])})
    roots = {'workspace': args.workspace.resolve(), 'mindgut': args.mindgut.resolve(), 'downloads': args.downloads.resolve()}
    def source_key(path):
        return next(key + '/' + path.relative_to(root).as_posix() for key, root in roots.items() if path.is_relative_to(root))
    def redact(data):
        text = data.decode('utf-8')
        for key, root in sorted(roots.items(), key=lambda pair: len(str(pair[1])), reverse=True):
            text = text.replace(str(root), 'source://' + key)
        return text.replace(str(Path.home()), 'source://user-home').encode('utf-8')
    inventory, scanned, added_assets, preview_errors, release_names = [], [], [], [], {}
    for path in candidate_paths(roots['workspace'], roots['mindgut'], roots['downloads']):
        data = path.read_bytes()
        sha, key = digest(data), source_key(path)
        previous = previous_files.get(key)
        state = 'new' if not previous else ('changed' if previous['sha256'] != sha else 'unchanged')
        scanned.append({'source': key, 'sha256': sha, 'size': len(data), 'change': state})
        dependency = '/NKP-R2-Hype-v04/' in key and path.suffix.lower() not in {'.pdf', '.zip', '.ai'}
        if state == 'unchanged' and not dependency:
            continue
        record = {'source': key, 'filename': path.name, 'sha256': sha, 'size': len(data), 'archivedDate': date,
                  'sourceDate': None, 'dateBasis': 'Unknown; no filesystem date used', 'change': state, 'sourceVersion': args.version,
                  'versionTokens': list(dict.fromkeys(re.findall(r'(?i)(?<![a-z0-9])(?:v\d+|r\d+)(?![a-z0-9])', key)))}
        if previous:
            record.update(previousSha256=previous['sha256'], previousDestination=previous['destination'])
        if '/NKP-R2-Hype-v04/' in key:
            record.update(sourceDate='2026-11-30', dateBasis='Package source audit explicitly dated 30 Nov 2026')
        elif '/2026-11-24-board-read-v09/' in key or '/nkdpk_study/v0' in key:
            record.update(sourceDate='2026-11-24', dateBasis='Visible date in source presentation')
        if (path.suffix.lower() in {'.pdf', '.zip', '.ai'} and len(data) >= 10_000_000) or len(data) >= 90_000_000:
            filename = path.name
            if filename in release_names and release_names[filename] != sha:
                filename = path.stem + '-' + sha[:8] + path.suffix
            release_names[filename] = sha
            record.update(status='pending-large-file', releaseFilename=filename,
                          destination=f'https://github.com/jalulia/nkdpk/releases/download/archive-{args.version}/' + quote(filename))
        else:
            dest, captured = snapshot / 'files' / key, data
            if path.suffix.lower() in TEXT_EXTS:
                try:
                    captured = redact(data)
                except UnicodeDecodeError:
                    pass
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(captured)
            record.update(status='dependency-copy' if state == 'unchanged' else 'archived', destination=dest.relative_to(REPO).as_posix())
            if captured != data:
                record.update(redaction='Personal absolute source roots replaced with source:// labels.', archivedSha256=digest(captured))
        inventory.append(record)
        if path.suffix.lower() not in IMAGE_EXTS or '/audit-v02/' in key or state == 'unchanged' or '/assets/raster/lettering/' in key:
            continue
        if sha in by_hash:
            if key not in by_hash[sha]['aliases']:
                by_hash[sha]['aliases'].append(key)
            continue
        old = by_alias.get(key)
        asset = {'id': 'IMG-' + sha[:12].upper(), 'title': re.sub(r'[-_]+', ' ', path.stem), 'direction': 'Other studies',
                 'round': 'Newly available source', 'type': 'vector' if path.suffix.lower() == '.svg' else 'raster',
                 'status': 'study', 'date': record['sourceDate'], 'dateBasis': record['dateBasis'], 'sha256': sha,
                 'aliases': [key], 'sourceVersion': args.version,
                 'original': os.path.relpath(REPO / record['destination'], REPO / 'library').replace(os.sep, '/')}
        if old:
            asset.update({field: old[field] for field in ['title', 'direction', 'round', 'status', 'notes'] if field in old})
            asset['round'] += ' / source update ' + args.version.rsplit('-', 1)[-1]
            asset['previousId'] = old['id']
        elif '/NKP-R2-Hype-v04/' in key:
            asset.update(direction='Hype v04', round='R2 Hype v04 / source update ' + args.version.rsplit('-', 1)[-1])
            if 'gosh' in path.name:
                asset['direction'] = 'Gosh'
            elif 'secret' in path.name or 'supper' in path.name:
                asset['direction'] = 'Secret Supper Club'
        try:
            asset['width'], asset['height'] = make_preview(REPO / record['destination'], asset['id'])
            asset.update(thumbnail='thumbs/' + asset['id'] + '.jpg', preview='previews/' + asset['id'] + '.jpg')
        except Exception as exc:
            preview_errors.append({'id': asset['id'], 'source': key, 'error': str(exc)})
            asset.update(thumbnail=asset['original'], preview=asset['original'])
        assets.append(asset)
        by_hash[sha] = asset
        added_assets.append(asset)
    visible, archived = apply_policy(assets, policy)
    prior_visible, prior_hidden = apply_policy(full_catalog['assets'], policy)
    result = {**full_catalog, 'version': args.version, 'date': date, 'assets': visible,
              'archivePolicy': '../data/library-archive.json', 'archivePolicySha256': policy_hash,
              'archivedCount': len(archived), 'previewErrors': preview_errors,
              'coverage': 'Available source snapshots. User-archived pieces are excluded here; originals and earlier editions remain preserved.'}
    save_json(snapshot / 'catalog-all.json', {**result, 'assets': assets, 'purpose': 'Historical full catalog; public browser reads library/catalog.json.'})
    save_json(snapshot / 'catalog-public.json', result)
    save_json(REPO / 'library/catalog.json', result)
    stats = {'sourcesScanned': len(scanned), 'newSources': sum(r['change'] == 'new' for r in scanned),
             'changedSources': sum(r['change'] == 'changed' for r in scanned), 'unchangedSources': sum(r['change'] == 'unchanged' for r in scanned),
             'snapshotFiles': len(inventory), 'statuses': dict(Counter(r['status'] for r in inventory)),
             'previousCatalogImages': len(full_catalog['assets']), 'archivedPriorImages': len(prior_hidden), 'remainingPriorImages': len(prior_visible),
             'newUniqueImages': len(added_assets), 'newVisibleImages': sum(not archive_match(a, policy) for a in added_assets),
             'newArchivedImages': sum(bool(archive_match(a, policy)) for a in added_assets),
             'catalogImages': len(visible), 'historicalCatalogImages': len(assets), 'previewErrors': len(preview_errors)}
    save_json(snapshot / 'inventory.json', {'version': args.version, 'date': date, 'baseVersion': args.base_version,
              'dateBasis': 'Archive ingestion date, not file creation date', 'sourceRoots': previous_inventory['sourceRoots'],
              'exclusions': previous_inventory['exclusions'], 'stats': stats, 'files': inventory, 'scannedSources': scanned,
              'snapshotCutoff': {'startedAtUtc': started, 'frozenAtUtc': datetime.now(timezone.utc).isoformat()}, 'archivePolicySha256': policy_hash})
    readme = f'# NakedPak available-work update {args.version}\n\n'
    readme += f"This snapshot adds {stats['newSources']} new source files and new bytes for {stats['changedSources']} changed source files. v01 remains frozen. Unchanged Hype dependencies are copied so the updated HTML remains a complete package.\n\n"
    readme += f"The public library contains **{len(visible)} pieces**: {len(prior_visible)} prior pieces plus {stats['newVisibleImages']} newly visible pieces. The user's 126 exact selections are preserved in `archive-selection-v01.json` and excluded by persistent ID, hash, and alias rules in `data/library-archive.json`. Original sources remain preserved.\n\n"
    readme += 'The complete prior catalog and exact library/build scripts are in `provenance/`. `catalog-all.json` preserves the expanded historical catalog. `catalog-public.json` is the public edition.\n\n'
    readme += '[Open master library](../../library/) · [Snapshot inventory](inventory.json) · [Archive selection](archive-selection-v01.json)\n\n'
    readme += '## New and changed deliverables\n\n| File | Change | Source date | Delivery |\n| --- | --- | --- | --- |\n'
    for record in inventory:
        if record['change'] == 'unchanged' or Path(record['filename']).suffix.lower() not in {'.pdf', '.ai', '.zip', '.pptx', '.html', '.md'}:
            continue
        target = record['destination']
        if not target.startswith('https:'):
            target = os.path.relpath(REPO / target, snapshot).replace(os.sep, '/')
        delivery = 'Release upload pending' if record['status'] == 'pending-large-file' else 'Archived file'
        readme += f"| [{record['filename']}]({quote(target, safe=':/')}) | {record['change']} | {record['sourceDate'] or 'Undated'} | {delivery} |\n"
    (snapshot / 'README.md').write_text(readme)
    print(json.dumps(stats, indent=2))

if __name__ == '__main__':
    main()
