"""Reproducible analysis for all four Cognifyz Level 2 tasks."""

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "dataset" / "Dataset.csv"
OUTPUT_PATH = ROOT / "Level_2" / "results_summary.md"
CHART_PATH = ROOT / "charts" / "level_2"
MIN_CUISINE_SUPPORT = 20
MIN_CHAIN_SUPPORT = 5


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
        "Longitude",
        "Latitude",
        "Cuisines",
        "Aggregate rating",
        "Votes",
    }
    frame = pd.read_csv(path, encoding="utf-8-sig")
    missing_columns = sorted(required.difference(frame.columns))
    if missing_columns:
        raise ValueError("Dataset is missing required columns: " + ", ".join(missing_columns))
    if frame.empty:
        raise ValueError("Dataset contains no restaurant rows.")
    for column in ("Longitude", "Latitude", "Aggregate rating", "Votes"):
        frame[column] = pd.to_numeric(frame[column], errors="raise")
    return frame


def normalized_cuisines(value):
    if pd.isna(value) or not str(value).strip():
        return "Unknown"
    parts = {part.strip() for part in str(value).split(",") if part.strip()}
    return ", ".join(sorted(parts)) if parts else "Unknown"


def save_chart(figure, path):
    figure.tight_layout()
    figure.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(figure)


def analyze(data):
    CHART_PATH.mkdir(parents=True, exist_ok=True)
    rated = data.loc[data["Aggregate rating"] > 0].copy()
    unrated_count = int(data["Aggregate rating"].eq(0).sum())

    # Task 1: aggregate rating distribution and restaurant votes.
    rating_labels = ["0-1", "1-2", "2-3", "3-4", "4-5"]
    rating_bins = pd.cut(
        rated["Aggregate rating"],
        bins=[0, 1, 2, 3, 4, 5],
        labels=rating_labels,
        include_lowest=True,
    )
    rating_counts = rating_bins.value_counts(sort=False).reindex(rating_labels, fill_value=0)
    common_rating_range = str(rating_counts.idxmax())
    mean_votes = float(data["Votes"].mean())
    rating_plot = pd.concat(
        [pd.Series({"Not rated": unrated_count}), rating_counts.rename(index=lambda label: str(label))]
    )
    figure, axis = plt.subplots(figsize=(9, 5))
    rating_plot.plot(kind="bar", color="#3B82A0", ax=axis)
    axis.set_title("Restaurant Aggregate Rating Distribution")
    axis.set_xlabel("Rating range")
    axis.set_ylabel("Number of restaurants")
    axis.tick_params(axis="x", rotation=0)
    save_chart(figure, CHART_PATH / "rating_distribution.png")

    # Task 2: cuisine combinations, with a minimum-support comparison.
    data["Cuisine combination"] = data["Cuisines"].map(normalized_cuisines)
    cuisine_stats = (
        data.groupby("Cuisine combination")
        .agg(
            restaurants=("Restaurant ID", "nunique"),
            rated_restaurants=("Aggregate rating", lambda values: int(values.gt(0).sum())),
            average_rating=(
                "Aggregate rating",
                lambda values: values[values.gt(0)].mean(),
            ),
            average_votes=("Votes", "mean"),
        )
        .reset_index()
    )
    supported_cuisines = cuisine_stats.loc[
        cuisine_stats["restaurants"] >= MIN_CUISINE_SUPPORT
    ].copy()
    most_common_cuisine = supported_cuisines.sort_values(
        ["restaurants", "Cuisine combination"], ascending=[False, True]
    ).iloc[0]
    best_rated_cuisines = (
        supported_cuisines.dropna(subset=["average_rating"])
        .sort_values(["average_rating", "restaurants"], ascending=[False, False])
        .head(10)
        .copy()
    )
    common_cuisines = supported_cuisines.sort_values(
        ["restaurants", "Cuisine combination"], ascending=[False, True]
    ).head(10)
    figure, axis = plt.subplots(figsize=(10, 6))
    plot_cuisines = common_cuisines.sort_values("restaurants")
    axis.barh(plot_cuisines["Cuisine combination"], plot_cuisines["restaurants"], color="#E28A45")
    axis.set_title("Most Common Cuisine Combinations (20+ restaurants)")
    axis.set_xlabel("Number of restaurants")
    axis.set_ylabel("Cuisine combination")
    save_chart(figure, CHART_PATH / "cuisine_combinations.png")

    # Task 3: coordinate density and city-level concentration.
    coordinates = data.loc[
        data["Longitude"].between(-180, 180)
        & data["Latitude"].between(-90, 90)
        & ~(data["Longitude"].eq(0) & data["Latitude"].eq(0))
    ].copy()
    placeholder_coordinates = int(
        (data["Longitude"].eq(0) & data["Latitude"].eq(0)).sum()
    )
    city_counts = (
        data.groupby("City", dropna=False)
        .agg(restaurants=("Restaurant ID", "nunique"))
        .sort_values(["restaurants"], ascending=False)
        .head(10)
        .reset_index()
    )
    city_counts["share_of_dataset_pct"] = (
        city_counts["restaurants"] / len(data) * 100
    ).round(2)
    top_city = city_counts.iloc[0]
    figure, axis = plt.subplots(figsize=(10, 6))
    density = axis.hexbin(
        coordinates["Longitude"],
        coordinates["Latitude"],
        gridsize=70,
        mincnt=1,
        bins="log",
        cmap="magma",
    )
    figure.colorbar(density, ax=axis, label="Restaurant count (log scale)")
    axis.set_title("Restaurant Geographic Coordinate Density")
    axis.set_xlabel("Longitude")
    axis.set_ylabel("Latitude")
    save_chart(figure, CHART_PATH / "geographic_density.png")

    # Task 4: same-name groups are used as a practical chain proxy.
    chain_stats = (
        data.groupby("Restaurant Name", dropna=False)
        .agg(
            locations=("Restaurant ID", "nunique"),
            rated_locations=("Aggregate rating", lambda values: int(values.gt(0).sum())),
            average_rating=(
                "Aggregate rating",
                lambda values: values[values.gt(0)].mean(),
            ),
            total_votes=("Votes", "sum"),
            average_votes=("Votes", "mean"),
        )
        .reset_index()
    )
    chains = chain_stats.loc[chain_stats["locations"] >= 2].copy()
    most_locations = chains.sort_values(
        ["locations", "Restaurant Name"], ascending=[False, True]
    ).head(10)
    best_rated_chains = (
        chains.loc[chains["locations"] >= MIN_CHAIN_SUPPORT]
        .dropna(subset=["average_rating"])
        .sort_values(["average_rating", "locations"], ascending=[False, False])
        .head(10)
    )
    most_voted_chains = chains.sort_values(
        ["total_votes", "Restaurant Name"], ascending=[False, True]
    ).head(10)
    figure, axes = plt.subplots(1, 2, figsize=(14, 6))
    top_location_plot = most_locations.sort_values("locations")
    axes[0].barh(
        top_location_plot["Restaurant Name"],
        top_location_plot["locations"],
        color="#3B82A0",
    )
    axes[0].set_title("Largest Repeated-Name Restaurant Groups")
    axes[0].set_xlabel("Locations")
    top_rated_plot = best_rated_chains.sort_values("average_rating")
    axes[1].barh(
        top_rated_plot["Restaurant Name"],
        top_rated_plot["average_rating"],
        color="#74A66A",
    )
    axes[1].set_title("Highest-Rated Groups (5+ locations)")
    axes[1].set_xlabel("Average aggregate rating")
    save_chart(figure, CHART_PATH / "restaurant_chains.png")

    common_cuisines_table = common_cuisines[
        ["Cuisine combination", "restaurants", "rated_restaurants", "average_rating"]
    ].copy()
    common_cuisines_table["average_rating"] = common_cuisines_table[
        "average_rating"
    ].round(2)
    best_cuisines_table = best_rated_cuisines[
        ["Cuisine combination", "restaurants", "rated_restaurants", "average_rating"]
    ].copy()
    best_cuisines_table["average_rating"] = best_cuisines_table["average_rating"].round(2)
    city_table = city_counts.copy()
    chain_locations_table = most_locations[
        ["Restaurant Name", "locations", "average_rating", "total_votes"]
    ].copy()
    chain_locations_table["average_rating"] = chain_locations_table["average_rating"].round(2)
    chain_rating_table = best_rated_chains[
        ["Restaurant Name", "locations", "average_rating", "total_votes"]
    ].copy()
    chain_rating_table["average_rating"] = chain_rating_table["average_rating"].round(2)
    chain_votes_table = most_voted_chains[
        ["Restaurant Name", "locations", "average_rating", "total_votes"]
    ].copy()
    chain_votes_table["average_rating"] = chain_votes_table["average_rating"].round(2)

    report = f"""# Level 2 Analysis Results

Dataset rows analyzed: **{len(data):,}**. Rated restaurants: **{len(rated):,}**; unrated restaurants (rating 0): **{unrated_count:,}**. Average votes per restaurant, including zero-vote rows: **{mean_votes:,.2f}**.

## Task 1 — Restaurant ratings

The most common non-zero aggregate rating range is **{common_rating_range}** ({int(rating_counts.loc[common_rating_range]):,} restaurants). Zero-rated entries are shown separately as *Not rated* rather than treated as low ratings.

![Rating distribution](../charts/level_2/rating_distribution.png)

## Task 2 — Cuisine combinations

Cuisine names are normalized as order-independent combinations. The most common supported combination is **{most_common_cuisine['Cuisine combination']}** ({int(most_common_cuisine['restaurants']):,} restaurants). The highest average-rated supported combination is **{best_rated_cuisines.iloc[0]['Cuisine combination']}** ({best_rated_cuisines.iloc[0]['average_rating']:.2f} average rating). Comparisons require at least {MIN_CUISINE_SUPPORT} restaurants; averages use rated restaurants only.

### Most common combinations

{markdown_table(common_cuisines_table)}

### Highest average ratings among supported combinations

{markdown_table(best_cuisines_table)}

![Common cuisine combinations](../charts/level_2/cuisine_combinations.png)

## Task 3 — Geographic analysis

The coordinate-density plot excludes **{placeholder_coordinates:,}** rows at (0, 0), which are treated as placeholder coordinates, and plots {len(coordinates):,} valid coordinate rows. The largest city cluster is **{top_city['City']}** ({int(top_city['restaurants']):,} restaurants; {top_city['share_of_dataset_pct']:.2f}% of the dataset). The city table and density plot show the concentration pattern; the plot uses longitude/latitude coordinates without a basemap.

{markdown_table(city_table)}

![Restaurant geographic coordinate density](../charts/level_2/geographic_density.png)

## Task 4 — Restaurant chains

Repeated restaurant names with at least two distinct restaurant IDs are treated as likely chain groups (a name match is a proxy, not verified corporate ownership). The dataset contains **{len(chains):,}** such groups. **{most_locations.iloc[0]['Restaurant Name']}** has the most locations ({int(most_locations.iloc[0]['locations'])}); **{most_voted_chains.iloc[0]['Restaurant Name']}** has the most total votes ({int(most_voted_chains.iloc[0]['total_votes']):,}). Average ratings exclude unrated locations.

### Most locations

{markdown_table(chain_locations_table)}

### Highest average ratings (at least {MIN_CHAIN_SUPPORT} locations)

{markdown_table(chain_rating_table)}

### Most total votes

{markdown_table(chain_votes_table)}

![Restaurant chain comparison](../charts/level_2/restaurant_chains.png)

## Method notes

- Rating value 0 is treated as unrated, not as a valid score.
- Cuisine and chain comparisons can be influenced by sample size; minimum support is stated above.
- Same-name outlets are a practical chain proxy and may combine unrelated restaurants with identical names.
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
    print(f"Level 2 analysis complete. Report: {report_path}")


if __name__ == "__main__":
    main()
