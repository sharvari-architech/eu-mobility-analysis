"""
analysis.py
-----------
Analysis functions for EU modal split data.
Each function takes a clean DataFrame (from data_loader.load_data())
and returns a transformed DataFrame ready for plotting or reporting.
"""

import pandas as pd


def latest_snapshot(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return modal share for each country at the most recent available year.
    Each country may have a different latest year — we take the max per country.
    """
    latest_year_per_country = df.groupby("country")["year"].max().reset_index()
    latest_year_per_country.columns = ["country", "latest_year"]

    merged = df.merge(latest_year_per_country, on="country")
    snapshot = merged[merged["year"] == merged["latest_year"]].copy()
    snapshot = snapshot.drop(columns="latest_year")

    return snapshot.sort_values(["country", "mode"])


def modal_trend(df: pd.DataFrame, country: str) -> pd.DataFrame:
    """
    Return year-by-year modal share trend for a single country.

    Parameters
    ----------
    df      : clean DataFrame from load_data()
    country : ISO 2-letter country code e.g. 'IT', 'NL', 'DE'
    """
    trend = df[df["country"] == country].copy()
    trend = trend.sort_values(["year", "mode"]).reset_index(drop=True)
    return trend


def rank_countries_by_mode(df: pd.DataFrame, mode: str, year: int = None) -> pd.DataFrame:
    """
    Rank all countries by modal share for a given transport mode.

    Parameters
    ----------
    df   : clean DataFrame
    mode : one of 'Bus & Coach', 'Passenger Car', 'Train'
    year : specific year; if None, uses the latest available per country
    """
    if year is None:
        snapshot = latest_snapshot(df)
    else:
        snapshot = df[df["year"] == year]

    ranked = (
        snapshot[snapshot["mode"] == mode]
        .copy()
        [["country", "year", "mode", "value"]]
        .sort_values("value", ascending=False)
        .reset_index(drop=True)
    )
    ranked.index += 1  # rank from 1
    return ranked


def compute_shift(df: pd.DataFrame, start_year: int, end_year: int) -> pd.DataFrame:
    """
    Compute the percentage point change in modal share between two years,
    for each country and mode. Positive = mode grew, negative = mode declined.

    Parameters
    ----------
    df         : clean DataFrame
    start_year : e.g. 2010
    end_year   : e.g. 2022
    """
    start = df[df["year"] == start_year][["country", "mode", "value"]].rename(
        columns={"value": "value_start"}
    )
    end = df[df["year"] == end_year][["country", "mode", "value"]].rename(
        columns={"value": "value_end"}
    )

    merged = start.merge(end, on=["country", "mode"])
    merged["change_pp"] = (merged["value_end"] - merged["value_start"]).round(2)
    merged = merged.sort_values(["mode", "change_pp"], ascending=[True, False])

    return merged.reset_index(drop=True)


def top_improvers(df: pd.DataFrame, mode: str, start_year: int, end_year: int,
                  n: int = 5) -> pd.DataFrame:
    """
    Return the top N countries that improved the most (or declined least)
    in a given transport mode between start and end year.

    Parameters
    ----------
    df         : clean DataFrame
    mode       : 'Bus & Coach', 'Passenger Car', 'Train'
    start_year : int
    end_year   : int
    n          : number of top countries to return
    """
    shifts = compute_shift(df, start_year, end_year)
    mode_shifts = shifts[shifts["mode"] == mode].copy()

    top = mode_shifts.nlargest(n, "change_pp").reset_index(drop=True)
    top.index += 1
    return top


def summary_stats(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return summary statistics (mean, min, max modal share) per mode,
    across all countries and years.
    """
    stats = (
        df.groupby("mode")["value"]
        .agg(mean="mean", median="median", min="min", max="max", std="std")
        .round(2)
        .reset_index()
    )
    return stats
