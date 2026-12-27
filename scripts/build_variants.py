#!/usr/bin/env python3
"""Generate Tjoomde variant pages, data files, bottle photos, and 404 router from Data/Tjoomde.xlsx.

Usage: python3 scripts/build_variants.py
Reads : Data/Tjoomde.xlsx (Sheet1), Data/fragrantica_accords.json, Data/overrides.json,
        and bottle images from /Users/wahidalwahdi/Desktop/PERFUME/TJOOMDE DISPLAY/NEW Tjoomde WHITE/<No>/
Writes:
  - <No>-<Slug>/index.html (87 variant pages, using Shopee column as name)
  - assets/variant-images/<No>-<Slug><ext> (copied from NEW Tjoomde WHITE)
  - assets/variants.js
  - Data/produk.json
  - 404.html (clean URL router: https://tjoomde.my.id/<Slug>/ -> /<No>-<Slug>/index.html)
"""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
XLSX = ROOT / "Data" / "Tjoomde.xlsx"
OVERRIDES = ROOT / "Data" / "overrides.json"
FRAG_ACCORDS = ROOT / "Data" / "fragrantica_accords.json"
PHOTO_SOURCE_ROOT = Path("/Users/wahidalwahdi/Desktop/PERFUME/TJOOMDE DISPLAY/NEW Tjoomde WHITE")
VARIANT_IMG_DIR = ROOT / "assets" / "variant-images"
WA_NUMBER = "6281384812214"

# Legacy aliases from the previous 36 folders -> new Shopee url_slug
LEGACY_ALIASES = {
    "wulong-cha-nishane": "Wulong-Cha",
    "9-am-dive": "Fructo-Fougere",
    "vibrato": "Sorentos",
    "9-pm-night-out": "Night-Out",
    "blooming-bouquet": "Enchantiq",
    "creed-aventus-absolu": "CRD-Aventus-Absolu",
    "untamed": "Bal-dafrique",
    "california-club": "Club-of-California",
    "california-signature": "Signature-of-California",
    "on-the-rocks": "On-The-Rock",
    "myslf": "YeeSel-MYSLF",
    "lavender-musk": "Lavender-Veil",
    "miami-tabac": "Tabac-28-Miami",
    "sauvage-elixir": "Savage-Elixir",
    "lv-afternoon-swim": "Afternoon-Swim",
    "kirke-tiziana-terenzi": "Kirke",
    "mykonos-crimson": "Crimson",
    "candy-love-escada": "Candy-Love",
    "kreasi-berry-candies": "Berry-Candy",
    "mykonos-pink-drops": "Bianco-Latte",
    "marshmallow": "Marshmallow-81",
    "hudson-valley": "PentaHouse",
}

NOTE_ACCORDS = {
    "bergamot": [("citrus", 1.0)], "calabrian bergamot": [("citrus", 1.0)],
    "sicilian bergamot": [("citrus", 1.0)], "bitter orange": [("citrus", .8), ("aromatic", .2)],
    "blood orange": [("citrus", .8), ("fruity", .2)], "citron": [("citrus", 1.0)],
    "grapefruit": [("citrus", .9), ("fruity", .1)], "italian lemon": [("citrus", 1.0)],
    "lemon": [("citrus", 1.0)], "mandarin": [("citrus", .9), ("fruity", .1)],
    "mandarin orange": [("citrus", .9), ("fruity", .1)], "orange": [("citrus", .8), ("fruity", .2)],
    "orange peel": [("citrus", 1.0)], "sicilian mandarin": [("citrus", .9), ("fruity", .1)],
    "sicilian orange": [("citrus", .9), ("fruity", .1)], "litsea cubeba": [("citrus", .7), ("fresh", .3)],
    "neroli": [("citrus", .6), ("white floral", .4)], "rhubarb": [("green", .5), ("fruity", .3), ("fresh", .2)],
    "apple": [("fruity", .9), ("sweet", .1)], "red apple": [("fruity", .9), ("sweet", .1)],
    "green apple": [("fruity", .8), ("fresh", .2)], "apricot": [("fruity", .8), ("sweet", .2)],
    "black currant": [("fruity", .8), ("green", .2)], "blackcurrant": [("fruity", .8), ("green", .2)],
    "blackberry": [("fruity", .8), ("sweet", .2)], "cassis": [("fruity", .7), ("green", .3)],
    "candy apple": [("sweet", .6), ("fruity", .4)], "coconut": [("lactonic", .5), ("sweet", .3), ("tropical", .2)],
    "coconut cream": [("lactonic", .6), ("sweet", .3), ("tropical", .1)],
    "dates": [("sweet", .7), ("fruity", .3)], "fig": [("green", .5), ("fruity", .3), ("woody", .2)],
    "grapes": [("fruity", .9), ("sweet", .1)], "granny smith apple": [("fruity", .9), ("green", .1)],
    "litchi": [("fruity", .8), ("floral", .2)], "lychee": [("fruity", .8), ("floral", .2)],
    "melon": [("fruity", .7), ("aquatic", .3)], "nectarine blossom": [("floral", .5), ("fruity", .5)],
    "passionfruit": [("fruity", .8), ("tropical", .2)], "peach": [("fruity", .8), ("sweet", .2)],
    "pear": [("fruity", .9), ("green", .1)], "red pear": [("fruity", .9), ("sweet", .1)],
    "pineapple": [("fruity", .8), ("tropical", .2)], "pitahaya": [("fruity", .7), ("tropical", .3)],
    "plum": [("fruity", .8), ("sweet", .2)], "green plum": [("fruity", .8), ("green", .2)],
    "raspberry": [("fruity", .8), ("sweet", .2)], "raspberry liqueur": [("fruity", .6), ("sweet", .4)],
    "strawberry": [("fruity", .7), ("sweet", .3)], "tropical fruits": [("tropical", .7), ("fruity", .3)],
    "watermelon": [("aquatic", .6), ("fruity", .4)], "kiwi": [("fruity", .8), ("fresh", .2)],
    "damask rose": [("floral", 1.0)], "turkish rose": [("floral", 1.0)], "rose": [("floral", 1.0)],
    "carnation": [("floral", .7), ("warm spicy", .3)], "freesia": [("floral", .8), ("fresh", .2)],
    "frangipani": [("floral", .7), ("sweet", .3)], "geranium": [("floral", .6), ("green", .4)],
    "heliotrope": [("powdery", .6), ("floral", .4)], "iris": [("powdery", .7), ("floral", .3)],
    "orris root": [("powdery", .8), ("earthy", .2)], "jasmine": [("white floral", .9), ("floral", .1)],
    "jasmine sambac": [("white floral", 1.0)], "lavender": [("aromatic", .7), ("floral", .3)],
    "french lavender": [("aromatic", .7), ("floral", .3)], "lily": [("white floral", .9), ("floral", .1)],
    "lily-of-the-valley": [("white floral", .8), ("green", .2)], "magnolia": [("floral", .7), ("citrus", .3)],
    "mimosa absolute": [("powdery", .5), ("floral", .5)], "orange blossom": [("white floral", .9), ("citrus", .1)],
    "tunisian orange blossom": [("white floral", .9), ("citrus", .1)], "osmanthus": [("floral", .6), ("fruity", .4)],
    "peony": [("floral", .9), ("fresh", .1)], "pink peony": [("floral", .9), ("fresh", .1)],
    "black peony": [("floral", .8), ("sweet", .2)], "tiare flower": [("white floral", .7), ("tropical", .3)],
    "tuberose": [("white floral", .9), ("sweet", .1)], "violet": [("powdery", .5), ("floral", .5)],
    "violet leaf": [("green", .8), ("powdery", .2)], "white flowers": [("white floral", 1.0)],
    "ylang-ylang": [("floral", .6), ("sweet", .4)],
    "amber vanilla": [("amber", .5), ("vanilla", .5)], "benzoin": [("balsamic", .7), ("sweet", .3)],
    "caramel": [("sweet", 1.0)], "coffee": [("warm spicy", .6), ("sweet", .4)],
    "coumarin": [("sweet", .6), ("powdery", .4)], "gourmand accord": [("sweet", 1.0)],
    "hazelnut": [("nutty", .7), ("sweet", .3)], "honey": [("honey", .8), ("sweet", .2)],
    "marshmallow": [("sweet", .6), ("powdery", .4)], "praline": [("sweet", .8), ("nutty", .2)],
    "sarsaparilla": [("sweet", .5), ("aromatic", .5)], "sugar": [("sweet", 1.0)],
    "toffee": [("sweet", .9), ("balsamic", .1)], "tonka": [("sweet", .6), ("powdery", .4)],
    "tonka bean": [("sweet", .6), ("powdery", .4)], "vanilla": [("vanilla", .7), ("sweet", .3)],
    "vanilla bean": [("vanilla", .7), ("sweet", .3)], "bourbon vanilla": [("vanilla", .7), ("sweet", .3)],
    "madagascar vanilla": [("vanilla", .7), ("sweet", .3)], "whipped cream": [("lactonic", .6), ("sweet", .4)],
    "agarwood": [("oud", .8), ("woody", .2)], "oud": [("oud", .8), ("woody", .2)],
    "akigalawood": [("woody", .8), ("warm spicy", .2)], "cashmeran": [("woody", .6), ("musky", .4)],
    "cedar": [("woody", 1.0)], "cedarwood": [("woody", 1.0)], "dry wood": [("woody", 1.0)],
    "driftwood": [("woody", .7), ("aquatic", .3)], "evernyl": [("woody", .6), ("earthy", .4)],
    "guaiac wood": [("woody", .7), ("smoky", .3)], "moss": [("earthy", .8), ("green", .2)],
    "oak wood": [("woody", 1.0)], "oakmoss": [("earthy", .8), ("green", .2)],
    "patchouli": [("earthy", .6), ("woody", .4)], "sandalwood": [("woody", .8), ("lactonic", .2)],
    "teak wood": [("woody", 1.0)], "vetiver": [("woody", .6), ("green", .4)],
    "haitian vetiver": [("woody", .6), ("green", .4)], "woody notes": [("woody", 1.0)],
    "woodsy notes": [("woody", .8), ("green", .2)], "sand": [("aquatic", .5), ("musky", .5)],
    "amber": [("amber", 1.0)], "ambergris": [("amber", .6), ("musky", .4)],
    "amberwood": [("amber", .6), ("woody", .4)], "ambrette": [("musky", .8), ("sweet", .2)],
    "ambrofix": [("musky", .5), ("woody", .3), ("amber", .2)],
    "ambroxan": [("musky", .5), ("woody", .3), ("amber", .2)],
    "black amber": [("amber", .8), ("smoky", .2)], "labdanum": [("amber", .6), ("balsamic", .4)],
    "mahonial": [("woody", .6), ("amber", .4)], "musk": [("musky", 1.0)],
    "white musk": [("musky", 1.0)], "white amber": [("amber", .7), ("musky", .3)],
    "cardamom": [("warm spicy", .8), ("aromatic", .2)], "cardamon": [("warm spicy", .8), ("aromatic", .2)],
    "caraway": [("warm spicy", .7), ("green", .3)], "cinnamon": [("warm spicy", 1.0)],
    "cinnamon bark": [("warm spicy", 1.0)], "cloves": [("warm spicy", 1.0)],
    "coriander": [("fresh spicy", .7), ("green", .3)], "ginger": [("fresh spicy", .7), ("citrus", .3)],
    "nutmeg": [("warm spicy", .8), ("sweet", .2)], "pepper": [("warm spicy", .8), ("fresh spicy", .2)],
    "pink pepper": [("fresh spicy", .6), ("fruity", .4)], "saffron": [("warm spicy", .6), ("leathery", .4)],
    "star anise": [("warm spicy", .8), ("aromatic", .2)], "timur": [("fresh spicy", .7), ("citrus", .3)],
    "fennel": [("aromatic", .6), ("sweet", .4)], "licorice": [("sweet", .6), ("aromatic", .4)],
    "celery seeds": [("green", .7), ("fresh spicy", .3)], "bay leaf": [("aromatic", .6), ("fresh spicy", .4)],
    "basil": [("aromatic", .7), ("green", .3)], "rosemary": [("aromatic", .8), ("fresh", .2)],
    "sage": [("aromatic", .8), ("green", .2)], "clary sage": [("aromatic", .8), ("green", .2)],
    "aquatic notes": [("aquatic", 1.0)], "sea notes": [("aquatic", 1.0)], "marine notes": [("aquatic", 1.0)],
    "green notes": [("green", 1.0)], "green tea": [("green", .6), ("fresh", .4)],
    "black tea": [("aromatic", .5), ("green", .3), ("smoky", .2)], "tea": [("green", .6), ("aromatic", .4)],
    "mint": [("fresh", .7), ("green", .3)], "oolong tea": [("green", .5), ("floral", .3), ("smoky", .2)],
    "white tea": [("green", .4), ("white floral", .4), ("fresh", .2)],
    "solar notes": [("floral", .5), ("sweet", .3), ("fresh", .2)],
    "hay": [("green", .4), ("sweet", .3), ("powdery", .3)],
    "cognac": [("sweet", .5), ("warm spicy", .3), ("smoky", .2)],
    "rum": [("sweet", .7), ("warm spicy", .3)], "tobacco": [("smoky", .5), ("sweet", .3), ("leathery", .2)],
    "cuban tobacco": [("smoky", .5), ("sweet", .3), ("leathery", .2)],
    "tobacco leaf": [("smoky", .5), ("sweet", .3), ("leathery", .2)],
    "tabac": [("smoky", .5), ("sweet", .3), ("leathery", .2)],
    "leather": [("leathery", 1.0)], "suede": [("leathery", .7), ("powdery", .3)],
    "incense": [("smoky", .7), ("balsamic", .3)], "myrrh": [("balsamic", .7), ("amber", .3)],
}

TIER_W = {"top": 1.0, "heart": 1.2, "base": 1.4, "main": 1.2}

ACCORD_COLORS = {
    "citrus": "#EFA13B", "fruity": "#E4572E", "sweet": "#B565D8",
    "floral": "#EC6FAE", "white floral": "#9FB6CD", "green": "#6AA84F",
    "fresh": "#4FB0A5", "aquatic": "#4FA3D1", "aromatic": "#8A9A5B",
    "woody": "#8B5E34", "earthy": "#6E6259", "powdery": "#C9A9C9",
    "musky": "#9AA5B1", "amber": "#D97B29", "balsamic": "#9C6B30",
    "smoky": "#555555", "leathery": "#7B4B2A", "lactonic": "#D9BE8C",
    "warm spicy": "#C1440E", "fresh spicy": "#D97941", "honey": "#C9A227",
    "tropical": "#8AC926", "nutty": "#A67C52", "soapy": "#AFC6D8",
    "vanilla": "#EAD9A8", "coconut": "#EFE3CB", "patchouli": "#66744F",
    "rose": "#C2185B", "oud": "#4A3728", "mossy": "#5B6E4A",
    "ozonic": "#81C4DF", "soft spicy": "#D18D6B", "yellow floral": "#E8C547",
    "tuberose": "#D889B8", "animalic": "#7C5E4B", "lavender": "#9683EC",
    "whiskey": "#A36A2E", "cinnamon": "#B84A27", "iris": "#9B87B2",
    "caramel": "#C47D3B", "coffee": "#6F4E37", "tobacco": "#7A5230",
}

RATING_LABELS = {
    1: ("Intimate", "Sangat dekat"),
    2: ("Polite", "Sopan"),
    3: ("Moderate", "Moderat"),
    4: ("Strong", "Kuat"),
    5: ("Enormous", "Sangat kuat"),
}


def esc(s):
    return html.escape(s or "", quote=True)


def make_slug(s):
    s = str(s or "").strip()
    s = s.replace("'", "").replace("\u2019", "")
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")


def split_notes(text):
    if not text:
        return []
    return [n.strip() for n in str(text).split(",") if n.strip()]


def parse_notes(desc_shopee, fallback_col9):
    text = str(desc_shopee or "")
    mt = re.search(r"Top\s*\(([^)]+)\)", text, re.I)
    mm = re.search(r"(?:Middle|Heart)\s*\(([^)]+)\)", text, re.I)
    mb = re.search(r"Base\s*\(([^)]+)\)", text, re.I)
    if mt or mm or mb:
        return (
            split_notes(mt.group(1) if mt else ""),
            split_notes(mm.group(1) if mm else ""),
            split_notes(mb.group(1) if mb else ""),
            [],
        )
    mlinear = re.search(r"Notes\s*\(([^)]+)\)", text, re.I)
    if mlinear:
        return ([], [], [], split_notes(mlinear.group(1)))
    return ([], [], [], split_notes(fallback_col9))


def parse_profile(prof_text):
    text = str(prof_text or "")
    ms = re.search(r"Sillage\s*:\s*(\d)\s*\(([^)]+)\)", text, re.I)
    mp = re.search(r"Projection\s*:\s*(\d)\s*\(([^)]+)\)", text, re.I)
    ml = re.search(r"Longe(?:tivity|vity)\s*:\s*(\d)\s*\(([^)]+)\)", text, re.I)
    mskin = re.search(r"[±~]?\s*([\d–-]+)\s*(?:h|hours?|jam)?\s*in\s*skin", text, re.I)
    mfab = re.search(r"[±~]?\s*([\d–-]+)\s*(?:h|hours?|jam)?\s*in\s*fabric", text, re.I)

    sillage = int(ms.group(1)) if ms else 3
    projection = int(mp.group(1)) if mp else 3
    longevity = int(ml.group(1)) if ml else 3
    skin_h = mskin.group(1) if mskin else "6"
    fab_h = mfab.group(1) if mfab else "8"
    return {
        "sillage": max(1, min(5, sillage)),
        "projection": max(1, min(5, projection)),
        "longevity": max(1, min(5, longevity)),
        "skin_h": skin_h,
        "fab_h": fab_h,
    }


def parse_day_night(moments_text):
    text = str(moments_text or "")
    md = re.search(r"Day\s*:\s*(\d+)\s*%", text, re.I)
    mn = re.search(r"Night\s*:\s*(\d+)\s*%", text, re.I)
    if md and mn:
        d, n = int(md.group(1)), int(mn.group(1))
        if d + n == 100:
            return d, n
        if d + n > 0:
            d2 = round(100 * d / (d + n))
            return d2, 100 - d2
    return 50, 50


def parse_gender(g_text):
    low = str(g_text or "").strip().lower()
    if low in ("female", "women", "wanita"):
        return ("Women", "Wanita")
    if low in ("male", "men", "pria"):
        return ("Men", "Pria")
    return ("Unisex", "Unisex")


def guess_note_accords(note):
    low = note.strip().lower()
    if low in NOTE_ACCORDS:
        return NOTE_ACCORDS[low]
    if any(k in low for k in ("bergamot", "lemon", "orange", "citrus", "grapefruit", "mandarin", "lime", "yuzu", "citron")):
        return [("citrus", .9)]
    if any(k in low for k in ("rose", "peony", "jasmine", "tuberose", "blossom", "flower", "lily", "iris", "violet", "magnolia", "freesia", "ylang", "orchid", "tiare", "neroli", "gardenia")):
        return [("floral", .8)]
    if any(k in low for k in ("apple", "berry", "peach", "pear", "plum", "pineapple", "mango", "cherry", "melon", "fig", "grape", "lychee", "litchi", "currant", "fruit", "passionfruit", "coconut")):
        return [("fruity", .8)]
    if any(k in low for k in ("vanilla", "caramel", "sugar", "honey", "praline", "toffee", "marshmallow", "tonka", "chocolate", "candy", "cocoa", "cream", "milk")):
        return [("sweet", .8)]
    if any(k in low for k in ("oud", "agarwood")):
        return [("oud", .8), ("woody", .2)]
    if any(k in low for k in ("wood", "cedar", "sandal", "vetiver", "patchouli", "oak", "cypress", "pine", "birch")):
        return [("woody", .8)]
    if any(k in low for k in ("cinnamon", "cardamom", "pepper", "ginger", "clove", "nutmeg", "saffron", "anise", "spice", "coffee")):
        return [("warm spicy", .8)]
    if any(k in low for k in ("tea", "mint", "basil", "lavender", "rosemary", "sage", "herb", "green", "leaf", "leaves")):
        return [("aromatic", .6), ("green", .4)]
    if any(k in low for k in ("amber", "benzoin", "labdanum", "resin", "myrrh")):
        return [("amber", .8)]
    if any(k in low for k in ("tobacco", "tabac", "smoke", "incense")):
        return [("smoky", .7)]
    if any(k in low for k in ("leather", "suede")):
        return [("leathery", .8)]
    if any(k in low for k in ("sea", "marine", "aquatic", "water", "salt", "ozonic")):
        return [("aquatic", .8)]
    return [("musky", .4)]


def accords_for(tiers):
    scores = {}
    for tier_name, notes in tiers:
        w = TIER_W.get(tier_name, 1.0)
        for n in notes:
            for accord, aw in guess_note_accords(n):
                scores[accord] = scores.get(accord, 0) + aw * w
    if not scores:
        return []
    mx = max(scores.values())
    return sorted(((a, round(s / mx * 100)) for a, s in scores.items()),
                  key=lambda x: -x[1])[:5]


def primary_accord(accords):
    return accords[0][0] if accords else "musky"


def frag_id_from_url(url):
    m = re.search(r"-(\d+)\.html", str(url or ""))
    return m.group(1) if m else None


def load_frag_accords_by_id():
    if not FRAG_ACCORDS.exists():
        return {}
    raw = json.loads(FRAG_ACCORDS.read_text(encoding="utf-8"))
    by_id = {}
    for key, val in raw.items():
        if not isinstance(val, dict):
            continue
        thumb = str(val.get("thumb") or "")
        m = re.search(r"\.(\d+)\.", thumb)
        if m:
            by_id[m.group(1)] = (key, val)
    return by_id


def find_source_photo(no):
    folder = PHOTO_SOURCE_ROOT / str(no)
    if not folder.is_dir():
        return None
    for candidate in ("EDITED-main image-revisi.jpg", "EDITED-main image.jpg"):
        p = folder / candidate
        if p.is_file():
            return p
    if no == 45:
        p = folder / "Gemini_Generated_Image_7r6lk47r6lk47r6l.jpeg"
        if p.is_file():
            return p
    return None


def format_rp(val):
    if val is None or val == "":
        return "—"
    try:
        n = int(round(float(val)))
        return "Rp " + f"{n:,}".replace(",", ".")
    except Exception:
        return "—"


def describe_id(name, mood, top, mid, base, main_notes):
    parts = [f"{name} adalah Extrait de Parfum 30ml dari Tjoomde."]
    if mood:
        parts.append(f"Menghadirkan karakter {mood.lower()}.")
    if top or mid or base:
        if top:
            parts.append(f"Dibuka dengan {', '.join(top[:3]).lower()}.")
        if mid:
            parts.append(f"Jantungnya {', '.join(mid[:3]).lower()}.")
        if base:
            parts.append(f"Mengering menjadi {', '.join(base[:4]).lower()} yang tahan lama.")
    elif main_notes:
        parts.append(f"Memadukan {', '.join(main_notes[:5]).lower()} yang seimbang dan tahan lama.")
    return " ".join(parts)


def describe_en(name, mood, top, mid, base, main_notes):
    parts = [f"{name} is a 30ml Extrait de Parfum by Tjoomde."]
    if mood:
        parts.append(f"Crafted for a {mood.lower()} vibe.")
    if top or mid or base:
        if top:
            parts.append(f"It opens with {', '.join(top[:3]).lower()}.")
        if mid:
            parts.append(f"The heart features {', '.join(mid[:3]).lower()}.")
        if base:
            parts.append(f"It dries down to long-lasting {', '.join(base[:4]).lower()}.")
    elif main_notes:
        parts.append(f"Blending {', '.join(main_notes[:5]).lower()} into a smooth, long-lasting trail.")
    return " ".join(parts)


PAGE_TPL = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{name} by Tjoomde | tjoomde.my.id</title>
  <meta name="description" content="{name} by Tjoomde — Extrait de Parfum 30ml. {accord_list}. {pyr_short}" />
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,ital,wght@9..144,0,300;9..144,0,400;9..144,0,500;9..144,1,400&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../styles.css" />
  <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='20' fill='%23111111'/><text x='50' y='68' font-size='55' text-anchor='middle' fill='white' font-family='serif'>T</text></svg>" />
</head>
<body>
  <div class="announce"><span>TJOOMDE • EXTRAIT DE PARFUM 30ML</span></div>
  <header class="nav"><div class="wrap nav-inner">
    <a href="../" class="logo"><img src="../assets/logo.png" alt="Tjoomde" /></a>
    <nav class="links" id="navLinks">
      <a href="../#collection" data-id="Koleksi" data-en="Collection">Koleksi</a>
      <a href="../#about" data-id="Tentang" data-en="About">Tentang</a>
      <a href="../#contact" data-id="Kontak" data-en="Contact">Kontak</a>
    </nav>
    <div class="nav-cta">
      <div class="lang"><button id="btnID" class="lang-btn active">ID</button><button id="btnEN" class="lang-btn">EN</button></div>
      <button class="burger" id="burger" aria-label="menu">☰</button>
    </div>
  </div></header>

  <main class="wrap vpage">
    <p class="crumb"><a href="../">Home</a> / {name}</p>
    <div class="vhero">
      {thumb_html}
      <div>
        <p class="eyebrow">TJOOMDE • EXTRAIT DE PARFUM 30ML</p>
        <h1>{name}</h1>
        {mood_html}
      </div>
    </div>

    <p class="sub" data-id="{desc_id}" data-en="{desc_en}">{desc_id}</p>
    {frag_html}

    <div class="vgrid">
      <section class="vcard">
        <h2 data-id="Main Accords" data-en="Main Accords">Main Accords</h2>
        {accords_html}
        {acc_note}
      </section>
      <section class="vcard">
        <h2 data-id="Performa" data-en="Performance">Performa</h2>
        <div class="perf"><div><strong data-id="Daya tahan" data-en="Longevity">Daya tahan</strong><span data-id="±{skin_h} jam kulit · ±{fab_h} jam kain" data-en="±{skin_h}h skin · ±{fab_h}h fabric">±{skin_h} jam kulit · ±{fab_h} jam kain</span></div>
        <div class="bar"><i style="width:{long_pct}%"></i></div></div>
        <div class="perf"><div><strong>Sillage</strong><span>{sil_en} / {sil_id}</span></div>
        <div class="dots">{sil_dots}</div></div>
        <div class="perf"><div><strong>Projection</strong><span>{proj_en} / {proj_id}</span></div>
        <div class="dots">{proj_dots}</div></div>
        <p class="est" data-id="* Profil performa resmi Tjoomde (Extrait de Parfum)." data-en="* Official Tjoomde performance profile (Extrait de Parfum).">* Profil performa resmi Tjoomde (Extrait de Parfum).</p>
      </section>
    </div>

    <section class="vcard">
      <h2 data-id="Piramida Parfum" data-en="Perfume Pyramid">Piramida Parfum</h2>
      <div class="pyr-stack">
        {tiers_html}
      </div>
    </section>

    <section class="vcard">
      <h2 data-id="Fakta" data-en="Facts">Fakta</h2>
      <div class="facts">
        <div><span data-id="Gender" data-en="Gender">Gender</span><strong>{gender_id} / {gender_en}</strong></div>
        <div><span data-id="Mood" data-en="Mood">Mood</span><strong>{mood_val}</strong></div>
        <div class="fact-time"><span data-id="Waktu pakai" data-en="Best time to wear">Waktu pakai</span>
          <div class="dn"><span class="dn-day" style="width:{day_pct}%">{day_label}</span><span class="dn-night" style="width:{night_pct}%">{night_label}</span></div>
        </div>
      </div>
    </section>

    <div class="vorder">
      <button class="btn btn-dark" id="orderBtn"><span data-id="Order {name} via WhatsApp" data-en="Order {name} via WhatsApp">Order {name} via WhatsApp</span> →</button>
      <a class="btn btn-ghost" href="../"><span data-id="← Beranda" data-en="← Home">← Beranda</span></a>
    </div>

    {related_html}
  </main>

  <footer><div class="wrap foot">
    <div class="logo"><img src="../assets/logo.png" alt="Tjoomde" /></div>
    <p class="muted">© <span id="year"></span> Tjoomde.</p>
  </div></footer>

  <script src="../assets/notes-db.js"></script>
  <script src="../assets/note-images.js"></script>
  <script>
    const WA = "{wa}", NAME = "{js_name}";
    let lang = localStorage.getItem("tjoomde-lang") || "id";
    function applyLang() {{
      document.documentElement.lang = lang;
      document.querySelectorAll("[data-id]").forEach(el => {{
        el.textContent = lang === "id" ? el.dataset.id : el.dataset.en;
      }});
      document.getElementById("btnID").classList.toggle("active", lang === "id");
      document.getElementById("btnEN").classList.toggle("active", lang === "en");
      localStorage.setItem("tjoomde-lang", lang);
    }}
    document.getElementById("btnID").onclick = () => {{ lang = "id"; applyLang(); }};
    document.getElementById("btnEN").onclick = () => {{ lang = "en"; applyLang(); }};
    document.getElementById("burger").onclick = () => document.getElementById("navLinks").classList.toggle("open");
    document.getElementById("year").textContent = new Date().getFullYear();
    document.getElementById("orderBtn").onclick = () => {{
      const msg = lang === "id"
        ? "Halo Tjoomde! Saya mau order " + NAME + " 30ml Extrait de Parfum. Apakah masih ready?"
        : "Hi Tjoomde! I'd like to order " + NAME + " 30ml Extrait de Parfum. Is it available?";
      window.open("https://wa.me/" + WA + "?text=" + encodeURIComponent(msg), "_blank");
    }};
    applyLang();
  </script>
</body>
</html>
"""


ROUTER_404_TPL = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>404 — Halaman Tidak Ditemukan | Tjoomde</title>
  <script>
    (function () {{
      var ROUTES = {routes_json};
      var path = window.location.pathname || "/";
      var trimmed = path.replace(/^\\/+|\\/+$/g, "");
      if (!trimmed) return;
      var parts = trimmed.split("/");
      var first = parts[0] || "";
      var decoded = first;
      try {{ decoded = decodeURIComponent(first); }} catch (e) {{}}
      var key = decoded.toLowerCase();

      if (key === "admin") {{
        if (first !== "admin") {{
          parts[0] = "admin";
          var t = (path.endsWith("/") || parts.length === 1) ? "/" : "";
          window.location.replace("/" + parts.join("/") + t + window.location.search + window.location.hash);
        }}
        return;
      }}

      var route = ROUTES[key];
      var isSingle = parts.length === 1 || (parts.length === 2 && parts[1].toLowerCase() === "index.html");
      if (route && isSingle) {{
        document.documentElement.classList.add("loading");
        var cleanUrl = "/" + route.slug + "/" + window.location.search + window.location.hash;
        if (window.history && window.history.replaceState) {{
          window.history.replaceState(null, "", cleanUrl);
        }}
        fetch("/" + route.dir + "/index.html")
          .then(function (res) {{
            if (!res.ok) throw new Error("HTTP " + res.status);
            return res.text();
          }})
          .then(function (html) {{
            document.open();
            document.write(html);
            document.close();
          }})
          .catch(function () {{
            document.documentElement.classList.remove("loading");
          }});
      }}
    }})();
  </script>
  <style>
    .loading body{{visibility:hidden}}
    body{{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#FAFAF8;color:#141414;font-family:system-ui,sans-serif;text-align:center;padding:24px}}
    a{{color:#141414}}
  </style>
</head>
<body>
  <p>Halaman tidak ditemukan.<br />
  <a href="/">Kembali ke Beranda</a></p>
</body>
</html>
"""


def chips(notes):
    if not notes:
        return ""
    return "".join(
        f"<div class='note-item'><div class='img-wrap'>"
        f"<img data-note=\"{esc(n)}\" width=\"76\" height=\"76\" loading=\"lazy\" alt=\"{esc(n)}\" /></div>"
        f"<div class='note-name'>{esc(n)}</div></div>"
        for n in notes)


def tier(title, cls, notes):
    if not notes:
        return ""
    return (f"<div class='tier'><div class='tier-head'>"
            f"<span class='tier-pill {cls}'>{title} · {len(notes)}</span></div>"
            f"<div class='notes-grid'>{chips(notes)}</div></div>")


def dots_html(rating):
    return "".join("<i class='on'></i>" if i < int(rating) else "<i></i>" for i in range(5))


def render_page(v, rel):
    acc_list = ", ".join(a for a, _ in v["accords"]) or "musky"
    pyr = (v["top"][:3] + v["mid"][:2] + v["base"][:2] + v["main"][:5]) or ["—"]
    acc_html = "\n".join(
        f"<div class='acc'><span>{esc(a.title())}</span>"
        f"<div class='bar'><i style='width:{p}%;background:{ACCORD_COLORS.get(a.lower(), '#111')}'></i></div>"
        f"<b>{p}%</b></div>"
        for a, p in v["accords"]) or "<p>—</p>"

    long_pct = int(v["longevity"]) * 20
    sil_en, sil_id = RATING_LABELS.get(v["sillage"], ("Moderate", "Moderat"))
    proj_en, proj_id = RATING_LABELS.get(v["projection"], ("Moderate", "Moderat"))

    mood_html = (f"<p class='insp'>{esc(v['mood'])}</p>") if v["mood"] else ""
    frag_html = (f"<p class='frag'><a href='{esc(v['frag'])}' target='_blank' rel='noopener'>"
                 f"<span data-id='Referensi notes: Fragrantica' data-en='Note reference: Fragrantica'>Referensi notes: Fragrantica</span> ↗</a></p>") if v["frag"] else ""

    if rel:
        cards = []
        for r in rel:
            preview = (r["top"] or r["main"] or r["mid"] or r["base"])[:2]
            cards.append(
                f"<a class='rel-card' href='../{esc(r['slug'])}/'><strong>{esc(r['name'])}</strong>"
                f"<span>{esc(', '.join(preview))}</span></a>"
            )
        rel_html = (f"<section class='vcard'><h2 data-id='Varian se-aroma' data-en='Similar scents'>Varian se-aroma</h2>"
                    f"<div class='rel-grid'>{''.join(cards)}</div></section>")
    else:
        rel_html = ""

    g_en, g_id = v["gender"]
    thumb_html = (f"<img class='vbottle' src='{esc(v['thumb'])}' "
                  f"alt='{esc(v['name'])}' loading='lazy' />") if v.get("thumb") else ""

    if v.get("acc_src") == "frag":
        acc_note = ("<p class='est' data-id='* Main accords berdasarkan voting Fragrantica.' "
                    "data-en='* Main accords based on Fragrantica votes.'>"
                    "* Main accords berdasarkan voting Fragrantica.</p>")
    else:
        acc_note = ("<p class='est' data-id='* Interpretasi accords oleh Tjoomde dari komposisi notes.' "
                    "data-en='* Accord interpretation by Tjoomde from the note composition.'>"
                    "* Interpretasi accords oleh Tjoomde dari komposisi notes.</p>")

    if v["top"] or v["mid"] or v["base"]:
        tiers_html = (tier("Top Notes", "tier-top", v["top"])
                      + tier("Heart Notes", "tier-mid", v["mid"])
                      + tier("Base Notes", "tier-base", v["base"]))
    elif v["main"]:
        tiers_html = tier("Main Notes", "tier-top", v["main"])
    else:
        tiers_html = ("<p class='muted' data-id='Detail notes menyusul.' "
                      "data-en='Detailed notes coming soon.'>Detail notes menyusul.</p>")

    return PAGE_TPL.format(
        name=esc(v["name"]),
        js_name=json.dumps(v["name"])[1:-1].replace('"', '\\"'),
        wa=WA_NUMBER,
        thumb_html=thumb_html,
        mood_html=mood_html,
        mood_val=esc(v["mood"] or "—"),
        desc_id=esc(v["desc_id"]).replace('"', "&quot;"),
        desc_en=esc(v["desc_en"]).replace('"', "&quot;"),
        accord_list=esc(acc_list),
        pyr_short=esc(", ".join(pyr[:6])),
        accords_html=acc_html,
        frag_html=frag_html,
        acc_note=acc_note,
        skin_h=esc(str(v["skin_h"])),
        fab_h=esc(str(v["fab_h"])),
        long_pct=long_pct,
        sil_en=sil_en,
        sil_id=sil_id,
        sil_dots=dots_html(v["sillage"]),
        proj_en=proj_en,
        proj_id=proj_id,
        proj_dots=dots_html(v["projection"]),
        tiers_html=tiers_html,
        gender_en=g_en,
        gender_id=g_id,
        day_pct=v["day_pct"],
        night_pct=v["night_pct"],
        day_label=(f"☀ Day {v['day_pct']}%" if v["day_pct"] >= 20 else f"☀ {v['day_pct']}%"),
        night_label=(f"Night {v['night_pct']}% 🌙" if v["night_pct"] >= 20 else f"{v['night_pct']}% 🌙"),
        related_html=rel_html,
    )


def main():
    import openpyxl

    wb = openpyxl.load_workbook(XLSX, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))[1:]
    overrides = json.loads(OVERRIDES.read_text(encoding="utf-8")) if OVERRIDES.exists() else {}
    frag_by_id = load_frag_accords_by_id()

    VARIANT_IMG_DIR.mkdir(parents=True, exist_ok=True)

    variants = []
    seen_slugs = set()
    copied_photos = 0
    missing_photos = []

    for r in rows:
        if not r or not any(r):
            continue
        no_raw = r[1]
        shopee_raw = r[2]
        if no_raw is None or not shopee_raw:
            continue
        no = int(no_raw)
        name = str(shopee_raw).strip()
        slug = make_slug(name)
        if slug.lower() in seen_slugs:
            raise ValueError(f"Duplicate slug detected: {slug} (No={no}, Shopee={name!r})")
        seen_slugs.add(slug.lower())
        dir_name = f"{no}-{slug}"

        profile = parse_profile(r[5])
        day_pct, night_pct = parse_day_night(r[6])
        gender = parse_gender(r[7])
        mood = str(r[8] or "").strip()
        frag_raw = str(r[10] or "").strip()
        frag_url = frag_raw if frag_raw.startswith("http") else None
        top, mid, base, main_notes = parse_notes(r[19], r[9])
        price30 = format_rp(r[20])

        # Accords: prefer matched Fragrantica votes by perfume ID, else compute from notes
        fid = frag_id_from_url(frag_url)
        frag_key = None
        if fid and fid in frag_by_id and frag_by_id[fid][1].get("accords"):
            frag_key, fdata = frag_by_id[fid]
            acc = [(a, int(p)) for a, p in fdata["accords"][:5]]
            acc_src = "frag"
        else:
            tiers = [("top", top), ("heart", mid), ("base", base)] if (top or mid or base) else [("main", main_notes)]
            acc = accords_for(tiers)
            acc_src = "est"

        ov = overrides.get(slug) or overrides.get(dir_name) or {}
        if ov.get("gender"):
            gender = tuple(ov["gender"])
        if ov.get("day_night"):
            day_pct, night_pct = int(ov["day_night"][0]), int(ov["day_night"][1])

        # Bottle photo from NEW Tjoomde WHITE/<No>/
        src_photo = find_source_photo(no)
        thumb_rel = None
        if src_photo:
            dest_name = f"{dir_name}{src_photo.suffix.lower()}"
            dest_path = VARIANT_IMG_DIR / dest_name
            shutil.copy2(src_photo, dest_path)
            thumb_rel = f"../assets/variant-images/{dest_name}"
            copied_photos += 1
        else:
            missing_photos.append((no, name))

        variants.append({
            "no": no,
            "name": name,
            "slug": slug,
            "dir": dir_name,
            "frag": frag_url,
            "fragKey": frag_key,
            "mood": mood,
            "price30": price30,
            "top": top,
            "mid": mid,
            "base": base,
            "main": main_notes,
            "accords": acc,
            "primary": primary_accord(acc),
            "acc_src": acc_src,
            "gender": gender,
            "day_pct": day_pct,
            "night_pct": night_pct,
            "thumb": thumb_rel,
            "desc_id": ov.get("desc_id") or describe_id(name, mood, top, mid, base, main_notes),
            "desc_en": ov.get("desc_en") or describe_en(name, mood, top, mid, base, main_notes),
            **profile,
        })

    by_acc = {}
    for v in variants:
        by_acc.setdefault(v["primary"], []).append(v)

    for v in variants:
        rel = [x for x in by_acc[v["primary"]] if x["slug"] != v["slug"]][:3]
        if len(rel) < 3:
            for x in variants:
                if x["slug"] != v["slug"] and x not in rel:
                    rel.append(x)
                    if len(rel) == 3:
                        break
        out_dir = ROOT / v["dir"]
        out_dir.mkdir(exist_ok=True)
        page = "\n".join(line.rstrip() for line in render_page(v, rel).splitlines()) + "\n"
        (out_dir / "index.html").write_text(page, encoding="utf-8")

    # Write assets/variants.js
    js_entries = []
    for v in variants:
        cat = (
            "floral" if v["primary"] in ("floral", "white floral", "rose")
            else ("fresh" if v["primary"] in ("citrus", "fresh", "green", "aquatic", "aromatic") else "warm")
        )
        js_entries.append({
            "no": v["no"],
            "name": v["name"],
            "slug": v["slug"],
            "dir": v["dir"],
            "fragKey": v["fragKey"],
            "top": (v["top"] or v["main"])[:4],
            "mid": v["mid"],
            "base": v["base"],
            "mood": v["mood"],
            "price30": v["price30"],
            "cat": cat,
        })
    (ROOT / "assets" / "variants.js").write_text(
        "const VARIANTS = " + json.dumps(js_entries, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )

    # Write Data/produk.json
    produk = [
        {
            "no": v["no"],
            "slug": v["slug"],
            "dir": v["dir"],
            "nama": v["name"],
            "kategori": "Parfum",
            "harga": v["price30"],
            "status": "aktif",
        }
        for v in variants
    ]
    (ROOT / "Data" / "produk.json").write_text(
        json.dumps(produk, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # Write 404.html clean-URL router
    by_slug = {v["slug"]: v for v in variants}
    routes = {}
    for v in variants:
        entry = {"dir": v["dir"], "slug": v["slug"]}
        routes[v["slug"].lower()] = entry
        routes[v["dir"].lower()] = entry
    for alias, target_slug in LEGACY_ALIASES.items():
        if target_slug in by_slug and alias.lower() not in routes:
            v = by_slug[target_slug]
            routes[alias.lower()] = {"dir": v["dir"], "slug": v["slug"]}

    routes_json = json.dumps(routes, ensure_ascii=False, indent=2, sort_keys=True)
    routes_json_indented = "\n".join(
        ("      " + line if idx > 0 else line)
        for idx, line in enumerate(routes_json.splitlines())
    )
    (ROOT / "404.html").write_text(
        ROUTER_404_TPL.format(routes_json=routes_json_indented),
        encoding="utf-8",
    )

    print(f"OK: {len(variants)} variant pages, {copied_photos} bottle photos copied, {len(missing_photos)} without photo.")
    if missing_photos:
        print("No photo folder in NEW Tjoomde WHITE:", missing_photos)


if __name__ == "__main__":
    main()
