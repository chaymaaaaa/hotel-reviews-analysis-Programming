import numpy as np
import pandas as pd
import pytest

from src.spatial_clustering import (
    prepare_hotel_locations,
    cluster_hotels,
    summarize_clusters,
    compare_clustered_vs_isolated,
    evaluate_eps_values,
    plot_cluster_map,
    NOISE_LABEL
)


@pytest.fixture
def hotels():
    """
    Create a controlled hotel-level dataset.

    Input:
        None.

    Output:
        pandas DataFrame with two dense groups of 5 hotels
        (about 100 m wide, in Paris and in Rome) and one
        isolated hotel far away from both groups.
    """

    rng = np.random.default_rng(0)

    # 0.001 degree is roughly 100 metres.
    paris = pd.DataFrame({
        "Hotel_ID": [f"P{i}" for i in range(5)],
        "Country": "France",
        "lat": 48.85 + rng.uniform(0, 0.001, 5),
        "lng": 2.35 + rng.uniform(0, 0.001, 5),
        "Number_of_Reviews": [100, 100, 100, 100, 100],
        "Average_Reviewer_Score": [9.0, 9.0, 9.0, 9.0, 9.0]
    })
    rome = pd.DataFrame({
        "Hotel_ID": [f"R{i}" for i in range(5)],
        "Country": "Italy",
        "lat": 41.90 + rng.uniform(0, 0.001, 5),
        "lng": 12.50 + rng.uniform(0, 0.001, 5),
        "Number_of_Reviews": [100, 100, 100, 100, 300],
        "Average_Reviewer_Score": [8.0, 8.0, 8.0, 8.0, 7.0]
    })
    alone = pd.DataFrame({
        "Hotel_ID": ["A0"],
        "Country": "Spain",
        "lat": [40.0],
        "lng": [-3.0],
        "Number_of_Reviews": [50],
        "Average_Reviewer_Score": [6.0]
    })

    return pd.concat([paris, rome, alone], ignore_index=True)


def test_prepare_one_row_per_hotel_and_drop_missing_coordinates():
    """Verify one row per hotel and exclusion of missing coordinates."""

    reviews = pd.DataFrame({
        "Hotel_ID": ["A", "A", "B", "C"],
        "Country": ["France", "France", "Italy", "Spain"],
        "lat": [48.0, 48.0, np.nan, 40.0],
        "lng": [2.0, 2.0, np.nan, -3.0],
        "Reviewer_Score": [8.0, 10.0, 7.0, 9.0]
    })

    result = prepare_hotel_locations(reviews)

    # Hotel B has no coordinates and must be excluded.
    assert set(result["Hotel_ID"]) == {"A", "C"}
    assert result.loc[result["Hotel_ID"] == "A",
                      "Number_of_Reviews"].iloc[0] == 2
    assert result.loc[result["Hotel_ID"] == "A",
                      "Average_Reviewer_Score"].iloc[0] == 9.0


def test_prepare_rejects_impossible_coordinates():
    """Verify that impossible latitudes are removed."""

    reviews = pd.DataFrame({
        "Hotel_ID": ["A", "B"],
        "Country": ["France", "France"],
        "lat": [48.0, 95.0],
        "lng": [2.0, 2.0],
        "Reviewer_Score": [8.0, 8.0]
    })

    result = prepare_hotel_locations(reviews)

    assert list(result["Hotel_ID"]) == ["A"]


def test_dense_groups_and_isolated_hotel(hotels):
    """Verify two clusters and one isolated hotel."""

    result = cluster_hotels(hotels, eps_km=1.0, min_samples=5)

    clusters = set(result["Cluster"]) - {NOISE_LABEL}
    assert len(clusters) == 2

    # The Spanish hotel is alone, so it must be isolated.
    spain = result.loc[result["Hotel_ID"] == "A0", "Cluster"].iloc[0]
    assert spain == NOISE_LABEL

    # Hotels of the same city must share one cluster.
    paris = result[result["Hotel_ID"].str.startswith("P")]["Cluster"]
    assert paris.nunique() == 1


def test_radius_is_in_kilometres():
    """Verify that eps is expressed in kilometres."""

    # Two points about 0.55 km apart (0.005 degree of latitude).
    pair = pd.DataFrame({
        "Hotel_ID": ["A", "B"],
        "Country": ["France", "France"],
        "lat": [48.850, 48.855],
        "lng": [2.35, 2.35],
        "Number_of_Reviews": [10, 10],
        "Average_Reviewer_Score": [8.0, 8.0]
    })

    close = cluster_hotels(pair, eps_km=1.0, min_samples=2)
    far = cluster_hotels(pair, eps_km=0.1, min_samples=2)

    assert (close["Cluster"] != NOISE_LABEL).all()
    assert (far["Cluster"] == NOISE_LABEL).all()


def test_summary_uses_review_weights(hotels):
    """Verify the review-weighted score of a cluster."""

    clustered = cluster_hotels(hotels, eps_km=1.0, min_samples=5)
    summary = summarize_clusters(clustered)

    italy = summary[summary["Country"] == "Italy"].iloc[0]

    # (4 * 100 * 8 + 300 * 7) / 700 = 5300 / 700 = 7.571...
    assert italy["Average_Reviewer_Score"] == pytest.approx(7.571, abs=0.001)
    assert italy["Number_of_Hotels"] == 5
    assert italy["Number_of_Reviews"] == 700


def test_summary_sorted_by_score(hotels):
    """Verify that the best area comes first."""

    clustered = cluster_hotels(hotels, eps_km=1.0, min_samples=5)
    summary = summarize_clusters(clustered)

    assert summary.iloc[0]["Country"] == "France"


def test_summary_without_clusters_is_empty(hotels):
    """Verify that no cluster gives an empty summary, not an error."""

    clustered = cluster_hotels(hotels, eps_km=0.001, min_samples=5)
    summary = summarize_clusters(clustered)

    assert summary.empty


def test_clustered_vs_isolated(hotels):
    """Verify counts of clustered and isolated hotels."""

    clustered = cluster_hotels(hotels, eps_km=1.0, min_samples=5)
    comparison = compare_clustered_vs_isolated(clustered).set_index("Group")

    assert comparison.loc["In a hotel area", "Number_of_Hotels"] == 10
    assert comparison.loc["Isolated", "Number_of_Hotels"] == 1
    assert comparison.loc["Isolated", "Average_Reviewer_Score"] == 6.0


def test_eps_comparison_table(hotels):
    """Verify one row per radius and a valid isolated percentage."""

    table = evaluate_eps_values(hotels, eps_values=(0.5, 1.0), min_samples=5)

    assert list(table["Radius_km"]) == [0.5, 1.0]
    assert table["Isolated_Hotels_Percent"].between(0, 100).all()


def test_map_has_one_point_per_hotel(hotels):
    """Verify that the map draws every hotel."""

    clustered = cluster_hotels(hotels, eps_km=1.0, min_samples=5)
    figure = plot_cluster_map(clustered)

    points = sum(len(trace.lat) for trace in figure.data)
    assert points == len(hotels)
