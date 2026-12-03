#REQUIRED LIBRARIES
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path

#DEFINE PROJECT PATHS
BASE_DIR = Path(__file__).resolve().parents[1]

RAW_FILE = BASE_DIR / "data" / "raw" / "lab_usage_connectivity_raw.csv"

PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"
FIGURES_DIR = BASE_DIR / "figures"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

#LOAD DATASET
df = pd.read_csv(RAW_FILE)

#INITIAL DATA INSPECTION
print("\nDATASET INFORMATION")
print("=" * 50)

print(df.info())

print("\nDATASET DIMENSIONS")
print(df.shape)

print("\nCOLUMN NAMES")
print(df.columns.tolist())

print("\nFIRST FIVE RECORDS")
print(df.head())

print("\nLAST FIVE RECORDS")
print(df.tail())

# 4. MISSING VALUES

print("\nMISSING VALUES")
print(df.isnull().sum())

#DUPLICATE RECORDS
print("\nDUPLICATE RECORDS")
print(df.duplicated().sum())

# STATISTICAL SUMMARY
print("\nSTATISTICAL SUMMARY")
print(df.describe(include="all"))


# EXPORT INITIAL INSPECTION
df.head(20).to_csv(
    PROCESSED_DIR / "initial_dataset_preview.csv",
    index=False
)

print("\nINITIAL DATA INSPECTION COMPLETED")

#CONERTING TIMESTAMP TO DATETIME
df["Timestamp"] = pd.to_datetime(
    df["Timestamp"],
    errors="coerce"
)

print("\nUPDATED DATA TYPES")
print(df.dtypes)

print("\nINVALID TIMESTAMPS")
print(df["Timestamp"].isna().sum())

#ANALYSE DUPLICATE TIMESTAMPS
duplicate_timestamps = df[
    df.duplicated(
        subset=["Timestamp"],
        keep=False
    )
].sort_values("Timestamp")

print("\nREPEATED TIMESTAMPS")
print(duplicate_timestamps)

print("\nNUMBER OF REPEATED TIMESTAMP RECORDS")
print(len(duplicate_timestamps))

#ANALYSING MISSING VALUES
missing_records = df[
    df["Computers_In_Use"].isna() |
    df["Connectivity_Status"].isna()
]

print("\nRECORDS WITH MISSING UTILISATION OR CONNECTIVITY")
print(missing_records)

print("\nMISSING VALUE OVERLAP")
print(
    pd.crosstab(
        df["Computers_In_Use"].isna(),
        df["Connectivity_Status"].isna()
    )
)

#VALIDATING NUMERICAL AND CATEGORY VALUES
print("\nCOMPUTER USAGE RANGE")
print(df["Computers_In_Use"].describe())

print("\nUNIQUE CONNECTIVITY STATUSES")
print(df["Connectivity_Status"].unique())

print("\nUNIQUE POWER STATUSES")
print(df["Power_Status"].unique())

print("\nUNIQUE LESSON TYPES")
print(df["Lesson_Type"].unique())

# Check computer usage outside the permitted range
invalid_usage = df[
    (df["Computers_In_Use"] < 0) |
    (df["Computers_In_Use"] > df["Available_Computers"])
]

print("\nINVALID COMPUTER USAGE RECORDS")
print(invalid_usage)

# Check negative outage durations
negative_outages = df[
    df["Outage_Duration_Minutes"] < 0
]

print("\nNEGATIVE OUTAGE DURATIONS")
print(negative_outages)

#CREATING CLEAN/WORKING DATASET
clean_df = df.copy()

# Remove records with invalid timestamps only
clean_df = clean_df.dropna(
    subset=["Timestamp"]
)

# Sort chronologically
clean_df = clean_df.sort_values(
    "Timestamp"
).reset_index(drop=True)

print("\nPREPARED DATASET DIMENSIONS")
print(clean_df.shape)

print("\nREMAINING MISSING VALUES")
print(clean_df.isnull().sum())

print("\nDATASET CHRONOLOGICAL ORDER")
print(clean_df["Timestamp"].is_monotonic_increasing)

#RECORDS SHARING SAME TIMESTAMP
duplicate_timestamps = clean_df[
    clean_df.duplicated(subset=["Timestamp"], keep=False)
].sort_values("Timestamp")

print("\nREPEATED TIMESTAMP RECORDS")
print(duplicate_timestamps.to_string(index=False))

print("\nNUMBER OF RECORDS WITH REPEATED TIMESTAMPS")
print(len(duplicate_timestamps))

#MISSING RECORDS
missing_records = clean_df[
    clean_df["Computers_In_Use"].isna()
    | clean_df["Connectivity_Status"].isna()
]

print("\nRECORDS WITH MISSING VALUES")
print(missing_records.to_string(index=False))

#AGGREGATING RECORDS
# Aggregate records to one observation per timestamp
hourly_df = (
    clean_df.groupby("Timestamp", as_index=False)
    .agg(
        Computers_In_Use=("Computers_In_Use", "mean"),
        Available_Computers=("Available_Computers", "max"),
        Connectivity_Status=("Connectivity_Status", "first"),
        Connectivity_Incidents=("Connectivity_Incidents", "max"),
        Outage_Duration_Minutes=("Outage_Duration_Minutes", "max"),
        Power_Status=("Power_Status", "first"),
        Lesson_Type=("Lesson_Type", "first")
    )
)

# Create time-based analytical features
hourly_df["Date"] = hourly_df["Timestamp"].dt.date
hourly_df["Hour"] = hourly_df["Timestamp"].dt.hour
hourly_df["Day_Name"] = hourly_df["Timestamp"].dt.day_name()
hourly_df["Day_Of_Week"] = hourly_df["Timestamp"].dt.day_of_week
hourly_df["Month"] = hourly_df["Timestamp"].dt.to_period("M").astype(str)

# Verify the aggregated dataset
print("\nAGGREGATED DATASET DIMENSIONS")
print(hourly_df.shape)

print("\nREPEATED TIMESTAMPS REMAINING")
print(hourly_df["Timestamp"].duplicated().sum())

print("\nMISSING VALUES AFTER AGGREGATION")
print(hourly_df.isnull().sum())

print("\nTIME FEATURE PREVIEW")
print(hourly_df.head())

#Usage by hour
usage_by_hour = (
    hourly_df.groupby("Hour")["Computers_In_Use"]
    .mean()
    .round(2)
)

print("\nAVERAGE COMPUTER USAGE BY HOUR")
print(usage_by_hour)

print("\nHIGHEST USAGE HOUR")
print(usage_by_hour.idxmax(), ":", usage_by_hour.max(), "computers")

print("\nLOWEST USAGE HOUR")
print(usage_by_hour.idxmin(), ":", usage_by_hour.min(), "computers")

#Usage by day of the week
day_order = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday"
]

usage_by_day = (
    hourly_df.groupby("Day_Name")["Computers_In_Use"]
    .mean()
    .reindex(day_order)
    .round(2)
)

print("\nAVERAGE COMPUTER USAGE BY DAY")
print(usage_by_day)

#Monthly usage
usage_by_month = (
    hourly_df.groupby("Month")["Computers_In_Use"]
    .mean()
    .round(2)
)

print("\nAVERAGE COMPUTER USAGE BY MONTH")
print(usage_by_month)

#Power availability
known_connectivity = hourly_df["Connectivity_Status"].dropna()

online_count = (known_connectivity == "Online").sum()
offline_count = (known_connectivity == "Offline").sum()
total_known = len(known_connectivity)

connectivity_availability = (online_count / total_known) * 100
connectivity_downtime = (offline_count / total_known) * 100

print("\nCONNECTIVITY RELIABILITY")
print(f"Online: {connectivity_availability:.2f}%")
print(f"Offline: {connectivity_downtime:.2f}%")
print(f"Total known observations: {total_known}")

# CONNECTIVITY RELIABILITY

known_connectivity = hourly_df["Connectivity_Status"].dropna()

online_count = (known_connectivity == "Online").sum()
offline_count = (known_connectivity == "Offline").sum()
total_known = len(known_connectivity)

connectivity_availability = (online_count / total_known) * 100
connectivity_downtime = (offline_count / total_known) * 100

print("\nCONNECTIVITY RELIABILITY")
print(f"Online: {connectivity_availability:.2f}%")
print(f"Offline: {connectivity_downtime:.2f}%")
print(f"Total known observations: {total_known}")


# POWER RELIABILITY

known_power = hourly_df["Power_Status"].dropna()

power_availability = (
    (known_power == "Available").sum() / len(known_power)
) * 100

power_interruption = (
    (known_power == "Interrupted").sum() / len(known_power)
) * 100

print("\nPOWER RELIABILITY")
print(f"Power available: {power_availability:.2f}%")
print(f"Power interrupted: {power_interruption:.2f}%")

#Incident and outage analysis
total_incidents = hourly_df["Connectivity_Incidents"].sum()

total_outage_minutes = hourly_df[
    "Outage_Duration_Minutes"
].sum()

average_outage = hourly_df[
    "Outage_Duration_Minutes"
].mean()

maximum_outage = hourly_df[
    "Outage_Duration_Minutes"
].max()

power_interruptions = (
    hourly_df["Power_Status"].eq("Interrupted").sum()
)

print("\nINCIDENT AND OUTAGE SUMMARY")
print("Total connectivity incidents:", total_incidents)
print("Total outage minutes:", total_outage_minutes)
print(f"Average outage duration: {average_outage:.2f} minutes")
print("Longest recorded outage:", maximum_outage, "minutes")
print("Power interruption records:", power_interruptions)

#Visualization
#Usage per hour
plt.figure(figsize=(10, 5))
usage_by_hour.plot(kind="bar")

plt.title("Average Computer Usage by Hour")
plt.xlabel("Hour of Day")
plt.ylabel("Average Computers in Use")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(FIGURES_DIR / "usage_by_hour.png", dpi=300)
plt.show()

#Usage by day
plt.figure(figsize=(10, 5))
usage_by_day.plot(kind="bar")

plt.title("Average Computer Usage by Day")
plt.xlabel("Day of Week")
plt.ylabel("Average Computers in Use")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(FIGURES_DIR / "usage_by_day.png", dpi=300)
plt.show()

#Monthly usage
plt.figure(figsize=(10, 5))
usage_by_month.plot(kind="line", marker="o")

plt.title("Monthly Computer Usage Trend")
plt.xlabel("Month")
plt.ylabel("Average Computers in Use")
plt.grid(True)
plt.tight_layout()

plt.savefig(FIGURES_DIR / "monthly_usage_trend.png", dpi=300)
plt.show()

#Connectiviy Distribution
connectivity_counts = hourly_df["Connectivity_Status"].value_counts()

plt.figure(figsize=(7, 7))
connectivity_counts.plot(
    kind="pie",
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Connectivity Status Distribution")
plt.ylabel("")
plt.tight_layout()

plt.savefig(FIGURES_DIR / "connectivity_distribution.png", dpi=300)
plt.show()

#Outage Duration Over Time
plt.figure(figsize=(12, 5))
plt.plot(
    hourly_df["Timestamp"],
    hourly_df["Outage_Duration_Minutes"]
)

plt.title("Connectivity Outage Duration Over Time")
plt.xlabel("Date")
plt.ylabel("Outage Duration (Minutes)")
plt.grid(True)
plt.tight_layout()

plt.savefig(FIGURES_DIR / "outage_duration_trend.png", dpi=300)
plt.show()

#Excel Export
from openpyxl import load_workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

#Analysis Tables
hourly_summary = usage_by_hour.rename(
    "Average_Computers_In_Use"
).reset_index()

daily_summary = usage_by_day.rename(
    "Average_Computers_In_Use"
).reset_index()

monthly_summary = usage_by_month.rename(
    "Average_Computers_In_Use"
).reset_index()

reliability_summary = pd.DataFrame({
    "Metric": [
        "Connectivity Online (%)",
        "Connectivity Offline (%)",
        "Power Available (%)",
        "Power Interrupted (%)"
    ],
    "Value": [
        connectivity_availability,
        connectivity_downtime,
        power_availability,
        power_interruption
    ]
})

incident_summary = pd.DataFrame({
    "Metric": [
        "Total Connectivity Incidents",
        "Total Outage Duration (Minutes)",
        "Average Outage Duration (Minutes)",
        "Maximum Outage Duration (Minutes)",
        "Power Interruption Records"
    ],
    "Value": [
        total_incidents,
        total_outage_minutes,
        average_outage,
        maximum_outage,
        power_interruptions
    ]
})

#Exporting Tables to Excel

excel_file = REPORTS_DIR / "Lab_Usage_Connectivity_Analysis.xlsx"

with pd.ExcelWriter(excel_file, engine="openpyxl") as writer:

    hourly_df.to_excel(
        writer, sheet_name="Aggregated Data", index=False
    )

    hourly_summary.to_excel(
        writer, sheet_name="Hourly Usage", index=False
    )

    daily_summary.to_excel(
        writer, sheet_name="Daily Usage", index=False
    )

    monthly_summary.to_excel(
        writer, sheet_name="Monthly Usage", index=False
    )

    reliability_summary.to_excel(
        writer, sheet_name="Reliability", index=False
    )

    incident_summary.to_excel(
        writer, sheet_name="Incident Summary", index=False
    )

# Load exported workbook
wb = load_workbook(excel_file)

# Remove an existing dashboard before recreating it
if "Dashboard" in wb.sheetnames:
    del wb["Dashboard"]

dashboard = wb.create_sheet("Dashboard", 0)

# --------------------------------------------------
# DASHBOARD TITLE
# --------------------------------------------------

dashboard["A1"] = "COMPUTER LAB USAGE AND CONNECTIVITY DASHBOARD"
dashboard["A1"].font = Font(bold=True, size=16, color="FFFFFF")
dashboard["A1"].fill = PatternFill("solid", fgColor="1F4E78")
dashboard.merge_cells("A1:F1")

dashboard["A2"] = "Synthetic Dataset | January - June 2026"

#KPIs
dashboard["A4"] = "KEY PERFORMANCE INDICATORS"
dashboard["A4"].font = Font(bold=True, size=12)

kpis = [
    ("Total Observations", len(hourly_df)),
    ("Average Computers in Use", round(hourly_df["Computers_In_Use"].mean(), 2)),
    ("Connectivity Online (%)", round(connectivity_availability, 2)),
    ("Power Available (%)", round(power_availability, 2)),
    ("Connectivity Incidents", int(total_incidents)),
    ("Total Outage Minutes", round(total_outage_minutes, 2))
]

for i, (metric, value) in enumerate(kpis, start=5):
    dashboard.cell(row=i, column=1, value=metric)
    dashboard.cell(row=i, column=2, value=value)

    dashboard.cell(row=i, column=1).font = Font(bold=True)
    dashboard.cell(row=i, column=2).font = Font(bold=True)

#Hourly Usage
chart1 = BarChart()
chart1.title = "Average Computer Usage by Hour"
chart1.y_axis.title = "Computers in Use"
chart1.x_axis.title = "Hour"

data = Reference(
    wb["Hourly Usage"],
    min_col=2,
    min_row=1,
    max_row=wb["Hourly Usage"].max_row
)

categories = Reference(
    wb["Hourly Usage"],
    min_col=1,
    min_row=2,
    max_row=wb["Hourly Usage"].max_row
)

chart1.add_data(data, titles_from_data=True)
chart1.set_categories(categories)
chart1.height = 8
chart1.width = 15

dashboard.add_chart(chart1, "D4")

#Daily Usage
chart2 = BarChart()
chart2.title = "Average Computer Usage by Day"
chart2.y_axis.title = "Computers in Use"
chart2.x_axis.title = "Day"

data = Reference(
    wb["Daily Usage"],
    min_col=2,
    min_row=1,
    max_row=wb["Daily Usage"].max_row
)

categories = Reference(
    wb["Daily Usage"],
    min_col=1,
    min_row=2,
    max_row=wb["Daily Usage"].max_row
)

chart2.add_data(data, titles_from_data=True)
chart2.set_categories(categories)
chart2.height = 8
chart2.width = 15

dashboard.add_chart(chart2, "D20")

#Monthly Usage
chart3 = LineChart()
chart3.title = "Monthly Computer Usage Trend"
chart3.y_axis.title = "Computers in Use"
chart3.x_axis.title = "Month"

data = Reference(
    wb["Monthly Usage"],
    min_col=2,
    min_row=1,
    max_row=wb["Monthly Usage"].max_row
)

categories = Reference(
    wb["Monthly Usage"],
    min_col=1,
    min_row=2,
    max_row=wb["Monthly Usage"].max_row
)

chart3.add_data(data, titles_from_data=True)
chart3.set_categories(categories)
chart3.height = 8
chart3.width = 15

dashboard.add_chart(chart3, "A20")

#Connectivity Distribution
if "Connectivity Distribution" not in wb.sheetnames:

    connectivity_counts = (
        hourly_df["Connectivity_Status"]
        .value_counts()
        .rename_axis("Connectivity Status")
        .reset_index(name="Observations")
    )

    ws = wb.create_sheet("Connectivity Distribution")

    for row in [connectivity_counts.columns.tolist()] + connectivity_counts.values.tolist():
        ws.append(list(row))

chart4 = PieChart()
chart4.title = "Connectivity Status Distribution"

data = Reference(
    wb["Connectivity Distribution"],
    min_col=2,
    min_row=1,
    max_row=wb["Connectivity Distribution"].max_row
)

categories = Reference(
    wb["Connectivity Distribution"],
    min_col=1,
    min_row=2,
    max_row=wb["Connectivity Distribution"].max_row
)

chart4.add_data(data, titles_from_data=True)
chart4.set_categories(categories)
chart4.height = 8
chart4.width = 15

dashboard.add_chart(chart4, "A36")

# Worksheet Formatting
for sheet in wb.worksheets:

    if sheet.title != "Dashboard":
        sheet.freeze_panes = "A2"

    for column in sheet.columns:

        max_length = max(
            len(str(cell.value)) if cell.value is not None else 0
            for cell in column
        )

        column_letter = get_column_letter(column[0].column)

        sheet.column_dimensions[column_letter].width = min(
            max_length + 3, 35
        )

# Dashboard column widths
dashboard.column_dimensions["A"].width = 32
dashboard.column_dimensions["B"].width = 20
dashboard.column_dimensions["C"].width = 4
dashboard.column_dimensions["D"].width = 18

# Saving Final Workbook With Charts
wb.save(excel_file)

print("\nEXCEL DASHBOARD AND CHARTS SAVED SUCCESSFULLY")
print("Workbook location:", excel_file)
print("Charts embedded:", len(dashboard._charts))

print("\nEXCEL TABLES EXPORTED SUCCESSFULLY")

print(excel_file)



