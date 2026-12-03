"""
utils.py - helpers for the dashboard (no Streamlit inside, so it is easy to test).
"""
import difflib
import json
import re
import urllib.request
from pathlib import Path

import pandas as pd

# ----------------------------------------------------------------------------
# Number formatting in the Indian system
# ----------------------------------------------------------------------------


def inr(v) -> str:
    """Rupee amount -> ₹ Lakh Cr / ₹ Cr / ₹ L."""
    v = float(v)
    if v >= 1e12:
        return f"₹{v / 1e12:,.2f} Lakh Cr"
    if v >= 1e7:
        return f"₹{v / 1e7:,.2f} Cr"
    if v >= 1e5:
        return f"₹{v / 1e5:,.2f} L"
    return f"₹{v:,.0f}"


def num(v) -> str:
    """Plain count -> Cr / L / K."""
    v = float(v)
    if v >= 1e7:
        return f"{v / 1e7:,.2f} Cr"
    if v >= 1e5:
        return f"{v / 1e5:,.2f} L"
    if v >= 1e3:
        return f"{v / 1e3:,.1f} K"
    return f"{v:,.0f}"


def pct_change(cur, prev):
    """% change, or None when it cannot be computed."""
    if prev is None or pd.isna(prev) or prev == 0:
        return None
    return (cur / prev - 1) * 100


def period_label(pkey: int) -> str:
    return f"{pkey // 10} Q{pkey % 10}"


# ----------------------------------------------------------------------------
# GeoJSON handling
# ----------------------------------------------------------------------------

# A widely used India-states GeoJSON (property: ST_NM). If the download fails,
# download any India-states GeoJSON manually and save it as data/india_states.geojson
GEOJSON_URL = (
    "https://gist.githubusercontent.com/jbrobst/56c13bbbf9d97d187fea01ca62ea5112/"
    "raw/e388c4cae20aa53cb5090210a42ebb9b765c0a36/india_states.geojson"
)

MERGED_UT = "Dadra & Nagar Haveli & Daman & Diu"

# normalised GeoJSON name -> state name used in our clean data
ALIASES = {
    "andamanandnicobarisland": "Andaman & Nicobar Islands",
    "andamanandnicobarislands": "Andaman & Nicobar Islands",
    "dadaraandnagarhavelli": MERGED_UT,
    "dadraandnagarhaveli": MERGED_UT,
    "dadraandnagarhavelli": MERGED_UT,
    "damananddiu": MERGED_UT,
    "dadraandnagarhavelianddamananddiu": MERGED_UT,
    "nctofdelhi": "Delhi",
    "delhi": "Delhi",
    "jammuandkashmir": "Jammu & Kashmir",
    "orissa": "Odisha",
    "pondicherry": "Puducherry",
    "uttaranchal": "Uttarakhand",
}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(s).lower().replace("&", "and"))


def load_geojson_file(path: Path, url: str = GEOJSON_URL, timeout: int = 15):
    """Read the GeoJSON from disk; if missing try to download it once. Returns dict or None."""
    path = Path(path)
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=timeout) as r:
            raw = r.read().decode("utf-8")
        gj = json.loads(raw)
        path.write_text(raw, encoding="utf-8")
        return gj
    except Exception:
        return None


def geo_key_and_names(gj: dict):
    """Find which property holds the state name; return (key, [names])."""
    feats = gj.get("features", [])
    if not feats:
        return None, []
    props = feats[0].get("properties", {})
    key = next((k for k in ("ST_NM", "NAME_1", "st_nm", "STATE", "state", "NAME", "name") if k in props), None)
    if key is None:
        key = next((k for k, v in props.items() if isinstance(v, str)), None)
    names = [f["properties"].get(key) for f in feats if f.get("properties", {}).get(key)]
    return key, names


def match_state(feature_name: str, data_states):
    """Map a GeoJSON feature name to one of our state names (or None)."""
    n = norm(feature_name)
    if n in ALIASES:
        tgt = ALIASES[n]
        return tgt if tgt in data_states else None
    lookup = {norm(s): s for s in data_states}
    if n in lookup:
        return lookup[n]
    close = difflib.get_close_matches(n, list(lookup), n=1, cutoff=0.85)
    return lookup[close[0]] if close else None


def geo_frame(state_df: pd.DataFrame, value_col: str, feature_names) -> pd.DataFrame:
    """
    One row per GeoJSON feature: geo_name, label, value.
    * merged UT (Dadra & Nagar Haveli + Daman & Diu) -> both shapes get the merged value
    * if the GeoJSON has no Ladakh shape (older files), Ladakh is added into J&K
    """
    vals = state_df.set_index("state")[value_col].to_dict()
    has_ladakh_shape = any(match_state(n, vals) == "Ladakh" for n in feature_names)
    rows = []
    for n in feature_names:
        s = match_state(n, vals)
        if s is None:
            continue
        v, label = vals[s], s
        if s == "Jammu & Kashmir" and not has_ladakh_shape and "Ladakh" in vals:
            v += vals["Ladakh"]
            label = "Jammu & Kashmir (incl. Ladakh)"
        rows.append({"geo_name": n, "label": label, "value": v})
    return pd.DataFrame(rows, columns=["geo_name", "label", "value"])


# approximate state centres - only used by the fallback bubble map
CENTROIDS = {
    "Andaman & Nicobar Islands": (11.7, 92.7), "Andhra Pradesh": (15.9, 79.7),
    "Arunachal Pradesh": (28.2, 94.7), "Assam": (26.2, 92.9), "Bihar": (25.1, 85.3),
    "Chandigarh": (30.73, 76.78), "Chhattisgarh": (21.3, 81.9), MERGED_UT: (20.4, 72.9),
    "Delhi": (28.6, 77.2), "Goa": (15.3, 74.1), "Gujarat": (22.3, 71.7), "Haryana": (29.1, 76.1),
    "Himachal Pradesh": (31.9, 77.2), "Jammu & Kashmir": (33.8, 75.0), "Jharkhand": (23.6, 85.3),
    "Karnataka": (15.3, 75.7), "Kerala": (10.5, 76.3), "Ladakh": (34.2, 77.6),
    "Lakshadweep": (10.6, 72.6), "Madhya Pradesh": (23.5, 78.0), "Maharashtra": (19.5, 76.0),
    "Manipur": (24.7, 93.9), "Meghalaya": (25.5, 91.4), "Mizoram": (23.2, 92.8),
    "Nagaland": (26.1, 94.5), "Odisha": (20.5, 84.4), "Puducherry": (11.9, 79.8),
    "Punjab": (31.0, 75.4), "Rajasthan": (26.6, 74.2), "Sikkim": (27.6, 88.5),
    "Tamil Nadu": (11.0, 78.4), "Telangana": (17.9, 79.1), "Tripura": (23.8, 91.7),
    "Uttar Pradesh": (26.9, 80.9), "Uttarakhand": (30.1, 79.2), "West Bengal": (23.0, 87.9),
}
