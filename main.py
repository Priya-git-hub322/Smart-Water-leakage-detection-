"""
Smart Water Leakage Detection Using Big Data Analytics
Beginner-friendly case study demo using Python, pandas and matplotlib.

Run:
    python main.py

The program reads data/water_usage.csv, performs basic cleaning and analysis,
flags unusual usage/pressure readings, and saves charts and a results CSV
inside the outputs/ folder.
"""
from pathlib import Path
import sys

try:
    import pandas as pd
    import matplotlib.pyplot as plt
except ImportError as exc:
    print("A required package is missing.")
    print("Install dependencies using: pip install -r requirements.txt")
    print(f"Details: {exc}")
    sys.exit(1)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "water_usage.csv"
OUTPUT_DIR = BASE_DIR / "outputs"


def load_data(file_path: Path) -> pd.DataFrame:
    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}. Keep water_usage.csv in the data folder."
        )

    data = pd.read_csv(file_path)
    required = {"date", "zone", "water_usage_liters", "pressure_psi"}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["water_usage_liters"] = pd.to_numeric(
        data["water_usage_liters"], errors="coerce"
    )
    data["pressure_psi"] = pd.to_numeric(data["pressure_psi"], errors="coerce")

    data = data.dropna(subset=[
        "date", "zone", "water_usage_liters", "pressure_psi"
    ]).copy()
    data = data[
        (data["water_usage_liters"] >= 0) & (data["pressure_psi"] >= 0)
    ].copy()

    if data.empty:
        raise ValueError("No valid records remain after data cleaning.")

    return data.sort_values(["date", "zone"]).reset_index(drop=True)


def detect_anomalies(data: pd.DataFrame) -> pd.DataFrame:
    result = data.copy()

    # Per-zone usage threshold: mean + 2 standard deviations.
    # A pressure drop is also considered suspicious.
    zone_stats = result.groupby("zone")["water_usage_liters"].agg(["mean", "std"])
    result = result.join(zone_stats, on="zone")
    result["usage_threshold"] = result["mean"] + (2 * result["std"].fillna(0))
    result["high_usage"] = result["water_usage_liters"] > result["usage_threshold"]

    # Flag low pressure using a simple case-study threshold.
    result["low_pressure"] = result["pressure_psi"] < 45
    result["possible_leak"] = result["high_usage"] & result["low_pressure"]

    return result.drop(columns=["mean", "std"])


def create_outputs(data: pd.DataFrame, results: pd.DataFrame) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    summary = (
        data.groupby("zone", as_index=False)
        .agg(
            average_usage_liters=("water_usage_liters", "mean"),
            average_pressure_psi=("pressure_psi", "mean"),
            total_records=("zone", "size"),
        )
    )
    summary.to_csv(OUTPUT_DIR / "zone_summary.csv", index=False)
    results.to_csv(OUTPUT_DIR / "leak_detection_results.csv", index=False)

    # Chart 1: average water usage by zone
    plt.figure(figsize=(8, 5))
    plt.bar(summary["zone"], summary["average_usage_liters"])
    plt.title("Average Water Usage by Zone")
    plt.xlabel("Zone")
    plt.ylabel("Average Usage (liters)")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "average_usage_by_zone.png", dpi=150)
    plt.close()

    # Chart 2: daily usage trend
    daily = data.groupby("date", as_index=False)["water_usage_liters"].sum()
    plt.figure(figsize=(9, 5))
    plt.plot(daily["date"], daily["water_usage_liters"], marker="o")
    plt.title("Daily Total Water Usage")
    plt.xlabel("Date")
    plt.ylabel("Total Usage (liters)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "daily_water_usage.png", dpi=150)
    plt.close()

    # Chart 3: flagged possible leakage records
    flagged = results[results["possible_leak"]]
    plt.figure(figsize=(8, 5))
    if flagged.empty:
        plt.text(0.5, 0.5, "No possible leakage records detected",
                 ha="center", va="center")
        plt.axis("off")
    else:
        counts = flagged.groupby("zone").size()
        plt.bar(counts.index, counts.values)
        plt.title("Possible Leakage Alerts by Zone")
        plt.xlabel("Zone")
        plt.ylabel("Number of Alerts")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "possible_leak_alerts.png", dpi=150)
    plt.close()


def main() -> None:
    print("SMART WATER LEAKAGE DETECTION - BDA CASE STUDY")
    data = load_data(DATA_FILE)
    results = detect_anomalies(data)
    create_outputs(data, results)

    alerts = results[results["possible_leak"]]
    print(f"\nValid records analysed: {len(data)}")
    print(f"Possible leakage alerts: {len(alerts)}")
    if alerts.empty:
        print("No possible leakage patterns were detected.")
    else:
        print("\nPossible leakage records:")
        print(alerts[[
            "date", "zone", "water_usage_liters", "pressure_psi"
        ]].to_string(index=False))

    print(f"\nFiles saved in: {OUTPUT_DIR}")
    print("- zone_summary.csv")
    print("- leak_detection_results.csv")
    print("- average_usage_by_zone.png")
    print("- daily_water_usage.png")
    print("- possible_leak_alerts.png")
    print("\nNote: This is an educational anomaly-detection demo, not a certified")
    print("real-world leak detection system. Thresholds should be validated")
    print("with actual sensor data before operational use.")


if __name__ == "__main__":
    main()
