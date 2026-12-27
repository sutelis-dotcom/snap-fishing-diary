#!/usr/bin/env python3
"""Hakee saaliin ajan, paikan, sään, kuun vaiheen ja veden syvyyden.

  python3 kalatiedot.py kuva.jpg
  python3 kalatiedot.py kuva.jpg --lat 60.1 --lon 24.9
  python3 kalatiedot.py --lat 60.1 --lon 24.9 --aika "2026-07-01 12:00"

Tulostaa JSONin. Arvo, jota ei saatu, on null, ja syy on kohdassa "huomiot".
Tarvitsee Pillow'n vain kuvan lukemiseen (HEIC-kuviin myös pillow-heifin).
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

AGENT = "kalapaivakirja-skill/1.0"
SUUNNAT = ["P", "KO", "I", "KA", "E", "LO", "L", "LU"]
KUUT = ["uusikuu", "kasvava sirppi", "ensimmäinen neljännes", "kasvava kuu",
        "täysikuu", "vähenevä kuu", "viimeinen neljännes", "vähenevä sirppi"]


def hae(url, **params):
    osoite = url + "?" + urllib.parse.urlencode(params)
    pyynto = urllib.request.Request(osoite, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(pyynto, timeout=40) as vastaus:
        return vastaus.read()


def etaisyys_km(lat1, lon1, lat2, lon2):
    a, b = math.radians(lat1), math.radians(lat2)
    h = (math.sin((b - a) / 2) ** 2
         + math.cos(a) * math.cos(b) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 12742 * math.asin(math.sqrt(h))


def ilmansuunta(asteet):
    return SUUNNAT[int(asteet / 45 + 0.5) % 8]


def kuun_vaihe(aika):
    alku = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
    kierto = 29.530588
    ika = ((aika - alku).total_seconds() / 86400) % kierto
    return KUUT[int(ika / kierto * 8 + 0.5) % 8]


def lue_kuva(polku, vyohyke):
    """Palauttaa (aika, lat, lon). Puuttuva tieto on None."""
    from PIL import Image
    try:
        import pillow_heif
        pillow_heif.register_heif_opener()
    except ImportError:
        pass
    exif = Image.open(polku).getexif()
    kuvaus, gps = exif.get_ifd(0x8769), exif.get_ifd(0x8825)

    # Vain kuvaushetki kelpaa: kentän 306 aika voi olla muokkaus- tai jakoaika.
    aika = None
    teksti = kuvaus.get(36867)
    if teksti:
        try:
            aika = datetime.strptime(str(teksti)[:19], "%Y:%m:%d %H:%M:%S")
            siirtyma = str(kuvaus.get(36881) or "").strip("\x00 ")
            try:
                aika = datetime.strptime(f"{aika:%Y-%m-%d %H:%M:%S}{siirtyma}",
                                         "%Y-%m-%d %H:%M:%S%z")
            except ValueError:
                aika = aika.replace(tzinfo=vyohyke)
        except ValueError:
            aika = None

    def asteina(arvot, suunta):
        a, m, s = (float(x) for x in arvot)
        tulos = a + m / 60 + s / 3600
        return round(-tulos if suunta in ("S", "W") else tulos, 5)

    lat = lon = None
    try:
        lat = asteina(gps[2], gps.get(1, "N"))
        lon = asteina(gps[4], gps.get(3, "E"))
        # Jotkin sovellukset nollaavat sijainnin sen sijaan, että poistaisivat sen.
        if not (math.isfinite(lat) and math.isfinite(lon)) or (lat == 0 and lon == 0):
            lat = lon = None
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        lat = lon = None
    return aika, lat, lon


def hae_paikka(lat, lon):
    data = json.loads(hae("https://nominatim.openstreetmap.org/reverse", lat=lat, lon=lon,
                          format="jsonv2", zoom=14, **{"accept-language": "fi"}))
    osoite = data.get("address", {})

    def eka(*avaimet):
        return next((osoite[a] for a in avaimet if osoite.get(a)), None)

    return {
        "paikka": eka("water", "bay", "island", "islet", "village", "suburb", "hamlet",
                      "quarter", "neighbourhood") or data.get("name") or None,
        # Suomessa kentässä "municipality" on seutukunta, ei kunta.
        "kunta": eka("city", "town", "municipality"),
        "maa": osoite.get("country_code"),
    }


def fmi_saatila(wawa, pilvet):
    """FMI:n automaattinen säätila (wawa) ja pilvisyys kahdeksasosina suomeksi."""
    rajat = [(30, 34, "sumua"), (40, 49, "sadetta"), (50, 59, "tihkua"),
             (60, 66, "sadetta"), (67, 68, "räntää"), (70, 78, "lunta"),
             (80, 84, "sadekuuroja"), (85, 87, "lumikuuroja"), (89, 89, "rakeita"),
             (90, 99, "ukkosta")]
    if wawa is not None:
        for ala, yla, nimi in rajat:
            if ala <= wawa <= yla:
                return nimi
    if pilvet is None or pilvet > 8:
        return None
    return "selkeää" if pilvet <= 1 else "puolipilvistä" if pilvet <= 5 else "pilvistä"


def saa_fmi(lat, lon, aika):
    utc = aika.astimezone(timezone.utc)
    dlat = 0.5
    dlon = dlat / max(0.2, math.cos(math.radians(lat)))
    muoto = "%Y-%m-%dT%H:%M:%SZ"
    xml = hae("https://opendata.fmi.fi/wfs", service="WFS", version="2.0.0",
              request="getFeature", storedquery_id="fmi::observations::weather::simple",
              bbox=f"{lon-dlon:.4f},{lat-dlat:.4f},{lon+dlon:.4f},{lat+dlat:.4f}",
              starttime=(utc - timedelta(minutes=30)).strftime(muoto),
              endtime=(utc + timedelta(minutes=30)).strftime(muoto),
              parameters="t2m,ws_10min,wd_10min,p_sea,n_man,wawa")
    bs = "{http://xml.fmi.fi/schema/wfs/2.0}"
    # Jokaiselle suureelle lähin asema, jolla on arvo, ja siltä lähin ajanhetki.
    parhaat = {}
    for e in ET.fromstring(xml).iter(bs + "BsWfsElement"):
        arvo = float(e.findtext(bs + "ParameterValue") or "nan")
        if math.isnan(arvo):
            continue
        alat, alon = map(float, e.find(".//{http://www.opengis.net/gml/3.2}pos").text.split())
        hetki = datetime.fromisoformat(e.findtext(bs + "Time").replace("Z", "+00:00"))
        ero = (round(etaisyys_km(lat, lon, alat, alon), 1), abs((hetki - utc).total_seconds()))
        nimi = e.findtext(bs + "ParameterName")
        if nimi not in parhaat or ero < parhaat[nimi][0]:
            parhaat[nimi] = (ero, arvo)
    if not parhaat:
        return None

    def arvo(nimi):
        return parhaat[nimi][1] if nimi in parhaat else None

    lampo = parhaat.get("t2m") or next(iter(parhaat.values()))
    suunta = arvo("wd_10min")
    return {
        "lampotila_c": arvo("t2m"),
        "saa": fmi_saatila(arvo("wawa"), arvo("n_man")),
        "tuuli_ms": arvo("ws_10min"),
        "tuulen_suunta": None if suunta is None else ilmansuunta(suunta),
        "ilmanpaine_hpa": arvo("p_sea"),
        "lahde": f"FMI-asema {lampo[0][0]:.0f} km",
    }


def saa_open_meteo(lat, lon, aika):
    utc = aika.astimezone(timezone.utc)
    pvm = f"{utc:%Y-%m-%d}"
    tuore = datetime.now(timezone.utc) - utc < timedelta(days=80)
    url = ("https://api.open-meteo.com/v1/forecast" if tuore
           else "https://archive-api.open-meteo.com/v1/archive")
    tunnit = json.loads(hae(
        url, latitude=lat, longitude=lon, start_date=pvm, end_date=pvm,
        hourly="temperature_2m,weather_code,wind_speed_10m,wind_direction_10m,pressure_msl",
        wind_speed_unit="ms", timezone="UTC"))["hourly"]
    i = min(23, utc.hour + (utc.minute >= 30))
    koodi, suunta = tunnit["weather_code"][i], tunnit["wind_direction_10m"][i]
    rajat = [(0, "selkeää"), (2, "puolipilvistä"), (3, "pilvistä"), (48, "sumua"),
             (57, "tihkua"), (67, "sadetta"), (77, "lunta"), (82, "sadekuuroja"),
             (86, "lumikuuroja"), (99, "ukkosta")]
    return {
        "lampotila_c": tunnit["temperature_2m"][i],
        "saa": None if koodi is None else next((n for r, n in rajat if koodi <= r), None),
        "tuuli_ms": tunnit["wind_speed_10m"][i],
        "tuulen_suunta": None if suunta is None else ilmansuunta(suunta),
        "ilmanpaine_hpa": tunnit["pressure_msl"][i],
        "lahde": "Open-Meteo (mallinnettu)",
    }


def rengas_sisaltaa(rengas, x, y):
    sisalla = False
    for (x1, y1), (x2, y2) in zip(rengas, rengas[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            sisalla = not sisalla
    return sisalla


def rengas_etaisyys(rengas, x, y):
    pienin = math.inf
    for (x1, y1), (x2, y2) in zip(rengas, rengas[1:]):
        dx, dy = x2 - x1, y2 - y1
        pituus2 = dx * dx + dy * dy
        t = 0 if pituus2 == 0 else max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / pituus2))
        pienin = min(pienin, math.hypot(x - x1 - t * dx, y - y1 - t * dy))
    return pienin


def hae_syvyys(lat, lon, raja_m=400):
    """Traficomin syvyysalue pisteessä, tai lähin enintään raja_m metrin päässä."""
    kx, ky = 111320 * math.cos(math.radians(lat)), 111320
    dy, dx = raja_m / ky, raja_m / kx
    data = json.loads(hae(
        "https://julkinen.traficom.fi/inspirepalvelu/rajoitettu/wfs",
        service="WFS", version="2.0.0", request="GetFeature",
        typeNames="rajoitettu:DepthArea_A", outputFormat="application/json",
        srsName="EPSG:4326",
        bbox=f"{lat-dy:.6f},{lon-dx:.6f},{lat+dy:.6f},{lon+dx:.6f},urn:ogc:def:crs:EPSG::4326"))
    osumat, lahin = [], None
    for alue in data["features"]:
        geom, tiedot = alue.get("geometry"), alue["properties"]
        try:
            ala, yla = float(tiedot["DRVAL1"]), float(tiedot["DRVAL2"])
        except (KeyError, TypeError, ValueError):
            continue
        if not geom or geom["type"] not in ("Polygon", "MultiPolygon"):
            continue
        monikulmiot = ([geom["coordinates"]] if geom["type"] == "Polygon"
                       else geom["coordinates"])
        for monikulmio in monikulmiot:
            renkaat = [[((p[0] - lon) * kx, (p[1] - lat) * ky) for p in r] for r in monikulmio]
            if rengas_sisaltaa(renkaat[0], 0, 0) and not any(
                    rengas_sisaltaa(r, 0, 0) for r in renkaat[1:]):
                osumat.append((yla - ala, ala, yla))
            else:
                m = min(rengas_etaisyys(r, 0, 0) for r in renkaat)
                if m <= raja_m and (lahin is None or m < lahin[0]):
                    lahin = (m, ala, yla)
    if osumat:
        _, ala, yla = min(osumat)
        return f"{ala:g}–{yla:g}"
    if lahin:
        return f"{lahin[1]:g}–{lahin[2]:g} (lähin syvyysalue {lahin[0]:.0f} m päässä)"
    return None


def main():
    p = argparse.ArgumentParser(description="Hae saaliin aika, paikka, sää ja syvyys.")
    p.add_argument("kuva", nargs="?")
    p.add_argument("--lat", type=float)
    p.add_argument("--lon", type=float)
    p.add_argument("--aika", help='paikallinen aika, esim. "2026-07-01 12:00"')
    p.add_argument("--vyohyke", default="Europe/Helsinki")
    a = p.parse_args()
    if (a.lat is None) != (a.lon is None):
        p.error("anna sekä --lat että --lon")
    if not (a.kuva or a.aika or a.lat is not None):
        p.error("anna kuva, sijainti tai aika")

    vyohyke, huomiot = ZoneInfo(a.vyohyke), []
    aika = lat = lon = None
    if a.kuva:
        aika, lat, lon = lue_kuva(a.kuva, vyohyke)
    if a.lat is not None:
        lat, lon = a.lat, a.lon
    if a.aika:
        aika = datetime.fromisoformat(a.aika)
        if aika.tzinfo is None:
            aika = aika.replace(tzinfo=vyohyke)
    if aika is None:
        huomiot.append("Kuvausaika puuttuu: kysy käyttäjältä.")
    if lat is None:
        huomiot.append("Sijainti puuttuu: kysy käyttäjältä.")

    def yrita(nimi, funktio, *args):
        try:
            tulos = funktio(*args)
            if tulos is None:
                huomiot.append(f"{nimi}: ei tietoa tälle paikalle.")
            return tulos
        except Exception as virhe:
            huomiot.append(f"{nimi}: haku epäonnistui ({virhe}).")
            return None

    paikka = saa = syvyys = None
    if lat is not None:
        paikka = yrita("Paikka", hae_paikka, lat, lon)
        # Jos maata ei saatu, kokeillaan silti suomalaisia lähteitä.
        suomessa = not paikka or paikka["maa"] in (None, "fi")
        if suomessa:
            syvyys = yrita("Syvyys", hae_syvyys, lat, lon)
        if aika:
            if suomessa:
                saa = yrita("FMI-sää", saa_fmi, lat, lon, aika)
            saa = saa or yrita("Open-Meteo-sää", saa_open_meteo, lat, lon, aika)

    paikallinen = aika.astimezone(vyohyke) if aika else None
    print(json.dumps({
        "pvm": f"{paikallinen:%Y-%m-%d}" if aika else None,
        "kellonaika": f"{paikallinen:%H:%M}" if aika else None,
        "lat": lat, "lon": lon,
        "paikka": paikka and paikka["paikka"],
        "kunta": paikka and paikka["kunta"],
        "saa": saa,
        "kuun_vaihe": kuun_vaihe(aika) if aika else None,
        "veden_syvyys_m": syvyys,
        "huomiot": huomiot,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.exit(main())
