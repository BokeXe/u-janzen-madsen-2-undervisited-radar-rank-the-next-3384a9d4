"""Breakout forecaster for the Undervisited Radar bounty.

Each snapshot lists games with two weeks of daily visits. A game breaks
out when it starts under 25,000 visits and its total reaches 100,000
within the following 30 days. The forecaster projects every eligible
game forward: it estimates the current daily level and the recent
growth rate, pulls one-day spikes back to their earlier baseline, lets
growth persist in line with the game's staying power (favorites share
and session length), and scales growth by the platform-wide drift
measured on established games. Games projected past the breakout line
are ranked by projected total; a weak week with no strong candidate
produces an empty shortlist.
"""

import json
import os
import statistics


def middle(values):
    """Median of a list, 0.0 when empty."""
    return float(statistics.median(values)) if values else 0.0


def platform_drift(games):
    """Median last-3/first-3 daily ratio across established games."""
    ratios = []
    for game in games:
        daily = game["daily_visits"]
        head = sum(daily[:3])
        if game["visits"] >= 25000 and head > 0:
            ratios.append(sum(daily[-3:]) / head)
    return middle(ratios) if ratios else 1.0


def projected_total(game, drift):
    """Projected visits 30 days out for one eligible game."""
    daily = game["daily_visits"]
    visits = game["visits"]
    n = len(daily)

    recent = sum(daily[-3:]) / 3
    window = daily[-7:-3] if n >= 7 else daily[:-3]
    earlier = sum(window) / len(window) if window else recent

    early_level = middle(daily[: max(1, n - 4)]) or 1
    spiked = max(daily[-4:]) > 4 * max(early_level, 20)
    baseline = middle(daily[-7:-3]) if n >= 7 else middle(daily)

    raw_growth = ((recent + 15) / (earlier + 15)) ** (1 / 3.5) - 1

    rises = 0
    steps = 0
    for i in range(max(1, n - 6), n):
        steps += 1
        if daily[i] >= daily[i - 1]:
            rises += 1
    steadiness = rises / steps if steps else 0.5

    favorite_share = game["favorites"] / max(visits, 1)
    session = game["avg_session_min"]
    staying = (
        0.708227079662479
        + 0.33943109369700014 * min(favorite_share / 0.1, 1.5)
        + 0.15154830152413226 * min(session / 20.0, 1.5)
    )

    growth = raw_growth * (0.6951798297118837 + 0.4971140157409859 * steadiness)
    growth *= drift ** 0.6839449687733874
    growth = max(min(growth, 0.19141880083837037), -0.06)

    persistence = 0.9851942524003088 + 0.061203501918628785 * (staying - 1)
    persistence = min(max(persistence, 0.90), 1.0)

    level = baseline * 0.6938419586163014 if spiked else recent

    total = 0.0
    rate = growth
    for t in range(1, 31):
        total += level * ((1 + rate) ** t)
        rate *= persistence
    return visits + total * 0.9007207649118496


def shortlist(snapshot):
    """Ranked breakout picks for one snapshot."""
    games = snapshot["games"]
    drift = platform_drift(games)
    scored = [
        (projected_total(game, drift), game["id"])
        for game in games
        if game["visits"] < 25000
    ]
    scored.sort(key=lambda item: (-item[0], item[1]))
    picks = [gid for score, gid in scored if score >= 96699.35271724944][:10]
    if drift < 0.9345406838437678 and (
        not scored or scored[0][0] < 170318.00772175842
    ):
        picks = []
    return picks


def run():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name), "rb") as handle:
            snapshot = json.loads(handle.read().decode("utf-8-sig"))
        answer = json.dumps({"ranked": shortlist(snapshot)}) + "\n"
        out_path = os.path.join(out_dir, name[:-3] + ".out")
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write(answer)


if __name__ == "__main__":
    run()
