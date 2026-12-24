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
NATIVE_SET = set(NATIVE)

COND_RE = re.compile(
    r"^(With |On |If |When |For each |Collecting |Hold |Hitting |Enemies |Impaled |Shards |Kills |Attacks |Headshots )",
    re.I,
)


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


def clean_wiki(text):
    text = re.sub(r"\[\[File:[^\]]+\]\]", "", text)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</?[^>]+>", "", text)
    text = text.replace("&nbsp;", " ")

    def repl_tpl(m):
        parts = m.group(1).split("|")
        tag = parts[0].strip().lower()
        if tag in ("d", "m", "a", "wf", "arcane", "e", "keybind", "weapon"):
            if len(parts) >= 3 and "=" not in parts[2]:
                return parts[2].strip()
            return parts[1].strip() if len(parts) >= 2 else ""
        if tag == "tooltip" and len(parts) >= 2:
            return parts[1].strip()
        if tag == "text" and len(parts) >= 3:
            return parts[2].strip()
        return ""

    for _ in range(3):
        text = re.sub(r"\{\{([^{}]+)\}\}", repl_tpl, text)
    text = re.sub(r"\[\[[^\]|]+\|([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = text.replace("'''", "").replace("''", "")
    lines = [re.sub(r"^\*+\s*", "", ln).strip() for ln in text.splitlines()]
    lines = [re.sub(r"\s+", " ", ln) for ln in lines if ln]
    return "\n".join(lines)


def strip_cell_attrs(cell):
    depth_sq = 0
    depth_cu = 0
    for i, ch in enumerate(cell):
        if cell[i:i + 2] == "[[":
            depth_sq += 1
        elif cell[i:i + 2] == "]]" and depth_sq > 0:
            depth_sq -= 1
        elif cell[i:i + 2] == "{{":
            depth_cu += 1
        elif cell[i:i + 2] == "}}" and depth_cu > 0:
            depth_cu -= 1
        elif ch == "|" and depth_sq == 0 and depth_cu == 0:
            prefix = cell[:i]
            if any(k in prefix.lower() for k in ("=", "style", "colspan", "rowspan", "class")):
                return cell[i + 1:].strip()
            break
    return cell.strip()


def split_cells(row_text):
    cells = []
    cur = []
    for line in row_text.splitlines():
        s = line.strip()
        if s.startswith("!") or s.startswith("|"):
            if s.startswith("|+") or s.startswith("|}"):
                continue
            delim = "!!" if s.startswith("!") else "||"
            body = s[1:]
            if delim in body:
                if cur:
                    cells.append("\n".join(cur))
                    cur = []
                for p in body.split(delim):
                    cells.append(p.strip())
            else:
                if cur:
                    cells.append("\n".join(cur))
                cur = [body.strip()]
        elif cur:
            cur.append(line)
    if cur:
        cells.append("\n".join(cur))
    return cells


def resolve_vars(desc, var_text):
    if not var_text or var_text.strip() == "-":
        return desc
    vars_map = {
        m.group(1).upper(): m.group(2)
        for m in re.finditer(r"\b([XYZxyz])\s*=\s*([0-9]+(?:\.[0-9]+)?[%x]?)", var_text)
    }
    if not vars_map:
        return desc
    out = desc
    for k, v in vars_map.items():
        if v.endswith("%"):
            out = re.sub(rf"\b{k}%", v, out)
        if v.endswith("x"):
            out = re.sub(rf"\b{k}x", v, out)
        out = re.sub(rf"\b{k}\b", v, out)
    return out


def extract_effects(desc, is_native=False):
    effects = {}
    conditional = {}

    def parse_line(line, target):
        m = re.search(r"Increase (?:Base )?Damage by \+?(\d+(?:\.\d+)?)(?!%)", line, re.I)
        if m:
            target["baseDamage"] = target.get("baseDamage", 0) + float(m.group(1))
        m = re.search(r"Increase (?:Base )?Critical Chance by \+?(\d+(?:\.\d+)?)%", line, re.I)
        if m:
            target["baseCritChance"] = target.get("baseCritChance", 0) + float(m.group(1))
        elif is_native:
            m_cc = re.search(r"([+-]\d+(?:\.\d+)?)%\s*Critical Chance", line, re.I)
            if m_cc:
                target["flatCritChance"] = target.get("flatCritChance", 0) + float(m_cc.group(1))
            m_sc = re.search(r"([+-]\d+(?:\.\d+)?)%\s*Status Chance", line, re.I)
            if m_sc:
                target["flatStatusChance"] = target.get("flatStatusChance", 0) + float(m_sc.group(1))
        m = re.search(r"Increase (?:Base )?Critical (?:Damage )?Multiplier by \+?(\d+(?:\.\d+)?)x", line, re.I)
        if m:
            target["baseCritMult"] = target.get("baseCritMult", 0) + float(m.group(1))
        if "for incarnon form" in line.lower():
            m = re.search(r"\+?(\d+(?:\.\d+)?)%", line)
            if m:
                target["incarnonBaseStatusChance"] = float(m.group(1))
        else:
            m = re.search(r"Increase (?:Base )?Status(?: Chance)? (?:by|to) \+?(\d+(?:\.\d+)?)%", line, re.I)
            if m:
                target["baseStatusChance"] = target.get("baseStatusChance", 0) + float(m.group(1))
        m = re.search(r"\+(\d+(?:\.\d+)?)\s*m?\s*Range\b", line, re.I)
        if m and "slide" not in line.lower() and "aerial" not in line.lower():
            target["range"] = target.get("range", 0) + float(m.group(1))
        m = re.search(r"([+-]\d+(?:\.\d+)?)%\s*(?:Max Melee )?Attack Speed", line, re.I)
        if m:
            target["attackSpeedPct"] = target.get("attackSpeedPct", 0) + float(m.group(1))
        m = re.search(r"([+-]\d+(?:\.\d+)?)%\s*Fire Rate", line, re.I)
        if m:
            target["fireRatePct"] = target.get("fireRatePct", 0) + float(m.group(1))
        m = re.search(r"\+(\d+(?:\.\d+)?)%\s*Reload Speed", line, re.I)
        if m:
            target["reloadPct"] = target.get("reloadPct", 0) + float(m.group(1))
        m = re.search(r"\+(\d+(?:\.\d+)?)%\s*Multishot", line, re.I)
        if m:
            target["multishotPct"] = target.get("multishotPct", 0) + float(m.group(1))
        m = re.search(r"\+(\d+(?:\.\d+)?)\s*Base Multishot", line, re.I)
        if m:
            target["baseMultishot"] = target.get("baseMultishot", 0) + float(m.group(1))
        m = re.search(r"Increase Base Magazine Capacity by \+?(\d+)", line, re.I)
        if m:
            target["baseMagazine"] = target.get("baseMagazine", 0) + int(m.group(1))
        m = re.search(r"\+(\d+(?:\.\d+)?)\s*m?\s*Punch Through", line, re.I)
        if m:
            target["punchThrough"] = target.get("punchThrough", 0) + float(m.group(1))
        m = re.search(r"\+(\d+)\s*Initial Combo", line, re.I)
        if m:
            target["initialCombo"] = target.get("initialCombo", 0) + int(m.group(1))
        m = re.search(r"\+(\d+)s\s*Combo Duration", line, re.I)
        if m:
            target["comboDuration"] = target.get("comboDuration", 0) + int(m.group(1))
        m = re.search(r"\+(\d+(?:\.\d+)?)%\s*Status Damage", line, re.I)
        if m:
            target["statusDamagePct"] = target.get("statusDamagePct", 0) + float(m.group(1))
        m = re.search(r"\+(\d+(?:\.\d+)?)%\s*Status Duration", line, re.I)
        if m:
            target["statusDurationPct"] = target.get("statusDurationPct", 0) + float(m.group(1))
        m = re.search(r"\+(\d+(?:\.\d+)?)%\s*Melee Damage", line, re.I)
        if m:
            target["damagePct"] = target.get("damagePct", 0) + float(m.group(1))
        if "2000%" in line and "non-critical" in line.lower():
            target["nonCrit2000x50Pct"] = True
        ms = re.search(r"Stacks(?: up to)?\s*(\d+)x?", line, re.I)
        if ms and target is conditional:
            target["maxStacks"] = int(ms.group(1))

    in_cond = False
    for raw_line in desc.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        low = line.lower()
        if (
            COND_RE.search(line)
            or any(k in low for k in ("below ", "undamaged", "holster", "aiming", "sliding", "last shot", "final magazine", "consumes ammo"))
        ):
            in_cond = True
            parse_line(line, conditional)
        elif in_cond and line.startswith(("Increase Base ", "+")):
            parse_line(line, conditional)
        else:
            in_cond = False
            parse_line(line, effects)
    return effects, conditional


def parse_weapon(name, wikitext):
    table_m = re.search(r"\{\|.*?\|\}", wikitext, flags=re.S)
    if not table_m:
        return None
    rows = re.split(r"(?m)^\|\-.*$", table_m.group(0))

    variants = []
    for r in rows[:3]:
        found = re.findall(r"\{\{Weapon\|([^|}]+)", r)
        if found:
            variants = [v.strip() for v in found]
            break
    if not variants:
        variants = [name]

    is_native = name in NATIVE_SET
    tiers = {}
    current_tier = None

    for row in rows[1:]:
        cells = split_cells(row)
        if not cells:
            continue
        first_clean = clean_wiki(strip_cell_attrs(cells[0]))
        if "Evolution" in first_clean and ("Challenge" in first_clean or first_clean == "Evolution"):
            continue
        evo_m = re.match(r"EVO\s*(\d+)", first_clean, flags=re.I)
        if evo_m:
            current_tier = int(evo_m.group(1))
            rest = cells[1:]
        else:
            if current_tier is None:
                continue
            rest = cells
        if len(rest) < 2:
            continue

        perk_name = clean_wiki(strip_cell_attrs(rest[0])).replace("\n", " ").strip()
        desc_raw = clean_wiki(strip_cell_attrs(rest[1]))
        notes = clean_wiki(strip_cell_attrs(rest[-1])) if len(rest) >= 3 else ""
        if notes == "-":
            notes = ""
        if not perk_name or not desc_raw:
            continue

        mid = rest[2:-1] if len(rest) >= 3 else []
        by_variant = {}
        if len(mid) == len(variants):
            for vname, vcell in zip(variants, mid):
                vtext = clean_wiki(strip_cell_attrs(vcell))
                vdesc = resolve_vars(desc_raw, vtext)
                eff, cond = extract_effects(vdesc, is_native=is_native)
                by_variant[vname] = {
                    "description": vdesc,
                    "effects": eff,
                    "conditionalEffects": cond,
                }
        else:
            eff, cond = extract_effects(desc_raw, is_native=is_native)
            for vname in variants:
                by_variant[vname] = {
                    "description": desc_raw,
                    "effects": eff,
                    "conditionalEffects": cond,
                }

        slug = re.sub(r"[^a-z0-9]+", "_", perk_name.lower()).strip("_")
        tiers.setdefault(current_tier, []).append({
            "id": f"{re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')}_e{current_tier}_{slug}",
            "name": perk_name,
            "notes": notes,
            "variants": by_variant,
        })

    return {
        "family": name,
        "type": "native" if is_native else "genesis",
        "variants": variants,
        "evolutions": [
            {"tier": t, "perks": tiers[t]} for t in sorted(tiers)
        ],
    }


def main():
    try:
        with open("incarnon_raw.json", "r", encoding="utf-8") as f:
            prev_data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        prev_data = None

    previous = (prev_data or {}).get("weapons", {})
    raw_weapons = {}
    parsed_families = {}
    variant_index = {}
    missing = []
    errors = {}
    targets = NATIVE + [f"{w} Incarnon Genesis" for w in GENESIS]

    for title in targets:
        key = title.replace(" Incarnon Genesis", "")
        try:
            text = fetch_wikitext(title)
            evo = extract_evolutions(text)
            if evo:
                raw_weapons[key] = evo
            else:
                raw_weapons[key] = previous.get(key, "")
                missing.append(key)
                errors[key] = f"Heading not found (page len={len(text)})"
            print(f"{key}: {len(evo)} chars")
        except Exception as err:
            raw_weapons[key] = previous.get(key, "")
            missing.append(key)
            errors[key] = str(err)
            print(f"{key}: ERROR ({err})")

        if raw_weapons.get(key):
            parsed = parse_weapon(key, raw_weapons[key])
            if parsed:
                parsed_families[key] = parsed
                for v in parsed["variants"]:
                    variant_index[v.lower()] = key
                variant_index[key.lower()] = key
        time.sleep(REQUEST_DELAY)

    now = datetime.now(timezone.utc).isoformat()
    with open("incarnon_raw.json", "w", encoding="utf-8") as f:
        json.dump({
            "updated_at": now,
            "count": len(raw_weapons),
            "found": sum(1 for v in raw_weapons.values() if v),
            "missing": missing,
            "errors": errors,
            "weapons": raw_weapons,
        }, f, ensure_ascii=False, indent=2)

    with open("incarnons.json", "w", encoding="utf-8") as f:
        json.dump({
            "updated_at": now,
            "source": "Warframe Wiki (CC BY-NC-SA 3.0)",
            "count": len(parsed_families),
            "variantIndex": variant_index,
            "families": parsed_families,
        }, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
