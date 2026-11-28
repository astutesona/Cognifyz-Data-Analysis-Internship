# Cognifyz Data Analysis Internship (Levels 1-3)

Reproducible analysis for all four Level 1 tasks, all four Level 2 tasks, and all three Level 3 tasks of the Cognifyz Data Analysis Internship.

## Dataset setup

The source CSV is intentionally not tracked in Git. Place the supplied file at `dataset/Dataset.csv` (the `dataset/` folder is Git-ignored), or pass another CSV path as the first argument to either script. The dataset used for the checked-in results has 9,551 restaurant records and 21 columns.

## Run the analyses

Install the requirements:

```powershell
python -m pip install -r requirements.txt
```

From the repository root, run the analysis script for the level you want:

```powershell
python Level_1\Level_1_Analysis.py
python Level_2\Level_2_Analysis.py
python Level_3\Level_3_Analysis.py
```

To use a CSV at another location:

```powershell
python Level_1\Level_1_Analysis.py "C:\path\to\Dataset.csv"
python Level_2\Level_2_Analysis.py "C:\path\to\Dataset.csv"
python Level_3\Level_3_Analysis.py "C:\path\to\Dataset.csv"
```

The corresponding Jupyter notebooks can also be opened and run:

- [Level 1 notebook](Level_1/Level_1_Analysis.ipynb)
- [Level 2 notebook](Level_2/Level_2_Analysis.ipynb)
- [Level 3 notebook](Level_3/Level_3_Analysis.ipynb)

## Level 1 tasks

1. Top three cuisines and the share of restaurants serving each.
2. Restaurant counts and rated-only average ratings by city.
3. Restaurant counts and percentages by price range.
4. Online-delivery share and rated-only average ratings by delivery availability.

Results: [Level 1 report](Level_1/results_summary.md). City-level rating details are exported to [city_average_ratings.csv](Level_1/city_average_ratings.csv). Charts are generated under `charts/level_1/`.

## Level 2 tasks

1. Aggregate-rating distribution, most common rating range, and average votes.
2. Common cuisine combinations and ratings; comparisons use a minimum-support threshold.
3. Restaurant coordinate-density plot and city concentration.
4. Repeated-name restaurant groups, ratings, location counts, and votes.

Results: [Level 2 report](Level_2/results_summary.md). Charts are generated under `charts/level_2/`.

## Level 3 tasks

1. Review text keywords and length/rating relationship, if actual review text is present.
2. Highest and lowest vote counts and the votes/rating relationship.
3. Online-delivery and table-booking availability by price range.

Results: [Level 3 report](Level_3/results_summary.md). Charts are generated under `charts/level_3/`.

## Data limitations and interpretation

- The supplied CSV contains no written review/comment column. Level 3 Task 1 therefore reports a clearly labeled `Rating text` category proxy for positive/negative distribution, but does not present it as review keywords. Actual keyword extraction, review lengths, and the review-length/rating relationship require written review data.
- An aggregate rating of zero means “Not rated” and is excluded from rated-only averages and correlations.
- 497 records have coordinates `(0, 0)` and are excluded from the geographic density plot as likely placeholder coordinates.
- Repeated restaurant names are used as a practical chain proxy; name matches do not establish common ownership.
- Average cost data uses multiple currencies and is not compared as a single normalized monetary value.

## Requirements

Python, pandas, matplotlib, and Jupyter are listed in [requirements.txt](requirements.txt).

Internship organization: Cognifyz Technologies.
