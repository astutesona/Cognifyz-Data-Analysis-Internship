"""Reproducible analysis for all four Cognifyz Level 1 tasks."""

from collections import Counter
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "dataset" / "Dataset.csv"
OUTPUT_PATH = ROOT / "Level_1" / "results_summary.md"
CITY_OUTPUT_PATH = ROOT / "Level_1" / "city_average_ratings.csv"
CHART_PATH = ROOT / "charts" / "level_1"
MIN_CITY_RATED_RESTAURANTS = 10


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
        "City",
        "Cuisines",
        "Aggregate rating",
        "Price range",
        "Has Online delivery",
    }
    frame = pd.read_csv(path, encoding="utf-8-sig")
    missing_columns = sorted(required.difference(frame.columns))
    if missing_columns:
        raise ValueError("Dataset is missing required columns: " + ", ".join(missing_columns))
    if frame.empty:
        raise ValueError("Dataset contains no restaurant rows.")
    for column in ("Aggregate rating", "Price range"):
        frame[column] = pd.to_numeric(frame[column], errors="raise")
    return frame


def save_chart(figure, path):
    figure.tight_layout()
    figure.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(figure)


def analyze(data):
    CHART_PATH.mkdir(parents=True, exist_ok=True)
    total_restaurants = int(data["Restaurant ID"].nunique())
    if total_restaurants == 0:
        raise ValueError("Dataset contains no restaurant IDs.")

    # Task 1: count each cuisine at most once per restaurant.
    cuisine_counts = Counter()
    for cuisines in data[["Restaurant ID", "Cuisines"]].itertuples(index=False):
        if pd.isna(cuisines.Cuisines):
            continue
        restaurant_cuisines = {
            cuisine.strip()
            for cuisine in str(cuisines.Cuisines).split(",")
            if cuisine.strip()
        }
        cuisine_counts.update(restaurant_cuisines)
    top_cuisines = pd.DataFrame(
        [
            {
                "Cuisine": cuisine,
                "restaurants": count,
                "share_of_restaurants_pct": count / total_restaurants * 100,
            }
            for cuisine, count in cuisine_counts.most_common(3)
        ]
    )
    if top_cuisines.empty:
        raise ValueError("No cuisine values are available to analyze.")
    top_cuisines["share_of_restaurants_pct"] = top_cuisines[
        "share_of_restaurants_pct"
    ].round(2)
    figure, axis = plt.subplots(figsize=(8, 5))
    cuisine_plot = top_cuisines.sort_values("restaurants")
    axis.barh(cuisine_plot["Cuisine"], cuisine_plot["restaurants"], color="#3B82A0")
    axis.set_title("Top Three Cuisines")
    axis.set_xlabel("Restaurants serving cuisine")
    axis.set_ylabel("Cuisine")
    save_chart(figure, CHART_PATH / "top_cuisines.png")

    # Task 2: rating zero is not a rated restaurant.
    city_stats = (
        data.groupby("City", dropna=False)
        .agg(
            restaurants=("Restaurant ID", "nunique"),
            rated_restaurants=(
                "Aggregate rating",
                lambda values: int(values.gt(0).sum()),
            ),
            average_rating=(
                "Aggregate rating",
                lambda values: values[values.gt(0)].mean(),
            ),
        )
        .reset_index()
    )
    CITY_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    city_stats.sort_values("City", na_position="last").to_csv(
        CITY_OUTPUT_PATH, index=False, encoding="utf-8-sig", float_format="%.4f"
    )
    city_counts = city_stats.sort_values(
        ["restaurants", "City"], ascending=[False, True], na_position="last"
    ).head(10)
    highest_count_city = city_counts.iloc[0]
    highest_average_city = (
        city_stats.dropna(subset=["average_rating"])
        .sort_values(
            ["average_rating", "rated_restaurants", "City"],
            ascending=[False, False, True],
            na_position="last",
        )
        .iloc[0]
    )
    supported_city_ratings = city_stats.loc[
        city_stats["rated_restaurants"] >= MIN_CITY_RATED_RESTAURANTS
    ].sort_values(
        ["average_rating", "rated_restaurants", "City"],
        ascending=[False, False, True],
        na_position="last",
    )
    highest_supported_city = supported_city_ratings.iloc[0]
    top_average_cities = supported_city_ratings.head(10)
    city_counts_table = city_counts.copy()
    city_counts_table["average_rating"] = city_counts_table["average_rating"].round(2)
    city_average_table = top_average_cities[
        ["City", "restaurants", "rated_restaurants", "average_rating"]
    ].copy()
    city_average_table["average_rating"] = city_average_table[
        "average_rating"
    ].round(3)
    figure, axes = plt.subplots(1, 2, figsize=(14, 6))
    count_plot = city_counts.sort_values("restaurants")
    axes[0].barh(count_plot["City"].astype(str), count_plot["restaurants"], color="#3B82A0")
    axes[0].set_title("Cities with Most Restaurants")
    axes[0].set_xlabel("Restaurants")
    rating_plot = top_average_cities.sort_values("average_rating")
    axes[1].barh(
        rating_plot["City"].astype(str),
        rating_plot["average_rating"],
        color="#74A66A",
    )
    axes[1].set_title(f"Highest Average Rating ({MIN_CITY_RATED_RESTAURANTS}+ rated)")
    axes[1].set_xlabel("Average aggregate rating")
    save_chart(figure, CHART_PATH / "city_analysis.png")

    # Task 3: restaurant counts and shares in each price category.
    price_distribution = (
        data.groupby("Price range")
        .agg(restaurants=("Restaurant ID", "nunique"))
        .sort_index()
        .reset_index()
    )
    price_distribution["share_of_restaurants_pct"] = (
        price_distribution["restaurants"] / total_restaurants * 100
    ).round(2)
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.bar(
        price_distribution["Price range"].astype(str),
        price_distribution["restaurants"],
        color="#E28A45",
    )
    axis.set_title("Restaurant Price Range Distribution")
    axis.set_xlabel("Price range")
    axis.set_ylabel("Number of restaurants")
    save_chart(figure, CHART_PATH / "price_range_distribution.png")

    # Task 4: delivery share uses all restaurants; rating means exclude unrated rows.
    delivery_counts = (
        data.groupby("Has Online delivery", dropna=False)
        .agg(restaurants=("Restaurant ID", "nunique"))
        .reset_index()
    )
    delivery_counts["share_of_restaurants_pct"] = (
        delivery_counts["restaurants"] / total_restaurants * 100
    ).round(2)
    rated = data.loc[data["Aggregate rating"] > 0]
    delivery_ratings = (
        rated.groupby("Has Online delivery", dropna=False)
        .agg(
            rated_restaurants=("Restaurant ID", "nunique"),
            average_rating=("Aggregate rating", "mean"),
        )
        .reset_index()
    )
    delivery_summary = delivery_counts.merge(
        delivery_ratings, on="Has Online delivery", how="left"
    )
    delivery_summary["average_rating"] = delivery_summary["average_rating"].round(2)
    yes_row = delivery_summary.loc[
        delivery_summary["Has Online delivery"].eq("Yes")
    ].iloc[0]
    delivery_status_order = ["No", "Yes"]
    delivery_summary["Has Online delivery"] = pd.Categorical(
        delivery_summary["Has Online delivery"],
        categories=delivery_status_order,
        ordered=True,
    )
    delivery_summary = delivery_summary.sort_values("Has Online delivery")
    figure, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].bar(
        delivery_summary["Has Online delivery"].astype(str),
        delivery_summary["share_of_restaurants_pct"],
        color=["#9AA6B2", "#3B82A0"],
    )
    axes[0].set_title("Online Delivery Availability")
    axes[0].set_ylabel("Share of all restaurants (%)")
    axes[1].bar(
        delivery_summary["Has Online delivery"].astype(str),
        delivery_summary["average_rating"],
        color=["#9AA6B2", "#74A66A"],
    )
    axes[1].set_title("Average Rating by Delivery Availability")
    axes[1].set_ylabel("Average rating (rated restaurants only)")
    save_chart(figure, CHART_PATH / "online_delivery.png")

    report = f"""# Level 1 Analysis Results

Dataset rows analyzed: **{len(data):,}**; distinct restaurant IDs: **{total_restaurants:,}**. Aggregate rating 0 is treated as unrated for average-rating calculations.

## Task 1 — Top cuisines

Cuisine names are split from each restaurant's comma-separated list. A restaurant is counted once per cuisine, and the percentages use all {total_restaurants:,} restaurants as the denominator.

{markdown_table(top_cuisines)}

![Top three cuisines](../charts/level_1/top_cuisines.png)

## Task 2 — City analysis

**{highest_count_city['City']}** has the most restaurants (**{int(highest_count_city['restaurants']):,}**).

The highest raw city average is **{highest_average_city['City']}** at **{highest_average_city['average_rating']:.2f}** from {int(highest_average_city['rated_restaurants'])} rated restaurants. Because this maximum has a small sample, the highest average among cities with at least {MIN_CITY_RATED_RESTAURANTS} rated restaurants is **{highest_supported_city['City']}** (**{highest_supported_city['average_rating']:.3f}**, n={int(highest_supported_city['rated_restaurants'])}).

### Ten cities with the most restaurants

{markdown_table(city_counts_table)}

### Highest average ratings among cities with at least {MIN_CITY_RATED_RESTAURANTS} rated restaurants

{markdown_table(city_average_table)}

The full average rating and rated-restaurant count for every city are available in [city_average_ratings.csv](city_average_ratings.csv).

![City restaurant counts and ratings](../charts/level_1/city_analysis.png)

## Task 3 — Price range distribution

{markdown_table(price_distribution)}

![Price range distribution](../charts/level_1/price_range_distribution.png)

## Task 4 — Online delivery

**{int(yes_row['restaurants']):,}** of {total_restaurants:,} restaurants offer online delivery (**{yes_row['share_of_restaurants_pct']:.2f}%**). Average ratings are calculated among rated restaurants only.

{markdown_table(delivery_summary)}

![Online delivery availability and average ratings](../charts/level_1/online_delivery.png)

## Method notes

- Cuisine shares may sum to more than 100% because a restaurant can serve multiple cuisines.
- City averages exclude unrated restaurants (aggregate rating 0); the report shows rated sample sizes.
- The raw highest city average can be based on very few restaurants, so a separate minimum-support comparison is shown.
- Online-delivery availability uses all restaurants; rating comparisons use rated restaurants only.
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
    print(f"Level 1 analysis complete. Report: {report_path}")


if __name__ == "__main__":
    main()
