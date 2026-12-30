"""Find businesses with no website listed in OpenStreetMap, or import a CSV."""
import csv
import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request

from store import add_lead, clean_email

UA = {"User-Agent": "site-outreach/1.0"}
OVERPASS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]
# niche -> OSM tag filters
NICHES = {
    "barber": ['["shop"="hairdresser"]["hairdresser"="barber"]', '["shop"="hairdresser"]["name"~"barber",i]'],
    "salon": ['["shop"="beauty"]', '["shop"="hairdresser"]["name"!~"barber",i]'],
    "tattoo": ['["shop"="tattoo"]'],
    "restaurant": ['["amenity"~"^(restaurant|cafe|fast_food)$"]'],
    "auto": ['["shop"="car_repair"]', '["shop"="tyres"]'],
    "trades": ['["craft"~"^(plumber|electrician|hvac|roofer|carpenter|painter|gardener)$"]'],
}
WEB_TAGS = ("website", "contact:website", "url", "contact:url", "website:menu", "brand:website")


def _get(url, data=None, timeout=60):
    req = urllib.request.Request(url, data=data, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def geocode(place):
    q = urllib.parse.urlencode({"q": place, "format": "json", "limit": 1, "addressdetails": 1})
    hits = _get(f"https://nominatim.openstreetmap.org/search?{q}")
    if not hits:
        raise SystemExit(f"Could not find a place called {place!r}.")
    south, north, west, east = map(float, hits[0]["boundingbox"])
    addr = hits[0].get("address", {})
    city = addr.get("city") or addr.get("town") or addr.get("village") or place.split(",")[0]
    return (south, west, north, east), city, addr.get("country_code", "")


def overpass(query):
    data = urllib.parse.urlencode({"data": query}).encode()
    last = None
    for attempt, url in enumerate(OVERPASS * 2):
        if attempt == len(OVERPASS):
            time.sleep(15)  # free servers are often briefly busy
        try:
            result = _get(url, data, timeout=90)
            if result.get("remark") and not result.get("elements"):
                raise ValueError(result["remark"])
            return result["elements"]
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as e:
            last = e
            time.sleep(1)
    raise SystemExit(f"Every OpenStreetMap server failed (last error: {last}). Try again in a few minutes.")


def parse(element, niche, city, country):
    """Turn an OSM element into a lead, or None if it has a website or is a chain."""
    t = element.get("tags", {})
    if not t.get("name") or any(t.get(k) for k in WEB_TAGS):
        return None
    if t.get("brand") or t.get("brand:wikidata") or t.get("disused") == "yes":
        return None
    return {
        "source_id": f"osm:{element['type']}/{element['id']}",
        "name": t["name"].strip(),
        "niche": niche,
        "email": clean_email(t.get("email") or t.get("contact:email")),
        "phone": (t.get("phone") or t.get("contact:phone") or "").split(";")[0].strip(),
        "street": " ".join(x for x in (t.get("addr:housenumber"), t.get("addr:street")) if x),
        "city": t.get("addr:city") or city,
        "country": country,
        "hours": t.get("opening_hours", ""),
    }


def find(db, place, niche, limit):
    bbox, city, country = geocode(place)
    box = ",".join(map(str, bbox))
    parts = "".join(f"nwr{f}[\"name\"]({box});" for f in NICHES[niche])
    elements = overpass(f"[out:json][timeout:60];({parts});out tags;")
    found = [x for x in (parse(e, niche, city, country) for e in elements) if x]
    # Reachable businesses first: email, then phone, then a street address.
    found.sort(key=lambda x: (not x["email"], not x["phone"], not x["street"]))
    added = []
    for x in found:
        if len(added) >= limit:
            break
        if add_lead(db, x):
            added.append(x)
    db.commit()
    return len(elements), len(found), added


def import_csv(db, path):
    """CSV columns: name, niche, email, phone, street, city, country, hours."""
    added = 0
    with open(path, newline="", encoding="utf-8-sig") as f:
        for n, row in enumerate(csv.DictReader(f), 2):
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if isinstance(v, (str, type(None)))}
            if not row.get("name") or row.get("niche") not in NICHES:
                raise SystemExit(f"Line {n}: needs a name, and a niche from {', '.join(NICHES)}.")
            row["email"] = clean_email(row.get("email"))
            row["country"] = row.get("country", "").lower()
            key = "|".join(row.get(k, "").lower() for k in ("name", "street", "city"))
            row["source_id"] = "csv:" + hashlib.sha256(key.encode()).hexdigest()[:16]
            added += add_lead(db, row)
    db.commit()
    return added
