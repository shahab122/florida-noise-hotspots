# Florida Highway Noise Hotspots

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25613512.svg)](https://doi.org/10.5281/zenodo.25613512)

County-level screening for where homes near Florida's highways may need noise barriers. The tool uses public data only. For each county, it:

1. estimates worst-hour traffic noise at every home near a limited-access highway,
2. groups unprotected homes at or above 66 dB(A) into hotspots (DBSCAN),
3. tests roadside and shoulder walls against FDOT's feasibility and cost criteria, and
4. ranks the hotspots with Monte Carlo uncertainty.

It then checks the results against FDOT's own barrier inventory and against TNM levels from published FDOT noise studies.

**This is a screening model, not FHWA TNM.** Results identify *unprotected hotspots that warrant detailed barrier evaluation*. They don't identify homes confirmed to exceed a criterion or sites that require a barrier. FDOT has no Type II (retrofit) program, so any barrier would come through a project or a local request.

## Contents

| Path | What it is |
|---|---|
| `florida_noise_hotspots.ipynb` | Main notebook. Runs one county (sections 1–10). |
| `run_all_counties.ipynb` | Runs several counties in one go, with the mobile home density sensitivity test. |
| `florida_noise_barriers/tnm_receptors.csv` | Validation set (863 receptors: 797 Broward, 66 Orange) read by section 9. |
| `validation/` | Where the validation set came from: extracted noise-study tables, map–table checks, scripts. See `validation/README.md`. |
| `docs/DATA_SOURCES.md` | Data services, criteria and their sources, model assumptions. |
| `CITATION.cff`, `LICENSE`, `CHANGELOG.md` | Citation, MIT license, version history. |

## Running it

Works in any Jupyter server (tested on 2i2c) or Google Colab. No GPU is needed. Missing packages are installed by the first cell, or install them yourself with `pip install -r requirements.txt`.

**One county:** open `florida_noise_hotspots.ipynb`, set `COUNTY` in section 1 (any Florida county, e.g. `"Orange"`), and keep `AREA = "test"` for a first run (about 5 minutes, 8 km square). Then set `AREA = "county"` and use **Kernel > Restart Kernel and Run All Cells**.

**Several counties:** put `run_all_counties.ipynb` in the same folder, set `COUNTIES` and run all cells. With `MH_SENSITIVITY = [5, 12]` each county is also run at those mobile home densities. That takes about 10 minutes for Broward, Escambia and Orange once parcels are saved.

**First county run:** the parcel download takes hours for a large county. Tiles are saved in `florida_noise_barriers/cache/`. After that, set `PARCELS_FROM_SAVED_ONLY = True` to skip downloading.

Results go to `florida_noise_barriers/results/<county>_county/`:

- `summary_by_group.csv`: headline numbers
- `hotspot_ranking.csv`: every hotspot with its best wall design
- `fdot_check.csv`: agreement with FDOT-recommended walls
- `noise_hotspots.gpkg`: hotspots and walls for GIS
- `hotspot_map.html`
- `figures.png`
- `validation_*.csv` and `validation.png` (Broward and Orange)

## Method in brief

| Step | Approach |
|---|---|
| Traffic | FDOT AADT, truck share, K and D factors → design-hour volume by vehicle class; posted speed; lanes (both directions summed). |
| Homes | Statewide parcels with residential use codes (incl. mobile home parks, 8 units/acre where no count is given); condo unit parcels sharing an outline are combined; parcels over 1 acre spread on a 40 m grid. |
| Noise | FHWA TNM reference emission levels, 15 m line pieces, soft-ground spreading, shielding by rows of homes, existing walls by Kurze–Anderson. |
| Hotspots | DBSCAN (150 m, weighted by housing units) on unprotected homes ≥ 66 dB(A), split into ground-level homes and multi-unit buildings. Mid- and high-rise parcels (≥ 50 units and ≥ 80 units/acre) are flagged, not assessed. |
| Walls | Roadside walls 10–22 ft at 22–45 m from centerline, and shoulder walls up to 14 ft where homes are closer. A wall passes if at least 2 impacted homes get ≥ 5 dB, at least one gets 7 dB, and the cost is ≤ $64,000 per benefited home at $40/sq ft. |
| Uncertainty | 500 Monte Carlo draws (model SD 2.5 dB, traffic CV 0.10) → unit ranges and top-10 stability. |
| Checks | Agreement with FDOT's barrier inventory (enrichment and recall); TNM levels from FDOT noise studies (bias, RMSE, impacted homes found). |

## V1 results (Broward, Escambia, Orange)

| | Broward | Escambia | Orange | Total |
|---|---|---|---|---|
| Hotspots | 145 | 40 | 193 | 378 |
| Noisy housing units (≥ 66 dB(A)) | 6,050 | 829 | 8,979 | 15,858 |
| Hotspots passing screening | 51 | 11 | 84 | 146 |
| Units protected by passing walls | 3,731 | 487 | 5,326 | 9,544 |
| Cost of passing walls | $122.5M | $20.1M | $124.5M | $267.1M |
| FDOT-wall enrichment / recall | 4.0× / 0.77 | 2.85× / 0.97 | 4.41× / 0.65 | |

**Validation** (Broward, 797 receptors from two FDOT noise studies):
- bias +1.7 dB, RMSE 4.0 dB, r = 0.80
- 95% of TNM-impacted receptors found

**Independent test** (Orange, 66 receptors from the SR 429 noise study, 2018 existing):
- bias +4.2 dB, RMSE 4.9 dB, r = 0.73; all 9 TNM-impacted receptors found, 33% false alarms
- bias +3.2 dB beyond 125 m, +7.8 dB within 75 m (the model leaves out roadway elevation, terrain and berms)
- with the Broward constant correction (−1.7 dB): RMSE 3.6 dB, 18% false alarms

**Mobile home density sensitivity** (5–12 units/acre):
- noisy units −5% to +6%
- protected units −6% to +8%
- cost −7% to +6%
- hotspot rank correlation 0.94–0.97

## Citation

See `CITATION.cff`. Please also cite the FDOT data sources listed in `docs/DATA_SOURCES.md`.
