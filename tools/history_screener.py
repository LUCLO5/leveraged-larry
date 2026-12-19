"""Historical screener: finds events from data/history.json whose anniversary is coming up,
or that match a tag, and adds them to the backlog. Anniversaries are great posting dates.

  python3 tools/history_screener.py                 # anniversaries in the next 30 days
  python3 tools/history_screener.py --days 60
  python3 tools/history_screener.py --tag fraud     # every fraud episode not made yet
  python3 tools/history_screener.py --dry           # print only
"""
import argparse, datetime
from backlog import load, add_items

def upcoming(days, today=None):
    today = today or datetime.date.today(); out = []
    for e in load("history.json")["events"]:
        if "done" in e["tags"]: continue
        d = datetime.date.fromisoformat(e["date"])
        try: nxt = d.replace(year=today.year)
        except ValueError: nxt = d.replace(year=today.year, day=28)
        if nxt < today: nxt = nxt.replace(year=today.year + 1)
        delta = (nxt - today).days
        if delta <= days:
            years = nxt.year - d.year
            out.append((delta, e, nxt, years))
    return sorted(out, key=lambda x: x[0])

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=30); ap.add_argument("--tag"); ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    if a.tag:
        rows = [(None, e, None, None) for e in load("history.json")["events"] if a.tag in e["tags"] and "done" not in e["tags"]]
    else:
        rows = upcoming(a.days)
    new = []
    for delta, e, nxt, years in rows:
        when = f"anniversary {nxt} ({years} yrs) in {delta} days" if nxt else ", ".join(e["tags"])
        print(f"{e['title']:35} {when}\n    {e['hook']}")
        new.append({"id": e["id"], "title": e["title"], "kind": "history", "ref": e["id"], "hook": e["hook"],
                    "score": 90 if (delta is not None and delta <= 14) else 70,
                    "post_on": nxt.isoformat() if nxt else None})
    if not a.dry:
        for x in add_items(new): print("added:", x["title"])
