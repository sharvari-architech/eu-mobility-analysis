# EU Urban Mobility — Modal Split Analysis

Analysis of how Europeans travel — tracking the shift between car, train, and bus across EU countries using official Eurostat data.

**Dataset:** [tran_hv_psmod](https://ec.europa.eu/eurostat/databrowser/product/view/TRAN_HV_PSMOD) — Modal split of inland passenger transport  
**Source:** Eurostat public API (no sign-up, no download required)

---

## Run in Google Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/YOUR_USERNAME/eu-mobility-analysis/blob/main/notebooks/eu_mobility_analysis.ipynb)

---

## Project Structure

```
eu-mobility-analysis/
│
├── src/
│   ├── data_loader.py      # Fetches & parses Eurostat API data
│   ├── analysis.py         # Analysis functions (trends, rankings, shifts)
│   └── visualisation.py    # Plotting functions (returns matplotlib Figures)
│
├── notebooks/
│   └── eu_mobility_analysis.ipynb   # Interactive notebook (Colab-ready)
│
├── outputs/                # Saved charts (auto-created on run)
├── main.py                 # CLI entry point — runs full pipeline
└── README.md
```

---

## Run Locally

```bash
git clone https://github.com/YOUR_USERNAME/eu-mobility-analysis.git
cd eu-mobility-analysis
pip install requests pandas matplotlib seaborn
python main.py
```

Charts are saved to `outputs/`.

---

## What It Analyses

| Analysis | Function |
|----------|----------|
| Latest modal share per country | `analysis.latest_snapshot()` |
| Trend over time for one country | `analysis.modal_trend()` |
| Country rankings by mode | `analysis.rank_countries_by_mode()` |
| Modal share shift between years | `analysis.compute_shift()` |
| Top improving countries | `analysis.top_improvers()` |

---

## Tools

Python · pandas · matplotlib · seaborn · Eurostat REST API

---

*Built by Sharvari Kelkar — urban design & data analytics portfolio project*
