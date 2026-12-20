"""Download the project's public external files from download_manifest.json."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
from urllib.request import Request, urlopen
from urllib.parse import urlparse


PROJECT_ROOT = Path(__file__).resolve().parent
MANIFEST = PROJECT_ROOT / "download_manifest.json"
CHUNK_SIZE = 1024 * 1024


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_entry(entry):
    relative_path = Path(entry["path"])
    destination = (PROJECT_ROOT / relative_path).resolve()
    if relative_path.is_absolute() or (
        destination != PROJECT_ROOT / "hpmor.pdf"
        and not destination.is_relative_to(PROJECT_ROOT / "external")
    ):
        raise ValueError("Destination must be hpmor.pdf or a file under external/.")
    if urlparse(entry["url"]).scheme != "https":
        raise ValueError("Download URL must use HTTPS.")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", entry["sha256"]):
        raise ValueError("A valid SHA-256 checksum is required.")
    if not isinstance(entry["size_bytes"], int) or entry["size_bytes"] <= 0:
        raise ValueError("size_bytes must be a positive integer.")
    return destination


def verify_file(path, entry):
    return (
        path.is_file()
        and path.stat().st_size == entry["size_bytes"]
        and sha256_file(path) == entry["sha256"].lower()
    )


def download_file(entry, destination, timeout):
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = Request(entry["url"], headers={"User-Agent": "TheHPMOR-downloader/1.0"})
    deadline = time.monotonic() + timeout
    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            dir=destination.parent, prefix=destination.name + ".", suffix=".part", delete=False
        ) as output:
            temporary_path = Path(output.name)
            downloaded_bytes = 0
            with urlopen(request, timeout=min(30, timeout)) as response:
                while True:
                    if time.monotonic() >= deadline:
                        raise TimeoutError(f"Download exceeded {timeout} seconds.")
                    chunk = response.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    downloaded_bytes += len(chunk)
                    if downloaded_bytes > entry["size_bytes"]:
                        raise ValueError("Download is larger than the declared file size.")
                    output.write(chunk)

        if not verify_file(temporary_path, entry):
            raise ValueError("Downloaded file does not match the declared size and SHA-256.")

        # Publish the verified file without overwriting an existing file, even if
        # another downloader or contributor created it during the transfer.
        try:
            os.link(temporary_path, destination)
        except FileExistsError:
            if not verify_file(destination, entry):
                raise ValueError(f"Existing file differs from the manifest: {entry['path']}")
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify local files without downloading.")
    parser.add_argument(
        "--timeout", type=int, default=600, help="Maximum download time per file in seconds (default: 600)."
    )
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be a positive number of seconds")

    try:
        with MANIFEST.open(encoding="utf-8") as stream:
            entries = json.load(stream)["files"]
        if not isinstance(entries, list):
            raise ValueError("The manifest must contain a files list.")
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Could not read {MANIFEST.name}: {error}", file=sys.stderr)
        return 1

    failures = 0
    for entry in entries:
        try:
            destination = validate_entry(entry)
            if destination.exists():
                if not verify_file(destination, entry):
                    raise ValueError("Existing file differs from manifest. The file was preserved.")
                print(f"OK (already present): {entry['path']}")
            elif args.check:
                raise FileNotFoundError("File is missing.")
            else:
                print(f"Downloading: {entry['path']}", flush=True)
                download_file(entry, destination, args.timeout)
                print(f"OK (downloaded): {entry['path']}")
        except (OSError, ValueError, KeyError, TypeError) as error:
            name = entry.get("path", "invalid entry") if isinstance(entry, dict) else "invalid entry"
            print(f"FAILED: {name}: {error}", file=sys.stderr)
            failures += 1

    print(f"{len(entries) - failures}/{len(entries)} files verified.")
    return int(failures > 0)


if __name__ == "__main__":
    sys.exit(main())
