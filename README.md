# Computer-Lab Usage and Connectivity Time-Series Analysis

**Author:** Velorine Cherotich

## Project Overview

This project analyses computer-laboratory usage patterns, connectivity status, power availability and outage records using Python. It demonstrates how time-series analysis can support operational monitoring, resource planning and data-driven decision-making.

## Tools and Technologies

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- OpenPyXL
- Microsoft Excel
- Visual Studio Code

## Key Activities

1. Data loading and exploratory analysis.
2. Data quality assessment and duplicate timestamp handling.
3. Missing-value identification and validation.
4. Timestamp conversion and extraction of temporal features.
5. Hourly, daily and monthly computer usage analysis.
6. Connectivity and power availability analysis.
7. Connectivity incident and outage-duration analysis.
8. Data visualisation using Matplotlib.
9. Automated Excel reporting with embedded charts.

## Key Findings

- Average computer usage was highest at 11:00, with approximately 13.31 computers in use.
- Average usage was lowest at 13:00, with approximately 5.03 computers in use.
- Monday recorded the highest average daily usage at 9.46 computers.
- May recorded the highest monthly average usage at 9.76 computers.
- Observed connectivity availability was 97.66%, excluding missing connectivity observations.
- Observed power availability was 99.31%.
- The prepared dataset recorded 83 connectivity incidents and 1,320 minutes of outage duration.

## Project Structure

```text
Project-2-Lab-Usage-Time-Series/
├── data/
│   ├── raw/
│   └── processed/
├── figures/
├── reports/
├── src/
├── README.md
├── requirements.txt
└── .gitignore
```

## Outputs

The project produces:
- Cleaned and aggregated time-series data.
- Hourly, daily and monthly usage charts.
- Connectivity distribution and outage-duration visualisations.
- An Excel workbook containing analysis summaries, metrics and embedded charts.

## Limitations

- Four computer-usage observations and four connectivity observations contain missing values.
- Repeated timestamps were consolidated during preparation.
- Availability percentages represent proportions of recorded observations, not independently verified uptime.
- The dataset does not establish the causes of connectivity or power interruptions.

## Potential Extensions

- Implement automated monitoring and alerting.
- Analyse recurring connectivity interruptions.
- Incorporate real-time equipment and network telemetry.
- Develop predictive models for usage patterns and potential service disruptions.
- Integrate sensor-based monitoring into a broader operational analytics framework.