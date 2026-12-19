# Scooter availability feed collector

A Python prototype that discovers a `free_bike_status` feed from a GBFS discovery document and saves timestamped JSON snapshots. Despite the repository name, the current source configuration targets Oslo. The four archived snapshots are empty JSON lists. They are not evidence of Berlin vehicle availability.

## Where to look

| File or folder | Purpose |
| --- | --- |
| [`escooter_pipeline/scraper/scraper.py`](escooter_pipeline/scraper/scraper.py) | Discovers the feed, fetches its payload and writes a UTC timestamped JSON file. |
| `escooter_pipeline/data/raw/` | Archived snapshots, partitioned by UTC date. |
| [`test_feed_fetch.py`](test_feed_fetch.py) and [`test_snapshot_collection.py`](test_snapshot_collection.py) | Offline checks for HTTP handling, feed discovery and snapshot output. |

The collector expects the discovery document to use `data.en.feeds` and the vehicle payload to use `data.bikes`. A missing or unreachable feed is skipped. The prototype does not normalize snapshots or build a city-level availability dashboard. The collector source is marked as paused; the tests below do not start it or run any workflow.

## Run the tests offline

From the repository root, with Python 3.10 or newer:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install requests
python -m unittest discover -v
```

Installing the dependency may need internet access; the tests themselves mock request calls and use temporary folders. The fixtures are fictional and contain no real person or vehicle records. This README and the fixture-based tests were developed with AI assistance. The existing scraper and workflow files were left unchanged.
