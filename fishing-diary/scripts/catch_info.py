#!/usr/bin/env python3
"""Looks up the time, place, weather, moon phase and water depth of a catch.

  python3 catch_info.py photo.jpg
  python3 catch_info.py photo.jpg --lat 60.1 --lon 24.9
  python3 catch_info.py --lat 60.1 --lon 24.9 --time "2026-07-01 12:00"

Prints JSON. A value that could not be found is null, and "notes" says why.
Built for Finland: weather comes from FMI and depth from Traficom. Elsewhere
the weather falls back to Open-Meteo and there is no depth.
Pillow is needed only for reading photos (plus pillow-heif for HEIC).
"""
import argparse
import json
import math
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

AGENT = "snap-fishing-diary/1.0"
DIRECTIONS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
MOONS = ["new moon", "waxing crescent", "first quarter", "waxing gibbous",
         "full moon", "waning gibbous", "last quarter", "waning crescent"]


def fetch(url, **params):
    address = url + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(address, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=40) as response:
        return response.read()


def distance_km(lat1, lon1, lat2, lon2):
    a, b = math.radians(lat1), math.radians(lat2)
    h = (math.sin((b - a) / 2) ** 2
         + math.cos(a) * math.cos(b) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 12742 * math.asin(math.sqrt(h))


def compass(degrees):
    return DIRECTIONS[int(degrees / 45 + 0.5) % 8]


def moon_phase(when):
    start = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
    cycle = 29.530588
    age = ((when - start).total_seconds() / 86400) % cycle
    return MOONS[int(age / cycle * 8 + 0.5) % 8]


def read_photo(path, zone):
    """Returns (time, lat, lon). Missing information is None."""
    from PIL import Image
    try:
        import pillow_heif
        pillow_heif.register_heif_opener()
    except ImportError:
        pass
    exif = Image.open(path).getexif()
    details, gps = exif.get_ifd(0x8769), exif.get_ifd(0x8825)

    # Only the capture time will do: tag 306 can be when it was edited or shared.
    when = None
    text = details.get(36867)
    if text:
        try:
            when = datetime.strptime(str(text)[:19], "%Y:%m:%d %H:%M:%S")
            offset = str(details.get(36881) or "").strip("\x00 ")
            try:
                when = datetime.strptime(f"{when:%Y-%m-%d %H:%M:%S}{offset}",
                                         "%Y-%m-%d %H:%M:%S%z")
            except ValueError:
                when = when.replace(tzinfo=zone)
        except ValueError:
            when = None

    def to_degrees(values, ref):
        d, m, s = (float(x) for x in values)
        result = d + m / 60 + s / 3600
        return round(-result if ref in ("S", "W") else result, 5)

    lat = lon = None
    try:
        lat = to_degrees(gps[2], gps.get(1, "N"))
        lon = to_degrees(gps[4], gps.get(3, "E"))
        # Some apps zero the location instead of removing it.
        if not (math.isfinite(lat) and math.isfinite(lon)) or (lat == 0 and lon == 0):
            lat = lon = None
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        lat = lon = None
    return when, lat, lon


def find_place(lat, lon, language):
    data = json.loads(fetch("https://nominatim.openstreetmap.org/reverse", lat=lat, lon=lon,
                            format="jsonv2", zoom=14, **{"accept-language": language}))
    address = data.get("address", {})

    def first(*keys):
        return next((address[k] for k in keys if address.get(k)), None)

    return {
        "place": first("water", "bay", "island", "islet", "village", "suburb", "hamlet",
                       "quarter", "neighbourhood") or data.get("name") or None,
        # In Finland the "municipality" field holds the sub-region, not the municipality.
        "municipality": first("city", "town", "municipality"),
        "country": address.get("country_code"),
    }


def fmi_conditions(wawa, clouds):
    """FMI's automatic present weather (wawa) and cloud cover in eighths, in words."""
    ranges = [(30, 34, "fog"), (40, 49, "rain"), (50, 59, "drizzle"),
              (60, 66, "rain"), (67, 68, "sleet"), (70, 78, "snow"),
              (80, 84, "rain showers"), (85, 87, "snow showers"), (89, 89, "hail"),
              (90, 99, "thunder")]
    if wawa is not None:
        for low, high, name in ranges:
            if low <= wawa <= high:
                return name
    if clouds is None or clouds > 8:
        return None
    return "clear" if clouds <= 1 else "partly cloudy" if clouds <= 5 else "cloudy"


def weather_fmi(lat, lon, when):
    utc = when.astimezone(timezone.utc)
    dlat = 0.5
    dlon = dlat / max(0.2, math.cos(math.radians(lat)))
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    xml = fetch("https://opendata.fmi.fi/wfs", service="WFS", version="2.0.0",
                request="getFeature", storedquery_id="fmi::observations::weather::simple",
                bbox=f"{lon-dlon:.4f},{lat-dlat:.4f},{lon+dlon:.4f},{lat+dlat:.4f}",
                starttime=(utc - timedelta(minutes=30)).strftime(fmt),
                endtime=(utc + timedelta(minutes=30)).strftime(fmt),
                parameters="t2m,ws_10min,wd_10min,p_sea,n_man,wawa")
    bs = "{http://xml.fmi.fi/schema/wfs/2.0}"
    # For each quantity: the nearest station with a value, then its nearest reading in time.
    best = {}
    for e in ET.fromstring(xml).iter(bs + "BsWfsElement"):
        number = float(e.findtext(bs + "ParameterValue") or "nan")
        if math.isnan(number):
            continue
        slat, slon = map(float, e.find(".//{http://www.opengis.net/gml/3.2}pos").text.split())
        moment = datetime.fromisoformat(e.findtext(bs + "Time").replace("Z", "+00:00"))
        gap = (round(distance_km(lat, lon, slat, slon), 1), abs((moment - utc).total_seconds()))
        name = e.findtext(bs + "ParameterName")
        if name not in best or gap < best[name][0]:
            best[name] = (gap, number)
    if not best:
        return None

    def value(name):
        return best[name][1] if name in best else None

    station = best.get("t2m") or next(iter(best.values()))
    direction = value("wd_10min")
    return {
        "temperature_c": value("t2m"),
        "conditions": fmi_conditions(value("wawa"), value("n_man")),
        "wind_ms": value("ws_10min"),
        "wind_direction": None if direction is None else compass(direction),
        "pressure_hpa": value("p_sea"),
        "source": f"FMI station {station[0][0]:.0f} km away",
    }


def weather_open_meteo(lat, lon, when):
    utc = when.astimezone(timezone.utc)
    day = f"{utc:%Y-%m-%d}"
    recent = datetime.now(timezone.utc) - utc < timedelta(days=80)
    url = ("https://api.open-meteo.com/v1/forecast" if recent
           else "https://archive-api.open-meteo.com/v1/archive")
    hours = json.loads(fetch(
        url, latitude=lat, longitude=lon, start_date=day, end_date=day,
        hourly="temperature_2m,weather_code,wind_speed_10m,wind_direction_10m,pressure_msl",
        wind_speed_unit="ms", timezone="UTC"))["hourly"]
    i = min(23, utc.hour + (utc.minute >= 30))
    code, direction = hours["weather_code"][i], hours["wind_direction_10m"][i]
    limits = [(0, "clear"), (2, "partly cloudy"), (3, "cloudy"), (48, "fog"),
              (57, "drizzle"), (67, "rain"), (77, "snow"), (82, "rain showers"),
              (86, "snow showers"), (99, "thunder")]
    return {
        "temperature_c": hours["temperature_2m"][i],
        "conditions": None if code is None else next((n for c, n in limits if code <= c), None),
        "wind_ms": hours["wind_speed_10m"][i],
        "wind_direction": None if direction is None else compass(direction),
        "pressure_hpa": hours["pressure_msl"][i],
        "source": "Open-Meteo (modelled)",
    }


def ring_contains(ring, x, y):
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def ring_distance(ring, x, y):
    shortest = math.inf
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        dx, dy = x2 - x1, y2 - y1
        length2 = dx * dx + dy * dy
        t = 0 if length2 == 0 else max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / length2))
        shortest = min(shortest, math.hypot(x - x1 - t * dx, y - y1 - t * dy))
    return shortest


def find_depth(lat, lon, limit_m=400):
    """Traficom depth area at the point, or the nearest one within limit_m metres."""
    kx, ky = 111320 * math.cos(math.radians(lat)), 111320
    dy, dx = limit_m / ky, limit_m / kx
    data = json.loads(fetch(
        "https://julkinen.traficom.fi/inspirepalvelu/rajoitettu/wfs",
        service="WFS", version="2.0.0", request="GetFeature",
        typeNames="rajoitettu:DepthArea_A", outputFormat="application/json",
        srsName="EPSG:4326",
        bbox=f"{lat-dy:.6f},{lon-dx:.6f},{lat+dy:.6f},{lon+dx:.6f},urn:ogc:def:crs:EPSG::4326"))
    hits, nearest = [], None
    for area in data["features"]:
        geom, props = area.get("geometry"), area["properties"]
        try:
            low, high = float(props["DRVAL1"]), float(props["DRVAL2"])
        except (KeyError, TypeError, ValueError):
            continue
        if not geom or geom["type"] not in ("Polygon", "MultiPolygon"):
            continue
        polygons = ([geom["coordinates"]] if geom["type"] == "Polygon"
                    else geom["coordinates"])
        for polygon in polygons:
            rings = [[((p[0] - lon) * kx, (p[1] - lat) * ky) for p in r] for r in polygon]
            if ring_contains(rings[0], 0, 0) and not any(
                    ring_contains(r, 0, 0) for r in rings[1:]):
                hits.append((high - low, low, high))
            else:
                m = min(ring_distance(r, 0, 0) for r in rings)
                if m <= limit_m and (nearest is None or m < nearest[0]):
                    nearest = (m, low, high)
    if hits:
        _, low, high = min(hits)
        return f"{low:g}–{high:g}"
    if nearest:
        return f"{nearest[1]:g}–{nearest[2]:g} (nearest depth area, {nearest[0]:.0f} m away)"
    return None


def main():
    p = argparse.ArgumentParser(description="Look up the time, place, weather and depth of a catch.")
    p.add_argument("photo", nargs="?")
    p.add_argument("--lat", type=float)
    p.add_argument("--lon", type=float)
    p.add_argument("--time", help='local time, e.g. "2026-07-01 12:00"')
    p.add_argument("--timezone", default="Europe/Helsinki")
    p.add_argument("--place-language", default="fi", help="language of place names, e.g. fi, sv or en")
    a = p.parse_args()
    if (a.lat is None) != (a.lon is None):
        p.error("give both --lat and --lon")
    if not (a.photo or a.time or a.lat is not None):
        p.error("give a photo, a location or a time")

    zone, notes = ZoneInfo(a.timezone), []
    when = lat = lon = None
    if a.photo:
        when, lat, lon = read_photo(a.photo, zone)
    if a.lat is not None:
        lat, lon = a.lat, a.lon
    if a.time:
        when = datetime.fromisoformat(a.time)
        if when.tzinfo is None:
            when = when.replace(tzinfo=zone)
    if when is None:
        notes.append("Capture time is missing: ask the user.")
    if lat is None:
        notes.append("Location is missing: ask the user.")

    def attempt(name, function, *args):
        try:
            result = function(*args)
            if result is None:
                notes.append(f"{name}: no data for this place.")
            return result
        except Exception as error:
            notes.append(f"{name}: lookup failed ({error}).")
            return None

    place = weather = depth = None
    if lat is not None:
        place = attempt("Place", find_place, lat, lon, a.place_language)
        # If the country is unknown, the Finnish sources are still worth a try.
        in_finland = not place or place["country"] in (None, "fi")
        if in_finland:
            depth = attempt("Depth", find_depth, lat, lon)
        if when:
            if in_finland:
                weather = attempt("FMI weather", weather_fmi, lat, lon, when)
            weather = weather or attempt("Open-Meteo weather", weather_open_meteo, lat, lon, when)

    local = when.astimezone(zone) if when else None
    print(json.dumps({
        "date": f"{local:%Y-%m-%d}" if when else None,
        "time": f"{local:%H:%M}" if when else None,
        "lat": lat, "lon": lon,
        "place": place and place["place"],
        "municipality": place and place["municipality"],
        "weather": weather,
        "moon_phase": moon_phase(when) if when else None,
        "water_depth_m": depth,
        "notes": notes,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.exit(main())
