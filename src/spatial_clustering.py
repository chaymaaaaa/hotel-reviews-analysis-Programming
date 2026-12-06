import numpy as np
import pandas as pd
import plotly.express as px
from pathlib import Path
from sklearn.cluster import DBSCAN


# Define a portable directory for Query 4 results.
RESULTS_PATH = (
    Path(__file__).resolve().parents[1] / "results" / "query4"
)

# Mean radius of the Earth in kilometres. DBSCAN with the
# haversine metric works on angles (radians), so distances
# in kilometres must be divided by this radius.
EARTH_RADIUS_KM = 6371.0088

# Label that DBSCAN gives to isolated points (no cluster).
NOISE_LABEL = -1

# Starting view of the map: the six countries of the dataset
# (UK, France, Spain, Netherlands, Austria, Italy) fit on screen.
EUROPE_CENTER = {"lat": 47.0, "lon": 6.0}
EUROPE_ZOOM = 4


def prepare_hotel_locations(df):
    """
    Function: prepare_hotel_locations

    Purpose:
        Convert the review-level dataset into a hotel-level
        table. Spatial clustering needs one point per hotel,
        otherwise hotels with many reviews would count as
        many points and distort the density.

    Input:
        df: pandas DataFrame containing cleaned hotel reviews,
        including Hotel_ID, Country, lat, lng and Reviewer_Score.

    Output:
        pandas DataFrame with one row per hotel that has valid
        coordinates: Hotel_ID, Country, lat, lng,
        Number_of_Reviews and Average_Reviewer_Score.
    """

    # Group the reviews of each hotel into a single row.
    # Median coordinates protect against a rare typing error
    # in one review row of the same hotel.
    hotels = (
        df.groupby("Hotel_ID")
        .agg(
            Country=("Country", "first"),
            lat=("lat", "median"),
            lng=("lng", "median"),
            Number_of_Reviews=("Reviewer_Score", "size"),
            Average_Reviewer_Score=("Reviewer_Score", "mean")
        )
        .reset_index()
    )

    # Hotels without coordinates cannot be placed on a map.
    # They are excluded from Query 4 only; they stay in the
    # other queries (see preprocessing decisions).
    total_hotels = len(hotels)
    hotels = hotels.dropna(subset=["lat", "lng"])

    # Keep only physically possible coordinates.
    valid = hotels["lat"].between(-90, 90) & hotels["lng"].between(-180, 180)
    hotels = hotels[valid].reset_index(drop=True)

    print("\n--- QUERY 4: HOTEL LOCATIONS ---")
    print(f"Hotels in the dataset: {total_hotels}")
    print(f"Hotels with valid coordinates: {len(hotels)}")
    print(f"Hotels excluded (no coordinates): {total_hotels - len(hotels)}")

    return hotels


def cluster_hotels(hotels, eps_km=1.0, min_samples=5):
    """
    Function: cluster_hotels

    Purpose:
        Find groups of hotels that are close to each other
        (hotel districts) using DBSCAN with real distances
        on the Earth (haversine). A hotel belongs to a group
        if at least min_samples hotels lie within eps_km of it.
        Hotels with no such neighbourhood are labelled as
        isolated (cluster -1).

    Input:
        hotels: pandas DataFrame from prepare_hotel_locations.
        eps_km: neighbourhood radius in kilometres.
        min_samples: minimum number of hotels (including the
        hotel itself) needed to form a dense area.

    Output:
        Copy of hotels with a new column Cluster
        (0, 1, 2... for groups, -1 for isolated hotels).
    """

    # DBSCAN with the haversine metric expects [lat, lng] in radians.
    coordinates = np.radians(hotels[["lat", "lng"]].to_numpy())

    # Convert the radius from kilometres to radians.
    eps_radians = eps_km / EARTH_RADIUS_KM

    model = DBSCAN(
        eps=eps_radians,
        min_samples=min_samples,
        metric="haversine",
        algorithm="ball_tree"
    )

    # Fit the model and store one label per hotel.
    result = hotels.copy()
    result["Cluster"] = model.fit_predict(coordinates)

    return result


def summarize_clusters(clustered):
    """
    Function: summarize_clusters

    Purpose:
        Describe each hotel group with simple indicators so
        that districts can be compared.

    Input:
        clustered: pandas DataFrame from cluster_hotels.

    Output:
        pandas DataFrame with one row per cluster: Cluster,
        Country, Number_of_Hotels, Number_of_Reviews,
        Average_Reviewer_Score (weighted by reviews),
        Center_lat and Center_lng. Sorted by score.
    """

    groups = clustered[clustered["Cluster"] != NOISE_LABEL]

    if groups.empty:
        return pd.DataFrame(columns=[
            "Cluster", "Country", "Number_of_Hotels",
            "Number_of_Reviews", "Average_Reviewer_Score",
            "Center_lat", "Center_lng"
        ])

    rows = []
    for cluster_id, group in groups.groupby("Cluster"):
        reviews = group["Number_of_Reviews"].sum()

        # Weighted mean = average over all reviews of the group,
        # so a hotel with 2,000 reviews counts more than one
        # with 20. This matches the Query 1 definition.
        weighted_score = np.average(
            group["Average_Reviewer_Score"],
            weights=group["Number_of_Reviews"]
        )

        rows.append({
            "Cluster": cluster_id,
            "Country": group["Country"].mode().iloc[0],
            "Number_of_Hotels": len(group),
            "Number_of_Reviews": int(reviews),
            "Average_Reviewer_Score": weighted_score,
            "Center_lat": group["lat"].mean(),
            "Center_lng": group["lng"].mean()
        })

    summary = pd.DataFrame(rows)
    summary = summary.sort_values(
        "Average_Reviewer_Score", ascending=False
    ).reset_index(drop=True)

    return summary.round(3)


def compare_clustered_vs_isolated(clustered):
    """
    Function: compare_clustered_vs_isolated

    Purpose:
        Answer a simple question: do hotels located in a dense
        hotel area get different scores from isolated hotels?

    Input:
        clustered: pandas DataFrame from cluster_hotels.

    Output:
        pandas DataFrame with two rows (In a hotel area /
        Isolated) giving number of hotels, number of reviews
        and the review-weighted average score.
    """

    rows = []
    labels = [
        ("In a hotel area", clustered["Cluster"] != NOISE_LABEL),
        ("Isolated", clustered["Cluster"] == NOISE_LABEL)
    ]

    for name, mask in labels:
        part = clustered[mask]
        if part.empty:
            score = np.nan
        else:
            score = np.average(
                part["Average_Reviewer_Score"],
                weights=part["Number_of_Reviews"]
            )
        rows.append({
            "Group": name,
            "Number_of_Hotels": len(part),
            "Number_of_Reviews": int(part["Number_of_Reviews"].sum()),
            "Average_Reviewer_Score": score
        })

    return pd.DataFrame(rows).round(3)


def evaluate_eps_values(hotels, eps_values=(0.5, 1.0, 2.0, 5.0),
                        min_samples=5):
    """
    Function: evaluate_eps_values

    Purpose:
        Justify the choice of the radius. DBSCAN depends on
        eps, so several values are tried and compared.

    Input:
        hotels: pandas DataFrame from prepare_hotel_locations.
        eps_values: radii in kilometres to test.
        min_samples: minimum hotels needed for a dense area.

    Output:
        pandas DataFrame with, for each radius, the number of
        clusters and the share of isolated hotels.
    """

    rows = []
    for eps_km in eps_values:
        labels = cluster_hotels(hotels, eps_km, min_samples)["Cluster"]
        rows.append({
            "Radius_km": eps_km,
            "Number_of_Clusters": labels[labels != NOISE_LABEL].nunique(),
            "Isolated_Hotels_Percent": 100 * (labels == NOISE_LABEL).mean()
        })

    return pd.DataFrame(rows).round(2)


def plot_cluster_map(clustered):
    """
    Function: plot_cluster_map

    Purpose:
        Show the hotel groups on an interactive map. Each colour
        is one group; grey points are isolated hotels.

    Input:
        clustered: pandas DataFrame from cluster_hotels.

    Output:
        plotly Figure (open-street-map, no access token needed).
    """

    data = clustered.copy()

    # Text labels give discrete colours instead of a gradient.
    data["Group"] = np.where(
        data["Cluster"] == NOISE_LABEL,
        "Isolated",
        "Area " + data["Cluster"].astype(str)
    )

    figure = px.scatter_map(
        data,
        lat="lat",
        lon="lng",
        color="Group",
        size="Number_of_Reviews",
        size_max=14,
        hover_name="Hotel_ID",
        hover_data={
            "Country": True,
            "Average_Reviewer_Score": ":.2f",
            "Number_of_Reviews": True,
            "lat": False,
            "lng": False,
            "Group": False
        },
        color_discrete_map={"Isolated": "lightgrey"},
        center=EUROPE_CENTER,
        zoom=EUROPE_ZOOM,
        height=600,
        title="Query 4 - Hotel areas found by DBSCAN"
    )
    figure.update_layout(
        map_style="open-street-map",
        margin={"r": 0, "t": 40, "l": 0, "b": 0},
        showlegend=False
    )

    return figure


def plot_cluster_scores(summary, top_n=10):
    """
    Function: plot_cluster_scores

    Purpose:
        Compare the average satisfaction of the largest areas.

    Input:
        summary: pandas DataFrame from summarize_clusters.
        top_n: number of largest areas (by hotels) to show.

    Output:
        plotly Figure (horizontal bar chart).
    """

    largest = summary.nlargest(top_n, "Number_of_Hotels").copy()
    largest["Area"] = (
        largest["Country"] + " - area " + largest["Cluster"].astype(str)
    )
    largest = largest.sort_values("Average_Reviewer_Score")

    figure = px.bar(
        largest,
        x="Average_Reviewer_Score",
        y="Area",
        orientation="h",
        hover_data=["Number_of_Hotels", "Number_of_Reviews"],
        title=f"Query 4 - Average score of the {top_n} largest hotel areas",
        labels={"Average_Reviewer_Score": "Average reviewer score"}
    )
    figure.update_layout(height=450)

    return figure


def save_spatial_results(clustered, summary, comparison, eps_table):
    """
    Function: save_spatial_results

    Purpose:
        Export Query 4 results so that the dashboard and the
        presentation can use them without re-running the model.

    Input:
        clustered, summary, comparison, eps_table: DataFrames
        produced by the functions above.

    Output:
        None. Saves four CSV files in results/query4/.
    """

    RESULTS_PATH.mkdir(parents=True, exist_ok=True)

    clustered.to_csv(RESULTS_PATH / "hotel_clusters.csv", index=False)
    summary.to_csv(RESULTS_PATH / "cluster_summary.csv", index=False)
    comparison.to_csv(RESULTS_PATH / "clustered_vs_isolated.csv", index=False)
    eps_table.to_csv(RESULTS_PATH / "radius_comparison.csv", index=False)

    print("\n--- QUERY 4 RESULTS SAVED ---")
    print(f"Location: {RESULTS_PATH}")


def run_spatial_clustering(df, eps_km=1.0, min_samples=5):
    """
    Function: run_spatial_clustering

    Purpose:
        Run the complete Query 4 pipeline so that main.py
        needs only one call.

    Input:
        df: cleaned review-level DataFrame.
        eps_km: DBSCAN radius in kilometres.
        min_samples: minimum hotels needed for a dense area.

    Output:
        Tuple (clustered, summary, comparison, eps_table).
    """

    hotels = prepare_hotel_locations(df)
    clustered = cluster_hotels(hotels, eps_km, min_samples)
    summary = summarize_clusters(clustered)
    comparison = compare_clustered_vs_isolated(clustered)
    eps_table = evaluate_eps_values(hotels, min_samples=min_samples)

    print("\n--- QUERY 4: SPATIAL CLUSTERING ---")
    print(f"Radius: {eps_km} km | minimum hotels: {min_samples}")
    print(f"Hotel areas found: {len(summary)}")
    print(comparison.to_string(index=False))
    print("\nRadius comparison:")
    print(eps_table.to_string(index=False))

    save_spatial_results(clustered, summary, comparison, eps_table)

    return clustered, summary, comparison, eps_table
