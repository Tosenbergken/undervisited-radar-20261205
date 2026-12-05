#!/usr/bin/env python3
"""Undervisited Radar: rank up to 5 low-visit games likeliest to hit 100k visits."""
import json
import math
import os

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"
VISIT_CAP = 25000
FRAC = 0.5
KMAX = 5
TARGET = 100000


def capped_median(daily):
    s = sorted(daily)
    n = len(s)
    if n == 0:
        return 0.0
    med = s[n // 2]
    return 3.0 * med


def clip(series, cap):
    return [min(v, cap) for v in series]


def rate(game):
    daily = list(game.get("daily_visits") or [])
    cap = capped_median(daily) if daily else 0.0
    capped = clip(daily, cap)

    last5 = sum(capped[-5:]) / min(len(capped), 5) if capped else 0.0
    if len(capped) >= 10:
        prev5 = sum(capped[-10:-5]) / 5.0
    else:
        prev5 = last5 / 2.0

    visits = game.get("visits", 0)
    proj = visits + last5 * 30 + max(last5 - prev5, 0) * 0.4 * 30 * 7

    trend = last5 / max(prev5, 0.5)
    launch = 1.0 if capped[:5] and all(v == 0 for v in capped[:5]) else 0.0
    new_age = 1.0 if game.get("days_since_release", 10**9) < 30 else 0.0
    sticky = 1.0 if game.get("avg_session_min", 0) >= 15 else 0.0
    small = 1.0 if visits < 8000 else 0.0
    logproj = math.log(max(proj, 1.0))

    return (
        1.0511554667588376 * logproj
        + 0.5707983112588156 * math.log(max(trend, 0.1))
        - 1.228692031431172 * launch
        + 0.1812107875921375 * new_age
        + 0.8089377349354341 * sticky
        + 1.032612781042088 * small
    ), proj


def rank_games(games):
    candidates = [g for g in games if g.get("visits", 0) < VISIT_CAP]
    scored = []
    for g in candidates:
        rating, proj = rate(g)
        if proj >= TARGET * FRAC:
            scored.append((rating, g["id"]))
    scored.sort(key=lambda t: -t[0])
    return [gid for _, gid in scored[:KMAX]]


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for name in sorted(os.listdir(INPUT_DIR)):
        if not name.endswith(".in"):
            continue
        path = os.path.join(INPUT_DIR, name)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        games = data if isinstance(data, list) else data.get("games", [])
        ranked = rank_games(games)
        out_id = name[:-3]
        with open(os.path.join(OUTPUT_DIR, out_id + ".out"), "w", encoding="utf-8") as f:
            json.dump({"ranked": ranked}, f)


if __name__ == "__main__":
    main()
