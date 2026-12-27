# Taulukon rakenne

Taulukon nimi on **Kalapäiväkirja**. Siinä on kolme välilehteä, ja jokaisen rivi 1 on otsikkorivi. Kiinnitä otsikkorivi. Älä muuta sarakkeiden järjestystä, sillä kaavat viittaavat sarakkeisiin.

## Asetukset

| Asetus | Arvo |
|---|---|
| Oma nimi | käyttäjän nimi |
| Aikavyöhyke | Europe/Helsinki |

## Saaliit

Yksi rivi kalaa kohden, tai yksi rivi lajia kohden kasakuvasta.

| Sarake | Otsikko | Arvo |
|---|---|---|
| A | Pvm | `YYYY-MM-DD` |
| B | Kellonaika | `HH:MM` |
| C | Laji | perusnimi pienellä |
| D | Pituus (cm) | vain mitattu |
| E | Paino (kg) | vain punnittu |
| F | Paikka | vesistö tai lähin paikannimi |
| G | Kunta | skriptistä `kunta` |
| H | Leveysaste | `lat` |
| I | Pituusaste | `lon` |
| J | Ilman lämpötila (°C) | `saa.lampotila_c` |
| K | Sää | `saa.saa` |
| L | Tuuli (m/s) | `saa.tuuli_ms` |
| M | Tuulen suunta | `saa.tuulen_suunta` |
| N | Ilmanpaine (hPa) | `saa.ilmanpaine_hpa`, merenpinnan tasolla |
| O | Kuun vaihe | `kuun_vaihe` |
| P | Viehe / syötti | |
| Q | Kalastustapa | esim. heitto, vetouistelu, pilkki |
| R | Vapautettu | kyllä / ei |
| S | Kuvatiedosto | tiedoston nimi |
| T | Muistiinpanot | |
| U | Kpl | kokonaisluku, yhdestä kalasta 1 |
| V | Reissu-ID | `YYYY-MM-DD Paikka` |
| W | Kalastaja | saaliin saajan nimi |
| X | Veden syvyys (m) | `veden_syvyys_m`, tekstinä, esim. `0–3` |

## Reissut

Yksi rivi reissua kohden. Kaavat ovat riville 2, joten vaihda rivinumero. Kaavat on kirjoitettu pilkuilla, mikä toimii yhteyden kautta kirjoitettaessa. Jos käyttäjä kirjoittaa ne itse suomenkieliseen taulukkoon, erottimena on puolipiste.

| Sarake | Otsikko | Arvo |
|---|---|---|
| A | Reissu-ID | sama kuin Saaliit-välilehdellä |
| B | Pvm | `YYYY-MM-DD` |
| C | Paikka | |
| D | Kunta | |
| E | Kalastustapa | |
| F | Ilman lämpötila (°C) | |
| G | Sää | |
| H | Tuuli (m/s) | |
| I | Kalat yht. (kpl) | `=SUMIF(Saaliit!V:V,A2,Saaliit!U:U)` |
| J | Lajit | `=IFERROR(TEXTJOIN(", ",TRUE,UNIQUE(FILTER(Saaliit!C:C,Saaliit!V:V=A2))),"")` |
| K | Muistiinpanot | esim. sään lähde `saa.lahde` |
| L | ahven | `=SUMIFS(Saaliit!$U:$U,Saaliit!$V:$V,$A2,Saaliit!$C:$C,L$1)` |
| M | hauki | sama kaava, `M$1` |
| N | kuha | sama kaava, `N$1` |
| O | taimen | sama kaava, `O$1` |
| P | Muut | `=$I2-SUM(L2:O2)` |
| Q | Kalastajat | `=IFERROR(TEXTJOIN(", ",TRUE,UNIQUE(FILTER(Saaliit!W:W,Saaliit!V:V=A2))),"")` |
| R | Muut mukana | käsin: mukana olleet, jotka eivät saaneet kalaa |

Lajisarakkeet L–O voi valita käyttäjän saaliiden mukaan, koska kaava lukee lajin otsikosta. Uusi lajisarake lisätään ennen Muut-saraketta, ja Muut-kaavan summa laajennetaan kattamaan se.
