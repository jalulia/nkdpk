#!/usr/bin/env python3
"""Add a new immutable snapshot and rebuild the public master image library.

python3 tools/build_library.py --workspace /path/to/NakedPak \
    --version 2026-11-30-v03 --base-version 2026-11-30-v02

Requires Pillow and PyMuPDF. Existing snapshots cannot be overwritten.
Permanent archive policy is applied before public catalog serialization.
The original v01 builder is retained in work/2026-11-30-v02/provenance/.
"""
from apply_library_archive import main

if __name__ == '__main__':
    main()
