# World Happiness & Well-Being Dashboard

This project analyzes World Happiness Report data from 2015 to 2019 using Python, pandas, Plotly, and Streamlit.

## Project Overview

The dashboard explores happiness patterns across countries, regions, and years. It includes interactive filters, regional comparisons, country rankings, factor analysis, and country-level trend exploration.

## Dataset

The dataset comes from the World Happiness Report dataset on Kaggle.

Files used:
- 2015.csv
- 2016.csv
- 2017.csv
- 2018.csv
- 2019.csv

## How to Run

Install required libraries:

```bash
pip install -r requirements.txt

Run the Streamlit dashboard:
python -m streamlit run app.py



Main Features:

- Year slider
- Region filter
- Country search
- Top 10 / Bottom 10 / comparison ranking view
- Factor explorer for GDP, health, freedom, generosity, corruption, and social support
- Country trend comparison
- Interactive Plotly charts
- Key Findings
- Happiness scores vary significantly across regions.
- Western Europe, North America, and Australia/New Zealand tend to have higher happiness scores.
- GDP per capita generally shows a positive relationship with happiness.
- Global average happiness remains relatively stable from 2015 to 2019.