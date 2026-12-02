# Weather and Climate: checks against independent sources

Run: 2026-12-02 00:17 UTC, by `node tools/check_weather.mjs`.

## NOW against weather-station reports (METAR)

Golapada's NOW numbers come from Open-Meteo's model blend for a grid cell; the second source is the airport's own METAR report (NOAA Aviation Weather Center), fetched at the same time, for the airport's position rounded to 0.1° exactly as the page rounds it. Tolerances set before running: temperature ±2.5 °C, humidity ±15 points, wind ±10 km/h.

| City | Station | Station report (UTC) | Model valid (UTC) | Temp °C: station / ours (Δ) | Humidity %: station / ours (Δ) | Wind km/h: station / ours (Δ) | Result |
|---|---|---|---|---|---|---|---|
| Delhi | VIDP (28.6, 77.1) | 2026-12-02 00:00 | 2026-12-02 00:15 | 14 / 13.5 (−0.5) | 88 / 87 (−0.7) | 4 / 1 (−2.9) | pass |
| Mumbai | VABB (19.1, 72.9) | 2026-12-02 00:00 | 2026-12-02 00:15 | 24 / 20.5 (−3.5) | 54 / 65 (+11.4) | 13 / 5 (−8.1) | outside tolerance, see below |
| Bengaluru | VOBL (13.2, 77.7) | 2026-12-02 00:00 | 2026-12-02 00:15 | 19 / 17.3 (−1.7) | 94 / 98 (+4.1) | 7 / 11 (+3.2) | pass |
| Kolkata | VECC (22.7, 88.4) | 2026-12-02 00:00 | 2026-12-02 00:15 | 19 / 18.8 (−0.2) | 83 / 84 (+1.2) | 9 / 8 (−1.2) | pass |
| London | EGLL (51.5, -0.5) | 2026-12-01 23:50 | 2026-12-02 00:15 | 13 / 13.5 (+0.5) | 94 / 87 (−6.7) | 22 / 18 (−3.8) | pass |

Raw reports: `METAR VIDP 020000Z VRB02KT 1200 R28/P2000 R27/1900 R29R/2000 R29L/1900 BR NSC 14/12 Q1021 NOSIG`, `METAR VABB 020000Z 09007KT 2500 FU NSC 24/14 Q1016 NOSIG`, `METAR VOBL 020000Z 06004KT 4000 BR SCT010 19/18 Q1020 TEMPO 3000 BR`, `METAR VECC 020000Z COR 01005KT 2500 HZ FEW100 19/16 Q1019 NOSIG`, `METAR EGLL 012350Z COR AUTO 20012KT 8000 -RA OVC007 13/12 Q1019 NOSIG`

**1 row(s) outside tolerance.** See the notes below.

### Note on Mumbai (explained, not fixed)

At 00:00 UTC (5:30 am in Mumbai) the airport station read 24 °C, and Open-Meteo's model blend for the 0.1°-rounded airport position gave 20.5 °C: 3.5 °C colder, outside the ±2.5 °C tolerance. Earlier METARs from that night show why. Between 18:30 and 00:00 UTC the station stayed between 24 and 27 °C, while the model's hourly values for the same point fell steadily from 24.6 to 20.6 °C. Mumbai's built-up area holds its heat at night, helped that night by smoke (`FU` in the report). A model cell several kilometres across, spanning city, creek and wooded hills (cell height 42 m), cools like open country.

This is a known limitation of global models in big cities on still nights, not a bug in how Golapada reads the data: the page shows exactly what the model gives. The page says so in its NOW source line: "These are model values for that point, not a weather-station reading."

The daytime humidity and wind in Mumbai were also off (+11 points, −8 km/h). Both are within tolerance and follow from the same too-cool model air.

**Verdict:** 4 of 5 cities within tolerance. Mumbai at night is outside it, explained by the urban heat island, and disclosed on the page.
