"""Offline tests for the collector's HTTP wrapper; no operator is contacted."""

import unittest
from unittest.mock import Mock, patch

import requests

from escooter_pipeline.scraper import scraper


class FetchJsonTests(unittest.TestCase):
    @patch.object(scraper.requests, 'get')
    def test_success_returns_decoded_payload_and_sets_timeout(self, get):
        get.return_value = Mock(status_code=200)
        get.return_value.json.return_value = {'data': {'bikes': []}}
        url = 'https://feeds.example.test/status.json'

        self.assertEqual(scraper.fetch_json(url), {'data': {'bikes': []}})
        get.assert_called_once_with(url, timeout=10)

    @patch.object(scraper.requests, 'get')
    def test_non_success_does_not_decode_error_body(self, get):
        get.return_value = Mock(status_code=503)

        self.assertIsNone(scraper.fetch_json('https://feeds.example.test/status.json'))
        get.return_value.json.assert_not_called()

    @patch.object(scraper.requests, 'get')
    def test_timeout_returns_none(self, get):
        get.side_effect = requests.Timeout
        self.assertIsNone(scraper.fetch_json('https://feeds.example.test/status.json'))

    @patch.object(scraper.requests, 'get')
    def test_malformed_json_returns_none(self, get):
        get.return_value = Mock(status_code=200)
        get.return_value.json.side_effect = ValueError('invalid JSON')
        self.assertIsNone(scraper.fetch_json('https://feeds.example.test/status.json'))
