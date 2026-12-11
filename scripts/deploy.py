"""Upload the static site over the user's existing SSH connection."""

import hashlib
import json
import re
import shlex
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath


ROOT = Path(__file__).resolve().parents[1]
CONFIG = Path.home() / ".config" / "astro-chiri" / "deploy.json"


def pack(output):
    dist = ROOT / "dist"
    if dist.is_symlink() or not (dist / "index.html").is_file():
        raise SystemExit("Expected a static build in dist/")
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=3) as archive:
        for path in sorted(dist.rglob("*")):
            if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
                raise SystemExit(f"Refusing to upload a link: {path.name}")
            if path.is_dir():
                continue
            name = path.relative_to(dist)
            if (any(p.startswith(".") and p != ".well-known" for p in name.parts)
                    or path.suffix.lower() in {".key", ".pem", ".p12", ".pfx"}
                    or path.name.lower() == "deploy.json"):
                raise SystemExit(f"Unexpected file in dist/: {name}")
            archive.write(path, name.as_posix())
    output.seek(0)
    digest = hashlib.file_digest(output, "sha256").hexdigest()
    output.seek(0)
    return digest


def main():
    if sys.argv[1:] not in (["publish"], ["rollback"]):
        raise SystemExit("Usage: pnpm run deploy | pnpm run rollback")
    if not CONFIG.is_file():
        raise SystemExit(f"Create {CONFIG} first. See README.md.")
    config = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
    host, target, domain = (config[k] for k in ("host", "target", "domain"))
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", host):
        raise SystemExit("Use an SSH config alias for host.")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", domain):
        raise SystemExit("Expected a DNS name for domain.")
    path = PurePosixPath(target)
    if not path.is_absolute() or ".." in path.parts or len(path.parts) < 3:
        raise SystemExit("Expected an absolute remote document root.")

    action = sys.argv[1]
    receiver = Path(__file__).with_name("activate.py").read_text(encoding="utf-8")
    ssh = ["ssh", "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
           "-o", "ClearAllForwardings=yes", "-o", "ConnectTimeout=12",
           "-o", "ServerAliveInterval=15", host]
    with tempfile.TemporaryFile() as data:
        digest = pack(data) if action == "publish" else "-"
        command = shlex.join(["python3", "-c", receiver, action, target, domain, digest])
        print(f"{action}: sending request via SSH", flush=True)
        result = subprocess.run([*ssh, command], stdin=data)
        sys.exit(result.returncode)


if __name__ == "__main__":
    main()
