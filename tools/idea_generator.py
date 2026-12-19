"""Idea generator: turns the dictionaries, the history database and news hits into ranked episode ideas.

  python3 tools/idea_generator.py            # print the top 15 ideas
  python3 tools/idea_generator.py --add 5    # add the top 5 to data/backlog.json as 'idea'
  python3 tools/idea_generator.py --next     # print the single next episode the scheduled task should make
"""
import argparse, random, datetime
from backlog import load, add_items, covered_terms, slug

HOOKS = [
    "Larry learned about {term} the hard way.",
    "This is why Larry is broke: {term}.",
    "{term}, explained by the worst trader alive.",
    "Larry thought he understood {term}. He did not.",
    "{term} in 30 seconds (Larry edition).",
]
CATEGORY_BOOST = {"trading": 8, "statistics": 7, "accounting": 6, "investing": 5, "economics": 3}

def dictionary_ideas():
    out, seen = [], covered_terms()
    for d in load("finance_dictionary.json")["terms"]:
        if d["term"].lower() in seen: continue
        out.append({"id": slug(d["term"]), "title": d["term"], "kind": "dictionary", "term": d["term"],
                    "hook": d["larry_angle"], "score": 60 + CATEGORY_BOOST.get(d["category"], 0)})
    for d in load("technical_dictionary.json")["terms"]:
        if d["term"].lower() in seen: continue
        out.append({"id": slug(d["term"]), "title": d["term"], "kind": "technical", "term": d["term"],
                    "hook": d["larry_angle"], "score": 62})
    return out

def history_ideas(today=None):
    today = today or datetime.date.today(); out, seen = [], covered_terms()
    for e in load("history.json")["events"]:
        if e["id"] in seen or "done" in e["tags"]: continue
        d = datetime.date.fromisoformat(e["date"]).replace(year=today.year)
        days = (d - today).days % 365
        # anniversaries coming up within ~3 weeks get a big boost: post them on the day
        boost = 30 if days <= 21 else 0
        out.append({"id": e["id"], "title": e["title"], "kind": "history", "ref": e["id"], "hook": e["hook"],
                    "score": 65 + boost, "anniversary_in_days": days})
    return out

def ranked(today=None):
    ideas = dictionary_ideas() + history_ideas(today)
    queued = [i for i in load("backlog.json")["items"] if i["status"] in ("queued", "idea")]
    allx = {i["id"]: i for i in ideas}
    for q in queued: allx[q["id"]] = q          # backlog entries win (they may carry news hits / manual scores)
    return sorted(allx.values(), key=lambda i: (i["status"] == "queued" if "status" in i else False, i.get("score", 0)), reverse=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--add", type=int); ap.add_argument("--next", action="store_true")
    a = ap.parse_args(); r = ranked()
    if a.next:
        i = r[0]; print(f"{i['id']}\t{i['title']}\t{i.get('hook', '')}"); raise SystemExit
    if a.add:
        new = [x for x in r if "status" not in x][:a.add]
        for x in add_items(new): print("added:", x["title"])
        raise SystemExit
    for i in r[:15]:
        tag = i.get("status", "new")
        print(f"[{i.get('score', 0):>3}] {tag:7} {i['kind']:10} {i['title']}  --  {i.get('hook', random.choice(HOOKS).format(term=i['title']))}")
