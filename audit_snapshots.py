"""Inspect local vehicle snapshot files without contacting an operator."""
import argparse
import csv
import json
from pathlib import Path
import sys

ARCHIVE = Path(__file__).resolve().parent / 'escooter_pipeline/data/raw'


def classify(payload):
    if isinstance(payload, list):
        # A legacy empty array does not identify which feed returned it.
        return ('legacy_empty', None) if not payload else ('unsupported_shape', None)
    data = payload.get('data') if isinstance(payload, dict) else None
    bikes = data.get('bikes') if isinstance(data, dict) else None
    if not isinstance(bikes, list) or not all(isinstance(row, dict) for row in bikes):
        return 'unsupported_shape', None
    return 'gbfs' if bikes else 'gbfs_empty', len(bikes)


def inspect(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError('archive directory does not exist')
    for path in sorted(root.rglob('*.json')):
        if not path.is_file():
            continue
        try:
            status, count = classify(json.loads(path.read_text(encoding='utf-8')))
        except (OSError, UnicodeError, json.JSONDecodeError):
            status, count = 'unreadable', None
        yield path.relative_to(root).as_posix(), status, count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path, nargs='?', default=ARCHIVE)
    args = parser.parse_args()
    try:
        rows = list(inspect(args.archive))
    except ValueError as exc:
        parser.error(str(exc))
    if not rows:
        parser.error('no JSON snapshots found')
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(('snapshot', 'status', 'records'))
    writer.writerows(rows)
    return 1 if any(status in ('unreadable', 'unsupported_shape') for _, status, _ in rows) else 0


if __name__ == '__main__':
    sys.exit(main())
