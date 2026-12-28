#!/usr/bin/env python3
"""Lossless restoration of both original training wiki ZIP archives."""
import argparse
import hashlib
import json
import shutil
import stat
import tempfile
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
CHUNK = 4 * 1024 * 1024
EXPECTED_FILES = 15556

def stream_part(path, part, archive_hash, out=None):
    h = hashlib.sha256()
    total = 0
    with path.open("rb") as src:
        for block in iter(lambda: src.read(CHUNK), b""):
            total += len(block)
            h.update(block)
            archive_hash.update(block)
            if out is not None:
                out.write(block)
    if total != part["bytes"] or h.hexdigest() != part["sha256"]:
        raise RuntimeError(f"Missing/corrupt part: {part['path']}")
    return total

def restore_archive(archive, dest=None):
    h = hashlib.sha256()
    n = 0
    target = dest / archive["filename"] if dest else None
    out = target.open("wb") if target else None
    try:
        for part in archive["parts"]:
            part_path = ROOT / part["path"]
            if n != part["offset"]:
                raise RuntimeError(f"Invalid manifest offset: {part['path']}")
            n += stream_part(part_path, part, h, out)
    finally:
        if out is not None:
            out.close()
    if n != archive["bytes"] or h.hexdigest() != archive["sha256"]:
        raise RuntimeError(f"Archive integrity failed: {archive['filename']}")
    print(f"PASS {archive['filename']}: {n:,} bytes; SHA-256 {h.hexdigest()}", flush=True)
    return target

def extract_safe(archive, dest, seen):
    with ZipFile(archive) as z:
        for entry in z.infolist():
            name = PurePosixPath(entry.filename)
            if name.is_absolute() or ".." in name.parts or not name.parts or name.parts[0] != "WE-Wiki-Complete" or "\\" in entry.filename:
                raise RuntimeError(f"Unsafe archive path: {entry.filename!r}")
            if stat.S_ISLNK(entry.external_attr >> 16):
                raise RuntimeError(f"Unexpected symbolic link: {entry.filename}")
            path = dest.joinpath(*name.parts)
            if entry.is_dir():
                path.mkdir(parents=True, exist_ok=True)
                continue
            if entry.filename in seen:
                raise RuntimeError(f"Duplicate file: {entry.filename}")
            seen.add(entry.filename)
            path.parent.mkdir(parents=True, exist_ok=True)
            with z.open(entry) as src, path.open("wb") as out:
                shutil.copyfileobj(src, out, CHUNK)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true", help="Verify all split blobs and original archive SHA-256 without extracting.")
    parser.add_argument("--output", type=Path, default=ROOT / "restored", help="New folder for restored ZIPs and the extracted wiki.")
    args = parser.parse_args()
    data = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    if data["format"] != "split-zip-v1" or len(data["archives"]) != 2:
        raise RuntimeError("Unexpected manifest format")
    if args.verify_only:
        for archive in data["archives"]:
            restore_archive(archive)
        print("PASS: Both original ZIP archives verified; no data missing.")
        return
    out = args.output.resolve()
    if out.exists():
        raise RuntimeError(f"Output already exists: {out}. Choose a new --output folder or open the existing restored wiki.")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".wiki-restore-", dir=out.parent) as tmp:
        stage = Path(tmp) / "restored"
        stage.mkdir()
        seen = set()
        for archive in data["archives"]:
            path = restore_archive(archive, stage)
            extract_safe(path, stage, seen)
        if len(seen) != EXPECTED_FILES:
            raise RuntimeError(f"Expected {EXPECTED_FILES:,} files, extracted {len(seen):,}")
        entry = stage / "WE-Wiki-Complete" / "index.html"
        if not entry.is_file():
            raise RuntimeError("Wiki entry point missing")
        stage.rename(out)
    print(f"PASS: {len(seen):,} original files restored.")
    print(f"Open: {out / 'WE-Wiki-Complete' / 'index.html'}")

if __name__ == "__main__":
    main()
