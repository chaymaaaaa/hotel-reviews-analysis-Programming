import html as html_lib
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from dash import Dash, dcc, html, Input, Output


# Define portable paths relative to the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULTS_PATH = PROJECT_ROOT / "results"

# Information required by the course on the dashboard:
# the names of the team members and the name of the dataset.
TEAM_MEMBERS = [
    "Chaima Garoui",
    "Mariem Dridi",
    "Adam Nasri",
    "Youssef Damak"
]
DATASET_NAME = "515K Hotel Reviews Data in Europe (Booking.com, Kaggle)"
COURSE = "Programming for Data Science - ESILV"

# Plain-language explanation of each query. The course asks that
# every indicator is explained: what it is, how it is calculated
# and how to read it.
QUERY_TEXT = {
    "q1": {
        "title": "Query 1 - Satisfaction by country",
        "what": "Compares customer satisfaction and review activity "
                "in the six countries of the dataset.",
        "how": "Reviews are grouped by country. For each country we count "
               "the reviews, count the distinct hotels, and compute the "
               "mean and the median reviewer score.",
        "read": "A higher bar means guests were more satisfied on average. "
                "The mean counts every review equally, so countries with "
                "many reviews (United Kingdom) weigh the most inside their "
                "own average. Differences are small, so they do not prove "
                "that one country is better."
    },
    "q2": {
        "title": "Query 2 - Complaints that appear together",
        "what": "Finds the complaints that guests mention most often "
                "and the ones that tend to be mentioned together.",
        "how": "Negative reviews are scanned for 12 complaint categories "
               "(for example Noise or Breakfast and Food). Each review "
               "becomes a basket of complaints. FP-Growth finds the "
               "combinations that appear often (support). Association "
               "rules add confidence (how often B appears when A "
               "appears) and lift (how much more often than by chance).",
        "read": "Support is the share of reviews with the pattern. "
                "Lift above 1 means the complaints appear together more "
                "than chance would predict. It shows a link between "
                "complaints, not a cause."
    },
    "q3": {
        "title": "Query 3 - Average reviewer score over time",
        "what": "Shows how the average reviewer score changes month by "
                "month and forecasts the next months.",
        "how": "For each month, the average reviewer score is the sum of "
               "the scores given that month divided by the number of "
               "reviews of that month. The series is split by time: the "
               "model (damped Holt exponential smoothing) is fitted on "
               "the earlier months only and tested on the last four "
               "months, then compared with a naive baseline that repeats "
               "the last value. The forecast covers the four months "
               "after the end of the data (MAE and RMSE are in the "
               "notebook).",
        "read": "The solid line is the observed average reviewer score "
                "(out of 10), the dashed line is the forecast and the "
                "shaded band is its confidence interval. The dataset "
                "covers only two years, so the forecast sees only two "
                "seasonal cycles and should be read as an indication. "
                "It refers to the end of the dataset (August 2017), not "
                "to the hotels today."
    },
    "q4": {
        "title": "Query 4 - Hotel areas on the map",
        "what": "Finds districts where many hotels are close to each other "
                "and compares how satisfied guests are in each district.",
        "how": "Each hotel is one point (latitude, longitude). DBSCAN "
               "groups hotels that have at least a minimum number of "
               "neighbours within a given radius in kilometres, using real "
               "distances on the Earth. Hotels without enough neighbours "
               "are called isolated. The score of a group is the average "
               "over all its reviews.",
        "read": "Each colour on the map is one hotel area, grey points are "
                "isolated hotels. Compare the bars to see which areas "
                "score higher. The radius is a choice, so the radius "
                "table shows how the result changes with it."
    }
}


def _read_csv(path, **kwargs):
    """
    Function: _read_csv

    Purpose:
        Read a results file if it exists, so that the dashboard
        still opens when a query has not been run yet.

    Input:
        path: Path of the CSV file.
        kwargs: extra arguments for pandas.read_csv.

    Output:
        pandas DataFrame, or None when the file does not exist.
    """

    path = Path(path)
    if not path.exists():
        return None
    return pd.read_csv(path, **kwargs)


def load_results(results_path=RESULTS_PATH):
    """
    Function: load_results

    Purpose:
        Load the exported results of the four queries.

    Input:
        results_path: folder that contains the results.

    Output:
        dict of DataFrames. A value is None when the file is missing.
        Query 3 must export results/query3/forecast.csv with the
        columns Date, Actual, Forecast (and optionally Lower, Upper).
    """

    results_path = Path(results_path)

    return {
        "country": _read_csv(results_path / "country_summary.csv"),
        "complaints": _read_csv(
            results_path / "query2" / "complaint_frequencies.csv"),
        "rules": _read_csv(
            results_path / "query2" / "association_rules.csv"),
        "cooccurrence": _read_csv(
            results_path / "query2" / "complaint_cooccurrence.csv",
            index_col=0),
        "forecast": _read_csv(
            results_path / "query3" / "forecast.csv",
            parse_dates=["Date"]),
        "clusters": _read_csv(
            results_path / "query4" / "hotel_clusters.csv"),
        "cluster_summary": _read_csv(
            results_path / "query4" / "cluster_summary.csv"),
        "radius": _read_csv(
            results_path / "query4" / "radius_comparison.csv"),
        "isolated": _read_csv(
            results_path / "query4" / "clustered_vs_isolated.csv")
    }


def placeholder_figure(message):
    """
    Function: placeholder_figure

    Purpose:
        Show a clear message instead of a chart when the results
        of a query are not available yet.

    Input:
        message: text to display.

    Output:
        plotly Figure containing only the message.
    """

    figure = go.Figure()
    figure.add_annotation(
        text=message, showarrow=False, font={"size": 16}
    )
    figure.update_xaxes(visible=False)
    figure.update_yaxes(visible=False)
    figure.update_layout(height=300)
    return figure


def build_query1_figures(country):
    """
    Function: build_query1_figures

    Purpose:
        Build the charts of Query 1.

    Input:
        country: DataFrame from results/country_summary.csv.

    Output:
        list of plotly Figures: average score by country and
        number of reviews by country.
    """

    if country is None:
        return [placeholder_figure("Query 1 results not found. "
                                   "Run main.py first.")]

    ordered = country.sort_values("Average_Reviewer_Score")

    score = px.bar(
        ordered, x="Average_Reviewer_Score", y="Country",
        orientation="h", text="Average_Reviewer_Score",
        title="Average reviewer score by country",
        labels={"Average_Reviewer_Score": "Average reviewer score"}
    )
    # Start the axis at 7 so small differences are visible.
    # The title and the text above explain that differences are small.
    score.update_xaxes(range=[7, 10])

    volume = px.bar(
        ordered, x="Number_of_Reviews", y="Country", orientation="h",
        hover_data=["Number_of_Hotels"],
        title="Number of reviews by country",
        labels={"Number_of_Reviews": "Number of reviews"}
    )

    return [score, volume]


def build_query2_figures(complaints, rules, cooccurrence):
    """
    Function: build_query2_figures

    Purpose:
        Build the charts of Query 2.

    Input:
        complaints: DataFrame of individual complaint frequencies.
        rules: DataFrame of association rules.
        cooccurrence: DataFrame (matrix) of complaint pair counts.

    Output:
        list of plotly Figures.
    """

    if complaints is None or rules is None:
        return [placeholder_figure("Query 2 results not found "
                                   "in results/query2/.")]

    figures = []

    ordered = complaints.sort_values("Support_Percentage")
    figures.append(px.bar(
        ordered, x="Support_Percentage", y="Complaint_Pattern",
        orientation="h",
        title="Most frequent complaints (share of eligible reviews)",
        labels={"Support_Percentage": "Share of reviews (%)",
                "Complaint_Pattern": ""}
    ))

    rules = rules.copy()
    rules["Rule"] = rules["Antecedent"] + " -> " + rules["Consequent"]
    figures.append(px.scatter(
        rules, x="Support_Percentage", y="Confidence_Percentage",
        size="lift", hover_name="Rule",
        title="Association rules (bubble size = lift)",
        labels={"Support_Percentage": "Support (%)",
                "Confidence_Percentage": "Confidence (%)"}
    ))

    if cooccurrence is not None:
        figures.append(px.imshow(
            cooccurrence, aspect="auto", color_continuous_scale="Blues",
            title="How many reviews mention both complaints"
        ))

    return figures


def build_query3_figure(forecast):
    """
    Function: build_query3_figure

    Purpose:
        Build the forecast chart of Query 3.

    Input:
        forecast: DataFrame with columns Date, Actual, Forecast and
        optionally Lower and Upper (confidence interval).

    Output:
        plotly Figure.
    """

    if forecast is None:
        return placeholder_figure(
            "Query 3 results not found. Expected file: "
            "results/query3/forecast.csv "
            "(columns Date, Actual, Forecast)."
        )

    figure = go.Figure()
    figure.add_scatter(x=forecast["Date"], y=forecast["Actual"],
                       mode="lines+markers", name="Actual")
    figure.add_scatter(x=forecast["Date"], y=forecast["Forecast"],
                       mode="lines", name="Forecast",
                       line={"dash": "dash"})

    if {"Lower", "Upper"}.issubset(forecast.columns):
        figure.add_scatter(
            x=list(forecast["Date"]) + list(forecast["Date"])[::-1],
            y=list(forecast["Upper"]) + list(forecast["Lower"])[::-1],
            fill="toself", line={"width": 0}, opacity=0.2,
            name="Confidence interval", hoverinfo="skip"
        )

    figure.update_layout(
        title="Average reviewer score per month: actual and forecast",
        xaxis_title="Month", yaxis_title="Average reviewer score"
    )
    return figure


def build_query4_figures(clusters, cluster_summary):
    """
    Function: build_query4_figures

    Purpose:
        Build the map and the bar chart of Query 4.

    Input:
        clusters: DataFrame of hotels with their Cluster label.
        cluster_summary: DataFrame with one row per hotel area.

    Output:
        list of plotly Figures.
    """

    if clusters is None or cluster_summary is None:
        return [placeholder_figure("Query 4 results not found "
                                   "in results/query4/.")]

    # Import here to keep the dashboard module independent
    # of the clustering module when only reading results.
    from src.spatial_clustering import plot_cluster_map, plot_cluster_scores

    return [plot_cluster_map(clusters),
            plot_cluster_scores(cluster_summary)]


def build_all_sections(results):
    """
    Function: build_all_sections

    Purpose:
        Build every chart of the dashboard once, so that the
        interactive app and the HTML export show the same content.

    Input:
        results: dict returned by load_results.

    Output:
        dict: query key -> list of plotly Figures.
    """

    return {
        "q1": build_query1_figures(results["country"]),
        "q2": build_query2_figures(
            results["complaints"], results["rules"],
            results["cooccurrence"]),
        "q3": [build_query3_figure(results["forecast"])],
        "q4": build_query4_figures(
            results["clusters"], results["cluster_summary"])
    }


def explanation_block(key):
    """
    Function: explanation_block

    Purpose:
        Create the plain-language explanation of a query.

    Input:
        key: query key (q1, q2, q3 or q4).

    Output:
        Dash html.Div with what / how / how to read.
    """

    text = QUERY_TEXT[key]
    return html.Div([
        html.H3(text["title"]),
        html.P([html.B("What it shows: "), text["what"]]),
        html.P([html.B("How it is calculated: "), text["how"]]),
        html.P([html.B("How to read it: "), text["read"]])
    ], style={"background": "#f4f6f8", "padding": "12px 16px",
              "borderRadius": "8px", "marginBottom": "12px"})


def create_app(results=None):
    """
    Function: create_app

    Purpose:
        Create the interactive Dash dashboard with one tab per query.

    Input:
        results: dict from load_results (loaded if not given).

    Output:
        Dash application. Start it with app.run().
    """

    results = results if results is not None else load_results()
    sections = build_all_sections(results)

    app = Dash(__name__)

    app.layout = html.Div([
        html.H1("European Hotel Reviews - Customer Satisfaction Analysis"),
        html.P([html.B("Dataset: "), DATASET_NAME]),
        html.P([html.B("Team: "), ", ".join(TEAM_MEMBERS)]),
        html.P(COURSE),
        dcc.Tabs(id="tabs", value="q1", children=[
            dcc.Tab(label="Query 1 - Countries", value="q1"),
            dcc.Tab(label="Query 2 - Complaints", value="q2"),
            dcc.Tab(label="Query 3 - Time", value="q3"),
            dcc.Tab(label="Query 4 - Map", value="q4")
        ]),
        html.Div(id="tab-content", style={"marginTop": "16px"})
    ], style={"maxWidth": "1200px", "margin": "auto",
              "fontFamily": "sans-serif", "padding": "16px"})

    @app.callback(Output("tab-content", "children"),
                  Input("tabs", "value"))
    def render_tab(tab):
        """Show the explanation and charts of the selected query."""

        graphs = [dcc.Graph(figure=figure) for figure in sections[tab]]
        return html.Div([explanation_block(tab)] + graphs)

    return app


def export_dashboard_html(output_path, results=None):
    """
    Function: export_dashboard_html

    Purpose:
        Export the whole dashboard as one standalone HTML file.
        The course asks for an HTML or PDF file as evidence that
        the dashboard works. Charts stay interactive offline.

    Input:
        output_path: destination .html file.
        results: dict from load_results (loaded if not given).

    Output:
        None. Writes the HTML file.
    """

    results = results if results is not None else load_results()
    sections = build_all_sections(results)

    escape = html_lib.escape
    parts = [
        "<!DOCTYPE html><html><head><meta charset='utf-8'>",
        "<title>European Hotel Reviews - Dashboard</title>",
        "<style>body{font-family:sans-serif;max-width:1200px;"
        "margin:auto;padding:16px}.box{background:#f4f6f8;"
        "padding:12px 16px;border-radius:8px;margin-bottom:12px}"
        "</style></head><body>",
        "<h1>European Hotel Reviews - Customer Satisfaction "
        "Analysis</h1>",
        f"<p><b>Dataset:</b> {escape(DATASET_NAME)}</p>",
        f"<p><b>Team:</b> {escape(', '.join(TEAM_MEMBERS))}</p>",
        f"<p>{escape(COURSE)}</p>"
    ]

    # Plotly.js is embedded once (first chart), so the file works offline.
    first_chart = True
    for key in ["q1", "q2", "q3", "q4"]:
        text = QUERY_TEXT[key]
        parts.append(
            f"<h2>{escape(text['title'])}</h2><div class='box'>"
            f"<p><b>What it shows:</b> {escape(text['what'])}</p>"
            f"<p><b>How it is calculated:</b> {escape(text['how'])}</p>"
            f"<p><b>How to read it:</b> {escape(text['read'])}</p></div>"
        )
        for figure in sections[key]:
            parts.append(figure.to_html(
                full_html=False,
                include_plotlyjs=True if first_chart else False
            ))
            first_chart = False

    parts.append("</body></html>")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("".join(parts), encoding="utf-8")

    print("\n--- DASHBOARD EXPORTED ---")
    print(f"Location: {output_path}")


# Start the interactive dashboard only when this file is run directly.
if __name__ == "__main__":
    create_app().run(debug=False)
