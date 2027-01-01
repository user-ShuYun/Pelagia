"""Restore the baked assets of Pelagia without overwriting edited source or data."""
import argparse
import hashlib
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
NAME = 'Pelagia-Godot-4.5.zip'
ARCHIVE_HASH = '21e93ec567dde954a72d36fca0d5139bb9bc9fb868d828456c68f621a5fec547'
URL = 'https://github.com/user-ShuYun/Pelagia/releases/download/v1.3.0/' + NAME

def digest(path):
    hasher = hashlib.sha256()
    with path.open('rb') as stream:
        for data in iter(lambda: stream.read(1024 * 1024), b''):
            hasher.update(data)
    return hasher.hexdigest()

def resources():
    manifest = ROOT / 'tools/assets.sha256'
    entries = {}
    for line in manifest.read_text(encoding='utf-8').splitlines():
        sha, name = line.split('  ', 1)
        path = PurePosixPath(name)
        if path.parts[:2] != ('game', 'assets') or '..' in path.parts or ':' in name or '\\' in name:
            raise ValueError('Unexpected asset path: ' + name)
        dest = ROOT / name
        if dest.resolve() != dest or name in entries:
            raise ValueError('Symlink or duplicate path: ' + name)
        entries[name] = sha
    if len(entries) != 1904:
        raise ValueError('Unexpected asset count')
    return entries

def verify(entries):
    pending = {}
    for name, checksum in entries.items():
        dest = ROOT / name
        if not dest.exists():
            pending[name] = checksum
        elif not dest.is_file() or digest(dest) != checksum:
            raise ValueError('Local data differs. Move this file aside before restoring: ' + name)
    return pending

def extract(archive, pending):
    if digest(archive) != ARCHIVE_HASH:
        raise ValueError('The archive does not match the v1.3.0 SHA-256.')
    with zipfile.ZipFile(archive) as z:
        for name, checksum in pending.items():
            target = ROOT / name
            target.parent.mkdir(exist_ok=True, parents=True)
            with z.open('Pelagia/' + name) as source, tempfile.TemporaryFile() as temp:
                h = hashlib.sha256()
                for block in iter(lambda: source.read(1024 * 1024), b''):
                    h.update(block)
                    temp.write(block)
                if h.hexdigest() != checksum:
                    raise ValueError('Unverified resource: ' + name)
                temp.seek(0)
                with target.open('xb') as dest:
                    shutil.copyfileobj(temp, dest, length=1024 * 1024)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path, nargs='?', help='Existing local release ZIP')
    parser.add_argument('--check', action='store_true', help='Only verify current resources, offline')
    args = parser.parse_args()
    entries = resources()
    pending = verify(entries)
    if pending and args.check:
        raise ValueError(f'{len(pending)} assets still missing.')
    if pending:
        path = args.archive or ROOT / NAME
        if args.archive or path.is_file():
            extract(path, pending)
        else:
            print('Downloading ' + URL, flush=True)
            request = urllib.request.Request(URL, headers={'User-Agent': 'Pelagia-asset-restore/1.3'})
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / NAME
                with urllib.request.urlopen(request, timeout=120) as src, path.open('xb') as dst:
                    shutil.copyfileobj(src, dst, length=1024 * 1024)
                extract(path, pending)
        if verify(entries):
            raise ValueError('Incomplete restore.')
    print(f'Pelagia: verified {len(entries)} baked assets. Open game/project.godot in Godot 4.5.1.')

if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, zipfile.BadZipFile, KeyError) as exc:
        sys.exit('Restore failed: ' + str(exc))

