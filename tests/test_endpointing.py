import sys; sys.path.insert(0, "src")
from who_gets_interrupted import fixed_threshold, adaptive_threshold, simulate
from who_gets_interrupted.endpointing import PROFILES
from who_gets_interrupted.pilot import load_summary, silence_share, total_clips

def test_fixed_threshold():
    assert fixed_threshold(0.8) and not fixed_threshold(0.5)

def test_adaptive_scales_with_speaker():
    fast, slow = PROFILES[0], PROFILES[-1]
    assert adaptive_threshold(0.8, fast)       # long pause for a fast speaker
    assert not adaptive_threshold(0.8, slow)   # normal pause for slow speaker

def test_simulation_disparity_and_equalisation():
    rows = simulate(n=8000)
    fixed = [r["fixed_cut_in_rate"] for r in rows]
    adapt = [r["adaptive_cut_in_rate"] for r in rows]
    assert fixed[-1] > fixed[0] * 3            # fixed rule punishes long pausers
    assert max(adapt) - min(adapt) < 0.03      # adaptive roughly equalises
    assert rows[-1]["adaptive_wait_s"] > rows[-1]["fixed_wait_s"]  # latency cost

def test_pilot_data_integrity():
    s = load_summary()
    assert total_clips(s) == 167
    assert s["seventies"]["n"] == 7            # scarcity is part of the finding
    shares = silence_share(s)
    assert all(0.4 <= v <= 0.75 for v in shares.values())
