"""
main.py
-------
Entry point for the EU Urban Mobility Analysis project.
Runs the full pipeline: fetch data → analyse → save charts.

Usage:
    python main.py

Outputs are saved to the outputs/ directory.
"""

import os
import sys

# Allow running from project root
sys.path.insert(0, os.path.dirname(__file__))

from src.data_loader import load_data
from src import analysis, visualisation

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "outputs")

# Countries relevant to Sharvari's project experience
FOCUS_COUNTRIES = ["IT", "NL", "IE", "DE", "FR", "ES", "BE", "AT"]

START_YEAR = 2010
END_YEAR   = 2022  # adjust if newer data available


def save(fig, name: str):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, f"{name}.png")
    fig.savefig(path, bbox_inches="tight", dpi=150)
    print(f"  Saved → {path}")


def main():
    print("=" * 50)
    print("  EU Urban Mobility — Modal Split Analysis")
    print("=" * 50)

    # 1. Load data
    print("\n[1/5] Fetching data from Eurostat API...")
    df = load_data()
    print(f"      {len(df):,} rows | {df['country'].nunique()} countries | "
          f"{df['year'].min()}–{df['year'].max()}")

    # 2. Summary stats
    print("\n[2/5] Summary statistics:")
    stats = analysis.summary_stats(df)
    print(stats.to_string(index=False))

    # 3. Latest snapshot chart
    print("\n[3/5] Generating charts...")
    snapshot = analysis.latest_snapshot(df)
    save(visualisation.plot_latest_snapshot(snapshot), "01_latest_modal_share")

    # 4. Trend for Italy (Sharvari's base country)
    trend_it = analysis.modal_trend(df, "IT")
    save(visualisation.plot_trend(trend_it, "Italy"), "02_italy_trend")

    # 5. Country comparison for Train mode
    save(
        visualisation.plot_multi_country_comparison(df, FOCUS_COUNTRIES, "Train"),
        "03_train_comparison"
    )

    # 6. Who improved most on Train modal share?
    print("\n[4/5] Top improvers — Train modal share:")
    improvers = analysis.top_improvers(df, "Train", START_YEAR, END_YEAR, n=5)
    print(improvers[["country", "value_start", "value_end", "change_pp"]].to_string(index=True))

    # 7. Shift chart for Car
    shifts = analysis.compute_shift(df, START_YEAR, END_YEAR)
    save(visualisation.plot_shift(shifts, "Passenger Car"), "04_car_modal_shift")

    # 8. Rankings
    ranked_train = analysis.rank_countries_by_mode(df, "Train")
    save(visualisation.plot_ranking(ranked_train, "Train"), "05_train_ranking")

    print("\n[5/5] Done. Charts saved to outputs/")
    print("=" * 50)


if __name__ == "__main__":
    main()
