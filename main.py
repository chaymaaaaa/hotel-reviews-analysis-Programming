
from src.data_preparation import (
    load_data,
    explore_data,
    analyze_data_quality,
    explore_temporal_spatial
)

from src.eda_visualization import plot_eda

from src.preprocessing import (
    clean_data,
    save_cleaned_data
)

from src.aggregation import (
    aggregate_by_country,
    save_aggregation_results
)

from src.aggregation_visualization import plot_country_summary

from src.pattern_mining import run_pattern_mining

from src.spatial_clustering import run_spatial_clustering

from src.dashboard import export_dashboard_html


def main():
    """
    Function: main

    Purpose:
        Execute the hotel reviews analysis pipeline
        following the Knowledge Discovery in Databases
        (KDD) methodology.

    Input:
        None. The dataset is loaded from the project directory.

    Output:
        None. Displays exploratory and analytical results,
        saves the cleaned dataset, exports analytical indicators,
        generates visualizations and exports the dashboard.
    """

    # --------------------------------------------------
    # 1. Data collection
    # --------------------------------------------------

    df = load_data()

    # --------------------------------------------------
    # 2. Exploratory data analysis
    # --------------------------------------------------

    explore_data(df)
    analyze_data_quality(df)
    explore_temporal_spatial(df)

    plot_eda(df)

    # --------------------------------------------------
    # 3. Data preprocessing and transformation
    # --------------------------------------------------

    cleaned_df = clean_data(df)

    save_cleaned_data(cleaned_df)

    # --------------------------------------------------
    # 4. Query 1: Grouping and aggregation
    # --------------------------------------------------

    country_summary = aggregate_by_country(cleaned_df)

    save_aggregation_results(country_summary)

    # --------------------------------------------------
    # 5. Visualization and interpretation of Query 1
    # --------------------------------------------------

    plot_country_summary(country_summary)

    # --------------------------------------------------
    # 6. Query 2: Frequent complaint pattern mining
    # --------------------------------------------------

    # Identify complaint categories, extract frequent
    # patterns and association rules, and export results.
    run_pattern_mining(cleaned_df)

    # --------------------------------------------------
    # Query 3: Temporal analysis and forecasting
    # --------------------------------------------------

    # To be integrated when the forecasting module
    # is completed and validated.

    # --------------------------------------------------
    # 7. Query 4: Spatial clustering of hotels
    # --------------------------------------------------

    # Group hotels that are close to each other into hotel
    # areas with DBSCAN and export the results.
    run_spatial_clustering(cleaned_df)

    # --------------------------------------------------
    # 8. Interactive dashboard (static HTML export)
    # --------------------------------------------------

    # Export the dashboard as a standalone HTML file.
    # Run `python -m src.dashboard` for the interactive version.
    export_dashboard_html("results/dashboard.html")


# Execute the pipeline only when this file is run directly.
if __name__ == "__main__":
    main()
