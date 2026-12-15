from pipeline import backoff_delay, chunk_block_range, deduplicate_logs

def test_chunk_block_range():
    assert chunk_block_range(100, 104, chunk_size=2) == [(100, 101), (102, 103), (104, 104)]

def test_backoff_delay_caps_at_max():
    assert backoff_delay(0, base_sec=0.5, max_sec=2.0) == 0.5
    assert backoff_delay(5, base_sec=0.5, max_sec=2.0) == 2.0

def test_deduplicate_logs():
    sample = [
        {"tx_hash": "0xAb", "log_index": 1},
        {"tx_hash": "0xab", "log_index": 1},
        {"tx_hash": "0xab", "log_index": 2},
    ]
    assert len(deduplicate_logs(sample)) == 2
