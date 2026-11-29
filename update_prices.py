import html
import json
import re
import statistics
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

HEADERS = {
    "User-Agent": "TennoWatch-PriceCache/1.1 (GitHubActions)",
    "Accept": "application/json",
    "Platform": "pc",
    "Language": "en",
}

WIKI_HEADERS = {
    "User-Agent": "TennoWatch-PriceCache/1.1 (https://github.com)",
    "Accept": "application/json, text/html",
}

REQUEST_DELAY = 0.40

SYNDICATE_ITEMS = [
    # Pledge Syndicates
    ("Steel Meridian", "Pledge", "Accumulating Whipclaw", "accumulating_whipclaw", 25000),
    ("Steel Meridian", "Pledge", "Chromatic Blade", "chromatic_blade", 25000),
    ("Steel Meridian", "Pledge", "Pilfering Strangledome", "pilfering_strangledome", 25000),
    ("Steel Meridian", "Pledge", "Venom Dose", "venom_dose", 25000),
    ("Steel Meridian", "Pledge", "Blazing Pillage", "blazing_pillage", 25000),
    ("Steel Meridian", "Pledge", "Scattered Justice", "scattered_justice", 25000),
    ("Arbiters of Hexis", "Pledge", "Gilded Truth", "gilded_truth", 25000),
    ("Arbiters of Hexis", "Pledge", "Vampire Leech", "vampire_leech", 25000),
    ("Arbiters of Hexis", "Pledge", "Chromatic Blade", "chromatic_blade", 25000),
    ("Arbiters of Hexis", "Pledge", "Razorwing Blitz", "razorwing_blitz", 25000),
    ("Arbiters of Hexis", "Pledge", "Fused Reservoir", "fused_reservoir", 25000),
    ("Arbiters of Hexis", "Pledge", "Elusive Retribution", "elusive_retribution", 25000),
    ("Cephalon Suda", "Pledge", "Pilfering Swarm", "pilfering_swarm", 25000),
    ("Cephalon Suda", "Pledge", "Resonating Quake", "resonating_quake", 25000),
    ("Cephalon Suda", "Pledge", "Thermal Transfer", "thermal_transfer", 25000),
    ("Cephalon Suda", "Pledge", "Critical Surge", "critical_surge", 25000),
    ("Cephalon Suda", "Pledge", "Molecular Fission", "molecular_fission", 25000),
    ("Cephalon Suda", "Pledge", "Entropy Burst", "entropy_burst", 25000),
    ("The Perrin Sequence", "Pledge", "Despoil", "despoil", 25000),
    ("The Perrin Sequence", "Pledge", "Shield of Shadows", "shield_of_shadows", 25000),
    ("The Perrin Sequence", "Pledge", "Intrepid Stand", "intrepid_stand", 25000),
    ("The Perrin Sequence", "Pledge", "Blazing Pillage", "blazing_pillage", 25000),
    ("The Perrin Sequence", "Pledge", "Vampire Leech", "vampire_leech", 25000),
    ("The Perrin Sequence", "Pledge", "Deadly Sequence", "deadly_sequence", 25000),
    ("Red Veil", "Pledge", "Despoil", "despoil", 25000),
    ("Red Veil", "Pledge", "Accumulating Whipclaw", "accumulating_whipclaw", 25000),
    ("Red Veil", "Pledge", "Pilfering Strangledome", "pilfering_strangledome", 25000),
    ("Red Veil", "Pledge", "Venom Dose", "venom_dose", 25000),
    ("Red Veil", "Pledge", "Mesmer Shield", "mesmer_shield", 25000),
    ("Red Veil", "Pledge", "Gleaming Blight", "gleaming_blight", 25000),
    ("New Loka", "Pledge", "Pilfering Swarm", "pilfering_swarm", 25000),
    ("New Loka", "Pledge", "Razorwing Blitz", "razorwing_blitz", 25000),
    ("New Loka", "Pledge", "Fused Reservoir", "fused_reservoir", 25000),
    ("New Loka", "Pledge", "Intrepid Stand", "intrepid_stand", 25000),
    ("New Loka", "Pledge", "Bright Purity", "bright_purity", 25000),
    ("New Loka", "Pledge", "Winds of Purity", "winds_of_purity", 25000),

    # Hub Syndicates
    ("The Holdfasts", "Hub", "Molt Augmented", "molt_augmented", 10000),
    ("The Holdfasts", "Hub", "Molt Efficiency", "molt_efficiency", 7500),
    ("The Holdfasts", "Hub", "Cascadia Flare", "cascadia_flare", 5500),
    ("The Holdfasts", "Hub", "Eternal Onslaught", "eternal_onslaught", 5500),
    ("The Holdfasts", "Hub", "Eternal Eradicate", "eternal_eradicate", 5500),
    ("Cavia", "Hub", "Melee Influence", "melee_influence", 7500),
    ("Cavia", "Hub", "Melee Exposure", "melee_exposure", 7500),
    ("Cavia", "Hub", "Melee Vortex", "melee_vortex", 7500),
    ("Cavia", "Hub", "Melee Animosity", "melee_animosity", 7500),
    ("The Hex", "Hub", "Arcane Bellicose", "arcane_bellicose", 7500),
    ("The Hex", "Hub", "Arcane Crepuscular", "arcane_crepuscular", 7500),
    ("The Hex", "Hub", "Arcane Camisado", "arcane_camisado", 7500),
    ("The Hex", "Hub", "Arcane Impetus", "arcane_impetus", 7500),
    ("The Hex", "Hub", "Primary Crux", "primary_crux", 7500),
    ("The Hex", "Hub", "Secondary Enervate", "secondary_enervate", 7500),
    ("Vox Solaris", "Hub", "Magus Lockdown", "magus_lockdown", 10000),
    ("Vox Solaris", "Hub", "Magus Repair", "magus_repair", 10000),
    ("Vox Solaris", "Hub", "Magus Melt", "magus_melt", 10000),
    ("The Quills", "Hub", "Magus Elevate", "magus_elevate", 10000),
    ("The Quills", "Hub", "Virtuos Shadow", "virtuos_shadow", 10000),
    ("Ostrons", "Hub", "Exodia Force", "exodia_force", 10000),
    ("Ostrons", "Hub", "Exodia Hunt", "exodia_hunt", 10000),
    ("Entrati", "Hub", "Damzav-Vati", "damzav_vati", 20000),
    ("Entrati", "Hub", "Zazvat-Kar", "zazvat_kar", 20000),
]

VOSFOR_COLLECTIONS = {
    "Hollvania Collection": [
        ("Arcane Hot Shot", "arcane_hot_shot", "Legendary"),
        ("Arcane Universal Fallout", "arcane_universal_fallout", "Legendary"),
        ("Arcane Escapist", "arcane_escapist", "Legendary"),
        ("Arcane Bellicose", "arcane_bellicose", "Rare"),
        ("Arcane Camisado", "arcane_camisado", "Rare"),
        ("Arcane Crepuscular", "arcane_crepuscular", "Rare"),
        ("Arcane Impetus", "arcane_impetus", "Rare"),
        ("Arcane Truculence", "arcane_truculence", "Rare"),
        ("Primary Crux", "primary_crux", "Rare"),
        ("Melee Doughty", "melee_doughty", "Rare"),
        ("Secondary Enervate", "secondary_enervate", "Rare"),
    ],
    "Eidolon Collection": [
        ("Arcane Energize", "arcane_energize", "Legendary"),
        ("Arcane Grace", "arcane_grace", "Legendary"),
        ("Arcane Barrier", "arcane_barrier", "Legendary"),
        ("Arcane Aegis", "arcane_aegis", "Rare"),
        ("Arcane Avenger", "arcane_avenger", "Rare"),
        ("Arcane Fury", "arcane_fury", "Rare"),
        ("Arcane Precision", "arcane_precision", "Rare"),
        ("Arcane Rage", "arcane_rage", "Rare"),
        ("Arcane Ultimatum", "arcane_ultimatum", "Rare"),
        ("Arcane Arachne", "arcane_arachne", "Rare"),
        ("Arcane Pulse", "arcane_pulse", "Rare"),
        ("Arcane Velocity", "arcane_velocity", "Uncommon"),
        ("Arcane Strike", "arcane_strike", "Uncommon"),
        ("Arcane Guardian", "arcane_guardian", "Uncommon"),
        ("Arcane Nullifier", "arcane_nullifier", "Common"),
        ("Arcane Momentum", "arcane_momentum", "Common"),
    ],
    "Cavia Collection": [
        ("Melee Duplicate", "melee_duplicate", "Legendary"),
        ("Melee Crescendo", "melee_crescendo", "Legendary"),
        ("Melee Influence", "melee_influence", "Rare"),
        ("Melee Exposure", "melee_exposure", "Rare"),
        ("Melee Vortex", "melee_vortex", "Rare"),
        ("Melee Animosity", "melee_animosity", "Rare"),
        ("Melee Retaliation", "melee_retaliation", "Rare"),
        ("Melee Fortification", "melee_fortification", "Rare"),
    ],
    "Duviri Collection": [
        ("Arcane Reaper", "arcane_reaper", "Rare"),
        ("Longbow Sharpshot", "longbow_sharpshot", "Rare"),
        ("Primary Blight", "primary_blight", "Rare"),
        ("Primary Obstruct", "primary_obstruct", "Rare"),
        ("Secondary Shiver", "secondary_shiver", "Rare"),
        ("Shotgun Vendetta", "shotgun_vendetta", "Rare"),
        ("Magus Aggress", "magus_aggress", "Rare"),
        ("Arcane Power Ramp", "arcane_power_ramp", "Uncommon"),
        ("Primary Exhilarate", "primary_exhilarate", "Uncommon"),
        ("Secondary Outburst", "secondary_outburst", "Uncommon"),
        ("Arcane Intention", "arcane_intention", "Common"),
    ],
    "Holdfasts Collection": [
        ("Molt Augmented", "molt_augmented", "Rare"),
        ("Molt Efficiency", "molt_efficiency", "Rare"),
        ("Molt Reconstruct", "molt_reconstruct", "Rare"),
        ("Molt Vigor", "molt_vigor", "Rare"),
        ("Cascadia Flare", "cascadia_flare", "Rare"),
        ("Cascadia Empowered", "cascadia_empowered", "Rare"),
        ("Cascadia Overcharge", "cascadia_overcharge", "Rare"),
        ("Eternal Eradicate", "eternal_eradicate", "Rare"),
        ("Eternal Onslaught", "eternal_onslaught", "Rare"),
        ("Emergence Dissipate", "emergence_dissipate", "Rare"),
        ("Fractalized Reset", "fractalized_reset", "Rare"),
    ],
    "Necralisk Collection": [
        ("Secondary Encumber", "secondary_encumber", "Rare"),
        ("Arcane Blessing", "arcane_blessing", "Rare"),
        ("Arcane Steadfast", "arcane_steadfast", "Rare"),
        ("Arcane Double Back", "arcane_double_back", "Rare"),
        ("Primary Plated Round", "primary_plated_round", "Rare"),
        ("Theorem Contagion", "theorem_contagion", "Rare"),
        ("Theorem Demulcent", "theorem_demulcent", "Rare"),
        ("Theorem Infection", "theorem_infection", "Rare"),
        ("Residual Boils", "residual_boils", "Rare"),
        ("Residual Shock", "residual_shock", "Rare"),
    ],
    "Solaris Collection": [
        ("Magus Lockdown", "magus_lockdown", "Rare"),
        ("Magus Repair", "magus_repair", "Rare"),
        ("Magus Melt", "magus_melt", "Rare"),
        ("Magus Destruct", "magus_destruct", "Rare"),
        ("Pax Seeker", "pax_seeker", "Rare"),
        ("Pax Bolt", "pax_bolt", "Rare"),
        ("Pax Charge", "pax_charge", "Rare"),
        ("Pax Soar", "pax_soar", "Rare"),
        ("Virtuos Trojan", "virtuos_trojan", "Uncommon"),
        ("Magus Anomaly", "magus_anomaly", "Common"),
    ],
    "Ostron Collection": [
        ("Magus Elevate", "magus_elevate", "Rare"),
        ("Virtuos Shadow", "virtuos_shadow", "Rare"),
        ("Virtuos Strike", "virtuos_strike", "Rare"),
        ("Virtuos Fury", "virtuos_fury", "Rare"),
        ("Exodia Force", "exodia_force", "Rare"),
        ("Exodia Hunt", "exodia_hunt", "Rare"),
        ("Exodia Might", "exodia_might", "Rare"),
        ("Exodia Triumph", "exodia_triumph", "Rare"),
        ("Exodia Valor", "exodia_valor", "Rare"),
        ("Magus Husk", "magus_husk", "Uncommon"),
        ("Magus Vigor", "magus_vigor", "Common"),
    ],
    "Steel Path Collection": [
        ("Primary Merciless", "primary_merciless", "Rare"),
        ("Primary Deadhead", "primary_deadhead", "Rare"),
        ("Primary Dexterity", "primary_dexterity", "Rare"),
        ("Secondary Merciless", "secondary_merciless", "Rare"),
        ("Secondary Deadhead", "secondary_deadhead", "Rare"),
        ("Secondary Dexterity", "secondary_dexterity", "Rare"),
        ("Arcane Pistoleer", "arcane_pistoleer", "Rare"),
        ("Arcane Blade Charger", "arcane_blade_charger", "Rare"),
        ("Arcane Primary Charger", "arcane_primary_charger", "Rare"),
        ("Arcane Tanker", "arcane_tanker", "Rare"),
        ("Arcane Bodyguard", "arcane_bodyguard", "Rare"),
    ],
}

RARITY_TIER_WEIGHTS = {
    "Common": 0.45,
    "Uncommon": 0.30,
    "Rare": 0.20,
    "Legendary": 0.05,
}

CODA_BATCH_A = [
    "Dual Coda Torxica",
    "Coda Sporothrix",
    "Coda Hema",
    "Coda Mire",
    "Coda Motovore",
    "Coda Catabolyst",
    "Coda Pox",
]

CODA_BATCH_B = [
    "Coda Bassocyst",
    "Coda Bubonico",
    "Coda Pathocyst",
    "Coda Synapse",
    "Coda Hirudo",
    "Coda Caustacyst",
    "Coda Tysis",
]

TENET_ERGO_WEAPONS = [
    "Tenet Exec",
    "Tenet Grigori",
    "Tenet Agendus",
    "Tenet Livia",
    "Tenet Ferrox",
]

ELEMENT_REGEX = r"(Impact|Heat|Cold|Electric(?:ity)?|Toxin|Magnetic|Radiation)"

price_cache = {}


def fetch_url(url, headers=None, retries=3, delay=REQUEST_DELAY):
    req_headers = headers or HEADERS
    for attempt in range(retries):
        req = urllib.request.Request(url, headers=req_headers)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                if delay:
                    time.sleep(delay)
                return resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(2.5 * (attempt + 1))
                continue
            if e.code == 404:
                if delay:
                    time.sleep(delay)
                return None
            time.sleep(1.0)
        except Exception:
            time.sleep(1.0)
    return None


def fetch_json(url, headers=None, retries=3, delay=REQUEST_DELAY):
    raw = fetch_url(url, headers=headers, retries=retries, delay=delay)
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


def canonical_element(name):
    lower = name.strip().lower()
    if lower.startswith("electric"):
        return "Electricity"
    return lower.capitalize()


def fetch_wiki_html(page_title):
    encoded = urllib.parse.quote(page_title)
    api_urls = [
        f"https://wiki.warframe.com/api.php?action=parse&page={encoded}&prop=text&format=json",
        f"https://wiki.warframe.com/w/api.php?action=parse&page={encoded}&prop=text&format=json",
    ]
    for api_url in api_urls:
        data = fetch_json(api_url, headers=WIKI_HEADERS, retries=2, delay=0.5)
        if data and "parse" in data and "text" in data["parse"]:
            text_obj = data["parse"]["text"]
            if isinstance(text_obj, dict) and "*" in text_obj:
                return text_obj["*"]
            if isinstance(text_obj, str):
                return text_obj

    return fetch_url(
        f"https://wiki.warframe.com/w/{encoded}",
        headers=WIKI_HEADERS,
        retries=2,
        delay=0.5,
    )


def normalize_wiki_html(raw_html):
    # Preserve element names hidden inside icon alt/title/data-param attributes
    attr_pattern = re.compile(
        r'<(?P<tag>img|a|span)\b[^>]*(?:alt|title|data-param|href)="[^"]*?'
        + ELEMENT_REGEX
        + r'[^"]*?"[^>]*>',
        re.IGNORECASE,
    )

    def inject_element(match):
        elem = canonical_element(match.group(2))
        return f"{match.group(0)} {elem} "

    return attr_pattern.sub(inject_element, raw_html)


def strip_html(fragment):
    text = re.sub(r"<script[^>]*>.*?</script>", " ", fragment, flags=re.S | re.I)
    text = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def extract_roll_from_text(text):
    # Match "54.2% Toxin" or "Toxin 54.2%" closely paired so stats tables are ignored
    patterns = [
        (
            re.compile(
                r"(\d{2}(?:\.\d+)?)\s*%[^A-Za-z0-9]{0,25}?" + ELEMENT_REGEX + r"\b",
                re.IGNORECASE,
            ),
            1,
            2,
        ),
        (
            re.compile(
                r"\b" + ELEMENT_REGEX + r"[^A-Za-z0-9]{0,25}?(\d{2}(?:\.\d+)?)\s*%",
                re.IGNORECASE,
            ),
            2,
            1,
        ),
    ]
    for pattern, pct_idx, elem_idx in patterns:
        for match in pattern.finditer(text):
            pct = float(match.group(pct_idx))
            if 25.0 <= pct <= 60.0:
                return {
                    "element": canonical_element(match.group(elem_idx)),
                    "bonus": round(pct, 1),
                }
    return None


def parse_wiki_rolls(raw_html, weapon_names):
    found = {}
    if not raw_html:
        return found

    normalized = normalize_wiki_html(raw_html)

    # Pass 1: Parse table rows (<tr>...</tr>)
    rows = re.findall(r"<tr\b[^>]*>.*?</tr>", normalized, flags=re.S | re.I)
    for row in rows:
        row_text = strip_html(row)
        for weapon in weapon_names:
            if weapon in found:
                continue
            if weapon.lower() in row_text.lower():
                roll = extract_roll_from_text(row_text)
                if roll:
                    found[weapon] = roll

    # Pass 2: Fallback scan in narrow text window after weapon name (for card/div layouts)
    if len(found) < len(weapon_names):
        full_text = strip_html(normalized)
        lower_full = full_text.lower()
        for weapon in weapon_names:
            if weapon in found:
                continue
            start = 0
            w_lower = weapon.lower()
            while True:
                idx = lower_full.find(w_lower, start)
                if idx == -1:
                    break
                window = full_text[idx : idx + 140]
                roll = extract_roll_from_text(window)
                if roll:
                    found[weapon] = roll
                    break
                start = idx + len(w_lower)

    return found


def fetch_shop_rolls():
    coda_html = fetch_wiki_html("Coda_Weapons")
    coda_rolls = parse_wiki_rolls(coda_html, CODA_BATCH_A + CODA_BATCH_B)

    batch_a_hits = sum(1 for w in CODA_BATCH_A if w in coda_rolls)
    batch_b_hits = sum(1 for w in CODA_BATCH_B if w in coda_rolls)
    active_batch = None
    if batch_a_hits > batch_b_hits:
        active_batch = "Batch A"
    elif batch_b_hits > batch_a_hits:
        active_batch = "Batch B"

    tenet_rolls = {}
    for page in ("Tenet_Weapons", "Ergo_Glast"):
        page_html = fetch_wiki_html(page)
        parsed = parse_wiki_rolls(page_html, TENET_ERGO_WEAPONS)
        for weapon, roll in parsed.items():
            tenet_rolls.setdefault(weapon, roll)
        if len(tenet_rolls) == len(TENET_ERGO_WEAPONS):
            break

    return {
        "source": "wiki.warframe.com",
        "scrapedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "codaActiveBatch": active_batch,
        "coda": coda_rolls,
        "tenet": tenet_rolls,
    }


def get_market_data(slug):
    if slug in price_cache:
        return price_cache[slug]

    result = {"rank0": 0.0, "rank5": 0.0, "dailyVolume": 0}

    stats_url = f"https://api.warframe.market/v1/items/{slug}/statistics"
    stats_resp = fetch_json(stats_url)
    if stats_resp and "payload" in stats_resp:
        closed = stats_resp["payload"].get("statistics_closed", {})
        entries_48h = closed.get("48hours", [])
        entries_90d = closed.get("90days", [])
        source = entries_48h if entries_48h else entries_90d[-7:]

        if source:
            r0_prices = []
            r5_prices = []
            all_prices = []
            r0_vol = 0
            all_vol = 0

            for row in source:
                p = row.get("median") or row.get("avg_price") or 0
                v = row.get("volume", 0)
                mr = row.get("mod_rank")
                if p > 0:
                    all_prices.append(p)
                    all_vol += v
                    if mr == 0 or mr is None:
                        r0_prices.append(p)
                        r0_vol += v
                    elif mr >= 5:
                        r5_prices.append(p)

            days = 2.0 if entries_48h else max(1.0, float(len(source)))
            result["rank0"] = round(statistics.median(r0_prices or all_prices), 1)
            result["dailyVolume"] = int(round((r0_vol if r0_prices else all_vol) / days))
            if r5_prices:
                result["rank5"] = round(statistics.median(r5_prices), 1)

    if result["rank0"] == 0:
        v2_url = f"https://api.warframe.market/v2/orders/item/{slug}/top"
        v2_resp = fetch_json(v2_url)
        if v2_resp and "data" in v2_resp:
            sells = v2_resp["data"].get("sell", [])
            r0_sells = [o["platinum"] for o in sells if o.get("rank", 0) == 0]
            r5_sells = [o["platinum"] for o in sells if o.get("rank", 0) >= 5]
            if r0_sells:
                result["rank0"] = round(statistics.median(r0_sells[:5]), 1)
            if r5_sells and result["rank5"] == 0:
                result["rank5"] = round(statistics.median(r5_sells[:5]), 1)

    if result["rank5"] == 0 and result["rank0"] > 0:
        result["rank5"] = round(result["rank0"] * 21, 1)

    price_cache[slug] = result
    return result


SEASON_LABELS = {
    "CST_WINTER": "Winter",
    "CST_SPRING": "Spring",
    "CST_SUMMER": "Summer",
    "CST_AUTUMN": "Autumn",
}


def clean_lotus_path(path):
    if not path:
        return ""
    slug = path.rstrip("/").split("/")[-1]
    slug = re.sub(r"^(Calendar|Hex|Season)", "", slug)
    slug = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", slug)
    return slug.strip()


def fetch_calendar_1999():
    import gzip

    ws_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Encoding": "gzip",
    }
    urls = [
        "https://raw.githubusercontent.com/calamity-inc/warframe-worldstate-history/senpai/worldState.json",
        "https://api.warframe.com/cdn/worldState.php",
    ]

    world = None
    for url in urls:
        req = urllib.request.Request(url, headers=ws_headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw_bytes = resp.read()
                if resp.headers.get("Content-Encoding") == "gzip" or raw_bytes[:2] == b"\x1f\x8b":
                    raw_bytes = gzip.decompress(raw_bytes)
                world = json.loads(raw_bytes.decode("utf-8", errors="replace"))
                if world and world.get("KnownCalendarSeasons"):
                    print(f"Loaded worldState from {url}")
                    break
                print(f"No KnownCalendarSeasons in {url}")
                world = None
        except Exception as e:
            print(f"worldState fetch failed for {url}: {e}")

    if not world or not world.get("KnownCalendarSeasons"):
        return None

    langs = fetch_json(
        "https://raw.githubusercontent.com/WFCD/warframe-worldstate-data/master/data/languages.json",
        headers=WIKI_HEADERS,
        delay=0,
    ) or {}
    langs_lower = {k.lower(): v for k, v in langs.items() if isinstance(v, dict)}

    now_ms = int(time.time() * 1000)
    seasons = world["KnownCalendarSeasons"]
    active = seasons[0]
    for s in seasons:
        act = int(s.get("Activation", {}).get("$date", {}).get("$numberLong", 0))
        exp = int(s.get("Expiry", {}).get("$date", {}).get("$numberLong", 0))
        if act <= now_ms <= exp:
            active = s
            break

    def resolve(path):
        if not path:
            return {"name": "", "desc": ""}
        entry = langs.get(path) or langs_lower.get(path.lower())
        if entry:
            return {
                "name": entry.get("value") or clean_lotus_path(path),
                "desc": entry.get("desc") or "",
            }
        return {"name": clean_lotus_path(path), "desc": ""}

    prizes, challenges, overrides = [], [], []
    for day_obj in active.get("Days", []):
        day_num = day_obj.get("day", 0)
        day_rewards, day_upgrades = [], []
        for ev in day_obj.get("events", []):
            ev_type = ev.get("type", "")
            if ev_type == "CET_REWARD":
                info = resolve(ev.get("reward", ""))
                day_rewards.append({"name": info["name"], "raw": ev.get("reward", "")})
            elif ev_type == "CET_CHALLENGE":
                info = resolve(ev.get("challenge", ""))
                challenges.append({
                    "day": day_num,
                    "title": info["name"],
                    "description": info["desc"],
                })
            elif ev_type == "CET_UPGRADE":
                info = resolve(ev.get("upgrade", ""))
                day_upgrades.append({
                    "name": info["name"],
                    "description": info["desc"],
                })
        if day_rewards:
            prizes.append({"day": day_num, "options": day_rewards})
        if day_upgrades:
            overrides.append({"day": day_num, "options": day_upgrades})

    exp_ms = int(active.get("Expiry", {}).get("$date", {}).get("$numberLong", 0))
    season_name = SEASON_LABELS.get(active.get("Season", ""), active.get("Season", "Unknown"))
    print(f"Parsed 1999 Calendar: {season_name} ({len(prizes)} prize stops, {len(challenges)} challenges)")
    return {
        "season": season_name,
        "yearIteration": active.get("YearIteration", 1),
        "expiry": datetime.fromtimestamp(exp_ms / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if exp_ms else None,
        "prizes": prizes,
        "challenges": challenges,
        "overrides": overrides,
    }
    
def build_prices_json():
    syndicate_rows = []
    for syndicate, category, name, slug, cost in SYNDICATE_ITEMS:
        data = get_market_data(slug)
        median_price = data["rank0"]
        if median_price <= 0:
            continue
        plat_per_1k = round((median_price / cost) * 1000.0, 2)
        syndicate_rows.append(
            {
                "syndicate": syndicate,
                "category": category,
                "itemName": name,
                "slug": slug,
                "standingCost": cost,
                "medianPrice": median_price,
                "dailyVolume": data["dailyVolume"],
                "platPer1k": plat_per_1k,
            }
        )

    syndicate_rows.sort(key=lambda x: x["platPer1k"], reverse=True)

    vosfor_rows = []
    for pack_name, items in VOSFOR_COLLECTIONS.items():
        by_rarity = {}
        for name, slug, rarity in items:
            by_rarity.setdefault(rarity, []).append((name, slug, rarity))

        total_tier_weight = sum(RARITY_TIER_WEIGHTS[r] for r in by_rarity)
        expected_single_arcane = 0.0
        scored_hits = []

        for rarity, group in by_rarity.items():
            tier_prob = RARITY_TIER_WEIGHTS[rarity] / total_tier_weight
            item_prob = tier_prob / len(group)
            for name, slug, _ in group:
                data = get_market_data(slug)
                r0 = data["rank0"]
                r5 = data["rank5"]
                expected_single_arcane += r0 * item_prob
                scored_hits.append(
                    {
                        "name": name,
                        "rarity": rarity,
                        "rank0Price": r0,
                        "rank5Price": r5,
                    }
                )

        expected_per_pack = round(expected_single_arcane * 3.0, 2)
        plat_per_1000_vosfor = round(expected_per_pack * 5.0, 2)
        scored_hits.sort(key=lambda x: x["rank0Price"], reverse=True)

        vosfor_rows.append(
            {
                "packName": pack_name,
                "vosforCost": 200,
                "expectedPlatPerPack": expected_per_pack,
                "platPer1000Vosfor": plat_per_1000_vosfor,
                "topHits": scored_hits[:4],
            }
        )

    vosfor_rows.sort(key=lambda x: x["expectedPlatPerPack"], reverse=True)

    shop_rolls = fetch_shop_rolls()
    calendar_1999 = fetch_calendar_1999()
    
    output = {
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "syndicates": syndicate_rows,
        "vosforPacks": vosfor_rows,
        "shopRolls": shop_rolls,
        "calendar1999": calendar_1999,
    }

    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(
        f"Wrote {len(syndicate_rows)} syndicate items, {len(vosfor_rows)} Vosfor packs, "
        f"{len(shop_rolls['coda'])} Coda rolls, and {len(shop_rolls['tenet'])} Tenet rolls."
    )


if __name__ == "__main__":
    build_prices_json()
