"""
data_loader.py
--------------
Fetches EU modal split of inland passenger transport from the Eurostat API.
Dataset: tran_hv_psmod
API docs: https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access
"""

import requests
import pandas as pd

# Eurostat public JSON API endpoint
EUROSTAT_API = (
    "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
    "tran_hv_psmod?format=JSON&lang=EN"
)

# Human-readable labels for vehicle/mode codes
MODE_LABELS = {
    "BUS_TOT": "Bus & Coach",
    "CAR":     "Passenger Car",
    "TRN":     "Train",
}

# EU countries we care about (ISO 2-letter codes)
EU_COUNTRIES = [
    "AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "EL", "ES",
    "FI", "FR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT",
    "NL", "PL", "PT", "RO", "SE", "SI", "SK",
]


def fetch_raw_data() -> dict:
    """
    Fetch raw JSON from the Eurostat API.
    Returns the parsed JSON dict.
    Raises requests.HTTPError on failure.
    """
    response = requests.get(EUROSTAT_API, timeout=30)
    response.raise_for_status()
    return response.json()


def parse_to_dataframe(raw: dict) -> pd.DataFrame:
    """
    Parse the Eurostat JSON-stat response into a tidy DataFrame.

    Columns: year, country, mode, value (% modal share)
    """
    dims   = raw["dimension"]
    values = raw["value"]
    size   = raw["size"]

    # Extract dimension indices
    years    = list(dims["time"]["category"]["index"].keys())
    geos     = list(dims["geo"]["category"]["index"].keys())
    vehicles = list(dims["vehicle"]["category"]["index"].keys())

    n_time = size[raw["id"].index("time")]
    n_geo  = size[raw["id"].index("geo")]
    n_veh  = size[raw["id"].index("vehicle")]

    rows = []
    for t_i, year in enumerate(years):
        for g_i, geo in enumerate(geos):
            for v_i, veh in enumerate(vehicles):
                idx = t_i * (n_geo * n_veh) + g_i * n_veh + v_i
                val = values.get(str(idx))
                if val is not None:
                    rows.append({
                        "year":    int(year),
                        "country": geo,
                        "mode":    veh,
                        "value":   float(val),
                    })

    df = pd.DataFrame(rows)
    return df


def load_data() -> pd.DataFrame:
    """
    Full pipeline: fetch → parse → clean → label.
    Returns a clean DataFrame ready for analysis.
    """
    raw = fetch_raw_data()
    df  = parse_to_dataframe(raw)

    # Keep only EU countries and known modes
    df = df[df["country"].isin(EU_COUNTRIES)]
    df = df[df["mode"].isin(MODE_LABELS.keys())]

    # Apply human-readable mode labels
    df["mode"] = df["mode"].map(MODE_LABELS)

    # Sort
    df = df.sort_values(["country", "year", "mode"]).reset_index(drop=True)

    return df
