# Smart Water Leakage Detection Using Big Data Analytics

## Project contents
- `main.py` — data cleaning, analysis, anomaly detection and chart generation
- `data/water_usage.csv` — included sample dataset
- `requirements.txt` — Python dependencies
- `outputs/` — generated result files and charts after running the program

## Run on a computer
1. Install Python 3.9 or later.
2. Open a terminal in this project folder.
3. Install packages:
   `pip install -r requirements.txt`
4. Run:
   `python main.py`

## Run on Google Colab
1. Upload this ZIP file to Google Colab and extract it, or upload `main.py` and the CSV.
2. Install dependencies in a cell:
   `!pip install pandas matplotlib`
3. Run the script from the extracted project folder:
   `%run main.py`

## Method
The program validates and cleans the dataset, calculates average water usage by zone,
uses a per-zone mean-plus-two-standard-deviations threshold to flag unusually high
usage, and combines that signal with a pressure reading below 45 psi to mark a
possible leakage event. It exports a summary, detailed results and three charts.

## Important limitation
This is a reproducible educational case-study prototype using synthetic sample data.
The alert rule is a simple demonstration, not proof of a real leak. Real deployment
requires calibrated sensor readings, domain-validated thresholds and field testing.
