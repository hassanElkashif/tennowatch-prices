import json
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = "https://wiki.warframe.com/api.php"
WIKI_HEADERS = {
    "User-Agent": "TennoWatch-IncarnonCache/1.0 (https://github.com/hassanElkashif/tennowatch-prices)",
    "Accept": "application/json",
}
REQUEST_DELAY = 0.45

NATIVE = ["Laetum", "Phenmor", "Felarx", "Praedos", "Innodem", "Onos", "Ruvox", "Thalys"]
GENESIS = [
    "Braton", "Lato", "Skana", "Paris", "Kunai",
    "Boar", "Gammacor", "Angstrum", "Gorgon", "Anku",
    "Bo", "Latron", "Furis", "Furax", "Strun",
    "Lex", "Magistar", "Boltor", "Bronco", "Ceramic Dagger",
    "Torid", "Dual Toxocyst", "Dual Ichor", "Miter", "Atomos",
    "Ack & Brunt", "Soma", "Vasto", "Nami Solo", "Burston",
    "Zylok", "Sibear", "Dread", "Despair", "Hate",
    "Dera", "Sybaris", "Cestra", "Sicarus", "Okina",
    "Vectis", "Stug", "Ballistica", "Destreza", "Obex",
]


def fetch_wikitext(title):
    params = urllib.parse.urlencode({
        "action": "query",
        "titles": title,
        "prop": "revisions",
        "rvprop": "content",
        "rvslots": "main",
        "redirects": 1,
        "format": "json",
    })
    req = urllib.request.Request(f"{API}?{params}", headers=WIKI_HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    pages = data.get("query", {}).get("pages", {})
    page = next(iter(pages.values()), {})
    revs = page.get("revisions") or []
    if not revs:
        return ""
    slot = revs[0].get("slots", {}).get("main", {})
    return slot.get("*") or slot.get("content") or ""


def extract_evolutions(text):
    m = re.search(r"(?m)^==\s*Evolutions\s*==\s*$", text)
    if not m:
        return ""
    section = text[m.end():]
    return re.split(r"\n==(?!=)", section, maxsplit=1)[0].strip()


def main():
    try:
        with open("incarnon_raw.json", "r", encoding="utf-8") as f:
            prev_data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        prev_data = None

    previous = (prev_data or {}).get("weapons", {})
    prev_missing = (prev_data or {}).get("missing", [])

    weapons = {}
    missing = []
    targets = NATIVE + [f"{w} Incarnon Genesis" for w in GENESIS]

    for title in targets:
        key = title.replace(" Incarnon Genesis", "")
        try:
            text = fetch_wikitext(title)
            evo = extract_evolutions(text)
            if evo:
                weapons[key] = evo
            else:
                weapons[key] = previous.get(key, "")
                missing.append(key)
            print(f"{key}: {len(evo)} chars")
        except Exception as err:
            weapons[key] = previous.get(key, "")
            missing.append(key)
            print(f"{key}: ERROR ({err})")
        time.sleep(REQUEST_DELAY)

    if prev_data is not None and weapons == previous and missing == prev_missing:
        print("No Incarnon changes detected.")
        return

    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(weapons),
        "missing": missing,
        "weapons": weapons,
    }
    with open("incarnon_raw.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
