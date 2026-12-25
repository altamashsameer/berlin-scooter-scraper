# Offline snapshot audit

Run `python audit_snapshots.py` from the repository root to audit the archived JSON. Pass a local folder as the first argument to audit a separate set of files. The tool uses only the standard library; it does not call providers, modify inputs, or change the collector's schedule. The audit and its fictional test fixtures were developed with AI assistance.

| Status | Meaning |
| --- | --- |
| `legacy_empty` | A bare empty array, with no supported feed envelope to establish what it represents. Record count stays blank. |
| `gbfs_empty` | A `data.bikes` list with zero entries; counts zero records in the payload, not zero scooters in a city. |
| `gbfs` | A `data.bikes` list of objects. The count is the list length, not a validated or deduplicated vehicle count. |
| `unsupported_shape` / `unreadable` | The file did not match the supported format or could not be read as JSON. Record count stays blank. |

The command writes CSV to stdout. Exit code 1 means at least one file was unreadable or had an unsupported shape; 2 means the folder was missing or had no JSON snapshots. The four archived files here are all `legacy_empty`. None establishes city coverage or fresh vehicle availability.

Run `python -m unittest test_audit_snapshots -v` to exercise the audit without any network access.
