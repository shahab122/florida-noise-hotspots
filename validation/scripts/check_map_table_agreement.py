"""Check whether each report's maps and tables agree, area by area (NSA).

The maps colour each receptor circle by impact (green or red = impacted, blue or black = not).
For every receptor located on a circle, the map's impact is compared with the Yes/No in the
report's Appendix B-1 table. Areas agreeing on fewer than 85% of receptors were dropped
from the validation set (see validation/README.md)."""
import warnings; warnings.filterwarnings("ignore")
import argparse, numpy as np, pandas as pd, pymupdf as fitz, pypdf
from georef import page_transform, to_xy

def colour(c):
    if c[1] > .6 and c[0] < .5: return "green"
    if c[0] > .6 and c[1] < .4: return "red"
    if c[2] > .6 and c[0] < .4: return "blue"
    return "black" if max(c) < .3 else "other"

def check(pdf, pages, key, sheet, locations, extracts):
    d, r = fitz.open(pdf), pypdf.PdfReader(pdf)
    loc = pd.read_csv(locations)
    loc = loc[(loc.report == key) & (loc.how == "circle")].dropna(subset=["E", "N"])
    rows = []
    for pno in pages:
        pg = d[pno - 1]; H = pg.mediabox.height; vps = page_transform(r.pages[pno - 1].get_object())
        circ = []
        for dr in pg.get_drawings():
            R = dr["rect"]
            if 6 <= R.width <= 11 and abs(R.width - R.height) < 1.2 and any(i[0] == "c" for i in dr["items"]) and dr.get("color"):
                E, N = to_xy(vps, (R.x0 + R.x1) / 2, H - (R.y0 + R.y1) / 2); circ.append((E, N, colour(dr["color"])))
        C = pd.DataFrame(circ, columns=["E", "N", "col"]).dropna()
        for _, q in loc[loc.page == pno].iterrows():
            if C.empty: continue
            k = np.hypot(C.E - q.E, C.N - q.N).idxmin(); rows.append(dict(rec=q.rec, col=C.col[k]))
    m = pd.DataFrame(rows).drop_duplicates("rec")
    t = pd.read_excel(extracts, sheet_name=sheet)
    base = lambda s: s.str.replace(r"[A-Za-z]$|\.\d$", "", regex=True)
    imp = t.assign(b=base(t.rec)).groupby("b").imp.agg(lambda s: (s == "Yes").any())
    m["map_impacted"] = m.col.isin(["green", "red"]); m["table_impacted"] = base(m.rec).map(imp)
    m = m.dropna(subset=["table_impacted"]); m["nsa"] = m.rec.str[1:5]
    m["agree"] = m.map_impacted == m.table_impacted.astype(bool)
    return m.groupby("nsa").agree.agg(["size", "mean"]).rename(columns={"size": "receptors", "mean": "agreement"}).round(2)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--turnpike", required=True); ap.add_argument("--sawgrass", required=True)
    ap.add_argument("--locations", default="receptor_locations_geopdf.csv")
    ap.add_argument("--extracts", default="../noise_study_extracts.xlsx")
    a = ap.parse_args()
    out = pd.concat({"Turnpike": check(a.turnpike, range(106, 131), "tpk_i595_wiles_2023", "turnpike_595_wiles", a.locations, a.extracts),
                     "Sawgrass": check(a.sawgrass, range(77, 93), "sawgrass_tpk_2024", "sawgrass", a.locations, a.extracts)})
    out.to_csv("map_table_agreement.csv"); print(out.to_string())
