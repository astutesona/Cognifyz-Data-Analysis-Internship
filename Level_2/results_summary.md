# Level 2 Analysis Results

Dataset rows analyzed: **9,551**. Rated restaurants: **7,403**; unrated restaurants (rating 0): **2,148**. Average votes per restaurant, including zero-vote rows: **156.91**.

## Task 1 — Restaurant ratings

The most common non-zero aggregate rating range is **3-4** (4,388 restaurants). Zero-rated entries are shown separately as *Not rated* rather than treated as low ratings.

![Rating distribution](../charts/level_2/rating_distribution.png)

## Task 2 — Cuisine combinations

Cuisine names are normalized as order-independent combinations. The most common supported combination is **North Indian** (936 restaurants). The highest average-rated supported combination is **Japanese, Sushi** (4.06 average rating). Comparisons require at least 20 restaurants; averages use rated restaurants only.

### Most common combinations

| Cuisine combination | restaurants | rated_restaurants | average_rating |
| --- | --- | --- | --- |
| North Indian | 936 | 492 | 3.18 |
| Chinese, North Indian | 616 | 462 | 3.11 |
| Mughlai, North Indian | 395 | 332 | 3.28 |
| Chinese | 354 | 224 | 3.23 |
| Fast Food | 354 | 228 | 3.29 |
| Chinese, Mughlai, North Indian | 306 | 258 | 3.11 |
| Cafe | 299 | 252 | 3.43 |
| Bakery | 218 | 130 | 3.23 |
| Bakery, Desserts | 182 | 127 | 3.41 |
| Chinese, Fast Food | 159 | 107 | 3.08 |

### Highest average ratings among supported combinations

| Cuisine combination | restaurants | rated_restaurants | average_rating |
| --- | --- | --- | --- |
| Japanese, Sushi | 20 | 20 | 4.06 |
| Italian | 54 | 50 | 3.95 |
| American | 31 | 29 | 3.92 |
| Mexican | 36 | 34 | 3.85 |
| Cafe, Tea | 21 | 19 | 3.77 |
| Continental | 21 | 20 | 3.74 |
| Italian, Pizza | 43 | 42 | 3.74 |
| Continental, Italian, North Indian | 32 | 29 | 3.68 |
| Burger, Desserts, Fast Food | 22 | 19 | 3.63 |
| Chinese, Continental, Italian, North Indian | 37 | 37 | 3.61 |

![Common cuisine combinations](../charts/level_2/cuisine_combinations.png)

## Task 3 — Geographic analysis

The coordinate-density plot excludes **497** rows at (0, 0), which are treated as placeholder coordinates, and plots 9,054 valid coordinate rows. The largest city cluster is **New Delhi** (5,473 restaurants; 57.30% of the dataset). The city table and density plot show the concentration pattern; the plot uses longitude/latitude coordinates without a basemap.

| City | restaurants | share_of_dataset_pct |
| --- | --- | --- |
| New Delhi | 5473 | 57.3 |
| Gurgaon | 1118 | 11.71 |
| Noida | 1080 | 11.31 |
| Faridabad | 251 | 2.63 |
| Ghaziabad | 25 | 0.26 |
| Bhubaneshwar | 21 | 0.22 |
| Lucknow | 21 | 0.22 |
| Guwahati | 21 | 0.22 |
| Ahmedabad | 21 | 0.22 |
| Amritsar | 21 | 0.22 |

![Restaurant geographic coordinate density](../charts/level_2/geographic_density.png)

## Task 4 — Restaurant chains

Repeated restaurant names with at least two distinct restaurant IDs are treated as likely chain groups (a name match is a proxy, not verified corporate ownership). The dataset contains **734** such groups. **Cafe Coffee Day** has the most locations (83); **Barbeque Nation** has the most total votes (28,142). Average ratings exclude unrated locations.

### Most locations

| Restaurant Name | locations | average_rating | total_votes |
| --- | --- | --- | --- |
| Cafe Coffee Day | 83 | 3.0 | 2428 |
| Domino's Pizza | 79 | 2.93 | 6643 |
| Subway | 63 | 3.0 | 6124 |
| Green Chick Chop | 51 | 3.1 | 964 |
| McDonald's | 48 | 3.41 | 5291 |
| Keventers | 34 | 3.37 | 1263 |
| Pizza Hut | 30 | 3.43 | 4961 |
| Giani | 29 | 3.25 | 854 |
| Baskin Robbins | 28 | 3.26 | 428 |
| Barbeque Nation | 26 | 4.35 | 28142 |

### Highest average ratings (at least 5 locations)

| Restaurant Name | locations | average_rating | total_votes |
| --- | --- | --- | --- |
| Chili's | 5 | 4.58 | 8156 |
| Farzi Cafe | 6 | 4.37 | 10098 |
| Barbeque Nation | 26 | 4.35 | 28142 |
| Punjab Grill | 5 | 4.34 | 5424 |
| Mocha | 7 | 4.19 | 3111 |
| Nando's | 5 | 3.92 | 4045 |
| Happy Hakka | 5 | 3.86 | 1471 |
| Texas Roadhouse | 5 | 3.86 | 783 |
| TGI Friday's | 6 | 3.85 | 4357 |
| L'Opera | 5 | 3.82 | 1046 |

### Most total votes

| Restaurant Name | locations | average_rating | total_votes |
| --- | --- | --- | --- |
| Barbeque Nation | 26 | 4.35 | 28142 |
| AB's - Absolute Barbecues | 4 | 4.82 | 13400 |
| Big Chill | 4 | 4.47 | 10853 |
| Farzi Cafe | 6 | 4.37 | 10098 |
| Truffles | 2 | 3.95 | 9682 |
| Chili's | 5 | 4.58 | 8156 |
| Joey's Pizza | 2 | 4.25 | 7807 |
| Big Yellow Door | 3 | 4.27 | 7511 |
| Saravana Bhavan | 3 | 4.13 | 7238 |
| Starbucks | 18 | 3.81 | 7139 |

![Restaurant chain comparison](../charts/level_2/restaurant_chains.png)

## Method notes

- Rating value 0 is treated as unrated, not as a valid score.
- Cuisine and chain comparisons can be influenced by sample size; minimum support is stated above.
- Same-name outlets are a practical chain proxy and may combine unrelated restaurants with identical names.
