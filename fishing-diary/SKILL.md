---
name: fishing-diary
description: Keeps a fishing diary in Google Sheets, made especially for fishing in Finland. Use when the user sends a photo of a fish, tells about a catch or a fishing trip, asks to add a fish to the diary, or wants to set up a fishing diary.
---

# Fishing diary

A fish photo, or a catch the user describes, becomes a row in the **Fishing diary** spreadsheet. A script looks up the time, place, weather, moon phase and water depth. You identify the species from the photo.

The skill is made especially for Finland. The weather stations and water depths are Finnish data. Elsewhere the script uses modelled weather, and the depth stays empty.

Never make up values. A field that isn't known stays empty. Reply in the user's language.

## 1. Find the spreadsheet

Look for the spreadsheet ID in memory or in the project instructions. If it isn't there, search Google Drive for a spreadsheet named "Fishing diary". If there are several, ask which one is right.

If there is no spreadsheet, ask for the user's name and create one as described in `references/sheet.md`. Save its ID to memory if you can. Otherwise ask the user to add the link to the project instructions.

Then read the **Settings** tab. It has the user's name and time zone.

## 2. Get the photo's details

```
python3 scripts/catch_info.py PHOTO --timezone Europe/Helsinki
```

The path is relative to this skill's folder. Reading photos needs `pip install pillow`, and HEIC photos also need `pillow-heif`.

The result is JSON, and `notes` gives the reason for anything missing. If the photo has no time or location, ask for both in one message. Many messaging apps and phone share menus remove the location. A place name is enough: find its coordinates and run the script again with `--lat`, `--lon` and `--time "2026-07-01 12:00"`. Don't guess the place from the scenery.

The place name can be a village or a district. If you know the name of the lake, river or sea area, use that instead. Place names are in Finnish by default, and `--place-language` changes that. If the photo was clearly taken somewhere other than the fishing spot, such as at home, ask for the right place.

## 3. Look at the photo

- **Species:** only the common name in lower case, such as `perch`, `pike`, `zander` or `trout`. The totals per species rely on this exact name. Details and doubts, such as "sea trout" or "could be rainbow trout", go in the notes.
- **Length and weight:** only from a measuring tape, a scale or the user. Don't estimate.
- **Lure and method:** if they show in the photo or the user tells you.
- **Angler:** if the photo shows only the fish, the angler is the user. If someone is holding the fish, ask who it is, unless the user has already said. Don't identify people by their faces.

## 4. Decide the rows

- Several photos of the same fish make one row.
- A fish photographed on its own gets its own row, with a count of 1.
- A **photo of the whole catch** makes one row per species. The number goes in Count, and Length stays empty. If you can't count them all, enter the minimum and note "At least this many (counted from the photo)".
- Don't include a fish that has its own row in the count of the whole catch.
- Skip photos of gutting when the fish is already logged, and screenshots of other people's posts.
- **Trip ID** is `YYYY-MM-DD Place`. It is the same on every row from the same day and place.
- A trip without a catch is also logged if the user mentions one. In that case, add only a Trips row.

## 5. Write to the spreadsheet

The columns and formulas are in `references/sheet.md`.

1. Read the existing rows of the Catches tab. Check that the catch isn't there already.
2. Add the row in date order. If it goes between other rows, insert an empty row first so that nothing is overwritten.
3. If the Trip ID is new, add a row to the Trips tab and copy the formulas.
4. Read the rows back. Check that the date is a date, that decimals are numbers and that the formulas give a result.

Without a Google Sheets connection, ask the user to turn it on. Meanwhile, give them the row separated by tabs so that they can paste it in themselves.

## 6. Reply

Briefly give the species, place, time and weather, and link the spreadsheet. Ask for missing details, such as length, weight and lure, in one question. Fill in the row when the user answers.

If the user wants photos to be picked up automatically, read `references/schedule.md`.
