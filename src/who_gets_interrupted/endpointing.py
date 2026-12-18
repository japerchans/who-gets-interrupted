"""Endpointing simulator.

SYNTHETIC SIMULATION: pause distributions below are illustrative log-normal
models chosen to show the mechanism (a fixed silence threshold cuts off
long-pausing speakers more often). They are NOT measured from any speaker
population and must not be cited as empirical results. The empirical part of
this repo is the Common Voice pilot in data/pilot_summary.json.
"""
from __future__ import annotations
import math, random
from dataclasses import dataclass

@dataclass(frozen=True)
class SpeakerProfile:
    name: str
    median_pause_s: float   # synthetic mid-utterance pause median
    sigma: float = 0.55     # log-normal spread

# Clearly synthetic profiles spanning fast to long-pausing speakers.
PROFILES = [
    SpeakerProfile("fast (synthetic)", 0.25),
    SpeakerProfile("typical (synthetic)", 0.45),
    SpeakerProfile("long-pausing (synthetic)", 0.90),
    SpeakerProfile("very long-pausing (synthetic)", 1.40),
]

def _pause(rng: random.Random, p: SpeakerProfile) -> float:
    return math.exp(rng.gauss(math.log(p.median_pause_s), p.sigma))

def fixed_threshold(pause_s: float, threshold_s: float = 0.7) -> bool:
    """True = system speaks (cut-in) during this mid-utterance pause."""
    return pause_s >= threshold_s

def adaptive_threshold(pause_s: float, profile: SpeakerProfile, k: float = 2.2) -> bool:
    """Per-speaker threshold scaled to that speaker's own pause median."""
    return pause_s >= k * profile.median_pause_s

def simulate(n: int = 20000, seed: int = 42, threshold_s: float = 0.7) -> list[dict]:
    """Cut-in rate per synthetic profile under fixed vs adaptive rules.

    Also reports mean added wait at true turn ends (modelled as the threshold
    itself) so the latency cost of adaptation is visible, not hidden.
    """
    rng = random.Random(seed)
    rows = []
    for p in PROFILES:
        pauses = [_pause(rng, p) for _ in range(n)]
        fixed = sum(fixed_threshold(x, threshold_s) for x in pauses) / n
        adapt = sum(adaptive_threshold(x, p) for x in pauses) / n
        rows.append({
            "profile": p.name, "median_pause_s": p.median_pause_s,
            "fixed_cut_in_rate": round(fixed, 4),
            "adaptive_cut_in_rate": round(adapt, 4),
            "fixed_wait_s": threshold_s,
            "adaptive_wait_s": round(2.2 * p.median_pause_s, 3),
        })
    return rows

if __name__ == "__main__":
    for r in simulate():
        print(r)
