#!/usr/bin/env python3
"""200 DPI adapter for the native sOFD renderer."""

from pathlib import Path
import re
import subprocess
import sys


def convert(library, input_file, output):
    binary_dir = Path(__file__).resolve().parents[1] / 'bin'
    if library == 'sofd':
        result = subprocess.run(
            [str(binary_dir / 'sofd-cli'), '--locale', 'en-US', 'convert',
             input_file, '--format', 'png', '--dpi', '200', '--output', str(output)],
            capture_output=True, text=True)
        print(result.stdout, end='')
        print(result.stderr, end='', file=sys.stderr)
        # Like the existing PDF adapter, retain complete output on the CLI's
        # documented missing-glyph warning. Any other nonzero exit is a failure;
        # the benchmark driver still checks actual PNG headers and total pages.
        glyph_warning = re.fullmatch(
            r'Warning: \d+ characters had no glyph in any available font, so the page is missing them\s*',
            result.stderr)
        if result.returncode and not (result.returncode == 1 and glyph_warning):
            raise subprocess.CalledProcessError(result.returncode, result.args)
        pattern = re.compile(re.escape(Path(input_file).stem) + r'-(\d+)\.png')
        pages = {}
        for path in output.iterdir():
            match = pattern.fullmatch(path.name)
            if not match:
                raise ValueError(f'unexpected sOFD output: {path}')
            pages[int(match[1])] = path
        if not pages or sorted(pages) != list(range(len(pages))):
            raise ValueError('incomplete sOFD page sequence')
        for index, path in pages.items():
            path.rename(output / f'page_{index + 1}.png')
    else:
        raise ValueError(f'unknown native CLI: {library}')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit('Usage: native_cli_png.py <sofd> <input.ofd> <output-directory>')
    try:
        convert(sys.argv[1], sys.argv[2], Path(sys.argv[3]))
    except Exception as error:
        sys.exit(f'native PNG conversion failed: {error}')
