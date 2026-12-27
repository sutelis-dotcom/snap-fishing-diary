# Snap Fishing Diary: kalapäiväkirja-skilli Claudelle

Lähetä Claudelle kalakuva, niin saalis kirjautuu omaan Google Sheets -taulukkoosi. Claude tunnistaa lajin ja lukee kuvasta ajan ja sijainnin. Niiden perusteella se hakee paikan nimen, sään, kuun vaiheen ja veden syvyyden.

- Kasakuvasta tulee yksi rivi lajia kohden ja lukumäärä.
- Reissut-välilehti laskee saaliit reissuittain ja lajeittain.
- Tyhjätkin reissut voi kirjata.

## Käyttöönotto

1. **Lisää skilli.**
   - claude.ai: pakkaa kansio `kalapaivakirja` zip-tiedostoksi (`zip -r kalapaivakirja.zip kalapaivakirja`) ja lataa se skillien asetuksissa.
   - Claude Code: kopioi kansio `kalapaivakirja` kansioon `~/.claude/skills/`.
2. **Yhdistä Google Drive ja Google Sheets** Clauden yhteyksissä.
3. **Salli verkko-osoitteet**, jos Clauden ympäristö rajoittaa verkkoa:
   `nominatim.openstreetmap.org`, `opendata.fmi.fi`, `api.open-meteo.com`, `archive-api.open-meteo.com` ja `julkinen.traficom.fi`.
4. **Aloita** kirjoittamalla "Ota kalapäiväkirja käyttöön". Claude kysyy nimesi ja luo taulukon.

Lähetä sen jälkeen kuva tai kirjoita esimerkiksi "Sain eilen illalla kaksi ahventa".

## Hyvä tietää

- **Sijainti katoaa helposti.** Moni sovellus poistaa sijainnin kuvasta, kun sen jakaa. Claude kysyy silloin paikan.
- **Sää** tulee Suomessa lähimmältä Ilmatieteen laitoksen asemalta. Muualla, tai jos asemaa ei löydy, se tulee Open-Meteon mallista.
- **Veden syvyys** on karkea väli Traficomin aineistosta. Se kattaa Suomen merialueet ja osan järvistä, ja se kertoo kuvauspaikan syvyyden. Älä käytä sitä navigointiin.
- **Koordinaatit lähtevät ulkopuolisiin palveluihin**, kun paikka, sää ja syvyys haetaan. Kalapaikkasi näkyvät myös kaikille, joille jaat taulukon.

## Skripti erikseen

```
pip install pillow
python3 kalapaivakirja/scripts/kalatiedot.py kuva.jpg
python3 kalapaivakirja/scripts/kalatiedot.py --lat 60.14 --lon 24.98 --aika "2026-07-01 12:00"
```

## Tietolähteet

- Paikannimet: © [OpenStreetMapin](https://www.openstreetmap.org/copyright) tekijät (Nominatim)
- Sää: [Ilmatieteen laitoksen avoin data](https://www.ilmatieteenlaitos.fi/avoin-data) ja [Open-Meteo](https://open-meteo.com/)
- Syvyys: [Traficomin syvyysaineisto](https://traficom.fi/en/hydrography/hydrographic-data-services/bathymetric-data), omaan ei-kaupalliseen käyttöön

Tarkista palvelujen omat käyttöehdot, jos käytät skilliä muuhun kuin omaan päiväkirjaasi.

## Lisenssi

[MIT](LICENSE). Lisenssi koskee skilliä, ei sen hakemia tietoja, joilla on omat käyttöehtonsa.
