# Austin datasets for these readings

Small teaching files made from the [City of Austin Open Data Portal](https://data.austintexas.gov), downloaded 2026-12-21 and frozen so the numbers in the readings do not change.
The City keeps updating its own copies. Each Excel file has a second sheet named Codebook.

| Data | Codebook | One row is | Rows | City source |
|:---|:---|:---|---:|:---|
| [Restaurant inspections](restaurants.xlsx) ([csv](restaurants.csv)) | [codebook](codebooks/restaurants.md) | One place that serves food, at its most recent routine inspection | 6,417 | [Food Establishment Inspection Scores](https://data.austintexas.gov/d/ecmv-9xxi) |
| [Adopted dogs](adopted-dogs.xlsx) ([csv](adopted-dogs.csv)) | [codebook](codebooks/adopted-dogs.md) | One dog adoption | 4,246 | [Austin Animal Center Outcomes](https://data.austintexas.gov/d/gsvs-ypi7) |
| [Adopted dogs and cats (random sample)](pets-sample.xlsx) ([csv](pets-sample.csv)) | [codebook](codebooks/pets-sample.md) | One adoption | 1,000 | [Austin Animal Center Outcomes](https://data.austintexas.gov/d/gsvs-ypi7) |
| [Austin neighborhoods](neighborhoods.xlsx) ([csv](neighborhoods.csv)) | [codebook](codebooks/neighborhoods.md) | One census tract, a neighborhood of roughly 4,000 people | 249 | [Levers of Economic Mobility Index (LEMI), 2026 release](https://data.austintexas.gov/d/q7j6-qjnj) |
| [Austin Music Census](music-census.xlsx) ([csv](music-census.csv)) | [codebook](codebooks/music-census.md) | One person who works in Austin music | 2,059 | [2022 Music Census Details](https://data.austintexas.gov/d/an3p-3yqx) |
| [MetroBike trips (random sample)](bike-trips.xlsx) ([csv](bike-trips.csv)) | [codebook](codebooks/bike-trips.md) | One bike-share trip | 500 | [Austin MetroBike Trips](https://data.austintexas.gov/d/tyfh-5r8s) |
| [MetroBike trips by day](bike-days.xlsx) ([csv](bike-days.csv)) | [codebook](codebooks/bike-days.md) | One day | 264 | [Austin MetroBike Trips](https://data.austintexas.gov/d/tyfh-5r8s) |
| [Serious crash victims](crash-victims.xlsx) ([csv](crash-victims.csv)) | [codebook](codebooks/crash-victims.md) | One person killed or seriously injured in a traffic crash | 5,751 | [Austin Crash Report Data: Crash Victim Demographic Records](https://data.austintexas.gov/d/xecs-rpy9) |
| [Crashes by year](crashes-by-year.xlsx) ([csv](crashes-by-year.csv)) | [codebook](codebooks/crashes-by-year.md) | One year | 16 | [Austin Crash Report Data: Crash Level Records](https://data.austintexas.gov/d/y2wy-tgr5) |

**Terms.** The City offers these data free and without restriction ([terms of use](https://data.austintexas.gov/stories/s/ranj-cccq)) and asks for credit to the City and the department. Do not try to identify any person in the data. The City makes no warranty about the data, and it does not endorse this site.

Made by `tools/prepare_austin.py`. Do not edit these files by hand.
