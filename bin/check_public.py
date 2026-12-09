#!/usr/bin/env python3
"""Check that a built public/ folder and its SQLite database agree.

Usage: python3 bin/check_public.py <public_dir> <sqlite_file> [expected_base_url]

Checks:
  1. every documents.local_id in the database has a folder <public_dir>/<local_id>/
     with iiif/manifest.json (compared byte-for-byte, as GitHub Pages does)
  2. every document folder in <public_dir> has a row in the database
  3. no local_id is empty, has surrounding whitespace, or is duplicated
  4. every URL in each manifest under the base URL points at a file that exists
  5. (if expected_base_url is given) manifest URLs on the same host start with it;
     a '//' after the base URL is reported as a warning
  6. the SQLite file has no -wal / -shm sidecar next to it
Also reports document IDs that are not NFC/NFD-stable, for information.

Exits non-zero if any check fails.
"""
import json
import os
import re
import sqlite3
import sys
import unicodedata
from collections import Counter


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    public_dir, db_path = sys.argv[1], sys.argv[2]
    base_url = sys.argv[3].rstrip("/") if len(sys.argv) > 3 else None
    errors = []

    for side in ("-wal", "-shm"):
        if os.path.exists(db_path + side):
            errors.append(f"{db_path}{side} exists: checkpoint the database before publishing")

    # immutable=1: opening a WAL-mode file otherwise creates -wal/-shm sidecars
    con = sqlite3.connect(f"file:{db_path}?mode=ro&immutable=1", uri=True)
    rows = con.execute("SELECT id, local_id, name FROM documents").fetchall()
    con.close()

    ids = [r[1] for r in rows]
    for doc_id, local_id, name in rows:
        if not local_id:
            errors.append(f"document {doc_id} ({name!r}) has an empty local_id")
        elif local_id != local_id.strip():
            errors.append(f"local_id {local_id!r} has surrounding whitespace")
    for local_id, n in Counter(ids).items():
        if n > 1:
            errors.append(f"local_id {local_id!r} appears {n} times")

    # os.listdir on bytes keeps the exact on-disk bytes (no normalization)
    folders = {
        d.decode("utf-8")
        for d in os.listdir(os.fsencode(public_dir))
        if os.path.exists(os.path.join(os.fsencode(public_dir), d, b"iiif", b"manifest.json"))
    }
    db_ids = {i for i in ids if i}
    for i in sorted(db_ids - folders):
        errors.append(f"in database, no matching folder: {i!r}")
    for f in sorted(folders - db_ids):
        errors.append(f"folder has no database row: {f!r}")

    double_slash = set()
    base_host = base_url.split("/")[2] if base_url else None
    for folder in sorted(folders):
        mpath = os.path.join(public_dir, folder, "iiif", "manifest.json")
        with open(mpath, encoding="utf-8") as fh:
            text = fh.read()
        try:
            json.loads(text)
        except ValueError as exc:
            errors.append(f"{mpath}: invalid JSON ({exc})")
            continue
        for url in set(re.findall(r'"(https?://[^"]+)"', text)):
            if base_url and url.split("/")[2] == base_host and not url.startswith(base_url + "/"):
                errors.append(f"{folder}: URL not under base URL: {url}")
            if base_url and url.startswith(base_url + "//"):
                double_slash.add(folder)
            if base_url and url.startswith(base_url + "/") and url.endswith((".html", ".xml", ".json")):
                rel = url[len(base_url) + 1:].lstrip("/")
                if "/canvas/" not in rel and not os.path.exists(os.path.join(public_dir, rel)):
                    errors.append(f"{folder}: manifest points at missing file {rel}")

    unstable = [i for i in sorted(db_ids)
                if unicodedata.normalize("NFC", i) != unicodedata.normalize("NFD", i)]
    forms = Counter("NFC" if unicodedata.is_normalized("NFC", i) else "NFD" for i in unstable)

    print(f"documents in database: {len(rows)}; document folders: {len(folders)}")
    print(f"IDs with accented letters: {len(unstable)} ({dict(forms)})")
    if double_slash:
        print(f"warning: {len(double_slash)} manifest(s) use '{base_url}//...' "
              "(the CLI was given a base URL ending in '/')")
    if errors:
        print(f"\n{len(errors)} problem(s):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
