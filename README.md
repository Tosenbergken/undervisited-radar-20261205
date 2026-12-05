# Undervisited Radar

Ranks up to 5 games with under 25,000 total visits that are most likely to
reach 100,000 visits within 30 days, per input snapshot.

## Approach

1. Filter to games with `visits < 25000`; one-day spikes in the 14-day
   `daily_visits` series are clipped at 3x the median before trending.
2. Spike-capped trajectory projection: clip each of the 14 daily visit counts
   at 3x their median (kills one-day spikes); compute `last5` (mean of capped
   last 5 days) and `prev5` (mean of capped days -10..-5, or last5/2 when
   fewer than 10 days of data); project — the 0.4 damping factor credits
   only 40% of the recent gain as persistent, guarding against overfitting
   to a short uptick —
   `proj = visits + last5*30 + max(last5-prev5, 0) * 0.4 * 30 * 7`.
3. Score each candidate with a calibrated linear rating over
   log-projection, log trend (last5/prev5), and indicator features
   (just-launched, age < 30 days, sticky sessions >= 15 min, visits < 8000).
4. Keep only candidates with `proj >= 50000` (0.5x target; precision beats
   recall under DCG-style grading), sort by rating descending, take the
   first 5.

Spike-capping matters because snapshots routinely contain single-day viral
bursts (e.g. 12,469 among ~400/day neighbors); clipping at 3x the median
stops such an outlier from dominating `last5` and inflating the projection.

## Usage

    python3 main.py

Reads every `*.in` file under `/input`, writes `/output/<id>.out` containing
`{"ranked": [ids...]}`. Python 3, stdlib only.
