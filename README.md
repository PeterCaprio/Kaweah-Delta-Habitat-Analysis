# Kaweah Delta Habitat Analysis

Wall-art map of the Kaweah delta, Tulare Lake and the historic habitat of the southern San Joaquin Valley.

## Data
- Historic lakes of the San Joaquin Valley (Endangered Species Recovery Program, CSU Stanislaus, 1999), based on Griggs, Zaninovich & Werschkull (1992), *Historical Native Vegetation Map of the Tulare Basin*. Fetched from esrp.csustan.edu.
- Natural vegetation of Central California after Kuchler (1977), ESRP / Bureau of Reclamation (1999).
- NHD (USGS) hydrography, SRTM 1-arc-second elevation, GNIS place names.

## Pipeline
`scripts/01_prep.py` builds the working data in `data/proc/` (git-ignored) from the raw ESRP shapefiles in `data/raw/esrp/` and local NHD/SRTM/GNIS sources.
