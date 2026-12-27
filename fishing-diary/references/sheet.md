# Spreadsheet structure

The spreadsheet is named **Fishing diary**. It has three tabs, and row 1 of each is a header row. Freeze the header row. Don't change the order of the columns, because the formulas refer to them.

## Settings

| Setting | Value |
|---|---|
| Own name | the user's name |
| Time zone | Europe/Helsinki |

## Catches

One row per fish, or one row per species for a photo of the whole catch.

| Column | Header | Value |
|---|---|---|
| A | Date | `YYYY-MM-DD` |
| B | Time | `HH:MM` |
| C | Species | common name in lower case |
| D | Length (cm) | only if measured |
| E | Weight (kg) | only if weighed |
| F | Place | body of water or nearest place name |
| G | Municipality | `municipality` from the script |
| H | Latitude | `lat` |
| I | Longitude | `lon` |
| J | Air temperature (°C) | `weather.temperature_c` |
| K | Weather | `weather.conditions` |
| L | Wind (m/s) | `weather.wind_ms` |
| M | Wind direction | `weather.wind_direction` |
| N | Air pressure (hPa) | `weather.pressure_hpa`, at sea level |
| O | Moon phase | `moon_phase` |
| P | Lure / bait | |
| Q | Method | e.g. casting, trolling, ice fishing |
| R | Released | yes / no |
| S | Photo file | file name |
| T | Notes | |
| U | Count | whole number, 1 for a single fish |
| V | Trip ID | `YYYY-MM-DD Place` |
| W | Angler | name of the person who caught it |
| X | Water depth (m) | `water_depth_m`, as text, e.g. `0–3` |

## Trips

One row per trip. The formulas are for row 2, so change the row number. They are written with commas, which works when writing through the connection. A user who types them into a spreadsheet with Finnish settings needs semicolons instead.

| Column | Header | Value |
|---|---|---|
| A | Trip ID | same as in the Catches tab |
| B | Date | `YYYY-MM-DD` |
| C | Place | |
| D | Municipality | |
| E | Method | |
| F | Air temperature (°C) | |
| G | Weather | |
| H | Wind (m/s) | |
| I | Total fish | `=SUMIF(Catches!V:V,A2,Catches!U:U)` |
| J | Species | `=IFERROR(TEXTJOIN(", ",TRUE,UNIQUE(FILTER(Catches!C:C,Catches!V:V=A2))),"")` |
| K | Notes | e.g. the weather source, `weather.source` |
| L | perch | `=SUMIFS(Catches!$U:$U,Catches!$V:$V,$A2,Catches!$C:$C,L$1)` |
| M | pike | same formula, `M$1` |
| N | zander | same formula, `N$1` |
| O | trout | same formula, `O$1` |
| P | Other | `=$I2-SUM(L2:O2)` |
| Q | Anglers | `=IFERROR(TEXTJOIN(", ",TRUE,UNIQUE(FILTER(Catches!W:W,Catches!V:V=A2))),"")` |
| R | Also present | by hand: people who came along but caught nothing |

The species columns L–O can be chosen to match what the user catches, because the formula reads the species from the header. Add a new species column before the Other column, and extend the sum in the Other formula to cover it.
