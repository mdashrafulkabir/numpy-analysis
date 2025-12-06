import os
from datetime import datetime
from dateutil.relativedelta import relativedelta
from pydriller import Repository
import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.tsa.seasonal import seasonal_decompose
RAW_DATA_FILE = 'raw_data.csv'

# Constants
REPO_URL = 'https://github.com/numpy/numpy.git'
LOCAL_REPO_PATH = 'numpy_repo'
DATA_FOLDER = 'data'
PLOTS_FOLDER = 'plots'
CLEANED_DATA_FILE = os.path.join(DATA_FOLDER, 'cleaned_data.csv')

# Create folders if not exist
os.makedirs(DATA_FOLDER, exist_ok=True)
os.makedirs(PLOTS_FOLDER, exist_ok=True)

# Function to clone repo if not exists
def clone_repo():
    if not os.path.exists(LOCAL_REPO_PATH):
        os.system(f'git clone {REPO_URL} {LOCAL_REPO_PATH}')
    return LOCAL_REPO_PATH

# Extract data using PyDriller
def extract_data():
    repo_path = clone_repo()
    commits = []
    for commit in Repository(repo_path, num_workers=4).traverse_commits():
        added = 0
        removed = 0
        for mod in commit.modified_files:
            added += mod.added_lines
            removed += mod.deleted_lines
        commits.append({
            'date': commit.committer_date,
            'added': added,
            'removed': removed,
            'churn': added + removed
        })
    df = pd.DataFrame(commits)
    df['date'] = pd.to_datetime(df['date'],utc=True)
    return df

# Clean and aggregate to monthly
def clean_and_aggregate(df):
    df.set_index('date', inplace=True)
    monthly = df.resample('ME').agg({
        'added': 'sum',
        'removed': 'sum',
        'churn': 'sum'
    })
    monthly['commits'] = df.resample('ME').size()
    monthly.reset_index(inplace=True)
    monthly['month'] = monthly['date'].dt.to_period('M')
    return monthly

# Generate visualizations
def generate_visualizations(df):
    # 1. Time series: Monthly commit counts
    plt.figure(figsize=(12, 6))
    plt.plot(df['date'], df['commits'], label='Commits')
    plt.title('Monthly Commit Counts Over Time')
    plt.xlabel('Date')
    plt.ylabel('Number of Commits')
    plt.grid(True)
    plt.savefig(os.path.join(PLOTS_FOLDER, 'time_series_commits.png'))
    plt.close()

    # 2. Time series: Monthly code churn
    plt.figure(figsize=(12, 6))
    plt.plot(df['date'], df['churn'], label='Churn (Added + Removed)', color='orange')
    plt.title('Monthly Code Churn Over Time')
    plt.xlabel('Date')
    plt.ylabel('Lines Churned')
    plt.grid(True)
    plt.savefig(os.path.join(PLOTS_FOLDER, 'time_series_churn.png'))
    plt.close()

    # 3. Distribution: Histogram of monthly commit counts
    plt.figure(figsize=(10, 5))
    plt.hist(df['commits'], bins=20, color='skyblue')
    plt.title('Distribution of Monthly Commit Counts')
    plt.xlabel('Commits per Month')
    plt.ylabel('Frequency')
    plt.savefig(os.path.join(PLOTS_FOLDER, 'distribution_commits.png'))
    plt.close()

    # 4. Advanced: Seasonal decomposition of commit counts (trend, seasonal, residual)
    df.set_index('date', inplace=True)
    decomposition = seasonal_decompose(df['commits'], model='additive', period=12)  # Yearly seasonality
    fig = decomposition.plot()
    fig.set_size_inches(12, 8)
    plt.savefig(os.path.join(PLOTS_FOLDER, 'advanced_decomposition.png'))
    plt.close()

# Main execution
if __name__ == '__main__':
    if os.path.exists(RAW_DATA_FILE):
        raw_df = pd.read_csv(RAW_DATA_FILE, parse_dates=['date'])
    else:
        raw_df = extract_data()
        raw_df.to_csv(RAW_DATA_FILE, index=False)
    cleaned_df = clean_and_aggregate(raw_df)
    cleaned_df.to_csv(CLEANED_DATA_FILE, index=False)
    generate_visualizations(cleaned_df)
    print('Analysis complete. Check data/ and plots/ folders.')