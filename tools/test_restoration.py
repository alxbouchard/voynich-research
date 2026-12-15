"""Offline regression checks for restoration, including deliberate failures."""
import argparse
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import restore_phases as repo


class Restoration(unittest.TestCase):
    def setUp(self):
        self.files = repo.ledger()

    def test_frozen_and_documented(self):
        counts = [repo.compare_inventory(i, self.files[i]) for i in repo.PHASES]
        self.assertEqual(counts, [3, 2, 3, 3, 2, 4, 3, 2, 3, 3, 3, 3, 6, 6, 4])

    def test_bad_manifest_reference(self):
        self.files[51]['evaluator.py']['sha256'] = '0' * 64
        with self.assertRaises(ValueError):
            repo.compare_inventory(51, self.files[51])

    def test_bad_source_path(self):
        for p in ('', '../x', '/x', '.git/config', 'a//b', 'a/../b', 'a\\b'):
            with self.assertRaises(ValueError):
                repo.safe(p)

    def test_bad_source_host_or_unpinned_branch(self):
        for url in ('http://collections.library.yale.edu/a', 'https://localhost/',
                    'https://raw.githubusercontent.com/repo/owner/main/code.py',
                    'https://collections.library.yale.edu@example.org/'):
            with self.assertRaises(ValueError):
                repo.validate_url(url)

    def test_corrupt_or_shifted_share(self):
        r = copy.copy(self.files[39]['sources/records.json'])
        self.assertEqual(r['storage'], 'packed')
        r['offset'] = str(int(r['offset']) + 1)
        with self.assertRaises(ValueError):
            repo.content(r)

    def test_preserve_existing_directory(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / 'keep'
            f.write_bytes(b'only')
            args = argparse.Namespace(phase=37, destination=Path(d), inputs=None)
            with self.assertRaises(ValueError):
                repo.stage(args, self.files)
            self.assertEqual(list(Path(d).iterdir()), [f])
            self.assertEqual(f.read_bytes(), b'only')

    def test_missing_dependencies_and_tampered_copy(self):
        with tempfile.TemporaryDirectory() as d, patch.object(repo, 'download', side_effect=AssertionError):
            dest = Path(d) / 'new'
            args = argparse.Namespace(phase=51, destination=dest, inputs=Path(d),
                                      download=False, archive=None)
            with patch('sys.stderr'):
                with self.assertRaisesRegex(ValueError, '118 external files absent'):
                    repo.stage(args, self.files)
            self.assertFalse(dest.exists())
            entry = self.files[51]['upstream/xib/.gitignore']
            bad = Path(d) / entry['path']
            bad.parent.mkdir(parents=True)
            bad.write_bytes(b'bad')
            with self.assertRaisesRegex(ValueError, 'mismatch'):
                repo.stage(args, self.files)
            self.assertFalse(dest.exists())

    def test_full_small_offline_case(self):
        with tempfile.TemporaryDirectory() as d, patch.object(repo, 'download', side_effect=AssertionError):
            dest = Path(d) / 'new'
            args = argparse.Namespace(phase=47, destination=dest, inputs=None,
                                      download=False, archive=None)
            repo.stage(args, self.files)
            folder = dest / 'voynich_phase47'
            for p, r in self.files[47].items():
                repo.check((folder / p).read_bytes(), r)


if __name__ == '__main__':
    unittest.main()
