"""
visualisation.py
----------------
Plotting functions for EU modal split analysis.
Each function accepts a pre-computed DataFrame (from analysis.py)
and returns a matplotlib Figure — no side effects, easy to use in notebooks.
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import pandas as pd

# Consistent colour palette across the project
MODE_COLOURS = {
    "Passenger Car": "#E74C3C",
    "Bus & Coach":   "#3498DB",
    "Train":         "#2ECC71",
}

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 120
plt.rcParams["font.family"] = "DejaVu Sans"


def plot_latest_snapshot(snapshot: pd.DataFrame, title: str = "EU Modal Share — Latest Year") -> plt.Figure:
    """
    Horizontal stacked bar chart of modal share per country (latest available year).

    Parameters
    ----------
    snapshot : output of analysis.latest_snapshot()
    title    : chart title
    """
    pivot = snapshot.pivot_table(index="country", columns="mode", values="value", aggfunc="mean")
    pivot = pivot.sort_values("Passenger Car", ascending=True)

    fig, ax = plt.subplots(figsize=(10, max(6, len(pivot) * 0.35)))

    left = pd.Series([0.0] * len(pivot), index=pivot.index)
    for mode, colour in MODE_COLOURS.items():
        if mode in pivot.columns:
            ax.barh(pivot.index, pivot[mode], left=left, label=mode,
                    color=colour, edgecolor="white", linewidth=0.4)
            left += pivot[mode].fillna(0)

    ax.set_xlabel("Modal Share (%)", fontsize=11)
    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    ax.legend(loc="lower right", framealpha=0.9)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_xlim(0, 105)
    plt.tight_layout()
    return fig


def plot_trend(trend: pd.DataFrame, country: str) -> plt.Figure:
    """
    Line chart of modal share over time for a single country.

    Parameters
    ----------
    trend   : output of analysis.modal_trend()
    country : country code for the chart title
    """
    fig, ax = plt.subplots(figsize=(9, 5))

    for mode, colour in MODE_COLOURS.items():
        data = trend[trend["mode"] == mode]
        if data.empty:
            continue
        ax.plot(data["year"], data["value"], marker="o", linewidth=2,
                markersize=5, label=mode, color=colour)

    ax.set_title(f"Modal Share Trend — {country}", fontsize=13, fontweight="bold")
    ax.set_xlabel("Year")
    ax.set_ylabel("Modal Share (%)")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax.legend()
    plt.tight_layout()
    return fig


def plot_ranking(ranked: pd.DataFrame, mode: str) -> plt.Figure:
    """
    Horizontal bar chart ranking countries by modal share for one mode.

    Parameters
    ----------
    ranked : output of analysis.rank_countries_by_mode()
    mode   : mode label for title/colour
    """
    colour = MODE_COLOURS.get(mode, "steelblue")
    fig, ax = plt.subplots(figsize=(9, max(5, len(ranked) * 0.38)))

    bars = ax.barh(ranked["country"][::-1], ranked["value"][::-1],
                   color=colour, edgecolor="white", alpha=0.85)

    for bar, val in zip(bars, ranked["value"][::-1]):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%", va="center", fontsize=8.5)

    ax.set_xlabel("Modal Share (%)")
    ax.set_title(f"Countries Ranked by {mode} Share", fontsize=13, fontweight="bold")
    ax.set_xlim(0, ranked["value"].max() * 1.18)
    plt.tight_layout()
    return fig


def plot_shift(shifts: pd.DataFrame, mode: str) -> plt.Figure:
    """
    Diverging bar chart showing modal share change (pp) per country for one mode.

    Parameters
    ----------
    shifts : output of analysis.compute_shift()
    mode   : mode to filter and display
    """
    data = shifts[shifts["mode"] == mode].sort_values("change_pp")
    colour = MODE_COLOURS.get(mode, "steelblue")

    fig, ax = plt.subplots(figsize=(9, max(5, len(data) * 0.38)))

    colours = [colour if v >= 0 else "#BDC3C7" for v in data["change_pp"]]
    ax.barh(data["country"], data["change_pp"], color=colours, edgecolor="white")
    ax.axvline(0, color="black", linewidth=0.8, linestyle="--")

    ax.set_xlabel("Change in Modal Share (percentage points)")
    ax.set_title(f"{mode} — Modal Share Change", fontsize=13, fontweight="bold")
    plt.tight_layout()
    return fig


def plot_multi_country_comparison(df: pd.DataFrame, countries: list, mode: str) -> plt.Figure:
    """
    Overlay line chart comparing modal share trend across multiple countries.

    Parameters
    ----------
    df        : full clean DataFrame from load_data()
    countries : list of ISO country codes e.g. ['IT', 'NL', 'DE']
    mode      : one of 'Bus & Coach', 'Passenger Car', 'Train'
    """
    fig, ax = plt.subplots(figsize=(10, 5))

    for country in countries:
        data = df[(df["country"] == country) & (df["mode"] == mode)].sort_values("year")
        if data.empty:
            continue
        ax.plot(data["year"], data["value"], marker="o", linewidth=2,
                markersize=4, label=country)

    ax.set_title(f"{mode} Modal Share — Country Comparison", fontsize=13, fontweight="bold")
    ax.set_xlabel("Year")
    ax.set_ylabel("Modal Share (%)")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax.legend(title="Country", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.tight_layout()
    return fig
