"""Find each receptor label on the map pages and its drawn circle; convert to UTM 17N.

Labels are matched to circles 6-11 pt wide within 14 pt of either end of the label, closest pairs
first, one circle per label. Labels without a circle keep the label's own position (how = label)."""
import warnings; warnings.filterwarnings("ignore")
import pymupdf as fitz, pypdf, re, numpy as np, pandas as pd
from georef import page_transform, to_xy
LAB = re.compile(r"(?<![A-Z])([RN]?)([A-Z]{2}\d{2}-\d{3}[A-Za-z]?(?:\.\d)?)")
def run(path, pages, report, maxd=14):
    r = pypdf.PdfReader(path); d = fitz.open(path); rows = []
    for pno in pages:
        o = r.pages[pno - 1].get_object()
        if "/VP" not in o: continue
        vps = page_transform(o); pg = d[pno - 1]; H = pg.mediabox.height
        C = np.array([((dr["rect"].x0 + dr["rect"].x1)/2, (dr["rect"].y0 + dr["rect"].y1)/2) for dr in pg.get_drawings()
              if 6 <= dr["rect"].width <= 11 and 6 <= dr["rect"].height <= 11 and abs(dr["rect"].width - dr["rect"].height) < 1.2
              and any(it[0] == "c" for it in dr["items"])]).reshape(-1, 2)
        labs = []
        for b in pg.get_text("rawdict")["blocks"]:
            for l in b.get("lines", []):
                chars = [c for s in l["spans"] for c in s["chars"]]
                t = "".join(c["c"] for c in chars)
                for m in LAB.finditer(t.replace(" ", "")):
                    if " " in t: continue
                    c0, c1 = chars[m.start()], chars[m.end() - 1]
                    start = np.array(c0["origin"]); end = np.array(c1["origin"]) + np.array(l["dir"]) * (c1["bbox"][2] - c1["bbox"][0] if abs(l["dir"][0]) > .5 else c1["bbox"][3] - c1["bbox"][1])
                    labs.append(((m.group(1) or "R") + m.group(2), start, end))
        # distance from each label (either end) to each circle; assign greedily, closest pairs first, one circle per label
        pairs = []
        for i, (_, s, e) in enumerate(labs):
            if len(C):
                dd = np.minimum(np.hypot(*(C - s).T), np.hypot(*(C - e).T))
                for k in np.where(dd < maxd)[0]: pairs.append((dd[k], i, k))
        used_l, used_c, got = set(), set(), {}
        for dd, i, k in sorted(pairs):
            if i in used_l or k in used_c: continue
            used_l.add(i); used_c.add(k); got[i] = (k, dd)
        for i, (rid, s, e) in enumerate(labs):
            if i in got: (k, dd) = got[i]; px, py, how = C[k, 0], C[k, 1], "circle"
            else: px, py, how, dd = s[0], s[1], "label", np.nan
            E, N = to_xy(vps, px, H - py)
            rows.append(dict(report=report, rec=rid, page=pno, how=how, snap_pt=round(float(dd), 1) if dd == dd else None, E=E, N=N))
    df = pd.DataFrame(rows)
    print(report, f"{len(df)} labels, {df.rec.nunique()} receptors; matched to a circle: {(df.how=='circle').mean():.0%}")
    return df
if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Locate noise-study receptors on the reports' geo-referenced aerials")
    ap.add_argument("--turnpike", required=True, help="Turnpike I-595 to Wiles Rd draft Noise Study Report (PDF)")
    ap.add_argument("--sawgrass", required=True, help="Sawgrass Expressway draft Noise Study Report (PDF)")
    ap.add_argument("--out", default="receptor_locations_geopdf.csv")
    a = ap.parse_args()
    t = run(a.turnpike, range(106, 131), "tpk_i595_wiles_2023")   # aerial map pages
    s = run(a.sawgrass, range(77, 93), "sawgrass_tpk_2024")
    pd.concat([t, s]).to_csv(a.out, index=False)
