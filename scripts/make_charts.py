"""Generate charts: (1) real pilot, (2) synthetic simulation. Labels say which."""
import sys, json
sys.path.insert(0, "src")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from who_gets_interrupted import simulate
from who_gets_interrupted.pilot import load_summary, silence_share

s = load_summary(); bands = list(s)
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.bar(bands, [s[b]["cer_micro"] for b in bands], color="#334155")
for i, b in enumerate(bands):
    ax.text(i, s[b]["cer_micro"] + .015, f"n={s[b]['n']}", ha="center", fontsize=9)
ax.set_ylabel("Whisper-base CER (micro)")
ax.set_title("REAL pilot: Common Voice JA, CER by age band (n=167)\nSeventies = 7 clips / 3 speakers — scarcity is the finding")
fig.tight_layout(); fig.savefig("assets/pilot_cer.png", dpi=160); plt.close(fig)

shares = silence_share(s)
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.bar(bands, [shares[b] * 100 for b in bands], color="#b45309")
ax.set_ylabel("% clips with internal silence ≥ 0.3 s")
ax.set_title("REAL pilot: mid-utterance silence ≥0.3 s in ~half of clips, every band")
fig.tight_layout(); fig.savefig("assets/pilot_silence.png", dpi=160); plt.close(fig)

rows = simulate(); x = range(len(rows)); w = .38
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.bar([i - w/2 for i in x], [r["fixed_cut_in_rate"]*100 for r in rows], w, label="fixed 0.7 s threshold")
ax.bar([i + w/2 for i in x], [r["adaptive_cut_in_rate"]*100 for r in rows], w, label="adaptive per-speaker")
ax.set_xticks(list(x)); ax.set_xticklabels([r["profile"] for r in rows], fontsize=8)
ax.set_ylabel("cut-in rate on mid-utterance pauses (%)"); ax.legend()
ax.set_title("SYNTHETIC simulation (illustrative pause models, not measured speakers)")
fig.tight_layout(); fig.savefig("assets/simulation.png", dpi=160)
print(json.dumps(rows, indent=1))
