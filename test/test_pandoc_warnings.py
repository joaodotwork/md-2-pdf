"""Check Pandoc diagnostics without requiring a TeX installation."""

import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import md_to_pdf


class PandocDiagnosticsTests(unittest.TestCase):
    def convert(self, result):
        stdout, stderr = io.StringIO(), io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'example.md'
            source.write_text('Latin only: ɕ ɾ ɯ and γ and ≥.', encoding='utf-8')
            with patch.object(md_to_pdf, 'find_pdf_engine', return_value='xelatex'), \
                    patch('md_to_pdf.subprocess.run', side_effect=[result]) as run, \
                    redirect_stdout(stdout), redirect_stderr(stderr):
                success = md_to_pdf.convert_markdown_to_pdf(str(source), temp_dir=tmp)
            self.assertEqual(run.call_args.args[0][0], 'pandoc')
        return success, stdout.getvalue(), stderr.getvalue()

    def test_success_forwards_missing_character_warning(self):
        warning = '[WARNING] Missing character: There is no ɕ (U+0255) in font lmroman10-regular\n'
        result = subprocess.CompletedProcess(['pandoc'], 0, stderr=warning.encode('utf-8'))
        success, stdout, stderr = self.convert(result)
        self.assertTrue(success)
        self.assertIn('Successfully converted', stdout)
        self.assertNotIn('U+0255', stdout)
        self.assertEqual(stderr, warning)

    def test_success_without_warnings_keeps_stderr_empty(self):
        result = subprocess.CompletedProcess(['pandoc'], 0, stderr=b'')
        success, _, stderr = self.convert(result)
        self.assertTrue(success)
        self.assertEqual(stderr, '')

    def test_failed_conversion_still_returns_false(self):
        error = subprocess.CalledProcessError(1, ['pandoc'], output=b'', stderr=b'failed')
        success, stdout, _ = self.convert(error)
        self.assertFalse(success)
        self.assertNotIn('Successfully converted', stdout)
