# Quicknode Async On-Chain Monitor

Lightweight asynchronous Python worker designed to poll Quicknode EVM RPC endpoints and process Quicknode Streams webhook payloads in real time.

## Key Capabilities
- **Async RPC Polling (`aiohttp`):** Tracks latest block numbers, base gas fees, and transaction density with minimal latency.
- **Streams Webhook Receiver:** Ready-to-deploy JSON payload normalizer for Quicknode Streams filtered events.
- **Analytics Export:** Appends structured block & gas telemetry to `CSV` and `JSON` for downstream SQL/BI pipelines.

## Setup
```bash
pip install -r requirements.txt
export QUICKNODE_RPC_URL="https://quiknode.pro"
python monitor.py
```
