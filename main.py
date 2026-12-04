import json
import math
import os
import statistics


def median(xs):
    return statistics.median(xs) if xs else 0.0


def drift_of(games):
    ratios = []
    for g in games:
        d = g["daily_visits"]
        if g["visits"] >= 25000 and len(d) >= 6 and sum(d[:3]) > 0:
            ratios.append(sum(d[-3:]) / sum(d[:3]))
    return median(ratios) if ratios else 1.0


def project(g, drift):
    d = g["daily_visits"]
    v = g["visits"]
    n = len(d)
    tail = d[-3:]
    L3 = sum(tail) / len(tail)
    prev = d[-7:-3] if n >= 7 else d[:-3]
    prev_mean = sum(prev) / len(prev) if prev else L3
    med_early = median(d[: max(1, n - 4)]) or 1
    spike = max(d[-4:]) > 4 * max(med_early, 20)
    base = median(d[-7:-3]) if n >= 7 else median(d)
    ratio = (L3 + 15) / (prev_mean + 15)
    g1 = ratio ** (1 / 3.5) - 1
    ups = 0
    steps = 0
    for i in range(max(1, n - 6), n):
        steps += 1
        if d[i] >= d[i - 1]:
            ups += 1
    up = ups / steps if steps else 0.5
    fav = g["favorites"] / max(v, 1)
    ses = g["avg_session_min"]
    stay = 0.708227079662479 + 0.33943109369700014 * min(fav / 0.1, 1.5) + 0.15154830152413226 * min(ses / 20.0, 1.5)
    growth = g1 * (0.6951798297118837 + 0.4971140157409859 * up)
    growth *= drift ** 0.6839449687733874
    growth = max(min(growth, 0.19141880083837037), -0.06)
    rho = min(max(0.9851942524003088 + 0.061203501918628785 * (stay - 1), 0.90), 1.0)
    level = base * 0.6938419586163014 if spike else L3
    total = 0.0
    gg = growth
    for t in range(1, 31):
        total += level * ((1 + gg) ** t)
        gg *= rho
    return v + total * 0.9007207649118496


def solve(snapshot):
    games = snapshot["games"]
    drift = drift_of(games)
    scored = []
    for g in games:
        if g["visits"] >= 25000:
            continue
        scored.append((project(g, drift), g["id"]))
    scored.sort(key=lambda x: (-x[0], x[1]))
    picks = [gid for pr, gid in scored if pr >= 96699.35271724944][:10]
    if drift < 0.9345406838437678 and (not scored or scored[0][0] < 170318.00772175842):
        picks = []
    return picks


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name), "rb") as fh:
            snapshot = json.loads(fh.read().decode("utf-8-sig"))
        picks = solve(snapshot)
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"ranked": picks}) + "\n")


if __name__ == "__main__":
    main()
