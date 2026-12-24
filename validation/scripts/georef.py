"""Geo-referencing for FDOT GeoPDF map pages.

Reads each page's /VP viewport (GPTS lat/lon, LPTS normalised page points) and fits an affine
transform to UTM 17N (EPSG:26917). Residuals on the Turnpike and Sawgrass reports are about 0.4 m."""
import numpy as np
from pyproj import Transformer
to_utm = Transformer.from_crs(4326, 26917, always_xy=True); to_ll = Transformer.from_crs(26917, 4326, always_xy=True)
def page_transform(o):
    vps = []
    for v in o["/VP"]:
        v = v.get_object(); m = v["/Measure"].get_object()
        bb = [float(x) for x in v["/BBox"]]; L = np.array([float(x) for x in m["/LPTS"]]).reshape(-1, 2)
        G = np.array([float(x) for x in m["/GPTS"]]).reshape(-1, 2)              # lat, lon pairs
        E, N = to_utm.transform(G[:, 1], G[:, 0])
        A = np.c_[L, np.ones(len(L))]; cx = np.linalg.lstsq(A, E, rcond=None)[0]; cy = np.linalg.lstsq(A, N, rcond=None)[0]
        resid = np.hypot(A @ cx - E, A @ cy - N).max()
        vps.append((bb, cx, cy, resid))
    return vps
def to_xy(vps, x, y):
    for bb, cx, cy, _ in vps:
        x0, y0, x1, y1 = bb
        u, v = (x - x0) / (x1 - x0), (y - y0) / (y1 - y0)
        if -0.01 <= u <= 1.01 and -0.01 <= v <= 1.01:
            return cx @ [u, v, 1], cy @ [u, v, 1]
    return np.nan, np.nan
