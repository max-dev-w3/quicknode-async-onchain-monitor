# Architecture

```text
Quicknode RPC / Public Fallback (or --demo fixture)
        |
        v
Chunking (block ranges) + Exponential Backoff (429 / timeouts)
        |
        v
Event Deduplication by (tx_hash, log_index)
        |
        v
data/latest.json + data/history.csv + README.md snapshot table
```

- `pipeline.py` keeps pure, testable helpers for block chunking, retry delays, and log deduplication.
- `snapshot_runner.py` collects a live or `--demo` snapshot and updates `README.md` between markers.
- `.github/workflows/update-snapshot.yml` refreshes metrics on schedule without exposing secrets.
