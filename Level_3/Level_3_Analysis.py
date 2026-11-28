"""Reproducible analysis for all three Cognifyz Level 3 tasks."""

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "dataset" / "Dataset.csv"
OUTPUT_PATH = ROOT / "Level_3" / "results_summary.md"
CHART_PATH = ROOT / "charts" / "level_3"


def markdown_table(frame):
    """Render a small DataFrame as a Markdown table without extra dependencies."""
    headers = [str(column) for column in frame.columns]
    rows = []
    for row in frame.itertuples(index=False, name=None):
        rows.append(
            [
                "" if pd.isna(value) else str(value).replace("|", r"\|")
                for value in row
            ]
        )
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(row) + " |" for row in rows)
    return "\n".join(lines)


def load_dataset(path):
    required = {
        "Restaurant ID",
        "Restaurant Name",
        "City",
        "Votes",
        "Aggregate rating",
        "Price range",
        "Has Online delivery",
        "Has Table booking",
    }
    frame = pd.read_csv(path, encoding="utf-8-sig")
    missing_columns = sorted(required.difference(frame.columns))
    if missing_columns:
        raise ValueError("Dataset is missing required columns: " + ", ".join(missing_columns))
    if frame.empty:
        raise ValueError("Dataset contains no restaurant rows.")
    for column in ("Votes", "Aggregate rating", "Price range"):
        frame[column] = pd.to_numeric(frame[column], errors="raise")
    return frame


def save_chart(figure, path):
    figure.tight_layout()
    figure.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(figure)


def analyze(data):
    CHART_PATH.mkdir(parents=True, exist_ok=True)

    # Task 1: distinguish actual review text from categorical rating labels.
    review_columns = [
        column
        for column in data.columns
        if "review" in column.lower() or "comment" in column.lower()
    ]
    if review_columns:
        review_note = (
            "Review-like text column(s) are available: "
            + ", ".join(review_columns)
            + ". The supplied schema does not identify a review-text field with confidence; "
            "inspect its source and join key before treating it as customer review text."
        )
    else:
        review_note = (
            "Not computable from this dataset: it contains no customer review or comment text "
            "column. The `Rating text` field contains categorical labels such as Average and "
            "Excellent, not review text, so positive/negative keywords, average review length, "
            "and review-length/rating relationship cannot be calculated without another source."
        )
    positive_count = 0
    negative_count = 0
    positive_pct = 0.0
    negative_pct = 0.0
    positive_category = "Unavailable"
    negative_category = "Unavailable"
    rating_text_table = "Rating text category proxy is unavailable in this dataset."
    rating_text_chart = ""
    if "Rating text" in data.columns:
        sentiment_labels = {
            "Poor": "Negative category proxy",
            "Average": "Neutral category proxy",
            "Good": "Positive category proxy",
            "Very Good": "Positive category proxy",
            "Excellent": "Positive category proxy",
            "Not rated": "Unrated",
        }
        rating_text = data["Rating text"].fillna("Missing").astype(str)
        rating_text_counts = (
            rating_text.value_counts()
            .rename_axis("Rating category")
            .rename("restaurants")
            .reset_index()
        )
        rating_text_counts["category interpretation"] = (
            rating_text_counts["Rating category"]
            .map(sentiment_labels)
            .fillna("Unclassified")
        )
        rating_text_counts["share of dataset (%)"] = (
            rating_text_counts["restaurants"] / len(data) * 100
        ).round(2)
        rating_text_counts = rating_text_counts[
            [
                "Rating category",
                "category interpretation",
                "restaurants",
                "share of dataset (%)",
            ]
        ]
        rated_category_count = int(rating_text.isin(sentiment_labels).sum() - rating_text.eq("Not rated").sum())
        positive_count = int(rating_text.isin(["Good", "Very Good", "Excellent"]).sum())
        negative_count = int(rating_text.eq("Poor").sum())
        positive_label_counts = rating_text.loc[
            rating_text.isin(["Good", "Very Good", "Excellent"])
        ].value_counts()
        positive_category = (
            positive_label_counts.idxmax()
            if not positive_label_counts.empty
            else "No positive category present"
        )
        negative_category = "Poor" if negative_count else "No negative category present"
        positive_pct = positive_count / rated_category_count * 100 if rated_category_count else 0
        negative_pct = negative_count / rated_category_count * 100 if rated_category_count else 0
        rating_text_table = markdown_table(rating_text_counts)

        figure, axis = plt.subplots(figsize=(9, 5))
        ordered_counts = rating_text.value_counts().reindex(
            ["Not rated", "Poor", "Average", "Good", "Very Good", "Excellent"],
            fill_value=0,
        )
        ordered_counts.plot(kind="bar", color="#6C8EAD", ax=axis)
        axis.set_title("Rating Text Categories (sentiment proxy, not review text)")
        axis.set_xlabel("Rating category")
        axis.set_ylabel("Restaurants")
        axis.tick_params(axis="x", rotation=20)
        save_chart(figure, CHART_PATH / "rating_text_proxy.png")
        rating_text_chart = (
            "![Rating text category proxy](../charts/level_3/rating_text_proxy.png)"
        )

    # Task 2: vote extremes and vote/rating association.
    max_votes = int(data["Votes"].max())
    min_votes = int(data["Votes"].min())
    highest_voted = data.loc[data["Votes"].eq(max_votes)].sort_values(
        ["Restaurant Name", "City"]
    )
    lowest_voted = data.loc[data["Votes"].eq(min_votes)].sort_values(
        ["Restaurant Name", "City"]
    ).head(10)
    zero_vote_count = int(data["Votes"].eq(0).sum())
    rated = data.loc[data["Aggregate rating"] > 0].copy()
    all_rows_correlation = float(data["Votes"].corr(data["Aggregate rating"]))
    rated_correlation = float(rated["Votes"].corr(rated["Aggregate rating"]))
    top_votes = data.sort_values(
        ["Votes", "Restaurant Name", "City"], ascending=[False, True, True]
    ).head(10)
    figure, axis = plt.subplots(figsize=(9, 6))
    axis.scatter(
        rated["Votes"],
        rated["Aggregate rating"],
        alpha=0.28,
        s=18,
        color="#3B82A0",
        edgecolors="none",
    )
    axis.set_xscale("symlog", linthresh=1)
    axis.set_title("Votes and Aggregate Ratings (rated restaurants)")
    axis.set_xlabel("Votes (symmetric log scale)")
    axis.set_ylabel("Aggregate rating")
    axis.text(
        0.02,
        0.96,
        f"Pearson r = {rated_correlation:.3f}",
        transform=axis.transAxes,
        va="top",
    )
    save_chart(figure, CHART_PATH / "votes_vs_rating.png")

    # Task 3: compare service availability rates within each price category.
    price_services = (
        data.groupby("Price range")
        .agg(
            restaurants=("Restaurant ID", "nunique"),
            online_delivery_pct=("Has Online delivery", lambda values: values.eq("Yes").mean() * 100),
            table_booking_pct=("Has Table booking", lambda values: values.eq("Yes").mean() * 100),
        )
        .sort_index()
        .reset_index()
    )
    online_rates = price_services.set_index("Price range")["online_delivery_pct"]
    booking_rates = price_services.set_index("Price range")["table_booking_pct"]
    figure, axis = plt.subplots(figsize=(9, 5))
    axis.bar(
        price_services["Price range"] - 0.18,
        price_services["online_delivery_pct"],
        width=0.36,
        label="Online delivery",
        color="#E28A45",
    )
    axis.bar(
        price_services["Price range"] + 0.18,
        price_services["table_booking_pct"],
        width=0.36,
        label="Table booking",
        color="#3B82A0",
    )
    axis.set_title("Service Availability by Price Range")
    axis.set_xlabel("Price range (1 = lowest, 4 = highest)")
    axis.set_ylabel("Restaurants offering service (%)")
    axis.set_xticks(price_services["Price range"])
    axis.set_ylim(0, 100)
    axis.legend()
    save_chart(figure, CHART_PATH / "price_range_services.png")

    highest_table = highest_voted[
        ["Restaurant Name", "City", "Votes", "Aggregate rating"]
    ].copy()
    lowest_table = lowest_voted[
        ["Restaurant Name", "City", "Votes", "Aggregate rating"]
    ].copy()
    top_votes_table = top_votes[
        ["Restaurant Name", "City", "Votes", "Aggregate rating"]
    ].copy()
    services_table = price_services.copy()
    services_table["online_delivery_pct"] = services_table["online_delivery_pct"].round(2)
    services_table["table_booking_pct"] = services_table["table_booking_pct"].round(2)

    report = f"""# Level 3 Analysis Results

Dataset rows analyzed: **{len(data):,}**.

## Task 1 — Restaurant reviews

**Source limitation:** {review_note}

As a clearly limited proxy, the rating categories classify **{positive_count:,}** restaurants as positive labels ({positive_pct:.2f}% of rated category entries) and **{negative_count:,}** as negative labels ({negative_pct:.2f}%). The most common positive label is **{positive_category}**; the negative label is **{negative_category}**.

{rating_text_table}

{rating_text_chart}

These are category counts, not positive/negative review keywords. Average review length and the relationship between review length and rating remain unavailable because the source has no written reviews.

## Task 2 — Votes analysis

The highest vote count is **{max_votes:,}**. The highest-voted restaurant(s) are:

{markdown_table(highest_table)}

The lowest vote count is **{min_votes:,}**; **{zero_vote_count:,}** restaurants are tied at that minimum. The table shows up to ten of the tied lowest-vote restaurants.

{markdown_table(lowest_table)}

Among rated restaurants (rating greater than zero; n={len(rated):,}), votes and ratings have a Pearson correlation of **{rated_correlation:.3f}**. Including unrated entries with rating zero, the correlation is **{all_rows_correlation:.3f}**. This is an association, not evidence that votes cause higher ratings.

### Ten highest vote counts

{markdown_table(top_votes_table)}

![Votes and aggregate rating](../charts/level_3/votes_vs_rating.png)

## Task 3 — Price range vs. online delivery and table booking

Table booking is more available in the highest price range than the lowest (**{booking_rates.iloc[0]:.2f}%** vs. **{booking_rates.iloc[-1]:.2f}%**), so the endpoints support a positive relationship. Online delivery is **not** more available at the highest price range than the lowest (**{online_rates.iloc[0]:.2f}%** vs. **{online_rates.iloc[-1]:.2f}%**); its highest rate is in price range {int(online_rates.idxmax())} ({online_rates.max():.2f}%). Thus, the pattern differs by service.

{markdown_table(services_table)}

![Online delivery and table booking by price range](../charts/level_3/price_range_services.png)

## Method notes

- Vote/rating correlations are Pearson correlations; rating-zero rows are treated as unrated for the primary comparison.
- Service rates use the number of restaurants in each price range as the denominator.
- An endpoint comparison describes the observed pattern and does not establish causation.
"""
    OUTPUT_PATH.write_text(report, encoding="utf-8")
    return OUTPUT_PATH


def main():
    dataset_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA_PATH
    if not dataset_path.is_file():
        raise FileNotFoundError(
            f"Dataset not found at {dataset_path}. Copy Dataset.csv into the repository's dataset folder "
            "or pass the CSV path as the first argument."
        )
    report_path = analyze(load_dataset(dataset_path))
    print(f"Level 3 analysis complete. Report: {report_path}")


if __name__ == "__main__":
    main()
