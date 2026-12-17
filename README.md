# Who Gets Interrupted?

**Voice AI decides you've finished speaking by how long you pause. What if you pause longer than average?**

This repo explores endpointing — the silence threshold a voice system uses to decide a turn has ended — from the perspective of speakers who don't fit the average: older adults, people recalling memories mid-sentence, anyone whose thinking takes longer than 0.7 seconds of silence.

It has two parts, kept strictly separate:

1. **A real pilot** on Mozilla Common Voice (Japanese), measuring ASR error and mid-utterance silence by age band.
2. **A synthetic simulation** showing the mechanism: a fixed silence threshold interrupts long-pausing speakers far more often, and a per-speaker adaptive threshold roughly equalises cut-in rates — at a real latency cost.

> ⚠️ The simulation uses illustrative log-normal pause models. It demonstrates a mechanism; it is **not** measured speaker data and must not be cited as such.

## Why I built this

In a study I ran with 18 older adults with mild cognitive impairment (MCI) talking to a reminiscence-dialogue AI, the clearest failure wasn't recognition — it was timing. A woman in her early 80s paused mid-story to recall, the system's silence-based endpointing decided she was done, and it spoke over her. Her story was cut off in both experimental conditions.

That raised the question this repo pursues: **who does endpointing interrupt, and can it adapt to the speaker instead of forcing the speaker to adapt to it?**

## Part 1 — Real pilot: Common Voice age bands

Mozilla Common Voice 17.0, Japanese test split, random sample (seed 42), 40 clips per age band where available, **n = 167**. Whisper `base` (faster-whisper, int8, CPU, `language=ja`), CER with punctuation/spaces stripped. Internal silence via ffmpeg `silencedetect` (−35 dB, ≥ 0.3 s, excluding leading/trailing).

| Age band | n | CER (micro) | Clips with internal silence ≥ 0.3 s | Max internal silence | Mean duration |
|---|---|---|---|---|---|
| Teens | 40 | 0.498 | 18/40 (45%) | 0.72 s | 4.04 s |
| Twenties | 40 | 0.365 | 17/40 (43%) | 0.95 s | 4.94 s |
| Fourties | 40 | 0.313 | 21/40 (53%) | 2.81 s | 5.42 s |
| Sixties | 40 | 0.401 | 21/40 (53%) | 1.61 s | 5.37 s |
| Seventies | 7 | 0.048 | 5/7 (71%) | 0.55 s | 7.17 s |
| Eighties+ | **0** | — | — | — | — |

![Pilot CER by age band](assets/pilot_cer.png)
![Pilot internal silence](assets/pilot_silence.png)

### Honest findings

- **No clean "older = worse ASR" gradient.** Teens were worst; sixties worse than fourties; seventies best by far — but that band is 7 clips from 3 speakers reading slowly and carefully. It measures who volunteers for Common Voice and how they read, not elderly speech in general.
- **The scarcity is itself a finding.** The entire Japanese test split contains 7 clips from speakers in their seventies and **zero** from speakers in their eighties. ASR training/evaluation data barely contains the voices most affected by endpointing failures.
- **Mid-utterance silence ≥ 0.3 s appears in roughly half of clips in every band** — even in read speech, where pauses are shorter than in recall-heavy conversation. A fixed silence threshold is fragile for everyone, and worst for long pausers.

Limitations: read speech (not conversation), self-reported age, tiny/imbalanced older bands, small Whisper model (absolute CER inflated; band comparison is the point), single seed.

Raw aggregates: [`data/pilot_summary.json`](data/pilot_summary.json).

## Part 2 — Synthetic simulation: fixed vs adaptive endpointing

Four synthetic speaker profiles (log-normal mid-utterance pauses, medians 0.25–1.40 s), 20,000 pauses each, seed 42.

| Profile (synthetic) | Median pause | Fixed 0.7 s cut-in rate | Adaptive cut-in rate | Adaptive wait at turn end |
|---|---|---|---|---|
| Fast | 0.25 s | 2.9% | 7.4% | 0.55 s |
| Typical | 0.45 s | 21.1% | 7.6% | 0.99 s |
| Long-pausing | 0.90 s | 67.9% | 8.0% | 1.98 s |
| Very long-pausing | 1.40 s | 89.7% | 7.9% | 3.08 s |

![Synthetic simulation](assets/simulation.png)

A fixed threshold is not neutral: in this model it interrupts the longest-pausing speakers ~30× more often than fast speakers. Scaling the threshold to each speaker's own pause distribution roughly equalises cut-in rates (~8% for all) — but the system then waits up to ~3 s at true turn ends for those speakers. **Fairness and latency trade off; pretending the fixed threshold has no cost just hides who pays it.**

Modern voice models increasingly use semantic/prosodic turn detection rather than silence alone. The fixed threshold here is the baseline many systems still fall back on — and the one that failed in my n = 18 study.

## Run it

```bash
pip install -r requirements.txt
python3 scripts/make_charts.py     # regenerates assets/ + prints simulation table
python3 -m pytest -q               # tests (or run test functions directly)
PYTHONPATH=src python3 -m who_gets_interrupted.endpointing
```

## Structure

```
src/who_gets_interrupted/endpointing.py  # synthetic simulator (labelled)
src/who_gets_interrupted/pilot.py        # real pilot summary analysis
data/pilot_summary.json                  # real pilot aggregates (n=167)
scripts/make_charts.py                   # chart generation
tests/test_endpointing.py                # disparity, equalisation, data integrity
assets/                                  # generated charts
```

## What's next

- Endpointing replay on real conversational corpora (measuring cut-in disparity per speaker, not just pooled accuracy).
- Older-adult conversational data — the gap this pilot exposed — under proper consent/ethics, with mentor supervision.
- Adaptive policies that estimate a speaker's pause distribution online, with explicit latency budgets.

## Author

Jasper McGann — high school researcher in Tokyo working on voice AI that adapts to older adults. Related: reminiscence-dialogue AI study (n = 18, MCI older adults), Memora care-tech.

## License

MIT — see [LICENSE](LICENSE). Common Voice data is CC0 (Mozilla).
