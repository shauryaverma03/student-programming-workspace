"""Download the pinned, self-hosted browser Python runtime from Pyodide's CDN."""

import hashlib
from pathlib import Path
import urllib.request

VERSION = "314.0.8"
DEST = Path(__file__).resolve().parents[1] / "app" / "static" / "vendor" / "pyodide"
FILES = ["pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    checksums = []
    for name in FILES:
        url = f"https://cdn.jsdelivr.net/pyodide/v{VERSION}/full/{name}"
        with urllib.request.urlopen(url, timeout=90) as response:
            data = response.read()
        (DEST / name).write_bytes(data)
        checksums.append(f"{hashlib.sha256(data).hexdigest()}  {name}")
        print(f"Downloaded {name}: {len(data):,} bytes", flush=True)
    (DEST / "SHA256SUMS").write_text("\n".join(checksums) + "\n")
    (DEST / "VERSION").write_text(VERSION + "\n")
    with urllib.request.urlopen("https://raw.githubusercontent.com/pyodide/pyodide/314.0.8/LICENSE", timeout=30) as response:
        (DEST / "LICENSE").write_bytes(response.read())


if __name__ == "__main__":
    main()
