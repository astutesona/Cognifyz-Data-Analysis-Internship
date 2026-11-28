# Level 1 Analysis Results

Dataset rows analyzed: **9,551**; distinct restaurant IDs: **9,551**. Aggregate rating 0 is treated as unrated for average-rating calculations.

## Task 1 — Top cuisines

Cuisine names are split from each restaurant's comma-separated list. A restaurant is counted once per cuisine, and the percentages use all 9,551 restaurants as the denominator.

| Cuisine | restaurants | share_of_restaurants_pct |
| --- | --- | --- |
| North Indian | 3960 | 41.46 |
| Chinese | 2733 | 28.61 |
| Fast Food | 1986 | 20.79 |

![Top three cuisines](../charts/level_1/top_cuisines.png)

## Task 2 — City analysis

**New Delhi** has the most restaurants (**5,473**).

The highest raw city average is **Inner City** at **4.90** from 2 rated restaurants. Because this maximum has a small sample, the highest average among cities with at least 10 rated restaurants is **London** (**4.535**, n=20).

### Ten cities with the most restaurants

| City | restaurants | rated_restaurants | average_rating |
| --- | --- | --- | --- |
| New Delhi | 5473 | 4048 | 3.3 |
| Gurgaon | 1118 | 890 | 3.33 |
| Noida | 1080 | 696 | 3.16 |
| Faridabad | 251 | 151 | 3.1 |
| Ghaziabad | 25 | 23 | 3.1 |
| Ahmedabad | 21 | 21 | 4.16 |
| Amritsar | 21 | 21 | 3.69 |
| Bhubaneshwar | 21 | 21 | 3.98 |
| Guwahati | 21 | 21 | 4.19 |
| Lucknow | 21 | 21 | 4.2 |

### Highest average ratings among cities with at least 10 rated restaurants

| City | restaurants | rated_restaurants | average_rating |
| --- | --- | --- | --- |
| London | 20 | 20 | 4.535 |
| Rio de Janeiro | 20 | 19 | 4.489 |
| Orlando | 20 | 20 | 4.475 |
| Rest of Hawaii | 20 | 20 | 4.41 |
| Tampa Bay | 20 | 20 | 4.41 |
| Bangalore | 20 | 20 | 4.375 |
| Dubai | 20 | 20 | 4.37 |
| Jakarta | 16 | 16 | 4.356 |
| Hyderabad | 18 | 18 | 4.344 |
| Chennai | 20 | 20 | 4.315 |

The full average rating and rated-restaurant count for every city are available in [city_average_ratings.csv](city_average_ratings.csv).

![City restaurant counts and ratings](../charts/level_1/city_analysis.png)

## Task 3 — Price range distribution

| Price range | restaurants | share_of_restaurants_pct |
| --- | --- | --- |
| 1 | 4444 | 46.53 |
| 2 | 3113 | 32.59 |
| 3 | 1408 | 14.74 |
| 4 | 586 | 6.14 |

![Price range distribution](../charts/level_1/price_range_distribution.png)

## Task 4 — Online delivery

**2,451** of 9,551 restaurants offer online delivery (**25.66%**). Average ratings are calculated among rated restaurants only.

| Has Online delivery | restaurants | share_of_restaurants_pct | rated_restaurants | average_rating |
| --- | --- | --- | --- | --- |
| No | 7100 | 74.34 | 5048 | 3.47 |
| Yes | 2451 | 25.66 | 2355 | 3.38 |

![Online delivery availability and average ratings](../charts/level_1/online_delivery.png)

## Method notes

- Cuisine shares may sum to more than 100% because a restaurant can serve multiple cuisines.
- City averages exclude unrated restaurants (aggregate rating 0); the report shows rated sample sizes.
- The raw highest city average can be based on very few restaurants, so a separate minimum-support comparison is shown.
- Online-delivery availability uses all restaurants; rating comparisons use rated restaurants only.
