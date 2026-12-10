import asyncio
import csv
import json
import os
from datetime import datetime, timezone
import aiohttp

RPC_URL = os.getenv("QUICKNODE_RPC_URL", "https://llamarpc.com")

async def rpc_call(session: aiohttp.ClientSession, method: str, params: list) -> dict:
    payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    async with session.post(RPC_URL, json=payload, timeout=aiohttp.ClientTimeout(total=10)) as resp:
        resp.raise_for_status()
        return await resp.json()

async def fetch_block_telemetry(session: aiohttp.ClientSession) -> dict:
    block_res, gas_res = await asyncio.gather(
        rpc_call(session, "eth_getBlockByNumber", ["latest", False]),
        rpc_call(session, "eth_gasPrice", []),
    )
    block = block_res.get("result") or {}
    gas_wei = int(gas_res.get("result", "0x0"), 16)
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "block_number": int(block.get("number", "0x0"), 16),
        "tx_count": len(block.get("transactions", [])),
        "gas_price_gwei": round(gas_wei / 1e9, 4),
    }

async def main():
    async with aiohttp.ClientSession() as session:
        snapshot = await fetch_block_telemetry(session)

    with open("qn_telemetry.json", "w", encoding="utf-8") as f:
        json.dump([snapshot], f, indent=2)

    with open("qn_telemetry.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(snapshot.keys()))
        writer.writeheader()
        writer.writerow(snapshot)

    print(f"Captured block #{snapshot['block_number']} | Gas: {snapshot['gas_price_gwei']} Gwei")

if __name__ == "__main__":
    asyncio.run(main())
