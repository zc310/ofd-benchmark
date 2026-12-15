"""SVG regression tests: no fixture downloads or result YAML writes."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

import compare_svg

# 30x40 reference raster: white background with a 20x20 black block.
IMAGE = np.full((30, 40, 3), 255, dtype=np.uint8)
IMAGE[5:25, 10:30] = 0
DPI = 200
MM_PER_PX = 25.4 / DPI


def svg_page(body, width=40, height=30):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width * MM_PER_PX:.5f}mm" height="{height * MM_PER_PX:.5f}mm" '
        f'viewBox="0 0 {width} {height}">{body}</svg>'
    )


DEFAULT_BODY = '<rect x="10" y="5" width="20" height="20" fill="#000"/>'


class SVGComparisonTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ref = Path(self.tmp.name) / 'ref'
        self.out = Path(self.tmp.name) / 'out'
        self.ref.mkdir()
        self.out.mkdir()

    def save_page(self, number, src=None, dpi=DPI):
        Image.fromarray(IMAGE).save(self.ref / f'intro_{number}.png', dpi=(dpi, dpi))
        (self.out / f'page_{number}.svg').write_text(
            svg_page(DEFAULT_BODY if src is None else src), encoding='utf-8')

    def compare(self):
        return compare_svg.compare(self.ref, self.out, 'intro')

    def test_identical_and_numeric_page_order(self):
        for number in range(1, 16):
            self.save_page(number)
        self.assertEqual(self.compare(), (100.0, 100.0, 100.0, 100.0))

    def test_intro_page_14_is_not_excluded(self):
        for number in range(1, 20):
            self.save_page(number)
        (self.out / 'page_14.svg').write_text(svg_page(''), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'page 14:.*nearly blank'):
            self.compare()

    def test_missing_extra_and_nonconsecutive_pages(self):
        self.save_page(1)
        self.save_page(2)
        (self.out / 'page_2.svg').unlink()
        with self.assertRaisesRegex(ValueError, 'page count mismatch'):
            self.compare()
        (self.ref / 'intro_1.png').rename(self.ref / 'intro_3.png')
        with self.assertRaisesRegex(ValueError, 'nonconsecutive'):
            self.compare()

    def test_size_mismatch_is_not_rescaled(self):
        self.save_page(1)
        (self.out / 'page_1.svg').write_text(svg_page(DEFAULT_BODY, height=28), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'size mismatch'):
            self.compare()

    def test_one_pixel_rounding_is_allowed(self):
        self.save_page(1)
        (self.out / 'page_1.svg').write_text(svg_page(DEFAULT_BODY, height=31), encoding='utf-8')
        self.assertEqual(self.compare(), (100.0, 100.0, 100.0, 100.0))

    def test_reference_dpi_is_checked(self):
        self.save_page(1, dpi=96)
        with self.assertRaisesRegex(ValueError, 'not 200 DPI'):
            self.compare()

    def test_transparent_svg_is_composited_on_white(self):
        self.save_page(1, src=DEFAULT_BODY)
        (self.out / 'page_1.svg').write_text(svg_page(DEFAULT_BODY), encoding='utf-8')
        self.assertEqual(self.compare(), (100.0, 100.0, 100.0, 100.0))

    def test_corrupt_output_and_empty_output_fail(self):
        with self.assertRaisesRegex(ValueError, 'no '):
            self.compare()
        self.save_page(1)
        (self.out / 'page_1.svg').write_text('not svg', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'page 1'):
            self.compare()

    def test_blank_pages_have_no_content_score(self):
        blank = np.full_like(IMAGE, 255)
        Image.fromarray(blank).save(self.ref / 'intro_1.png', dpi=(DPI, DPI))
        (self.out / 'page_1.svg').write_text(svg_page(''), encoding='utf-8')
        self.assertEqual(self.compare(), (100.0, None, None, 100.0))

    def test_ssim_penalizes_partial_missing_content(self):
        self.save_page(1, src='<rect x="10" y="15" width="20" height="10" fill="#000"/>')
        self.assertLess(self.compare()[3], 100.0)

    def test_missing_output_resets_all_quality_cells(self):
        with patch('sys.argv', ['compare_svg.py', '999']), \
                patch('compare_svg.compare', side_effect=FileNotFoundError('missing output')), \
                patch('compare_svg.write_updates') as write, \
                patch('builtins.print'):
            compare_svg.main()
        updates = write.call_args.args[1]
        self.assertEqual(len(updates), len(compare_svg.CONVERTERS) * 4)
        self.assertTrue(all(update['value'] == 'FAILED' for update in updates))
        for excluded in ('python-ofd2img', 'python-easyofd', 'node-ofd2pdf', 'rust-easyofd'):
            self.assertNotIn(excluded, compare_svg.CONVERTERS)

    def test_no_write_does_not_change_yaml(self):
        with patch('sys.argv', ['compare_svg.py', '999', '--no-write']), \
                patch('compare_svg.compare', return_value=(100, 100, 100, 100)), \
                patch('compare_svg.write_updates') as write, \
                patch('builtins.print'):
            compare_svg.main()
        write.assert_not_called()

    def test_scores_are_written_with_four_decimal_places(self):
        with patch('sys.argv', ['compare_svg.py', '999', '--converters', 'go-zc310']), \
                patch('compare_svg.compare', return_value=(99.996, 98.123456, 100, None)), \
                patch('compare_svg.write_updates') as write, \
                patch('builtins.print'):
            compare_svg.main()
        updates = write.call_args.args[1]
        self.assertTrue(all(cell['converter'] == 'go-zc310-ofd' for cell in updates))
        self.assertEqual([cell['value'] for cell in updates],
                         ['99.9960%', '98.1235%', '100.0000%', 'FAILED'])


if __name__ == '__main__':
    unittest.main()
