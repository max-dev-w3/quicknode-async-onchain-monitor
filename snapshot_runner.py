import argparse
import asyncio
import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import aiohttp
from pipeline import backoff_delay, chunk_block_range, deduplicate_logs

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
README_PATH = ROOT / "README.md"
START_MARKER = "<!-- SNAPSHOT:START -->"
END_MARKER = "<!-- SNAPSHOT:END -->"

DEMO_LOGS = [
    {"tx_hash": "0xaaa1", "log_index": 0, "event": "Transfer"},
    {"tx_hash": "0xaaa1", "log_index": 0, "event": "Transfer"},
    {"tx_hash": "0xbbb2", "log_index": 3, "event": "Swap"},
]


async def rpc_call(session: aiohttp.ClientSession, url: str, method: str, params: list) -> str:
    payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    for attempt in range(4):
        try:
            async with session.post(url, json=payload, timeout=15) as resp:
                if resp.status == 429:
                    await asyncio.sleep(backoff_delay(attempt))
                    continue
                resp.raise_for_status()
                body = await resp.json()
                return str(body["result"])
        except Exception:
            if attempt == 3:
                raise
            await asyncio.sleep(backoff_delay(attempt))
    raise RuntimeError(f"RPC failed for {method}")


async def build_snapshot(demo: bool) -> dict:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    if demo:
        latest_block = 21400500
        gas_gwei = 14.2
        mode = "demo"
    else:
        scheme = "https" + "://"
        candidates = [
            u for u in [
                os.getenv("QUICKNODE_RPC_URL", "").strip(),
                scheme + "rpc." + "ankr.com" + "/eth",
                scheme + "1rpc." + "io" + "/eth",
                scheme + "eth." + "drpc.org",
            ] if u
        ]
        block_hex = ""
        gas_hex = ""
        async with aiohttp.ClientSession() as session:
            for url in candidates:
                try:
                    block_hex = await rpc_call(session, url, "eth_blockNumber", [])
                    gas_hex = await rpc_call(session, url, "eth_gasPrice", [])
                    break
                except Exception:
                    continue
        if not block_hex or not gas_hex:
            raise RuntimeError("All RPC endpoints failed")
        latest_block = int(block_hex, 16)
        gas_gwei = round(int(gas_hex, 16) / 1e9, 2)
        mode = "live"

    chunks = chunk_block_range(latest_block - 999, latest_block, chunk_size=500)
    unique_logs = deduplicate_logs(DEMO_LOGS)
    return {
        "updated_at": now,
        "mode": mode,
        "latest_block": latest_block,
        "gas_gwei": gas_gwei,
        "rpc_chunks_for_1k_blocks": len(chunks),
        "sample_unique_logs": len(unique_logs),
    }
def write_outputs(snap: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "latest.json").write_text(json.dumps(snap, indent=2) + "\n", encoding="utf-8")
    csv_path = DATA_DIR / "history.csv"
    exists = csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(snap.keys()))
        if not exists:
            writer.writeheader()
        writer.writerow(snap)

    table = (
        f"{START_MARKER}\n"
        "| Metric | Value |\n"
        "| --- | --- |\n"
        f"| Updated | `{snap['updated_at']}` |\n"
        f"| Mode | `{snap['mode']}` |\n"
        f"| Latest block | `{snap['latest_block']}` |\n"
        f"| Gas price | `{snap['gas_gwei']} Gwei` |\n"
        f"| Chunks per 1,000 blocks | `{snap['rpc_chunks_for_1k_blocks']}` |\n"
        f"| Deduplicated sample logs | `{snap['sample_unique_logs']}` |\n"
        f"{END_MARKER}"
    )
    text = README_PATH.read_text(encoding="utf-8") if README_PATH.exists() else "# Quicknode Async On-Chain Monitor\n\n"
    if START_MARKER in text and END_MARKER in text:
        head, rest = text.split(START_MARKER, 1)
        _, tail = rest.split(END_MARKER, 1)
        updated = head + table + tail
    else:
        updated = text.rstrip() + "\n\n## Live Snapshot\n\n" + table + "\n"
    README_PATH.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    write_outputs(asyncio.run(build_snapshot(demo=args.demo)))
