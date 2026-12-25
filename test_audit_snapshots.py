import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from audit_snapshots import classify, inspect


class SnapshotAuditTest(unittest.TestCase):
    def test_formats_and_missing_counts_are_distinct(self):
        self.assertEqual(classify([]), ('legacy_empty', None))
        self.assertEqual(classify({'data': {'bikes': []}}), ('gbfs_empty', 0))
        self.assertEqual(classify({'data': {'bikes': [{'bike_id': 'fictional-01'}]}}), ('gbfs', 1))
        for payload in ({}, {'data': {'bikes': [None]}}, {'data': {'vehicles': []}}, [{}]):
            with self.subTest(payload=payload):
                self.assertEqual(classify(payload), ('unsupported_shape', None))

    def test_archive_keeps_malformed_files_visible_and_orders_paths(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'b.json').write_text('not JSON')
            (root / 'a.json').write_text(json.dumps([]))
            (root / 'ignored.txt').write_text('[]')
            self.assertEqual(list(inspect(root)), [('a.json', 'legacy_empty', None),
                                                   ('b.json', 'unreadable', None)])

    def test_cli_reports_bad_files_and_signals_failure(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'bad.json').write_text('{}')
            program = Path(__file__).with_name('audit_snapshots.py')
            result = subprocess.run([sys.executable, str(program), directory],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout.splitlines(), ['snapshot,status,records',
                                                         'bad.json,unsupported_shape,'])
