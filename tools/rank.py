"""Ranks posted reels and applies the rules of strategies/growth-plan.md.

usage: rank.py [output/analytics/log.csv]
Columns: reel, channel (tech, finance or youtube), group, posted (YYYY-MM-DD), views_72h, skip_72h, views_7d, shares_7d.
group: explore (the 12 tech reels), finance, youtube, pair1-follow and pair1-fresh up to pair6, or extra (never counted).
"""
import csv, pathlib, sys
from statistics import median

BAR = {"explore": 100, "finance": 100, "youtube": 10}
SIZE = {"explore": 12, "finance": 10, "youtube": 12}
NAME = {"explore": "Tech", "finance": "Finance", "youtube": "YouTube"}


def num(row, key):
    text = (row.get(key) or "").strip().rstrip("%").replace(",", "")
    return float(text) if text else None


def rank(rows):
    """Most 72-hour views first. Within 20% of the leader of a group of near-ties, the lower skip rate goes first."""
    left = sorted((r for r in rows if num(r, "views_72h") is not None), key=lambda r: -num(r, "views_72h"))
    out = []
    while left:
        near = [r for r in left if num(r, "views_72h") >= .8 * num(left[0], "views_72h")]
        skip = lambda r: 101 if num(r, "skip_72h") is None else num(r, "skip_72h")
        best = min(near, key=skip)  # min keeps the first, so with no skip rates views decide.
        out.append(best)
        left.remove(best)
    return out


def verdict(group, rows):
    done = [r for r in rows if num(r, "views_7d") is not None]
    if len(done) < SIZE[group]:
        return f"{NAME[group]}: wait, {len(done)} of {SIZE[group]} reels have 7-day views."
    views, shares = [num(r, "views_7d") for r in done], sum(num(r, "shares_7d") or 0 for r in done)
    mid, good = median(views), median(views) >= BAR[group]
    if group == "finance":
        good = good or (shares >= 5 and shares >= sum(views) / 100)
    after = {"explore": "new format after round two", "finance": "two a week in a story format for five weeks", "youtube": "stop until March"}
    return f"{NAME[group]}: middle reel {mid:.0f} views, {shares:.0f} shares. " + ("Continue." if good else f"Below the bar: {after[group]}.")


def pairs(rows):
    follow = fresh = tie = 0
    for i in range(1, 7):
        a, b = ([num(r, "views_72h") for r in rows if r["group"] == f"pair{i}-{side}"] for side in ("follow", "fresh"))
        if a and b and None not in (a[0], b[0]):
            follow, fresh, tie = follow + (a[0] > b[0]), fresh + (a[0] < b[0]), tie + (a[0] == b[0])
    done = follow + fresh + tie
    if done < 6:
        return f"Round two: wait, {done} of 6 pairs have 72-hour views."
    if max(follow, fresh) >= 5:
        return f"Round two: {'follow-ups' if follow > fresh else 'fresh topics'} won {max(follow, fresh)} of 6. Give them 3 of every 4 slots. Luck alone does this about 1 time in 5."
    return f"Round two: follow-ups {follow}, fresh {fresh}. No clear winner: half and half."


def main():
    path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "output/analytics/log.csv")
    if not path.exists():
        sys.exit(f"{path} is missing. Copy strategies/log-template.csv there and fill it in.")
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    explore = [r for r in rows if r["group"] == "explore"]
    order = rank(explore)
    print(f"Round one: {len(order)} of {SIZE['explore']} tech reels have 72-hour views.")
    for i, r in enumerate(order, 1):
        skip = num(r, "skip_72h")
        print(f"  {i:2}. {r['reel']}: {num(r, 'views_72h'):.0f} views" + (f", {skip:.0f}% skipped" if skip is not None else ""))
    if len(order) >= SIZE["explore"]:
        print("Make two follow-ups each of: " + "; ".join(r["reel"] for r in order[:3]))
    for r in rows:
        if r["channel"] == "tech" and (num(r, "views_72h") or 0) >= 400:
            print(f"Breakout: {r['reel']}. Make up to three follow-ups.")
    for g in SIZE:
        print(verdict(g, [r for r in rows if r["group"] == g]))
    print(pairs(rows))


if __name__ == "__main__":
    main()
