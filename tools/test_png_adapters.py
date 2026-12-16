"""Native sOFD CLI contracts: exact DPI and every page."""

from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import native_cli_png


class NativeCLITests(unittest.TestCase):
    def test_sofd_numeric_page_sequence(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            for index in range(12):
                (output / f'sample-{index}.png').write_bytes(str(index).encode())
            with patch('native_cli_png.subprocess.run',
                       return_value=SimpleNamespace(returncode=0, stdout='', stderr='')) as run:
                native_cli_png.convert('sofd', '/tmp/build/bin/sofd-cli', '/input/sample.ofd', output)
            self.assertEqual(run.call_args.args[0][0], '/tmp/build/bin/sofd-cli')
            self.assertIn('200', run.call_args.args[0])
            self.assertEqual((output / 'page_10.png').read_bytes(), b'9')
            self.assertEqual(len(list(output.iterdir())), 12)

    def test_sofd_missing_page_is_not_renumbered_away(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            for index in (0, 2):
                (output / f'sample-{index}.png').write_bytes(b'PNG')
            with patch('native_cli_png.subprocess.run',
                       return_value=SimpleNamespace(returncode=0, stdout='', stderr='')):
                with self.assertRaisesRegex(ValueError, 'incomplete'):
                    native_cli_png.convert('sofd', '/tmp/build/bin/sofd-cli', '/input/sample.ofd', output)

    def test_sofd_glyph_warning_is_retained_but_other_errors_fail(self):
        for warning, succeeds in (
            ('Warning: 2 characters had no glyph in any available font, so the page is missing them\n', True),
            ('error: malformed document\n', False),
        ):
            with self.subTest(warning=warning), tempfile.TemporaryDirectory() as tmp:
                output = Path(tmp)
                (output / 'sample-0.png').write_bytes(b'PNG')
                result = SimpleNamespace(returncode=1, stdout='', stderr=warning, args=['sofd'])
                with patch('native_cli_png.subprocess.run', return_value=result):
                    if succeeds:
                        native_cli_png.convert('sofd', '/tmp/build/bin/sofd-cli', '/input/sample.ofd', output)
                        self.assertTrue((output / 'page_1.png').exists())
                    else:
                        with self.assertRaises(Exception):
                            native_cli_png.convert('sofd', '/tmp/build/bin/sofd-cli', '/input/sample.ofd', output)


if __name__ == '__main__':
    unittest.main()
