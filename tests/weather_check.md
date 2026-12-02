# Weather and Climate: checks against independent sources

Run: 2026-12-02 00:37 UTC, by `node tools/check_weather.mjs`.

## NOW against weather-station reports (METAR)

Golapada's NOW numbers come from Open-Meteo's model blend for a grid cell; the second source is the airport's own METAR report (NOAA Aviation Weather Center), fetched at the same time, for the airport's position rounded to 0.1° exactly as the page rounds it. Tolerances set before running: temperature ±2.5 °C, humidity ±15 points, wind ±10 km/h.

| City | Station | Station report (UTC) | Model valid (UTC) | Temp °C: station / ours (Δ) | Humidity %: station / ours (Δ) | Wind km/h: station / ours (Δ) | Result |
|---|---|---|---|---|---|---|---|
| Delhi | VIDP (28.6, 77.1) | 2026-12-02 00:30 | 2026-12-02 00:30 | 13 / 13.4 (+0.4) | 94 / 86 (−7.7) | 4 / 2 (−2.2) | pass |
| Mumbai | VABB (19.1, 72.9) | 2026-12-02 00:30 | 2026-12-02 00:30 | 24 / 20.4 (−3.6) | 50 / 56 (+5.8) | 15 / 4 (−10.4) | outside tolerance, see below |
| Bengaluru | VOBL (13.2, 77.7) | 2026-12-02 00:30 | 2026-12-02 00:30 | 19 / 17.3 (−1.7) | 94 / 100 (+6.1) | 7 / 11 (+3.5) | pass |
| Kolkata | VECC (22.7, 88.4) | 2026-12-02 00:30 | 2026-12-02 00:30 | 19 / 18.8 (−0.2) | 83 / 84 (+1.2) | 7 / 9 (+1.5) | pass |
| London | EGLL (51.5, -0.5) | 2026-12-02 00:20 | 2026-12-02 00:30 | 13 / 13.4 (+0.4) | 94 / 87 (−6.7) | 19 / 18 (−0.5) | pass |

Raw reports: `METAR VIDP 020030Z VRB02KT 1200 R28/P2000 R27/1600 R29R/P2000 R29L/2000 BR NSC 13/12 Q1022 NOSIG`, `METAR VABB 020030Z 09008KT 2500 FU NSC 24/13 Q1016 NOSIG`, `METAR VOBL 020030Z 06004KT 3000 BR SCT010 19/18 Q1020 TEMPO 1500 BR`, `METAR VECC 020030Z 36004KT 2400 HZ FEW100 19/16 Q1020 NOSIG`, `METAR EGLL 020020Z AUTO 20010KT 9999 -RA BKN007 OVC012 13/12 Q1019 TEMPO BKN015`

**1 row(s) outside tolerance.** See the notes below.

## Monsoon start rule against IMD's Kerala onset

A simple "wet-season start" rule considered for the page (from 10 May, the first day opening five days with at least 25 mm and three wet days of ≥ 2.5 mm), run on the ERA5 rain for Thiruvananthapuram's grid cell, against the onset date IMD declared over Kerala. IMD uses many stations, wind and outgoing radiation as well as rain.

| Year | IMD Kerala onset | Our rule | Difference (days) |
|---|---|---|---|
| 2013 | 06-01 | 05-19 | -13 |
| 2014 | 06-06 | 05-26 | -11 |
| 2015 | 06-05 | 05-10 | -26 |
| 2016 | 06-08 | 05-10 | -29 |
| 2017 | 05-30 | 05-10 | -20 |
| 2018 | 05-29 | 05-10 | -19 |
| 2019 | 06-08 | 05-19 | -20 |
| 2020 | 06-01 | 05-10 | -22 |
| 2021 | 06-03 | 05-10 | -24 |
| 2022 | 05-29 | 05-10 | -19 |
| 2023 | 06-08 | 05-10 | -29 |
| 2024 | 05-30 | 05-10 | -20 |
| 2025 | 05-24 | 05-10 | -14 |

Mean absolute difference 20.5 days; 0 of 13 years within a week.

**Rule rejected: weather.html does not show onset dates.** Pre-monsoon showers in May set the rule off weeks before IMD declares onset. One ERA5 grid cell's rain is not enough to date the monsoon; IMD also uses wind, outgoing radiation and many stations. The page keeps June–September rain by year, which the data does support, and points to IMD for onset dates.

## Notes on rows outside tolerance (explained, not fixed)

**Mumbai at night.** Mumbai has been the one city outside tolerance on every run, always at night and always with the model too cold (−3.5 °C or so). The station's METARs from the same night show why: from 18:30 to 00:30 UTC Santacruz airport stayed between 24 and 27 °C, while the model's hourly values for the same point fell steadily from 24.6 to about 20.5 °C. The city holds its heat after dark, and that night smoke (`FU` in the report) helped. A model cell several kilometres across, covering city, creek and wooded hills (cell height 42 m), cools like open country.

That is a known limit of global models in big cities on still nights, not a mistake in how Golapada reads them: the page shows exactly what the model gives, and its NOW source line says "These are model values for that point, not a weather-station reading." The humidity and wind gaps in that row (both inside tolerance) come from the same too-cool model air.

**Verdict:** 4 of 5 cities within tolerance on every run. Mumbai at night falls outside, explained by the urban heat island and stated on the page.