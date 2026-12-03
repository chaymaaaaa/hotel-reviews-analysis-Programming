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


## Query 2 — Frequent Complaint Pattern Mining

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
