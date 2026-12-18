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

REQUEST_DELAY = 0.45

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
    ("The Holdfasts", "Hub", "Eternal Eradicate", "eternal_eradicate", 5000),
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
    ("Ostrons", "Hub", "Manifold Bond", "manifold_bond", 20000),
    ("Ostrons", "Hub", "Mystic Bond", "mystic_bond", 20000),
    ("Ostrons", "Hub", "Restorative Bond", "restorative_bond", 20000),
    ("Ostrons", "Hub", "Tandem Bond", "tandem_bond", 20000),
    ("Solaris United", "Hub", "Tenacious Bond", "tenacious_bond", 20000),
    ("Solaris United", "Hub", "Reinforced Bond", "reinforced_bond", 20000),
    ("Solaris United", "Hub", "Momentous Bond", "momentous_bond", 20000),
    ("Solaris United", "Hub", "Aerial Bond", "aerial_bond", 20000),
    ("Solaris United", "Hub", "Astral Bond", "astral_bond", 20000),
    ("Entrati", "Hub", "Duplex Bond", "duplex_bond", 20000),
    ("Entrati", "Hub", "Contagious Bond", "contagious_bond", 20000),
    ("Entrati", "Hub", "Vicious Bond", "vicious_bond", 20000),
    ("Entrati", "Hub", "Seismic Bond", "seismic_bond", 20000),
    ("Necraloid", "Hub", "Necramech Intensify", "necramech_intensify", 25000),
    ("Necraloid", "Hub", "Necramech Flow", "necramech_flow", 25000),
    ("Necraloid", "Hub", "Necramech Efficiency", "necramech_efficiency", 25000),
    ("Necraloid", "Hub", "Necramech Pressure Point", "necramech_pressure_point", 25000),
    ("Cephalon Simaris", "Hub", "Health Conversion", "health_conversion", 100000),
    ("Cephalon Simaris", "Hub", "Energy Conversion", "energy_conversion", 100000),
    ("The Holdfasts", "Hub", "Molt Reconstruct", "molt_reconstruct", 8500),
    ("The Holdfasts", "Hub", "Molt Vigor", "molt_vigor", 5000),
    ("The Holdfasts", "Hub", "Cascadia Empowered", "cascadia_empowered", 7500),
    ("Cavia", "Hub", "Melee Retaliation", "melee_retaliation", 5000),
    ("Cavia", "Hub", "Melee Fortification", "melee_fortification", 5000),
    ("The Hex", "Hub", "Melee Doughty", "melee_doughty", 7500),
    ("The Hex", "Hub", "Arcane Truculence", "arcane_truculence", 7500),
    ("Ostrons", "Hub", "Covert Bond", "covert_bond", 20000),
    ("Cephalon Simaris", "Hub", "Looter", "looter", 75000),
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


_cached_worldstate = None


def fetch_live_worldstate():
    global _cached_worldstate
    if _cached_worldstate is not None:
        return _cached_worldstate

    import gzip

    ws_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Encoding": "gzip",
    }
    urls = [
        f"https://api.warframe.com/cdn/worldState.php?_={int(time.time())}",
        "https://raw.githubusercontent.com/calamity-inc/warframe-worldstate-history/senpai/worldState.json",
    ]

    now_ms = int(time.time() * 1000)
    fallback_world = None

    for url in urls:
        req = urllib.request.Request(url, headers=ws_headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw_bytes = resp.read()
                if resp.headers.get("Content-Encoding") == "gzip" or raw_bytes[:2] == b"\x1f\x8b":
                    raw_bytes = gzip.decompress(raw_bytes)
                world = json.loads(raw_bytes.decode("utf-8", errors="replace"))
                seasons = world.get("KnownCalendarSeasons") if world else None
                if not seasons:
                    continue

                has_unexpired = any(
                    int(s.get("Expiry", {}).get("$date", {}).get("$numberLong", 0)) > now_ms
                    for s in seasons
                )
                if has_unexpired:
                    print(f"Loaded fresh worldState from {url}")
                    _cached_worldstate = world
                    return world

                print(f"worldState from {url} has expired calendar, checking next source...")
                if fallback_world is None:
                    fallback_world = world
        except Exception as e:
            print(f"worldState fetch failed for {url}: {e}")

    _cached_worldstate = fallback_world
    return fallback_world


def fetch_calendar_1999():
    world = fetch_live_worldstate()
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
    active = max(
        seasons,
        key=lambda s: int(s.get("Expiry", {}).get("$date", {}).get("$numberLong", 0)),
    )
    for s in seasons:
        act = int(s.get("Activation", {}).get("$date", {}).get("$numberLong", 0))
        exp = int(s.get("Expiry", {}).get("$date", {}).get("$numberLong", 0))
        if act <= now_ms < exp:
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
RELIC_NAME_RE = re.compile(r"\b(Lith|Meso|Neo|Axi)\s+([A-Z]\d+)\s+Relic\b", re.IGNORECASE)

ITEM_CATEGORY_FILES = [
    ("Warframes.json", "Warframes"),
    ("Primary.json", "Weapons"),
    ("Secondary.json", "Weapons"),
    ("Melee.json", "Weapons"),
    ("Sentinels.json", "Companions"),
    ("Pets.json", "Companions"),
    ("Archwing.json", "Archwing"),
    ("Arch-Gun.json", "Archwing"),
    ("Arch-Melee.json", "Archwing"),
]

META_FARM_NODES = {
    "Lith": "Hepit, Void (Capture)",
    "Meso": "Ukko, Void (Capture) / Olympus, Mars (Disruption)",
    "Neo": "Ukko, Void (Capture) / Ur, Uranus (Disruption)",
    "Axi": "Apollo, Lua (Disruption)",
}


def _collect_relics_from_obj(obj, out_set):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "itemName" and isinstance(v, str):
                m = RELIC_NAME_RE.search(v)
                if m:
                    out_set.add(f"{m.group(1).capitalize()} {m.group(2).upper()}")
            else:
                _collect_relics_from_obj(v, out_set)
    elif isinstance(obj, list):
        for entry in obj:
            _collect_relics_from_obj(entry, out_set)


def fetch_prime_relics():
    # 1. Active mission-drop relics
    mission_data = (
        fetch_json("https://drops.warframestat.us/data/missionRewards.json", headers=WIKI_HEADERS, delay=0)
        or fetch_json(
            "https://raw.githubusercontent.com/WFCD/warframe-drop-data/gh-pages/data/missionRewards.json",
            headers=WIKI_HEADERS,
            delay=0,
        )
    )
    dropping_relics = set()
    if mission_data:
        _collect_relics_from_obj(mission_data, dropping_relics)

    # 2. Active Prime Resurgence relics from Varzia (live worldState)
    resurgence_relics = set()
    resurgence_expiry = None
    world = fetch_live_worldstate()

    if world and world.get("PrimeVaultTraders"):
        langs = fetch_json(
            "https://raw.githubusercontent.com/WFCD/warframe-worldstate-data/master/data/languages.json",
            headers=WIKI_HEADERS,
            delay=0,
        ) or {}
        langs_lower = {k.lower(): v for k, v in langs.items() if isinstance(v, dict)}

        trader = world["PrimeVaultTraders"][0]
        exp_ms = int(trader.get("Expiry", {}).get("$date", {}).get("$numberLong", 0))
        if exp_ms:
            resurgence_expiry = datetime.fromtimestamp(exp_ms / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        for item in trader.get("Manifest", []):
            raw_path = item.get("ItemType", "")
            alt_path = raw_path.replace("/StoreItems/", "/")
            entry = langs_lower.get(raw_path.lower()) or langs_lower.get(alt_path.lower())
            if entry and entry.get("value"):
                m = RELIC_NAME_RE.search(entry["value"])
                if m:
                    resurgence_relics.add(f"{m.group(1).capitalize()} {m.group(2).upper()}")

    # 3. Map every Prime part from WFCD relics.json (Intact tier)
    relics_data = (
        fetch_json("https://drops.warframestat.us/data/relics.json", headers=WIKI_HEADERS, delay=0)
        or fetch_json(
            "https://raw.githubusercontent.com/WFCD/warframe-drop-data/gh-pages/data/relics.json",
            headers=WIKI_HEADERS,
            delay=0,
        )
    )
    if not relics_data or not relics_data.get("relics"):
        return None

    all_parts = {}
    dropping_map = {}
    resurgence_map = {}

    for rel in relics_data["relics"]:
        if rel.get("state") != "Intact":
            continue
        tier = rel.get("tier", "")
        code = rel.get("relicName", "")
        if tier not in META_FARM_NODES:
            continue
        relic_key = f"{tier} {code}"

        for rw in rel.get("rewards", []):
            iname = rw.get("itemName", "")
            if " Prime " not in iname:
                continue
            prefix, part_raw = iname.split(" Prime ", 1)
            prime_name = f"{prefix} Prime"
            part_name = part_raw[:-10] if (part_raw != "Blueprint" and part_raw.endswith(" Blueprint")) else part_raw

            chance = float(rw.get("chance", 0))
            rarity = "Rare" if chance < 5.0 else ("Uncommon" if chance < 20.0 else "Common")
            rec = {"relic": relic_key, "tier": tier, "rarity": rarity}

            all_parts.setdefault(prime_name, set()).add(part_name)
            if relic_key in dropping_relics:
                dropping_map.setdefault(prime_name, {}).setdefault(part_name, []).append(rec)
            if relic_key in resurgence_relics:
                resurgence_map.setdefault(prime_name, {}).setdefault(part_name, []).append(rec)

    # 4. Pull categories and official thumbnails from WFCD/warframe-items
    item_meta = {}
    for fname, cat in ITEM_CATEGORY_FILES:
        entries = fetch_json(
            f"https://raw.githubusercontent.com/WFCD/warframe-items/master/data/json/{fname}",
            headers=WIKI_HEADERS,
            delay=0,
        )
        if not isinstance(entries, list):
            continue
        for entry in entries:
            name = entry.get("name", "")
            if name.endswith(" Prime") and name not in item_meta:
                img = entry.get("imageName")
                item_meta[name] = {
                    "category": cat,
                    "image": f"https://cdn.warframestat.us/img/{img}" if img else "",
                }

    rarity_rank = {"Common": 0, "Uncommon": 1, "Rare": 2}

    def build_prime_card(prime_name, status, parts_source, fallback_source=None):
        parts_list = []
        unique_relics = []
        for part_name in sorted(all_parts[prime_name]):
            options = parts_source.get(part_name) or (fallback_source.get(part_name) if fallback_source else [])
            options = sorted(options, key=lambda x: rarity_rank.get(x["rarity"], 2))
            best = options[0]
            for opt in options:
                if opt["relic"] not in unique_relics:
                    unique_relics.append(opt["relic"])
            farm_node = (
                "Varzia (Buy with Aya, farm at Deimos Brute Force / Ukko)"
                if status == "resurgence" and part_name in parts_source
                else META_FARM_NODES.get(best["tier"], "Void Capture / Disruption")
            )
            parts_list.append({
                "part": part_name,
                "bestRelic": best["relic"],
                "tier": best["tier"],
                "rarity": best["rarity"],
                "refinement": "Radshare" if best["rarity"] == "Rare" else ("Flawless/Rad" if best["rarity"] == "Uncommon" else "Intact"),
                "farmNode": farm_node,
                "allRelics": [o["relic"] for o in options],
            })

        slug = re.sub(r"[^a-z0-9]+", "_", prime_name.lower()).strip("_") + "_set"
        market = get_market_data(slug)
        meta = item_meta.get(prime_name, {"category": "Weapons", "image": ""})
        return {
            "name": prime_name,
            "status": status,
            "category": meta["category"],
            "image": meta["image"],
            "setPrice": market["rank0"],
            "relics": unique_relics,
            "parts": parts_list,
        }

    dropping_list = []
    resurgence_list = []
    for prime_name, req_parts in sorted(all_parts.items()):
        if len(req_parts) < 2:
            continue
        d_parts = dropping_map.get(prime_name, {})
        r_parts = resurgence_map.get(prime_name, {})
        if req_parts.issubset(d_parts.keys()):
            dropping_list.append(build_prime_card(prime_name, "dropping", d_parts))
        elif r_parts and req_parts.issubset(set(d_parts.keys()) | set(r_parts.keys())):
            resurgence_list.append(build_prime_card(prime_name, "resurgence", r_parts, fallback_source=d_parts))

    print(f"Parsed Prime Relics: {len(dropping_list)} dropping, {len(resurgence_list)} resurgence.")
    return {
        "resurgenceExpiry": resurgence_expiry,
        "dropping": dropping_list,
        "resurgence": resurgence_list,
    }
VARIANT_PREFIX_RE = re.compile(
    r"^(MK1-|Kuva |Tenet |Coda |Prisma |Dex |Vaykor |Telos |Synoid |Secura |Rakta |Sancti |Mara |Carmine |Ceti )",
    re.IGNORECASE,
)
VARIANT_SUFFIX_RE = re.compile(r"\s+(Prime|Wraith|Vandal)$", re.IGNORECASE)


def fetch_weapon_variants():
    families = {}
    for fname in ("Primary.json", "Secondary.json", "Melee.json"):
        entries = fetch_json(
            f"https://raw.githubusercontent.com/WFCD/warframe-items/master/data/json/{fname}",
            headers=WIKI_HEADERS,
            delay=0,
        )
        if not isinstance(entries, list):
            continue
        for entry in entries:
            name = entry.get("name", "").strip()
            if not name or entry.get("masterable") is False:
                continue
            base = VARIANT_PREFIX_RE.sub("", name)
            base = re.sub(r"\bCoda\s+", "", base, flags=re.IGNORECASE)
            base = VARIANT_SUFFIX_RE.sub("", base).strip()
            families.setdefault(base, [])
            if name not in families[base]:
                families[base].append(name)

    for base in families:
        families[base].sort()
    print(f"Parsed Weapon Variants: {len(families)} weapon families.")
    return families
PLEDGE_SYNDICATES = {
    "SteelMeridianSyndicate": "Steel Meridian",
    "ArbitersSyndicate": "Arbiters of Hexis",
    "CephalonSudaSyndicate": "Cephalon Suda",
    "PerrinSyndicate": "The Perrin Sequence",
    "RedVeilSyndicate": "Red Veil",
    "NewLokaSyndicate": "New Loka",
}
HUB_SYNDICATES = {
    "CetusSyndicate": "Ostrons",
    "QuillsSyndicate": "The Quills",
    "SolarisSyndicate": "Solaris United",
    "VentKidsSyndicate": "Ventkids",
    "VoxSyndicate": "Vox Solaris",
    "EntratiSyndicate": "Entrati",
    "NecraloidSyndicate": "Necraloid",
    "ZarimanSyndicate": "The Holdfasts",
    "EntratiLabSyndicate": "Cavia",
    "HexSyndicate": "The Hex",
    "LibrarySyndicate": "Cephalon Simaris",
    "TauFornaxSyndicate": "Fornax Alliance",
}

def fetch_wfm_slug_map():
    v2 = fetch_json("https://api.warframe.market/v2/items", delay=0.5)
    if v2 and isinstance(v2.get("data"), list):
        slug_map = {}
        for item in v2["data"]:
            slug = item.get("slug")
            name = (item.get("i18n") or {}).get("en", {}).get("name")
            if name and slug:
                slug_map[name.strip().lower()] = slug
        if slug_map:
            print(f"Loaded {len(slug_map)} items from WFM v2.")
            return slug_map

    v1 = fetch_json("https://api.warframe.market/v1/items", delay=0.5)
    if v1 and "payload" in v1:
        return {
            item["item_name"].strip().lower(): item["url_name"]
            for item in v1["payload"].get("items", [])
            if item.get("item_name") and item.get("url_name")
        }

    print("Warning: Failed to load WFM item list from both v2 and v1.")
    return {}


def get_all_syndicate_items():
    base = "https://raw.githubusercontent.com/calamity-inc/warframe-public-export-plus/senpai"
    syndicates_raw = fetch_json(f"{base}/ExportSyndicates.json", headers=WIKI_HEADERS, delay=0) or {}
    upgrades_raw = fetch_json(f"{base}/ExportUpgrades.json", headers=WIKI_HEADERS, delay=0) or {}
    dict_en = fetch_json(f"{base}/dict.en.json", headers=WIKI_HEADERS, delay=0) or {}
    wfm_slugs = fetch_wfm_slug_map()

    if not syndicates_raw or not upgrades_raw or not dict_en or not wfm_slugs:
        print("Warning: Dynamic syndicate load failed, falling back to hardcoded list.")
        return SYNDICATE_ITEMS

    # Keep hardcoded Hub items first as a verified baseline
    items = [row for row in SYNDICATE_ITEMS if row[1] == "Hub"]
    seen = {(row[0], row[3]) for row in items}

    syndicate_groups = [
        (PLEDGE_SYNDICATES, "Pledge"),
        (HUB_SYNDICATES, "Hub"),
    ]

    for syn_map, category in syndicate_groups:
        for syn_key, syn_name in syn_map.items():
            for offer in syndicates_raw.get(syn_key, {}).get("favours", []):
                store_item = offer.get("storeItem", "")
                if not store_item:
                    continue
                normal_path = store_item.replace("/Lotus/StoreItems/", "/Lotus/", 1)
                obj = upgrades_raw.get(normal_path)
                if not obj:
                    continue
                name_key = obj.get("name", "")
                item_name = dict_en.get(name_key, name_key).strip()
                slug = wfm_slugs.get(item_name.lower())
                if not slug:
                    continue
                cost = offer.get("standingCost") or offer.get("cost") or (25000 if category == "Pledge" else 0)
                if cost <= 0:
                    continue
                if (syn_name, slug) not in seen:
                    seen.add((syn_name, slug))
                    items.append((syn_name, category, item_name, slug, cost))

    print(f"Loaded {len(items)} total syndicate items for scanning.")
    return items

def build_prices_json():
    syndicate_rows = []
    for syndicate, category, name, slug, cost in get_all_syndicate_items():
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
    prime_relics = fetch_prime_relics()
    weapon_variants = fetch_weapon_variants()
    
    output = {
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "syndicates": syndicate_rows,
        "vosforPacks": vosfor_rows,
        "shopRolls": shop_rolls,
        "calendar1999": calendar_1999,
        "primeRelics": prime_relics,
        "weaponVariants": weapon_variants,
    }

    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(
        f"Wrote {len(syndicate_rows)} syndicate items, {len(vosfor_rows)} Vosfor packs, "
        f"{len(shop_rolls['coda'])} Coda rolls, and {len(shop_rolls['tenet'])} Tenet rolls."
    )

DE_USAGE_URL = "https://www-static.warframe.com/repos/WarframeUsageData2025.json"

WEAPON_OVERRIDES = {
    "Vondar": {"isNewRelease": True, "overrideNote": "Update 45: Tau release"},
    "Rain & Shine": {"isNewRelease": True, "overrideNote": "Update 45: Tau release"},
    "Dabormu": {"isNewRelease": True, "overrideNote": "Update 45: Tau release"},
}

META_SLOTS = ("primary", "secondary", "melee")


def _norm_weapon_name(name):
    return re.sub(r"[^a-z0-9]+", " ", str(name).lower()).strip()


def _to_weapon_slug(name):
    return re.sub(r"[^a-z0-9]+", "_", str(name).lower()).strip("_")


def _is_high_mr_key(key):
    s = str(key).strip().upper()
    if s.startswith("LR"):
        return True
    digits = re.sub(r"[^0-9]", "", s)
    return digits.isdigit() and int(digits) >= 25


SKIP_CATEGORIES = {
    "warframe", "warframes", "archwing", "archwings",
    "companion", "companions", "sentinel", "sentinels",
    "pet", "pets", "amp", "amps", "necramech", "necramechs",
    "kdrive", "kdrives", "k drive", "operator", "focus",
}

USAGE_KEYS = {"usage", "pct", "percent", "percentage", "value", "rate", "ratio"}


def _match_slot(key):
    kl = str(key).lower().replace("_", " ").strip()
    if kl in ("primary", "primaries", "primary weapon", "primary weapons"):
        return "Primary"
    if kl in ("secondary", "secondaries", "secondary weapon", "secondary weapons"):
        return "Secondary"
    if kl in ("melee", "melees", "melee weapon", "melee weapons"):
        return "Melee"
    return None


def _parse_mr_key(key):
    s = str(key).strip().upper()
    if re.fullmatch(r"(?:LR|L|LEGENDARY(?:\s*RANK)?)\s*[-_]?\s*\d+(?:\s*[-–]\s*(?:LR|L)?\s*\d+)?", s):
        return True
    m_range = re.fullmatch(r"(?:MR|MASTERY(?:\s*RANK)?\s*)?(\d{1,2})\s*[-–]\s*(\d{1,2})", s)
    if m_range:
        return int(m_range.group(1)) >= 25
    m_lr_range = re.fullmatch(r"(?:MR|MASTERY(?:\s*RANK)?\s*)?(\d{1,2})\s*[-–]\s*(?:LR|L)\s*\d+", s)
    if m_lr_range:
        return int(m_lr_range.group(1)) >= 25
    m_mr = re.fullmatch(r"(?:MR|MASTERY(?:\s*RANK)?)\s*[-_]?\s*(\d+)\+?", s)
    if m_mr:
        return int(m_mr.group(1)) >= 25
    if re.fullmatch(r"\d{1,2}\+?", s):
        return int(s.rstrip("+")) >= 25
    return None


def _parse_de_usage(raw):
    high_mr = {}
    fallback = {}

    def record(target, slot_label, w_name, val):
        if not w_name or not isinstance(val, (int, float)) or isinstance(val, bool):
            return
        if str(w_name).strip().upper() in ("ALL", "TOTAL", "OTHER", "NONE"):
            return
        key = _norm_weapon_name(w_name)
        if not key:
            return
        bucket = target.setdefault(key, {"name": str(w_name), "slot": slot_label, "vals": []})
        bucket["vals"].append(float(val))

    def walk(node, slot=None, mr_state=None, weapon=None):
        if isinstance(node, dict):
            for k, v in node.items():
                if mr_state is False:
                    continue
                kl = str(k).lower().replace("_", " ").strip()
                if kl in SKIP_CATEGORIES:
                    continue
                detected_slot = _match_slot(k)
                detected_mr = _parse_mr_key(k)
                next_slot = detected_slot if detected_slot else slot
                next_mr = detected_mr if detected_mr is not None else mr_state

                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    if not next_slot or detected_slot is not None:
                        continue
                    if detected_mr is not None:
                        if weapon and detected_mr is True:
                            record(high_mr, next_slot, weapon, v)
                    elif weapon and kl not in USAGE_KEYS:
                        continue
                    else:
                        target_name = weapon if weapon else k
                        if next_mr is True:
                            record(high_mr, next_slot, target_name, v)
                        elif next_mr is None:
                            record(fallback, next_slot, target_name, v)
                elif isinstance(v, (dict, list)):
                    if detected_slot is not None or detected_mr is not None or kl in ("all", "total", "pc", "ps", "xbox", "switch", "ios"):
                        next_weapon = None
                    else:
                        next_weapon = str(k) if (next_slot and weapon is None) else weapon
                    walk(v, slot=next_slot, mr_state=next_mr, weapon=next_weapon)
        elif isinstance(node, list) and slot and mr_state is not False:
            target = high_mr if mr_state is True else fallback
            for entry in node:
                if not isinstance(entry, dict):
                    continue
                name = entry.get("name") or entry.get("weapon") or entry.get("item")
                val = None
                for vk in USAGE_KEYS:
                    if isinstance(entry.get(vk), (int, float)) and not isinstance(entry.get(vk), bool):
                        val = entry[vk]
                        break
                if name and val is not None:
                    record(target, slot, name, val)

    walk(raw)

    chosen = high_mr if high_mr else fallback
    mode = "high-MR" if high_mr else "overall (no MR split found)"

    if not chosen:
        all_node = raw.get("ALL", raw) if isinstance(raw, dict) else raw
        keys = list(all_node.keys())[:15] if isinstance(all_node, dict) else type(all_node).__name__
        print(f"[meta] 0 DE entries parsed. ALL keys: {keys}")
        print(f"[meta] Sample: {json.dumps(all_node)[:600]}")
        return {}

    max_raw = max(max(b["vals"]) for b in chosen.values() if b["vals"])
    scale = 100.0 if 0 < max_raw <= 1.0 else 1.0
    print(f"[meta] Parsed {len(chosen)} DE weapons ({mode}, max_raw={max_raw}, scale={scale})")

    return {
        key: {
            "name": entry["name"],
            "slot": entry["slot"],
            "highMrUsagePct": round((sum(entry["vals"]) / len(entry["vals"])) * scale, 4),
        }
        for key, entry in chosen.items()
        if entry["vals"]
    }

MELEE_SUBCLASSES = (
    "Heavy Blade", "Two-Handed Nikana", "Blade and Whip", "Dual Swords",
    "Dual Daggers", "Dual Nikana", "Sword and Shield", "Assault Saw",
    "Glaive", "Gunblade", "Nikana", "Scythe", "Hammer", "Whip",
    "Polearm", "Staff", "Claws", "Tonfa", "Dagger", "Machete",
    "Rapier", "Sparring", "Fist", "Nunchaku", "Warfan", "Sword",
)


def _has_aoe(item):
    desc = str(item.get("description", "")).lower()
    if any(k in desc for k in ("chain", "chains", "ricochet", "explod", "radial", "aoe", "shockwave", "cluster")):
        return True
    for atk in (item.get("attacks") or []):
        if not isinstance(atk, dict):
            continue
        aname = str(atk.get("name", "")).lower()
        if any(k in aname for k in ("radial", "explosion", "blast", "splash", "aoe")):
            return True
        falloff = atk.get("falloff")
        if isinstance(falloff, dict) and (falloff.get("end") or 0) >= 2.5:
            return True
    return False


def _clean_subclass(item, slot):
    raw = str(item.get("type") or "").strip()
    trigger = str(item.get("trigger") or "").lower()
    desc = str(item.get("description") or "").lower()
    text = f"{str(item.get('name', '')).lower()} {desc}"

    if slot == "Melee":
        if raw.lower() in ("", "melee", "rifle", "shotgun", "pistol", "primary", "secondary"):
            for sub in MELEE_SUBCLASSES:
                if sub.lower() in text:
                    return sub
            return "Melee"
        return raw

    if trigger == "held":
        return "Beam"
    if raw.lower() in ("", "rifle", "pistol") and _has_aoe(item) and "launcher" in desc:
        return "Launcher"
    return raw or slot


def _infer_roles(item, slot, subclass, flags):
    roles = []
    cc = item.get("criticalChance") or 0
    cd = item.get("criticalMultiplier") or 0
    sc = item.get("procChance") or 0
    aoe = _has_aoe(item)

    if aoe or subclass in ("Beam", "Launcher", "Glaive") or flags.get("incarnon"):
        roles.append("Ad Clear")
    if (cc >= 0.28 and cd >= 2.2) or (flags.get("incarnon") and slot != "Melee") or (subclass in ("Sniper", "Gunblade") and cc >= 0.20):
        roles.append("Boss DPS")
    if (slot in ("Primary", "Secondary") and sc >= 0.25 and (aoe or subclass == "Beam")) or (slot == "Secondary" and sc >= 0.28 and cc <= 0.22):
        roles.append("Primer")
    if slot == "Melee" and (subclass in ("Glaive", "Gunblade", "Scythe", "Hammer", "Heavy Blade", "Nikana") or (cc >= 0.26 and cd >= 2.2)):
        roles.append("Heavy Attack")
    if not roles:
        roles.append("Single Target" if cc >= 0.20 else "General DPS")
    return roles[:3]


def _load_wfcd_weapons():
    catalog = {}
    for fname in ("Primary.json", "Secondary.json", "Melee.json"):
        slot = fname.replace(".json", "")
        url = f"https://raw.githubusercontent.com/WFCD/warframe-items/master/data/json/{fname}"
        items = fetch_json(url, headers=WIKI_HEADERS, delay=0)
        if not isinstance(items, list):
            print(f"[meta] Failed WFCD {slot}")
            continue
        for item in items:
            name = item.get("name", "").strip()
            if not name or item.get("masterable") is False:
                continue
            nl = name.lower()
            desc = str(item.get("description", "")).lower()
            flags = {
                "prime": bool(item.get("isPrime")) or " prime" in nl,
                "kuva": nl.startswith("kuva "),
                "tenet": nl.startswith("tenet "),
                "coda": nl.startswith("coda "),
                "incarnon": "incarnon" in desc,
            }
            subclass = _clean_subclass(item, slot)
            catalog[_norm_weapon_name(name)] = {
                "name": name,
                "slot": slot,
                "subclass": subclass,
                "roles": _infer_roles(item, slot, subclass, flags),
                "masteryReq": item.get("masteryReq", 0),
                "flags": flags,
                "stats": {
                    "critChance": round(item["criticalChance"] * 100, 1) if isinstance(item.get("criticalChance"), (int, float)) else None,
                    "critMult": round(item["criticalMultiplier"], 2) if isinstance(item.get("criticalMultiplier"), (int, float)) else None,
                    "statusChance": round(item["procChance"] * 100, 1) if isinstance(item.get("procChance"), (int, float)) else None,
                },
            }

                "stats": {
                    "critChance": item.get("criticalChance"),
                    "critMult": item.get("criticalMultiplier"),
                    "statusChance": item.get("procChance"),
                },
            }
    return catalog


def build_meta_weapons(output_path="metaWeapons.json", limit=150):
    de_raw = fetch_json(DE_USAGE_URL, headers=WIKI_HEADERS, delay=0)
    de_usage = _parse_de_usage(de_raw) if de_raw else {}
    if not de_raw:
        print(f"[meta] Failed DE usage fetch: {DE_USAGE_URL}")

    wfcd = _load_wfcd_weapons()
    wfm_slugs = fetch_wfm_slug_map()
    rows = []
    seen = set()

    ranked_de = sorted(de_usage.items(), key=lambda kv: kv[1]["highMrUsagePct"], reverse=True)
    for key, u in ranked_de[:200]:
        meta = wfcd.get(key)
        if not meta:
            if len(rows) < 50:
                print(f"[meta] Unmatched top weapon: {u['name']}")
            continue
        seen.add(key)
        override = WEAPON_OVERRIDES.get(meta["name"], {})
        flags = dict(meta["flags"])
        if override.get("incarnon") is True:
            flags["incarnon"] = True
        rows.append({
            "name": meta["name"],
            "slug": _to_weapon_slug(meta["name"]),
            "slot": meta["slot"],
            "subclass": override.get("subclass", meta["subclass"]), 
            "roles": override.get("roles", meta["roles"]),
            "masteryReq": meta["masteryReq"],
            "flags": flags,
            "signals": {
                "highMrUsagePct": u["highMrUsagePct"],
                "wfmDailyVolume": None,
                "wfmMedianPrice": None,
            },
            "stats": meta["stats"],
            "overrideNote": override.get("overrideNote"),
            "isNewRelease": bool(override.get("isNewRelease", False)),
        })

    for ov_name, ov in WEAPON_OVERRIDES.items():
        key = _norm_weapon_name(ov_name)
        if key in seen:
            continue
        meta = wfcd.get(key, {})
        flags = dict(meta.get("flags", {"prime": False, "kuva": False, "tenet": False, "coda": False, "incarnon": False}))
        if ov.get("incarnon") is True:
            flags["incarnon"] = True
        rows.append({
            "name": meta.get("name", ov_name),
            "slug": _to_weapon_slug(ov_name),
            "slot": meta.get("slot", "Unknown"),
            "subclass": ov.get("subclass", meta.get("subclass", "Unknown")),
            "roles": ov.get("roles", meta.get("roles", ["General DPS"])),
            "masteryReq": meta.get("masteryReq", 0),
            "flags": flags,
            "signals": {"highMrUsagePct": None, "wfmDailyVolume": None, "wfmMedianPrice": None},
            "stats": meta.get("stats", {"critChance": None, "critMult": None, "statusChance": None}),
            "overrideNote": ov.get("overrideNote"),
            "isNewRelease": bool(ov.get("isNewRelease", True)),
        })

    rows = sorted(
        rows,
        key=lambda r: (r["isNewRelease"], r["signals"]["highMrUsagePct"] or 0.0),
        reverse=True,
    )[:limit]

    for row in rows:
        nl = row["name"].lower()
        wfm_slug = wfm_slugs.get(f"{nl} set") if row["flags"].get("prime") else wfm_slugs.get(nl)
        if not wfm_slug:
            continue
        market = get_market_data(wfm_slug)
        if market["rank0"] > 0 or market["dailyVolume"] > 0:
            row["signals"]["wfmDailyVolume"] = market["dailyVolume"]
            row["signals"]["wfmMedianPrice"] = market["rank0"] if market["rank0"] > 0 else None

    payload = {
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sources": {
            "deUsage": DE_USAGE_URL,
            "wfcd": "WFCD/warframe-items (Primary/Secondary/Melee)",
            "wfm": "warframe.market daily volume & median price",
        },
        "weapons": rows,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"[meta] Wrote {len(rows)} weapons to {output_path}")
    
if __name__ == "__main__":
    build_prices_json()
    build_meta_weapons()
