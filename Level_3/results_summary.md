# Level 3 Analysis Results

Dataset rows analyzed: **9,551**.

## Task 1 — Restaurant reviews

**Source limitation:** Not computable from this dataset: it contains no customer review or comment text column. The `Rating text` field contains categorical labels such as Average and Excellent, not review text, so positive/negative keywords, average review length, and review-length/rating relationship cannot be calculated without another source.

As a clearly limited proxy, the rating categories classify **3,480** restaurants as positive labels (47.01% of rated category entries) and **186** as negative labels (2.51%). The most common positive label is **Good**; the negative label is **Poor**.

| Rating category | category interpretation | restaurants | share of dataset (%) |
| --- | --- | --- | --- |
| Average | Neutral category proxy | 3737 | 39.13 |
| Not rated | Unrated | 2148 | 22.49 |
| Good | Positive category proxy | 2100 | 21.99 |
| Very Good | Positive category proxy | 1079 | 11.3 |
| Excellent | Positive category proxy | 301 | 3.15 |
| Poor | Negative category proxy | 186 | 1.95 |

![Rating text category proxy](../charts/level_3/rating_text_proxy.png)

These are category counts, not positive/negative review keywords. Average review length and the relationship between review length and rating remain unavailable because the source has no written reviews.

## Task 2 — Votes analysis

The highest vote count is **10,934**. The highest-voted restaurant(s) are:

| Restaurant Name | City | Votes | Aggregate rating |
| --- | --- | --- | --- |
| Toit | Bangalore | 10934 | 4.8 |

The lowest vote count is **0**; **1,094** restaurants are tied at that minimum. The table shows up to ten of the tied lowest-vote restaurants.

| Restaurant Name | City | Votes | Aggregate rating |
| --- | --- | --- | --- |
| #hashtag | New Delhi | 0 | 0.0 |
| 13 Cafe | New Delhi | 0 | 0.0 |
| 34, Chowringhee Lane | New Delhi | 0 | 0.0 |
| 3x Cafe | New Delhi | 0 | 0.0 |
| 44 Grills | Noida | 0 | 0.0 |
| 6 Packs Momos | Noida | 0 | 0.0 |
| 7 Colours Xpress Kitchen | New Delhi | 0 | 0.0 |
| A Patisseries Gallery | New Delhi | 0 | 0.0 |
| A1 Restaurant | Noida | 0 | 0.0 |
| ABC Restaurant | New Delhi | 0 | 0.0 |

Among rated restaurants (rating greater than zero; n=7,403), votes and ratings have a Pearson correlation of **0.409**. Including unrated entries with rating zero, the correlation is **0.314**. This is an association, not evidence that votes cause higher ratings.

### Ten highest vote counts

| Restaurant Name | City | Votes | Aggregate rating |
| --- | --- | --- | --- |
| Toit | Bangalore | 10934 | 4.8 |
| Truffles | Bangalore | 9667 | 4.7 |
| Hauz Khas Social | New Delhi | 7931 | 4.3 |
| Peter Cat | Kolkata | 7574 | 4.3 |
| AB's - Absolute Barbecues | Bangalore | 6907 | 4.6 |
| Barbeque Nation | Kolkata | 5966 | 4.9 |
| Big Brewsky | Bangalore | 5705 | 4.5 |
| AB's - Absolute Barbecues | Hyderabad | 5434 | 4.9 |
| The Black Pearl | Bangalore | 5385 | 4.1 |
| BarBQ | Kolkata | 5288 | 4.2 |

![Votes and aggregate rating](../charts/level_3/votes_vs_rating.png)

## Task 3 — Price range vs. online delivery and table booking

Table booking is more available in the highest price range than the lowest (**0.02%** vs. **46.76%**), so the endpoints support a positive relationship. Online delivery is **not** more available at the highest price range than the lowest (**15.77%** vs. **9.04%**); its highest rate is in price range 2 (41.31%). Thus, the pattern differs by service.

| Price range | restaurants | online_delivery_pct | table_booking_pct |
| --- | --- | --- | --- |
| 1 | 4444 | 15.77 | 0.02 |
| 2 | 3113 | 41.31 | 7.68 |
| 3 | 1408 | 29.19 | 45.74 |
| 4 | 586 | 9.04 | 46.76 |

![Online delivery and table booking by price range](../charts/level_3/price_range_services.png)

## Method notes

- Vote/rating correlations are Pearson correlations; rating-zero rows are treated as unrated for the primary comparison.
- Service rates use the number of restaurants in each price range as the denominator.
- An endpoint comparison describes the observed pattern and does not establish causation.
