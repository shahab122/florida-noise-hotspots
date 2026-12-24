# Changelog

## 1.0.0 (2026-12-23)
First release.
- County screening notebook (`florida_noise_hotspots.ipynb`): FDOT traffic, statewide parcels, TNM-based
  line-source model with row shielding and existing walls, DBSCAN hotspots, FDOT Chapter 18 barrier screening
  (roadside and shoulder walls), Monte Carlo ranking, FDOT-inventory check, validation against noise studies,
  imagery check list.
- One-click runner (`run_all_counties.ipynb`) with mobile home density sensitivity.
- Validation set of 863 receptors: 797 from two Broward FDOT noise studies and 66 from the SR 429 study in Orange County
  (independent test), with the scripts and transforms that located them.

### Known limitations, planned for 1.1
- Validation covers Broward and Orange (SR 429), not Escambia. SR 429 positions are uncertain by up to about 20 m.
- Four small Broward parcel tiles (near 25.973 N, 80.229 W) could not be downloaded.
- Multi-unit buildings are assessed at ground level; mid- and high-rise buildings are flagged, not assessed.
- Shoulder-wall offset (half the lanes plus 6 m) is this study's assumption.
