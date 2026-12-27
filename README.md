# Snap Fishing Diary: a fishing diary skill for Claude

> 🇫🇮 **Made especially for Finland.** Weather comes from the Finnish Meteorological Institute's stations and water depth from the Finnish Transport and Communications Agency Traficom. The skill also works elsewhere, but with modelled weather and no water depth.

Send Claude a photo of a fish, and the catch is logged in your own Google Sheets spreadsheet. Claude identifies the species and reads the time and location from the photo. It then uses them to look up the place name, weather, moon phase and water depth.

- A photo of the whole catch becomes one row per species, with a count.
- The Trips tab adds up the catch by trip and by species.
- You can log trips without a catch too.

## Setup

1. **Add the skill.**
   - claude.ai: zip the `fishing-diary` folder (`zip -r fishing-diary.zip fishing-diary`) and upload it in the skill settings.
   - Claude Code: copy the `fishing-diary` folder to `~/.claude/skills/`.
2. **Connect Google Drive and Google Sheets** in Claude's connectors.
3. **Allow these hosts** if your Claude environment limits network access:
   `nominatim.openstreetmap.org`, `opendata.fmi.fi`, `api.open-meteo.com`, `archive-api.open-meteo.com` and `julkinen.traficom.fi`.
4. **Start** by writing "Set up my fishing diary". Claude asks for your name and creates the spreadsheet.

After that, send a photo or write something like "I caught two perch last night".

## Good to know

- **Location is easily lost.** Many apps remove the location from a photo when you share it. Claude then asks you for the place.
- **Weather** in Finland comes from the nearest Finnish Meteorological Institute station. Elsewhere, or if no station is found, it comes from Open-Meteo's model.
- **Water depth** is a rough range from Traficom's data. It covers Finland's sea areas and some of its lakes, and it is the depth where the photo was taken. Don't use it for navigation.
- **Place names** are in Finnish by default.
- **Coordinates are sent to outside services** to look up the place, weather and depth. Your fishing spots are also visible to anyone you share the spreadsheet with.

## Using the script on its own

```
pip install pillow
python3 fishing-diary/scripts/catch_info.py photo.jpg
python3 fishing-diary/scripts/catch_info.py --lat 60.14 --lon 24.98 --time "2026-07-01 12:00"
```

## Data sources

- Place names: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (Nominatim)
- Weather: [Finnish Meteorological Institute open data](https://en.ilmatieteenlaitos.fi/open-data) and [Open-Meteo](https://open-meteo.com/)
- Depth: [Traficom bathymetric data](https://traficom.fi/en/hydrography/hydrographic-data-services/bathymetric-data), for personal, non-commercial use

Check each service's own terms if you use the skill for anything other than your own diary.

## License

[MIT](LICENSE). The license covers the skill, not the data it looks up, which has its own terms.
