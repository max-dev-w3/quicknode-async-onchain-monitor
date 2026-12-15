from typing import Iterable

def chunk_block_range(start_block: int, end_block: int, chunk_size: int = 500) -> list[tuple[int, int]]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if end_block < start_block:
        return []
    ranges: list[tuple[int, int]] = []
    current = start_block
    while current <= end_block:
        upper = min(current + chunk_size - 1, end_block)
        ranges.append((current, upper))
        current = upper + 1
    return ranges

def backoff_delay(attempt: int, base_sec: float = 0.5, max_sec: float = 16.0) -> float:
    return min(max_sec, base_sec * (2 ** max(0, attempt)))

def deduplicate_logs(logs: Iterable[dict]) -> list[dict]:
    seen: set[tuple[str, int]] = set()
    unique: list[dict] = []
    for item in logs:
        key = (str(item.get("tx_hash", "")).lower(), int(item.get("log_index", -1)))
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique
