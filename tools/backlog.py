"""Shared helpers for reading and writing data/backlog.json."""
import json, os, re, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

def load(name):
    with open(os.path.join(DATA, name)) as f:
        return json.load(f)

def save(name, obj):
    with open(os.path.join(DATA, name), "w") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False); f.write("\n")

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]

def add_items(new_items):
    """Append items whose id isn't already in the backlog. Returns the ones added."""
    bl = load("backlog.json"); have = {i["id"] for i in bl["items"]}
    added = []
    for it in new_items:
        if it["id"] in have: continue
        it.setdefault("status", "idea"); it.setdefault("added", datetime.date.today().isoformat())
        bl["items"].append(it); have.add(it["id"]); added.append(it)
    if added: save("backlog.json", bl)
    return added

def covered_terms():
    bl = load("backlog.json")
    return {i.get("term", "").lower() for i in bl["items"]} | {i.get("ref", "") for i in bl["items"]}
