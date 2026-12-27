---
name: kalapaivakirja
description: Pitää kalapäiväkirjaa Google Sheetsissä. Käytä, kun käyttäjä lähettää kalakuvan, kertoo saaliista tai kalareissusta, pyytää lisäämään kalan päiväkirjaan tai haluaa ottaa kalapäiväkirjan käyttöön.
---

# Kalapäiväkirja

Kalakuvasta tai käyttäjän kertomasta saaliista tulee rivi taulukkoon **Kalapäiväkirja**. Skripti hakee ajan, paikan, sään, kuun vaiheen ja veden syvyyden. Laji tunnistetaan kuvasta.

Älä keksi arvoja. Kenttä, jota ei tiedetä, jää tyhjäksi.

## 1. Etsi taulukko

Etsi taulukon tunniste muistista tai projektin ohjeista. Jos sitä ei ole, hae Google Drivesta taulukkoa nimeltä "Kalapäiväkirja". Jos osumia on useita, kysy, mikä niistä on oikea.

Jos taulukkoa ei ole, kysy käyttäjän nimi ja luo taulukko tiedoston `references/taulukko.md` mukaan. Tallenna tunniste muistiin, jos se on mahdollista. Muuten pyydä käyttäjää lisäämään taulukon linkki projektin ohjeisiin.

Lue sitten **Asetukset**-välilehti. Siellä ovat käyttäjän nimi ja aikavyöhyke.

## 2. Hae kuvan tiedot

```
python3 scripts/kalatiedot.py KUVA --vyohyke Europe/Helsinki
```

Polku on tämän skillin kansiosta. Kuvien lukemiseen tarvitaan `pip install pillow` ja HEIC-kuviin lisäksi `pillow-heif`.

Tulos on JSON, ja puuttuvien tietojen syyt ovat kohdassa `huomiot`. Jos kuvasta puuttuu aika tai sijainti, kysy niitä yhdellä viestillä. Moni viestisovellus ja puhelimen jakotoiminto poistaa sijainnin. Paikan nimi riittää: etsi sille koordinaatit ja aja skripti uudelleen valitsimilla `--lat`, `--lon` ja `--aika "2026-07-01 12:00"`. Älä arvaa paikkaa maisemasta.

Nominatimin nimi voi olla kylä tai kaupunginosa. Jos tiedät vesistön nimen, käytä sitä. Jos kuva on selvästi otettu muualla kuin kalapaikalla, esimerkiksi kotona, kysy oikea paikka.

## 3. Katso kuva

- **Laji:** pelkkä perusnimi pienellä, esimerkiksi `ahven`, `hauki`, `kuha` tai `taimen`. Lajikohtaiset summat perustuvat täsmälleen tähän nimeen. Tarkenteet ja epävarmuus, kuten "meritaimen" tai "voi olla kirjolohi", kirjataan muistiinpanoihin.
- **Pituus ja paino:** vain mittanauhasta, vaa'asta tai käyttäjältä. Älä arvioi.
- **Viehe ja kalastustapa:** jos ne näkyvät kuvassa tai käyttäjä kertoo ne.
- **Kalastaja:** jos kuvassa on pelkkä kala, kalastaja on käyttäjä itse. Jos kalaa pitelee joku, kysy kuka hän on, ellei käyttäjä ole jo kertonut sitä. Älä tunnista ihmisiä kasvoista.

## 4. Päätä rivit

- Samasta kalasta otetut kuvat ovat yksi rivi.
- Erikseen kuvattu kala saa oman rivin, jossa Kpl on 1.
- **Kasakuvasta** tulee yksi rivi lajia kohden. Lukumäärä menee Kpl-sarakkeeseen ja Pituus jää tyhjäksi. Jos kaikkia ei voi laskea, kirjaa vähimmäismäärä ja muistiinpanoon "Kpl vähintään (laskettu kuvasta)".
- Älä laske erikseen kirjattua kalaa enää kasan lukumäärään.
- Ohita perkuukuvat, joiden kala on jo kirjattu, ja muiden julkaisemat kuvakaappaukset.
- **Reissu-ID** on `YYYY-MM-DD Paikka`. Se on sama kaikilla saman päivän ja paikan riveillä.
- Myös tyhjä reissu kirjataan, jos käyttäjä kertoo siitä. Silloin lisätään vain Reissut-rivi.

## 5. Kirjoita taulukkoon

Sarakkeet ja kaavat ovat tiedostossa `references/taulukko.md`.

1. Lue Saaliit-välilehden nykyiset rivit. Tarkista, ettei saalista ole jo kirjattu.
2. Lisää rivi päivämäärän mukaiseen kohtaan. Jos se tulee rivien väliin, lisää ensin tyhjä rivi, jotta mitään ei kirjoiteta yli.
3. Jos Reissu-ID on uusi, lisää rivi Reissut-välilehdelle ja kopioi kaavat.
4. Lue kirjoitetut rivit takaisin. Tarkista, että päivämäärä on päivämäärä, desimaalit ovat lukuja ja kaavat antavat tuloksen.

Jos Google Sheets -yhteyttä ei ole, pyydä käyttäjää ottamaan se käyttöön. Anna rivi sillä välin sarkaimilla eroteltuna, jotta sen voi liittää taulukkoon itse.

## 6. Vastaa

Kerro lyhyesti laji, paikka, aika ja sää, ja linkitä taulukko. Kysy puuttuvat tiedot, kuten pituus, paino ja viehe, yhdellä kysymyksellä. Täydennä rivi, kun käyttäjä vastaa.

Jos käyttäjä haluaa, että kuvat haetaan automaattisesti, lue `references/ajastus.md`.
