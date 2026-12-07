# European Hotel Reviews Analysis

## 1. Project Overview

This project was developed as part of the Programming
for Data Science course at ESILV.

The objective is to analyze European hotel reviews
using the Knowledge Discovery in Databases (KDD)
process and identify meaningful insights into customer
satisfaction, review patterns, temporal trends and
geographical hotel distribution.

## 2. Project Objectives

The project addresses four analytical queries:

- Query 1: Country-level grouping and aggregation.
- Query 2: Frequent patterns in customer reviews.
- Query 3: Temporal analysis and forecasting.
- Query 4: Spatial clustering of hotels.

An interactive dashboard will bring together the
results of the four analytical queries.

## 3. Dataset Description

The project uses the Hotel_Reviews.csv dataset,
containing hotel reviews from six European countries.

### Original dataset

- Number of observations: 515,738
- Number of variables: 17
- Distinct hotel names: 1,492
- Number of countries: 6
- First review date: August 4, 2015
- Last review date: August 3, 2017

### Main variables

| Variable | Description |
|---|---|
| Hotel_Name | Name of the hotel |
| Hotel_Address | Hotel address |
| Review_Date | Date of the customer review |
| Reviewer_Score | Individual customer rating |
| Average_Score | Overall hotel rating |
| Positive_Review | Positive customer feedback |
| Negative_Review | Negative customer feedback |
| Reviewer_Nationality | Customer nationality |
| Tags | Additional review information |
| lat | Hotel latitude |
| lng | Hotel longitude |

### Dataset Source and Description

The dataset used in this project is **515K Hotel Reviews Data in Europe**, published by Jiashen Liu on Kaggle.

**Source:** https://www.kaggle.com/datasets/jiashenliu/515k-hotel-reviews-data-in-europe

The dataset contains 515,738 hotel review records and 17 original variables. It covers hotels located in Austria, France, Italy, the Netherlands, Spain and the United Kingdom.

The reviews were collected between August 4, 2015, and August 3, 2017.

### Justification of Dataset Selection

The dataset was selected because it supports three complementary analytical dimensions:

- **Temporal dimension:** Review dates enable time-series analysis and forecasting.
- **Spatial dimension:** Hotel addresses, latitude and longitude enable geographical analysis and spatial clustering.
- **Analytical dimension:** Customer ratings and textual reviews enable statistical aggregation, customer satisfaction analysis and frequent pattern mining.

The dataset is particularly relevant to the hospitality industry because it provides insights into customer satisfaction, recurring customer preferences, review activity and geographical differences.

### Data Availability and Reproducibility

Due to its large file size, the original dataset is not stored directly in the GitHub repository.

To reproduce the analysis, download `Hotel_Reviews.csv` from the Kaggle source and place it in:

`data/raw/Hotel_Reviews.csv`

The preprocessing pipeline automatically generates the cleaned dataset in:

`data/processed/hotel_reviews_cleaned.csv`


## 4. Project Structure

```text
hotel-reviews-analysis-Programming/
|-- data/
|   |-- raw/
|   `-- processed/
|-- notebooks/
|   |-- data_preparation_query1.ipynb
|   |-- query2_pattern_mining.ipynb
|   `-- final_project_analysis.ipynb
|-- results/
|   |-- query2/
|   |-- query3/
|   |-- query4/
|   |-- country_summary.csv
|   |-- reviewer_score_distribution.png
|   |-- reviews_per_country.png
|   |-- monthly_review_trends.png
|   |-- q1_average_score_by_country.png
|   |-- q1_hotels_by_country.png
|   |-- q1_reviews_vs_satisfaction.png
|   |-- q3_satisfaction_forecast.png
|   `-- dashboard.html
|-- src/
|   |-- __init__.py
|   |-- data_preparation.py
|   |-- eda_visualization.py
|   |-- preprocessing.py
|   |-- aggregation.py
|   |-- aggregation_visualization.py
|   |-- pattern_mining.py
|   |-- forecasting.py
|   |-- spatial_clustering.py
|   `-- dashboard.py
|-- tests/
|   |-- test_preprocessing.py
|   |-- test_aggregation.py
|   |-- test_pattern_mining.py
|   `-- test_spatial_clustering.py
|-- submission/
|   |-- Damak_notebook.ipynb
|   |-- Damak_dashboard.html
|   `-- Damak_slides.pdf
|-- main.py
|-- requirements.txt
|-- README.md
`-- .gitignore
```


## 5. Installation

### Clone the repository

```bash
git clone https://github.com/chaymaaaaa/hotel-reviews-analysis-Programming.git
cd hotel-reviews-analysis-Programming
```

### Create a virtual environment

```bash
python -m venv .venv
```

### Activate the environment on Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
```

### Activate the environment on Linux or macOS

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

Python 3.12.10 was used during development.

## 6. Dataset Setup

Place the original dataset in:

```text
data/raw/Hotel_Reviews.csv
```

The original and processed datasets are excluded
from GitHub because of their large file sizes.

The preprocessing pipeline automatically generates:

```text
data/processed/hotel_reviews_cleaned.csv
```

## 7. Exploratory Data Analysis

The exploratory analysis includes:

- Dataset dimensions and variable types.
- Missing values and missing percentages.
- Duplicate records.
- Numerical descriptive statistics.
- Temporal coverage.
- Geographical coverage.
- Reviewer score distribution.

Three EDA visualizations are generated:

- Reviewer score distribution.
- Number of reviews per country.
- Monthly review trends.

The visualizations are stored in the results folder.

## 8. Data Preprocessing

The preprocessing pipeline performs the following
operations:

- Removal of 526 exact duplicate records.
- Conversion of review dates into datetime format.
- Removal of unnecessary leading and trailing spaces.
- Extraction of hotel countries from addresses.
- Creation of a unique hotel identifier based on
  hotel name and address.
- Preservation of missing geographical coordinates
  for non-spatial analyses.

### Preprocessing results

| Indicator | Before | After |
|---|---:|---:|
| Reviews | 515,738 | 515,212 |
| Variables | 17 | 19 |
| Missing latitude | 3,268 | 3,268 |
| Missing longitude | 3,268 | 3,268 |
| Invalid dates | 0 | 0 |
| Unidentified countries | 0 | 0 |

The cleaned dataset contains 1,494 distinct
hotel name-address identifiers.

### New variables

- Country: Country extracted from the hotel address.
- Hotel_ID: Identifier combining hotel name and address.

When loading the cleaned CSV independently, parse
Review_Date again because CSV does not preserve
datetime data types.

## 9. Query 1 - Grouping and Aggregation

### Research question

How does customer satisfaction vary across European
countries, and how does it relate to the number of
hotels and reviews in each country?

### Methodology

The cleaned dataset is grouped by Country using
the pandas groupby() and agg() functions.

The following indicators are calculated:

- Number of reviews.
- Number of distinct hotel identifiers.
- Average reviewer score.
- Median reviewer score.

### Results

| Country | Reviews | Hotels | Mean | Median |
|---|---:|---:|---:|---:|
| Spain | 60,149 | 211 | 8.55 | 9.2 |
| Austria | 38,937 | 158 | 8.55 | 8.8 |
| Netherlands | 57,211 | 105 | 8.46 | 8.8 |
| France | 59,413 | 458 | 8.42 | 8.8 |
| Italy | 37,204 | 162 | 8.35 | 8.8 |
| United Kingdom | 262,298 | 400 | 8.32 | 8.8 |

Spain and Austria have the highest rounded average
reviewer scores, while the United Kingdom has the
largest review volume and the lowest average score.

France has the largest number of distinct hotel
identifiers in the dataset.

### Visualizations

#### Average customer satisfaction by country

![Average score](results/q1_average_score_by_country.png)

#### Number of hotels per country

![Hotel count](results/q1_hotels_by_country.png)

#### Review volume versus customer satisfaction

![Review volume](results/q1_reviews_vs_satisfaction.png)

### Limitations

The average reviewer score is review-weighted,
meaning that hotels with more reviews contribute
more to the country-level average.

The dataset is geographically imbalanced.

The scatter plot contains only six country-level
observations and does not establish causality.

Hotel identifiers are based on names and addresses
and may be affected by address inconsistencies.

## 10. Query 2 - Frequent Complaint Pattern Mining

### Objective

Identify recurring complaint categories and discover which
complaints frequently occur together in European hotel reviews.

### Methodology

1. Normalize negative review text and remove non-complaint
   placeholders.
2. Extract complaint categories using contextual regular
   expressions and negation handling.
3. Convert detected complaints into Boolean transactions.
4. Apply FP-Growth to identify frequent complaint itemsets.
5. Generate association rules using support, confidence
   and lift.
6. Visualize and export the results.

### Main Parameters

- Minimum support: 0.05%
- Minimum confidence: 5%
- Minimum lift: 1
- Number of complaint categories: 12

All eligible reviews, including empty transactions,
are retained in the support denominator.

### Main Results

| Metric | Result |
|---|---:|
| Initial reviews | 515,212 |
| Eligible reviews | 357,740 |
| Reviews with detected complaints | 91,685 |
| Detection coverage | 25.63% |
| Reviews with multiple detected complaints | 14,963 |
| Frequent itemsets | 40 |
| Individual complaint categories | 12 |
| Frequent complaint pairs | 28 |
| Retained association rules | 21 |

The most frequently detected individual complaints are
Price and Value, Room Size, and Noise.

The most frequent complaint combination is Breakfast
and Food with Price and Value, appearing in 3,671
reviews, with a support of 1.026%.

The association rule Breakfast and Food -> Price and Value
has a confidence of 47.66% and a lift of 7.86.

### Implementation

- `src/pattern_mining.py`: reusable analysis functions.
- `notebooks/query2_pattern_mining.ipynb`: complete analysis.
- `tests/test_pattern_mining.py`: 21 automated unit tests.
- `results/query2/`: exported tables and visualizations.

### Reusable Functions

- `normalize_text(text)`
- `preprocess_reviews(df)`
- `detect_complaints(text)`
- `identify_complaints(reviews)`
- `build_transactions(reviews)`
- `extract_frequent_patterns(transactions, min_support=0.0005)`
- `extract_association_rules(patterns)`
- `visualize_patterns(patterns)`
- `visualize_association_rules(rules)`
- `visualize_cooccurrence(transactions)`

### How to Run

Generate the cleaned dataset using the shared preprocessing
pipeline, then execute all cells in:

`notebooks/query2_pattern_mining.ipynb`

Run the Query 2 automated tests:

```bash
python -m pytest tests/test_pattern_mining.py -v
```

### Validation

The FP-Growth and association rule calculations were
verified using a manually calculated synthetic dataset.

All 21 Query 2 unit tests passed.

The complete project test suite also passed all 45 tests.

### Limitations

- Rule-based extraction cannot capture all linguistic
  variations, implicit complaints or spelling errors.
- Detection coverage is 25.63% and does not represent
  classification accuracy.
- Overlapping category definitions may inflate certain
  associations, particularly those involving breakfast
  prices and paid WiFi.
- Minimum support and confidence thresholds are
  exploratory methodological choices.
- Association rules describe co-occurrence and do not
  establish causality.

## 11. Query 3 - Temporal Forecasting

### Research Question

How does customer satisfaction evolve over time, and what
average reviewer scores can be expected in the coming months?

### Methodology

1. Convert review dates into datetime format.
2. Aggregate reviews by month.
3. Calculate monthly review counts, mean scores and median scores.
4. Identify missing periods and exclude incomplete boundary months (`drop_incomplete_edges=True`), so the modeled series starts on a complete month (`September 2015`).
5. Split the time series chronologically into training and test sets.
6. Reserve the last four historical months for model evaluation.
7. Apply Damped Holt Exponential Smoothing.
8. Compare the model with a naive last-value baseline.
9. Evaluate forecasting performance using MAE and RMSE.
10. Refit the model on the available historical series and forecast
    the next four months.

### Indicators

| Indicator | Calculation and interpretation |
|---|---|
| Monthly mean score | Sum of reviewer scores divided by the number of reviews in each month |
| Monthly median score | Middle reviewer score for each month |
| Review count | Number of reviews recorded during each month |
| MAE | Average absolute difference between actual and predicted scores |
| RMSE | Square root of the average squared prediction errors |
| Forecast | Predicted monthly average reviewer score |
| Uncertainty band | Approximate forecast range based on historical test RMSE |

Lower MAE and RMSE values indicate better forecasting accuracy.

### Main Results

The historical monthly average reviewer scores remain relatively
stable, ranging approximately from 8.20 to 8.55.

On the chronological test set (`4` months), **Damped Holt Exponential Smoothing** achieved `Test MAE = 0.1032` and `Test RMSE = 0.1121`, compared with `Test MAE = 0.1014` and `Test RMSE = 0.1103` for the **Naive Last-Value Baseline** (reflecting the low-volatility behavior of monthly average ratings).

The exported forecasting results contain the following predictions:

| Month | Predicted average score |
|---|---:|
| August 2017 | 8.2766 |
| September 2017 | 8.2769 |
| October 2017 | 8.2771 |
| November 2017 | 8.2773 |

The model predicts an almost flat average customer
satisfaction of about 8.28, which remains relatively high.

These predictions are historical projections based on the
2015-2017 dataset, not forecasts of current hotel satisfaction.

### Visualization

![Customer satisfaction forecast](results/q3_satisfaction_forecast.png)

### Implementation

- `src/forecasting.py`: reusable forecasting functions.
- `notebooks/final_project_analysis.ipynb`: integrated analysis.
- `results/query3/forecast.csv`: exported forecasting results.
- `results/q3_satisfaction_forecast.png`: forecasting visualization.

### Reusable Functions

- `aggregate_time_series()`
- `handle_boundary_periods()`
- `split_chronological_series()`
- `forecast_satisfaction()`
- `evaluate_forecast()`
- `run_forecasting_pipeline()`
- `save_forecast_results()`
- `plot_forecast_results()`

### Limitations

- The dataset covers approximately two years.
- Incomplete boundary months (such as August 2015, which starts on August 4, 2015) are excluded (`drop_incomplete_edges=True`) so the series starts on a complete month (`September 2015`).
- The model does not explicitly model seasonal effects.
- Only four historical months are used for testing.
- The uncertainty bands are approximate and are not formal
  statistical confidence intervals.
- External factors affecting customer satisfaction are not included.
- Forecasts are estimates rather than guaranteed future outcomes.


## 12. Query 4 - Spatial Clustering

### Research question

Are there districts where many hotels are close to each other,
and do guests rate hotels in these districts differently from
isolated hotels?

### Methodology

1. Convert the review-level dataset into a hotel-level table
   (one row per `Hotel_ID`, median coordinates). Hotels without
   coordinates are excluded from Query 4 only.
2. Apply DBSCAN with the haversine distance, so the radius is a
   real distance in kilometres. Default parameters: radius 1 km,
   at least 5 hotels (the hotel included) to form a hotel area.
3. Hotels with no dense neighbourhood are labelled isolated.
4. Summarize each hotel area: number of hotels, number of reviews,
   review-weighted average score and centre of the area.
5. Compare hotels in a hotel area with isolated hotels.
6. Compare four radii (0.5, 1, 2 and 5 km) to justify the choice.

### Indicators

| Indicator | Meaning | How to read it |
|---|---|---|
| Number of clusters | Number of hotel areas found | More clusters with a smaller radius is normal |
| Isolated hotels (%) | Share of hotels with no dense neighbourhood | High values mean the radius is too small |
| Average reviewer score of an area | Mean score over all reviews of the hotels of the area | Compare areas, not individual hotels |

### Implementation

- `src/spatial_clustering.py`: reusable functions
  (`prepare_hotel_locations`, `cluster_hotels`, `summarize_clusters`,
  `compare_clustered_vs_isolated`, `evaluate_eps_values`,
  `plot_cluster_map`, `plot_cluster_scores`, `run_spatial_clustering`).
- `tests/test_spatial_clustering.py`: 10 automated unit tests.
- `results/query4/`: exported tables (generated by `python main.py`).

### Results

Run `python main.py` to generate the results in `results/query4/`
and open `results/dashboard.html` to see the map.

Full dataset, radius 1 km, minimum 5 hotels:

- 1,494 hotels in the data, 1,477 with valid coordinates, 17 excluded
  (no coordinates).
- DBSCAN found 10 hotel areas. 1,340 hotels (90.7%) are in an area and
  137 (9.3%) are isolated.
- Best scoring area: Vienna (Austria), 8.62 average over 116 hotels.
  Other top areas: Barcelona (8.57), Milan (8.48), Amsterdam (8.48).
- Lowest scoring area: a small group of 8 hotels in east London (7.91).
  The biggest area is central London: 339 hotels, 214,123 reviews, 8.33.
- Hotels in an area average 8.41 and isolated hotels 8.32, so the
  difference is small.
- Cluster scores are review-weighted (each review counts once, so
  hotels with many reviews weigh more).

| Radius (km) | Hotel areas | Isolated hotels (%) |
|---|---|---|
| 0.5 | 24 | 24.44 |
| 1.0 | 10 | 9.28 |
| 2.0 | 9 | 2.84 |
| 5.0 | 6 | 0.20 |

We kept 1 km: at 0.5 km a quarter of hotels are isolated, and at 5 km
neighbouring areas start to merge.

### Limitations

- DBSCAN results depend on the selected radius and the minimum
  number of hotels required to form a cluster.
- The selected parameters are exploratory methodological choices.
- Hotels without valid geographical coordinates are excluded
  from this query.
- Coordinates describe hotel locations, not customer locations.
- Average reviewer scores are review-weighted, meaning that
  hotels with more reviews contribute more to the results.
- Geographical coverage is not balanced across countries.
- Differences in satisfaction between clustered and isolated
  hotels describe associations and do not establish causality.


## 13. Interactive Dashboard

The dashboard is built with Plotly Dash and has one tab per query.
It shows the names of the team members, the name of the dataset and a
plain-language explanation (what it shows, how it is calculated, how to
read it) for each query.

It reads the exported result files:

- Query 1: `results/country_summary.csv`
- Query 2: `results/query2/`
- Query 3: `results/query3/forecast.csv` (columns `Date`, `Actual`,
  `Forecast`, optionally `Lower` and `Upper`)
- Query 4: `results/query4/`

A query whose result files are missing shows a clear message instead
of a chart.

Run the interactive dashboard from the project root:

```bash
python -m src.dashboard
```

`python main.py` also exports a standalone file, `results/dashboard.html`,
that works offline and is used as evidence that the dashboard works.

## 14. Running the Project

### Available Notebooks

- `notebooks/data_preparation_query1.ipynb`: EDA, preprocessing and Query 1.
- `notebooks/query2_pattern_mining.ipynb`: detailed Query 2 analysis.
- `notebooks/final_project_analysis.ipynb`: integrated final project notebook.

### Main Pipeline

Make sure the original dataset is available at:

`data/raw/Hotel_Reviews.csv`

From the project root, execute:

```bash
python main.py
```

The main pipeline performs the following operations:

1. Load the original dataset.
2. Perform exploratory data analysis.
3. Generate EDA visualizations.
4. Clean and preprocess the dataset.
5. Export the cleaned dataset.
6. Execute Query 1: country-level grouping and aggregation.
7. Generate Query 1 visualizations.
8. Execute Query 2: frequent complaint pattern mining.
9. Execute Query 3: temporal analysis and satisfaction forecasting.
10. Export forecasting results and visualizations.
11. Execute Query 4: spatial clustering using DBSCAN.
12. Export the standalone dashboard.

All four analytical queries are integrated into the main pipeline.

### Interactive Dashboard

After generating the analytical results, run:

```bash
python -m src.dashboard
```

Open the local URL displayed in the terminal to access
the interactive dashboard.

Alternatively, open the exported HTML dashboard:

`results/dashboard.html`

### Final Notebook

Open `notebooks/final_project_analysis.ipynb` in Jupyter
Notebook or Visual Studio Code.

Select the Python environment containing the project
dependencies and execute the notebook cells in order.

### Generated Results

The analytical tables, visualizations and dashboard
are available in the `results/` directory.

### Final Deliverables

The files submitted on DVLC are in the `submission/` directory:

- `Damak_notebook.ipynb`: final integrated notebook, executed from start to finish.
- `Damak_dashboard.html`: standalone export of the interactive dashboard (optional).
- `Damak_slides.pdf`: presentation slides.


## 15. Testing

The project uses pytest to validate the correctness of its
main data processing and analytical functions.

Run the complete test suite from the project root:

```bash
python -m pytest tests/ -v
```

### Test Results

| Module | Test file | Passed |
|---|---|---:|
| Data preprocessing | test_preprocessing.py | 7/7 |
| Country aggregation | test_aggregation.py | 7/7 |
| Frequent pattern mining | test_pattern_mining.py | 21/21 |
| Spatial clustering | test_spatial_clustering.py | 10/10 |
| Total | | 45/45 |

Latest validation: December 6, 2026.

- Python version: 3.12.10
- Total tests: 45
- Passed: 45
- Failed: 0
- Success rate: 100%
- Execution time: 16.10 seconds
- Warnings: 1 dependency deprecation warning from Dash

The tests use controlled synthetic datasets to verify
individual functions independently of the original dataset.

Dedicated automated tests for temporal forecasting and
end-to-end dashboard execution are not yet included.


## 16. Team Responsibilities

| Member | Responsibility |
|---|---|
| Chayma | GitHub management, EDA, preprocessing and Query 1 |
| Maryem | Query 2 - Frequent pattern mining |
| Adam | Query 3 - Temporal forecasting and notebook integration |
| Youssef (team leader) | Query 4 - Spatial clustering and dashboard |

## 17. Development Status

### Completed

- [x] Dataset selection and description
- [x] GitHub repository organization
- [x] Exploratory data analysis
- [x] Data cleaning and preprocessing
- [x] Query 1 - Grouping and aggregation
- [x] Query 2 - Frequent complaint pattern mining
- [x] Query 3 - Temporal forecasting
- [x] Query 4 - Spatial clustering
- [x] Integration of all four queries into main.py
- [x] Final integrated notebook created
- [x] Interactive dashboard implementation
- [x] HTML dashboard export
- [x] Unit testing - 45 tests passed
- [x] README documentation updated

### Final Validation and Submission

- [x] Execute the complete main pipeline
- [x] Validate the final notebook from start to finish
- [x] Verify dashboard functionality and consistency
- [x] Review function documentation and indicator explanations
- [x] Finalize presentation slides
- [x] Rename final submission files
- [ ] Prepare the oral presentation and demonstration
- [ ] Submit final deliverables on DVLC


## 18. Academic Context

Institution: ESILV

Course: Programming for Data Science

Professor: Hugo Alatrista-Salas

Academic year: 2026-2027
