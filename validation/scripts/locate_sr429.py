"""Convert SR 429 receptor positions on the report maps (page pixels) to lon/lat.

The SR 429 maps carry no geo-transform. Each page (D1-2, D2-7, D3-3) was georeferenced by
matching street junctions and road lines to U.S. Census TIGER road centerlines and fitting a
scale-rotation-shift transform to UTM 17N. The fitted transforms and their control points are
in ../sr429/page_transforms.json; receptor pixels are in ../sr429/sr429_receptors_located.csv.

    python locate_sr429.py
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from pyproj import Transformer

HERE = Path(__file__).resolve().parent / ".." / "sr429"
T = json.load(open(HERE / "page_transforms.json"))
r = pd.read_csv(HERE / "sr429_receptors_located.csv")
to_ll = Transformer.from_crs(32617, 4326, always_xy=True)
out = []
for pg, g in r.groupby("page"):
    p = T["pages"][pg]; a = p["a_re"] + 1j * p["a_im"]; b = p["b_re"] + 1j * p["b_im"]
    w = a * (g.page_px_x.values - 1j * g.page_px_y.values) + b
    lon, lat = to_ll.transform(w.real, w.imag)
    out.append(g.assign(lon_check=np.round(lon, 6), lat_check=np.round(lat, 6)))
out = pd.concat(out)
d = np.hypot((out.lon - out.lon_check) * 97800, (out.lat - out.lat_check) * 111000)
print(f"{len(out)} receptors; largest difference from the published coordinates: {d.max():.2f} m")
