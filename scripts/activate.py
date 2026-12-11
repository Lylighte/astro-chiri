"""Run on the origin over SSH. The live document root is an atomic symlink."""

import fcntl
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
import zipfile
from pathlib import Path


def current(link, releases):
    if not link.is_symlink():
        if link.exists():
            raise SystemExit("Refusing to replace an unmanaged document root.")
        return None
    folder = link.resolve(strict=True)
    if folder.parent != releases or not (folder / "index.html").is_file():
        raise SystemExit("Unexpected release location.")
    return folder


def point(link, folder):
    temp = link.with_name(f".switch-{uuid.uuid4().hex}")
    temp.symlink_to(os.path.relpath(folder, link.parent))
    try:
        os.replace(temp, link)
    finally:
        temp.unlink(missing_ok=True)


def unpack(folder, digest):
    with tempfile.TemporaryFile() as data:
        shutil.copyfileobj(sys.stdin.buffer, data)
        data.seek(0)
        if hashlib.file_digest(data, "sha256").hexdigest() != digest:
            raise ValueError("Upload checksum mismatch.")
        data.seek(0)
        with zipfile.ZipFile(data) as archive:
            for entry in archive.infolist():
                path = Path(entry.filename)
                if path.is_absolute() or ".." in path.parts or entry.is_dir():
                    raise ValueError("Invalid archive path.")
                dest = folder / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(entry) as src, dest.open("xb") as out:
                    shutil.copyfileobj(src, out)
    if not (folder / "index.html").stat().st_size:
        raise ValueError("Empty site index.")


def verify(domain, folder):
    response = subprocess.check_output([
        "curl", "--disable", "--noproxy", "*", "--resolve", f"{domain}:443:127.0.0.1",
        "--max-time", "10", "-fsS", f"https://{domain}/",
    ])
    if response != (folder / "index.html").read_bytes():
        raise RuntimeError("Origin did not serve the expected home page.")


def main():
    action, target, domain, digest = sys.argv[1:]
    live = Path(target)
    releases = live.parent.resolve(strict=True) / f".{live.name}-releases"
    previous = releases / "previous"
    if releases.is_symlink():
        raise SystemExit("Unexpected releases symlink.")
    os.umask(0o022)
    releases.mkdir(exist_ok=True)
    with (releases / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        old = current(live, releases)
        prior = current(previous, releases)
        if action == "rollback" and old and prior:
            new = prior
        elif action == "publish":
            new = releases / f"site-{uuid.uuid4().hex}"
            new.mkdir()
            try:
                unpack(new, digest)
            except BaseException:
                shutil.rmtree(new)
                raise
        else:
            raise SystemExit("No previous release available.")

        try:
            point(live, new)
            verify(domain, new)
            if old:
                point(previous, old)
        except BaseException:
            if old:
                point(live, old)
            elif live.is_symlink():
                live.unlink()
            if action == "publish":
                shutil.rmtree(new)
            raise

        print(f"Active: {new.name}. Origin HTTPS check passed.")
        if prior and prior not in (old, new) and re.fullmatch(r"site-[0-9a-f]{32}", prior.name):
            shutil.rmtree(prior)


if __name__ == "__main__":
    main()
