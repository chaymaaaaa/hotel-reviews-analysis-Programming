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
|   `-- query2_pattern_mining.ipynb
|-- results/
|   `-- query2/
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
|   `-- test_pattern_mining.py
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

The complete project test suite also passed all 35 tests.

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

Status: Under development.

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

The complete project test suite also passed all 35 tests.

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

Status: Under development.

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

TODO (after running on the full dataset): add the number of hotel
areas found, the best and worst scoring areas, and the comparison
between hotels in an area and isolated hotels.

### Limitations

- DBSCAN depends on the radius and on the minimum number of hotels,
  which are exploratory choices (see the radius comparison table).
- Hotels without coordinates are not part of this query.
- Coordinates describe the hotel, not the guest.
- Differences in average score between areas describe association
  and do not establish causality.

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

### Available notebooks

- `notebooks/data_preparation_query1.ipynb`: EDA, preprocessing and Query 1.
- `notebooks/query2_pattern_mining.ipynb`: Query 2 analysis.

### Main pipeline

Execute the current analysis pipeline:

```bash
python main.py
```

The pipeline currently performs:

1. Dataset loading.
2. Exploratory data analysis.
3. EDA visualization.
4. Data preprocessing.
5. Cleaned dataset generation.
6. Country-level aggregation.
7. Query 1 visualization.
8. Query 4 spatial clustering.
9. Dashboard HTML export.

Query 2 is available through its dedicated notebook. Query 2 and the remaining analytical modules will be integrated
during the next development phase.

## 15. Testing

The project uses pytest for unit testing.

Run all tests using:

```bash
python -m pytest tests/ -v
```

Current test results:

- Preprocessing: 7 passed.
- Aggregation: 7 passed.
- Pattern mining: 21 passed.
- Spatial clustering: 10 passed.
- Total: 45 passed.
- Failed: 0.

The tests use controlled synthetic datasets to
validate the core functionality independently
of the original dataset.

## 16. Team Responsibilities

| Member | Responsibility |
|---|---|
| Chayma | GitHub management, EDA, preprocessing and Query 1 |
| Maryem | Query 2 - Frequent pattern mining |
| Adam | Query 3 - Temporal forecasting and notebook integration |
| Yousef | Query 4 - Spatial clustering and dashboard |

## 17. Development Status

- [x] Project initialization
- [x] Exploratory data analysis
- [x] Data preprocessing
- [x] Query 1 implementation
- [x] Query 1 visualizations
- [x] Unit testing for preprocessing and Query 1
- [x] Query 2 implementation
- [x] Query 2 visualizations
- [x] Query 2 unit testing
- [ ] Query 3 implementation
- [x] Query 4 implementation
- [x] Interactive dashboard
- [ ] Final notebook integration
- [ ] Final presentation

## 18. Academic Context

Institution: ESILV

Course: Programming for Data Science

Professor: Hugo Alatrista-Salas

Academic year: 2026-2027
