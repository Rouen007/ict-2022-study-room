#!/usr/bin/env python3
"""Generate the fingerprint of resources shipped in the study room."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'study-room'
FILES = ('index.html', 'style.css', 'distill.css', 'distill-data.js', 'distill.js',
         'course.js', 'library-data.js', 'app.js', 'study-sync.js')
DIRS = ('lesson-assets', 'comparative-assets')


def blob_sha(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def manifest(root=ROOT):
    paths = [root / name for name in FILES]
    for name in DIRS:
        directory = root / name
        if not directory.is_dir() or directory.is_symlink():
            raise ValueError(f'Missing or linked resource directory: {name}')
        paths.extend(p for p in directory.rglob('*') if p.is_file() and p.name != '.DS_Store')
    files = {}
    for path in sorted(paths):
        if path.is_symlink() or not path.is_file():
            raise ValueError(f'Missing or linked resource: {path}')
        files[path.relative_to(root).as_posix()] = blob_sha(path.read_bytes())
    return {'schema': 1, 'files': files}


def render(data):
    return 'window.STUDY_SOURCE_MANIFEST = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'


def write_manifest(root=ROOT):
    (root / 'source-manifest.js').write_text(render(manifest(root)), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.check:
        if (ROOT / 'source-manifest.js').read_text(encoding='utf-8') != render(manifest()):
            raise SystemExit('Study resource manifest is stale; run python3 study_manifest.py')
    else:
        write_manifest()
