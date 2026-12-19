"""Offline tests using fictional feeds and a temporary snapshot directory."""

import io
import json
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import call, patch

from escooter_pipeline.scraper import scraper

ROOT = 'https://feeds.example.test/gbfs.json'
STATUS = 'https://feeds.example.test/status.json'
DISCOVERY = {'data': {'en': {'feeds': [
    {'name': 'system_information', 'url': 'https://feeds.example.test/system.json'},
    {'name': 'free_bike_status', 'url': STATUS},
]}}}


class SnapshotTests(unittest.TestCase):
    @patch.object(scraper, 'fetch_json')
    def test_discovers_status_and_writes_original_payload(self, fetch):
        payload = {'data': {'bikes': [{'bike_id': 'fictional-unit-01'}]}}
        fetch.side_effect = [DISCOVERY, payload]
        with TemporaryDirectory() as folder, redirect_stdout(io.StringIO()) as log:
            with patch.object(scraper, 'datetime') as clock:
                clock.utcnow.return_value = datetime(2026, 1, 1, 9, 5)
                scraper.scrape_operator('demo', ROOT, folder)
            paths = list(Path(folder).iterdir())
            self.assertEqual([p.name for p in paths], ['demo_09-05.json'])
            self.assertEqual(json.loads(paths[0].read_text()), payload)

        self.assertEqual(fetch.call_args_list, [call(ROOT), call(STATUS)])
        self.assertIn('Saved 1 vehicles', log.getvalue())

    def test_unavailable_or_missing_feed_writes_nothing(self):
        cases = (
            ([None], [call(ROOT)], 'Could not fetch root'),
            ([{'data': {'en': {'feeds': []}}}], [call(ROOT)], 'No free_bike_status'),
            ([DISCOVERY, None], [call(ROOT), call(STATUS)], 'Could not fetch bikes'),
        )
        for responses, expected_calls, message in cases:
            with self.subTest(message=message), TemporaryDirectory() as folder:
                with patch.object(scraper, 'fetch_json', side_effect=responses) as fetch:
                    with redirect_stdout(io.StringIO()) as log:
                        scraper.scrape_operator('demo', ROOT, folder)
                    self.assertEqual(fetch.call_args_list, expected_calls)
                self.assertEqual(list(Path(folder).iterdir()), [])
                self.assertIn(message, log.getvalue())
