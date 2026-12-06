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

from src.forecasting import (
    run_forecasting_pipeline,
    save_forecast_results,
    plot_forecast_results
)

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
        saves the cleaned dataset, exports analytical query
        indicators, generates visualizations and exports
        the dashboard.
    """

    # --------------------------------------------------
    # 1. Data collection
    # --------------------------------------------------

    # Load the original hotel reviews dataset.
    df = load_data()

    # --------------------------------------------------
    # 2. Exploratory data analysis
    # --------------------------------------------------

    # Understand the dataset structure, quality,
    # temporal coverage and geographical distribution.
    explore_data(df)
    analyze_data_quality(df)
    explore_temporal_spatial(df)

    # Generate exploratory visualizations.
    plot_eda(df)

    # --------------------------------------------------
    # 3. Data preprocessing and transformation
    # --------------------------------------------------

    # Prepare a consistent dataset for all analytical queries.
    cleaned_df = clean_data(df)

    # Save the cleaned dataset for reproducibility.
    save_cleaned_data(cleaned_df)

    # --------------------------------------------------
    # 4. Query 1: Grouping and aggregation
    # --------------------------------------------------

    # Calculate country-level analytical indicators.
    country_summary = aggregate_by_country(cleaned_df)

    # Export the analytical results.
    save_aggregation_results(country_summary)

    # --------------------------------------------------
    # 5. Visualization and interpretation (Query 1)
    # --------------------------------------------------

    # Generate charts to support interpretation of Query 1.
    plot_country_summary(country_summary)

    # --------------------------------------------------
    # 6. Query 3: Temporal analysis and forecasting
    # --------------------------------------------------

    # Aggregate satisfaction over time, evaluate forecast
    # accuracy against a naive baseline, export
    # results/query3/forecast.csv and save the chart.
    forecast_bundle = run_forecasting_pipeline(cleaned_df)
    save_forecast_results(forecast_bundle["forecast_table"])
    plot_forecast_results(forecast_bundle)

    # --------------------------------------------------
    # 7. Query 4: Spatial clustering of hotels
    # --------------------------------------------------

    # Group hotels that are close to each other into hotel areas
    # with DBSCAN, compare their satisfaction and export the results.
    run_spatial_clustering(cleaned_df)

    # --------------------------------------------------
    # 8. Interactive dashboard (static HTML export)
    # --------------------------------------------------

    # Export the dashboard as a standalone HTML file that shows
    # the results found in the results/ folder.
    # Run `python -m src.dashboard` for the interactive version.
    export_dashboard_html("results/dashboard.html")

    # Query 2 reads/exports in results/query2/; its pipeline call
    # can be added alongside once Maryem's integration hook is ready.


# Execute the pipeline only when this file is run directly.
# Importing this module does not automatically run the analysis.
if __name__ == "__main__":
    main()