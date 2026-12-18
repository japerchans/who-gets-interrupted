"""Analysis of the REAL Common Voice pilot summary (data/pilot_summary.json)."""
from __future__ import annotations
import json
from pathlib import Path

def load_summary(path: str | Path = "data/pilot_summary.json") -> dict:
    return json.loads(Path(path).read_text())

def silence_share(summary: dict) -> dict[str, float]:
    """Share of clips with internal silence >= 0.3 s, per age band."""
    return {b: round(v["clips_with_internal_silence"] / v["n"], 3)
            for b, v in summary.items()}

def total_clips(summary: dict) -> int:
    return sum(v["n"] for v in summary.values())
