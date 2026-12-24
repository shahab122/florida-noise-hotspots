# Data sources, criteria and assumptions

## Data services (queried live by section 2, then cached)

| Data | Service | Fields used |
|---|---|---|
| Traffic: AADT, truck share, K and D factors | FDOT Transportation Data and Analytics, Truck Volume layer (`services1.arcgis.com/O1JpcwDW8sjYuddV`) | AADT, T-factor, K, D, ROADWAY, year |
| Posted speed | FDOT Maximum Speed Limit layer (same host) | speed |
| Lanes | FDOT Number of Lanes layer (same host) | left + right lanes |
| Homes | Florida Statewide Cadastral, Florida Department of Revenue (`services9.arcgis.com/Gh9awoU677aKree0`) | DOR use code, number of residential units, parcel outline. Owner names are not downloaded. |
| Existing and recommended noise barriers | FDOT barrier inventory, Florida Geographic Data Library, UF GeoPlan Center (`sagittarius.at.geoplan.ufl.edu`, FDOT_various/MapServer/4) | barrier status, geometry |

The traffic year is whatever FDOT publishes at run time (2025 for the V1 runs, December 2026).

## Criteria (FDOT)

| Criterion | Value | Source |
|---|---|---|
| Noise impact (residential, Activity Category B) | approaches 67 dB(A), i.e. ≥ 66 dB(A) | FDOT PD&E Manual, Part 2, Chapter 18, Highway Traffic Noise (effective July 31, 2024) |
| Feasibility | ≥ 5 dB(A) reduction at ≥ 2 impacted receptors | same |
| Noise reduction design goal | 7 dB(A) at ≥ 1 benefited receptor | same |
| Cost reasonableness | ≤ $64,000 per benefited receptor (FDOT 2024 limit) | same; FDOT Office of Environmental Management, Highway Traffic Noise page |
| Unit cost | $40 per square foot of wall | same |
| Roadside wall height | up to 22 ft (ground mounted) | FDOT design standards for noise walls |
| Shoulder wall height | 10, 12 or 14 ft | FDOT Standard Plans Index 521-511, Concrete Barrier/Noise Wall (14'-0") |

Values were checked in December 2026. Recheck them if FDOT issues a newer Chapter 18.

## Assumptions of this study (not FDOT values)

| Setting | Value | Why |
|---|---|---|
| Roadside wall offset | 22–45 m from centerline | typical limited-access right-of-way edge |
| Shoulder wall offset | lanes/2 × 3.66 m + 6 m | outside shoulder plus half the median |
| Mobile home park density where unit count is missing | 8 units/acre (sensitivity 5–12) | typical Florida park density |
| Multi-unit building | ≥ 2 units and (≥ 10 units at a point or parcel > 1 acre) | |
| Mid- or high-rise flag | ≥ 50 units and ≥ 80 units/acre | walls rarely help upper floors |
| Monte Carlo | model SD 2.5 dB, traffic CV 0.10, 500 draws | |
| DBSCAN | eps 150 m, weighted by housing units | |

## Validation data

Taken from published FDOT noise study reports. See `validation/README.md` for the reports, the pages used, and how the receptors were located and filtered.
