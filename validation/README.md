# Validation data

The model is compared with FHWA TNM levels that FDOT consultants computed for published noise studies. Each study's own traffic is used, so the comparison tests the noise model, not traffic forecasts.

## Reports

| Key | Report | Used for |
|---|---|---|
| `tpk_i595_wiles_2023` | Florida's Turnpike widening, I-595 to Wiles Rd, PD&E Noise Study Report (draft, 2023) | 2045 build levels assuming no existing walls (Appendix B-1, pp. 61–97). Traffic pp. 56–60. Geo-referenced aerials pp. 106–130. |
| `sawgrass_tpk_2024` | Sawgrass Expressway widening, Noise Study Report (draft, 2024) | 2022 existing levels with existing walls (Appendix B-1, pp. 50–64). Traffic p. 46. Geo-referenced aerials pp. 77–92. |
| `cfx_sr429_2021` | SR 429 widening, Tilden Rd to SR 414, Noise Study Report (CFX, 2021) | 2018 existing levels (Appendix C). Traffic p. B-1 (3,020 veh/h per direction, LOS C, 70 mph, 4.31% MT, 2.69% HT). Aerials pp. D1-2, D2-7, D3-3 (no geo-transform: georeferenced to Census streets, see below). |
| `i95_broward_2013` | I-95 PD&E Noise Study Report (2013) | Tables extracted, including 63 field measurements (TNM − measured: mean +1.0 dB, SD 1.7 dB). Receptors are located by station only, so they're not used yet. |
| `i4_seg2_2016` | I-4 Segment 2 Noise Study Report (2016) | Scanned printouts, design year only. Not used. |

The reports aren't redistributed here. They're public records available from FDOT and CFX.

## Files

| File | What it is |
|---|---|
| `../florida_noise_barriers/tnm_receptors.csv` | **The validation set used by the notebook**: 797 Broward receptors (15 areas) and 66 SR 429 receptors in Orange (9 areas). |
| `tnm_receptors_all_with_agreement.csv` | All 1,787 located ground-floor receptors, with each area's map–table agreement, the number of receptors checked, and `kept`. |
| `noise_study_extracts.xlsx` | Tables extracted from the reports (receptor levels, traffic, field measurements), one sheet per report. |
| `scripts/georef.py` | Reads each GeoPDF page's viewport and fits an affine transform to UTM 17N (residual ≈ 0.4 m). |
| `scripts/locate_receptors.py` | Finds receptor labels on the aerials, matches each to its drawn circle, and converts to coordinates. |
| `scripts/check_map_table_agreement.py` | Compares each receptor's impact colour on the map with the table's Yes/No, by area. |
| `sr429/sr429_receptors_located.csv` | The 66 SR 429 receptors: map page, pixel position, how the symbol was found, lon/lat, and distance to the nearest model home. |
| `sr429/SR429_receptors_located.kml` | The same receptors for Google Earth. |
| `sr429/page_transforms.json` | The fitted page-to-UTM transforms and their control points (Census street junctions and road lines). |
| `scripts/locate_sr429.py` | Applies the transforms to the pixel positions and checks the published coordinates. |

## How receptors were selected

1. **Ground floor only.** Receptor IDs with no letter or `A`. Upper floors would be computed at height by TNM but at ground level here.
2. **Sawgrass:** receptors east of Lyons Rd are dropped (collector–distributor roads the model doesn't represent).
3. **Traffic by segment.** Each receptor gets the study's peak-hour volume for its segment. Volumes are both directions, each capped at LOS C, as in TNM practice.
4. **Map–table consistency.** In several areas of the Turnpike report, the impact colours on the aerial maps contradict the Appendix B-1 tables (e.g. a front-row house drawn as impacted is listed at 49 dB). The agreement in those areas is about 40–75%, close to random, which suggests the receptor numbering differs between the maps and the tables. An area (NSA) is kept only if **at least 10 of its receptors could be checked and at least 85% agree**. The rule is applied the same way to both reports and doesn't use the model's results. It keeps 5 of 21 Turnpike areas and 10 of 13 Sawgrass areas.

## Results (V1, Broward)

| Set | Receptors | Bias | RMSE | r |
|---|---|---|---|---|
| Kept | 797 | +1.7 dB | 4.0 dB | 0.80 |
| Sawgrass (2022 existing, existing walls) | 511 | +1.1 | 3.9 | 0.69 |
| Turnpike (2045 build, no walls) | 286 | +2.8 | 4.2 | 0.86 |
| Dropped areas, for reference | 990 | +2.8 | 8.6 | 0.12 |

The higher Turnpike bias likely reflects the 2045 widened geometry, which the model represents with today's centerline.

## SR 429 (Orange County): independent test

The SR 429 maps have no geo-transform. On each of three map pages, receptor symbols were found by colour and matched to their labels by eye. Street junctions and road lines on the page were matched to U.S. Census TIGER road centerlines (TIGERweb), and a scale–rotation–shift transform was fitted per page. The control points fit to within about 2–8 m (worst 13 m). Distances to the highway measured on the maps differ from the model's by up to about 20 m, so treat positions as ±20 m. Two receptors in the table (2-13, 2-15) are not on the maps and were left out. The maps colour receptors by design-year impact, so the map–table check was not applied. Walls are set to `none`, since the 2018 levels predate the recommended walls.

| Set | Receptors | Bias | RMSE | r |
|---|---|---|---|---|
| SR 429, all | 66 | +4.2 dB | 4.9 dB | 0.73 |
| SR 429, beyond 125 m | 42 | +3.2 | 3.8 | 0.52 |
| SR 429, within 75 m | 8 | +7.8 | 8.2 | |
| SR 429, with Broward constant correction (−1.7 dB) | 66 | +2.5 | 3.6 | 0.73 |

The model found all 9 TNM-impacted receptors, with 33% false alarms. The bias grows toward the road. The SR 429 study modelled roadway elevations, terrain and berms, which the screening leaves out, and position errors matter most close to the road.

## Reproducing the locations

```
cd validation/scripts
python locate_receptors.py --turnpike <Turnpike NSR.pdf> --sawgrass <Sawgrass NSR.pdf>
python check_map_table_agreement.py --turnpike <Turnpike NSR.pdf> --sawgrass <Sawgrass NSR.pdf>
```
