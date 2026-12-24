import json
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = "https://wiki.warframe.com/api.php"
WIKI_RAW = "https://wiki.warframe.com/w/{title}?action=raw"
WIKI_HEADERS = {
    "User-Agent": "TennoWatch-PriceCache/1.1 (https://github.com/hassanElkashif/tennowatch-prices)",
    "Accept": "application/json, text/plain, */*",
}
REQUEST_DELAY = 0.5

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
        "formatversion": 2,
    })
    try:
        req = urllib.request.Request(f"{API}?{params}", headers=WIKI_HEADERS)
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        pages = data.get("query", {}).get("pages") or []
        if pages and not pages[0].get("missing"):
            revs = pages[0].get("revisions") or []
            if revs:
                return revs[0].get("slots", {}).get("main", {}).get("content", "")
    except Exception as api_err:
        last_err = f"api.php: {api_err}"
    else:
        last_err = "api.php: page missing or empty revisions"

    raw_url = WIKI_RAW.format(title=urllib.parse.quote(title.replace(" ", "_")))
    try:
        req = urllib.request.Request(raw_url, headers=WIKI_HEADERS)
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read().decode("utf-8")
    except Exception as raw_err:
        raise RuntimeError(f"{last_err} | raw: {raw_err}")


def extract_evolutions(text):
    m = re.search(r"(?im)^(=+)\s*Evolutions\s*\1\s*$", text)
    if m:
        level = len(m.group(1))
        section = text[m.end():]
        end = re.search(rf"(?m)^(={{1,{level}}})(?!=)[^\n]+?\1\s*$", section)
        return (section[:end.start()] if end else section).strip()
    m2 = re.search(r"(?im)^(=+)\s*Evolution\s+I\b", text)
    if m2:
        level = max(2, len(m2.group(1)) - 1)
        section = text[m2.start():]
        end = re.search(rf"(?m)^(={{1,{level}}})(?!=)[^\n]+?\1\s*$", section)
        return (section[:end.start()] if end else section).strip()
    return ""


def main():
    try:
        with open("incarnon_raw.json", "r", encoding="utf-8") as f:
            prev_data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        prev_data = None

    previous = (prev_data or {}).get("weapons", {})
    weapons = {}
    missing = []
    errors = {}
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
                errors[key] = f"Heading not found (page len={len(text)})"
            print(f"{key}: {len(evo)} chars")
        except Exception as err:
            weapons[key] = previous.get(key, "")
            missing.append(key)
            errors[key] = str(err)
            print(f"{key}: ERROR ({err})")
        time.sleep(REQUEST_DELAY)

    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(weapons),
        "found": sum(1 for v in weapons.values() if v),
        "missing": missing,
        "errors": errors,
        "weapons": weapons,
    }
    with open("incarnon_raw.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
