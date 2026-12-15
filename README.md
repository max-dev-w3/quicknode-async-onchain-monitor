# Quicknode Async On-Chain Monitor

<p>
  <a href="https://github.com/max-dev-w3/quicknode-async-onchain-monitor/actions/workflows/ci.yml">
    <img alt="CI" src="https://github.com/max-dev-w3/quicknode-async-onchain-monitor/actions/workflows/ci.yml/badge.svg">
  </a>
  <a href="https://github.com/max-dev-w3/quicknode-async-onchain-monitor/actions/workflows/update-snapshot.yml">
    <img alt="Update On-Chain Snapshot" src="https://github.com/max-dev-w3/quicknode-async-onchain-monitor/actions/workflows/update-snapshot.yml/badge.svg">
  </a>
</p>

Async Ethereum on-chain snapshot worker with RPC failover, exponential backoff on `429`/timeouts, block-range chunking, and log deduplication by `(tx_hash, log_index)`.
```bash
python snapshot_runner.py --demo
python -m pytest -q
