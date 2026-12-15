# Quicknode Async On-Chain Monitor

![CI](https://github.com)
![Update On-Chain Snapshot](https://github.com)

Async Ethereum on-chain snapshot worker with RPC failover, exponential backoff on `429`/timeouts, block-range chunking, and log deduplication by `(tx_hash, log_index)`.

```bash
python snapshot_runner.py --demo
python -m pytest -q
```

## Live Snapshot

<!-- SNAPSHOT:START -->

| Metric | Value |
| --- | --- |
| Updated | `2026-12-15 12:00 UTC` |
| Mode | `live` |
| Latest block | `26635563` |
| Gas price | `0.11 Gwei` |
| Chunks per 1,000 blocks | `2` |
| Deduplicated sample logs | `2` |
<!-- SNAPSHOT:END -->
