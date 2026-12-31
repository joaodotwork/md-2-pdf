"""Check Pandoc diagnostics without requiring a TeX installation."""

import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import md_to_pdf


def warning(char, font='[lmroman10-regular]:mapping=t'):
    code = f'(U+{ord(char):04X})'
    return f'[WARNING] Missing character: There is no {char} {code} {code} in font {font}\n'


def pandoc(stderr='', returncode=0):
    return subprocess.CompletedProcess(['pandoc'], returncode, stderr=stderr.encode('utf-8'))


class PandocDiagnosticsTests(unittest.TestCase):
    def convert(self, *results, fallback=False, strict=False):
        stdout, stderr = io.StringIO(), io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'example.md'
            source.write_text('Latin only: ɕ ɾ ɯ and γ and ≥.', encoding='utf-8')
            with patch.object(md_to_pdf, 'find_pdf_engine', return_value='xelatex'), \
                    patch.object(md_to_pdf, 'has_fallback_font', return_value=fallback), \
                    patch('md_to_pdf.subprocess.run', side_effect=results) as run, \
                    redirect_stdout(stdout), redirect_stderr(stderr):
                success = md_to_pdf.convert_markdown_to_pdf(str(source), temp_dir=tmp, strict=strict)
            self.assertEqual(run.call_count, len(results))
            self.assertEqual(run.call_args.args[0][0], 'pandoc')
        self.last_command = run.call_args.args[0]
        return success, stdout.getvalue(), stderr.getvalue()

    def test_success_reports_missing_character(self):
        success, stdout, stderr = self.convert(pandoc(warning('ɕ')))
        self.assertTrue(success)
        self.assertIn('Successfully converted', stdout)
        self.assertNotIn('U+0255', stdout)
        self.assertIn('example.md: [WARNING] Missing character: '
                      'ɕ (U+0255) is not in font lmroman10-regular\n', stderr)

    def test_each_character_is_reported_once(self):
        _, _, stderr = self.convert(pandoc(warning('γ') * 3 + warning('ɕ')))
        self.assertEqual(stderr.count('U+03B3'), 1)
        self.assertEqual(stderr.count('U+0255'), 1)

    def test_other_warnings_are_forwarded(self):
        _, _, stderr = self.convert(pandoc('[WARNING] Something else\n'))
        self.assertIn('example.md: [WARNING] Something else\n', stderr)

    def test_older_pandoc_format(self):
        missing, other = md_to_pdf.split_diagnostics(
            '[WARNING] Missing character: There is no ɕ in font lmroman10-regular!\n'.encode())
        self.assertEqual(missing, [('ɕ', 'lmroman10-regular')])
        self.assertEqual(other, [])

    def test_success_without_warnings_keeps_stderr_empty(self):
        success, _, stderr = self.convert(pandoc(), fallback=True)
        self.assertTrue(success)
        self.assertEqual(stderr, '')

    def test_fallback_font_fills_in_missing_characters(self):
        success, _, stderr = self.convert(
            pandoc(warning('γ')), pandoc(), fallback=True, strict=True)
        self.assertTrue(success)
        self.assertEqual(stderr, '')
        self.assertIn('\\newunicodechar{γ}', self.last_command[-1])

    def test_character_the_fallback_lacks_is_still_reported(self):
        _, _, stderr = self.convert(
            pandoc(warning('γ') + warning('🎉')),
            pandoc(warning('🎉', 'STIXTwoMath-Regular.otf')), fallback=True)
        self.assertNotIn('U+03B3', stderr)
        self.assertIn('U+1F389) is not in font lmroman10-regular', stderr)

    def test_failed_fallback_keeps_first_result(self):
        success, _, stderr = self.convert(
            pandoc(warning('γ')), pandoc('boom', 43), fallback=True)
        self.assertTrue(success)
        self.assertIn('U+03B3', stderr)

    def test_strict_fails_on_missing_characters(self):
        success, stdout, _ = self.convert(pandoc(warning('ɕ')), strict=True)
        self.assertFalse(success)
        self.assertNotIn('Successfully converted', stdout)

    def test_failed_conversion_still_returns_false(self):
        error = subprocess.CalledProcessError(1, ['pandoc'], output=b'', stderr=b'failed')
        success, stdout, _ = self.convert(error)
        self.assertFalse(success)
        self.assertNotIn('Successfully converted', stdout)


class DirectoryTests(unittest.TestCase):
    def process(self, names, results):
        stdout, stderr = io.StringIO(), io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            for name in names:
                (Path(tmp) / name).touch()
            with patch.object(md_to_pdf, 'convert_markdown_to_pdf', side_effect=results) as convert, \
                    redirect_stdout(stdout), redirect_stderr(stderr):
                success = md_to_pdf.process_directory(tmp, temp_dir=tmp)
            self.assertEqual(convert.call_count, len(names))
        return success, stdout.getvalue(), stderr.getvalue()

    def test_one_failure_fails_the_run_after_converting_the_rest(self):
        success, stdout, stderr = self.process(['a.md', 'b.md', 'c.md'], [True, False, True])
        self.assertFalse(success)
        self.assertIn('Converted 2 of 3 files', stdout)
        self.assertIn('b.md', stderr)

    def test_all_succeed(self):
        self.assertTrue(self.process(['a.md', 'b.md'], [True, True])[0])

    def test_empty_directory_fails(self):
        self.assertFalse(self.process([], [])[0])
