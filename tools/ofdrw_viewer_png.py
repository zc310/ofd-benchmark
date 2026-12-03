#!/usr/bin/env python3
"""Render all OFD pages at 200 DPI using the pinned ofdrw-viewer CLI."""

import re
import subprocess
import sys
from pathlib import Path


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: ofdrw_viewer_png.py <input.ofd> <output-dir>")
    source, output = map(Path, sys.argv[1:])
    cli = Path(__file__).resolve().parents[1] / "node/node_modules/.bin/ofdrw-viewer-cli"
    subprocess.run(
        [str(cli), str(source), "-o", str(output), "--format", "png", "--dpi", "200"],
        check=True,
    )
    pages = []
    for path in output.iterdir():
        match = re.fullmatch(r".+-p([0-9]+)\.png", path.name)
        if not match or not path.is_file() or path.is_symlink():
            raise ValueError(f"unexpected CLI output: {path}")
        pages.append((int(match[1]), path))
    if sorted(page for page, _ in pages) != list(range(1, len(pages) + 1)) or not pages:
        raise ValueError("CLI output has missing or duplicate pages")
    for page, path in pages:
        path.rename(output / f"page_{page}.png")


if __name__ == "__main__":
    main()
