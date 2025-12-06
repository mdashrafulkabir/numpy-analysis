# NumPy Repository Insight Analysis

## Objective
This project analyzes the GitHub repository numpy/numpy to answer RQ1: How does development activity evolve over time? We examine monthly commit counts and code churn, identifying trends and spikes.

## Setup
1. Install dependencies: `pip install pydriller pandas matplotlib statsmodels`
2. Run `python analysis.py`
   - Clones the repo if needed (may take time for large repo).
   - Extracts and cleans data into data/cleaned_data.csv (columns: date, added, removed, churn, commits, month).
   - Generates visualizations in plots/.

## Reproducibility
- The code is self-contained and runs on any machine with Git and Python.
- Data extraction uses PyDriller to traverse commits deterministically.
- Visualizations are saved as PNGs for easy viewing.

## Files
- analysis.py: Main script.
- data/cleaned_data.csv: Cleaned monthly aggregates.
- plots/: Contains time_series_commits.png, time_series_churn.png, distribution_commits.png, advanced_decomposition.png.

For reflection, see reflection.pdf.