# ForestQuery: Global Deforestation, 1990–2016

**Executive analysis | Prepared for ForestQuery leadership**

## Executive summary

The assessment-era World Bank snapshot records a net global forest-area decline of **1,324,449 km² (3.21%)** between 1990 and 2016. Latin America & Caribbean and Sub-Saharan Africa were the only regions whose forest-area totals and forest-cover percentages both fell. Brazil had the largest absolute national loss, while Togo had the steepest percentage decline. China recorded the largest absolute increase, although this net-area analysis does not identify why forest cover changed.

## 1. Global situation

The World Bank snapshot reports **41,282,694.9 km²** of forest worldwide in 1990 and **39,958,245.9 km²** in 2016. The net change was **−1,324,449.0 km²**, equal to a **3.21% decrease** relative to the 1990 total.

For scale, the country with 2016 land area closest to (but smaller than) the global loss was **Peru**, at **1,279,999.99 km²**. The global forest-area loss was about **44,449 km² greater** than Peru's entire land area. The accompanying SQL identifies this country by sorting candidate land-area gaps and does not hard-code Peru.

## 2. Regional outlook

The share of world land area covered by forest fell from **32.42% in 1990** to **31.38% in 2016**. Latin America & Caribbean had the highest regional forest-cover percentage in both years. Middle East & North Africa had the lowest. The regional ranking queries explicitly order each year's percentages from highest to lowest, so the top and bottom regions are directly identifiable from the results.

| Region | Forest cover, 1990 | Forest cover, 2016 | Forest-area change, 1990–2016 (km²) |
|---|---:|---:|---:|
| World | 32.42% | 31.38% | −1,324,449.00* |
| East Asia & Pacific | 25.78% | 26.36% | +141,073.55 |
| Europe & Central Asia | 37.28% | 38.04% | +238,761.71 |
| Latin America & Caribbean | 51.03% | 46.16% | −991,755.91 |
| Middle East & North Africa | 1.78% | 2.07% | +32,838.41 |
| North America | 35.65% | 36.04% | +66,694.06 |
| South Asia | 16.51% | 17.51% | +46,123.39 |
| Sub-Saharan Africa | 30.67% | 28.79% | −400,324.28 |

\*The World row is the World Bank aggregate. Regional area changes are calculated from the country rows assigned to each region and are shown separately; they are not added to the World aggregate.

Only **Latin America & Caribbean** and **Sub-Saharan Africa** lost forest area in the regional totals. Their forest-cover shares fell by **4.87 percentage points** and **1.89 percentage points**, respectively. Forest-cover percentages are ratios of summed forest area to summed land area, not averages of country percentages. Following the supplied SQL tables, each sum excludes null values independently; where a country has forest-area data but no land-area data, the numerator and denominator therefore have different coverage. Regional totals should be interpreted with that data limitation in mind.

## 3. Country-level detail

### Positive changes

China had the largest absolute increase, gaining **527,229.1 km²** of forest area between 1990 and 2016. The United States had the next-largest increase, at **79,200.0 km²**. Among countries with positive baseline forest area, Iceland had the largest percentage increase: **213.66%**, from approximately **161 km²** to **505 km²**. Iceland's high percentage reflects its small 1990 baseline; it should not be confused with the largest absolute gain.

### Largest decreases by area

| Country | Region | Change in forest area (km²) |
|---|---|---:|
| Brazil | Latin America & Caribbean | −541,510.00 |
| Indonesia | East Asia & Pacific | −282,193.98 |
| Myanmar | East Asia & Pacific | −107,234.00 |
| Nigeria | Sub-Saharan Africa | −106,506.00 |
| Tanzania | Sub-Saharan Africa | −102,320.00 |

### Largest decreases by percentage

| Country | Region | Change in forest area |
|---|---|---:|
| Togo | Sub-Saharan Africa | −75.45% |
| Nigeria | Sub-Saharan Africa | −61.80% |
| Uganda | Sub-Saharan Africa | −59.13% |
| Mauritania | Sub-Saharan Africa | −46.75% |
| Honduras | Latin America & Caribbean | −45.03% |

Four of the five largest percentage declines were in Sub-Saharan Africa: **Togo, Nigeria, Uganda, and Mauritania**. **Honduras**, in Latin America & Caribbean, was fifth. **Nigeria** was the only country appearing in both the five largest absolute-loss and five largest percentage-loss rankings.

### 2016 forest-cover bands

The project brief calls these groups quartiles and defines the top group as countries with more than 75% forest cover. Accordingly, the query uses fixed-width percentage bands—not equal-count statistical quartiles.

| Forest-cover band | Countries in 2016 |
|---|---:|
| Q1: 25% or less | 85 |
| Q2: over 25% through 50% | 72 |
| Q3: over 50% through 75% | 38 |
| Q4: over 75% | 9 |

The largest group was **Q1**, with 85 countries. The nine countries in Q4 were:

| Country | Region | Forest cover, 2016 |
|---|---|---:|
| Suriname | Latin America & Caribbean | 98.26% |
| Micronesia, Fed. Sts. | East Asia & Pacific | 91.86% |
| Gabon | Sub-Saharan Africa | 90.04% |
| Seychelles | Sub-Saharan Africa | 88.41% |
| Palau | East Asia & Pacific | 87.61% |
| American Samoa | East Asia & Pacific | 87.50% |
| Guyana | Latin America & Caribbean | 83.90% |
| Lao PDR | East Asia & Pacific | 82.11% |
| Solomon Islands | East Asia & Pacific | 77.86% |

The United States had **33.93%** forest cover in 2016. **94 countries** with valid 2016 forest and land-area records had a higher percentage.

## 4. Recommendations

1. **Prioritize validation and engagement in Nigeria.** It is the only country in both top-five loss rankings. Confirm current conditions and the drivers behind the net decline with recent national and independent monitoring before committing resources.
2. **Investigate large absolute losses in Brazil and Indonesia.** Their losses dominate the country-level area ranking. Work with in-country partners to identify where interventions can most effectively prevent further loss and support restoration.
3. **Coordinate regional research in Sub-Saharan Africa.** Four of the five largest percentage declines are in this region, and its regional forest-cover share fell by 1.89 percentage points. Treat this as a prioritization signal, not proof of a single regional cause.
4. **Learn from countries with net gains without assuming causation.** China's large increase and Iceland's high percentage increase are starting points for case studies. Compare policies, land-use histories, and independent evidence before attributing success to any intervention.
5. **Use newer, higher-resolution evidence for operational decisions.** The analysis ends in 2016 and measures net forest area. It cannot reveal gross tree-cover loss, forest quality, biodiversity impacts, or the causes of change. Update the baseline and validate hotspots before allocating staff or funding.

## 5. Appendix: SQL queries used

The complete, executable PostgreSQL script is reproduced below and is also available as [`sql/forestquery.sql`](sql/forestquery.sql). It creates and loads the source tables, creates a `forestation` view containing every source-table column plus forest-cover percentage, and includes every query used for the results. The closest-country query dynamically ranks 2016 land areas below the global loss by their remaining gap. Regional queries 2, 2a, and 2b sort by 2016, 2016, and 1990 forest-cover percentages, respectively, in descending order; query 3 sorts regions by 2016 forest cover. The country-change analysis self-joins the 1990 and 2016 rows, and its ranked loss query uses `ROW_NUMBER()` and `ABS()`.

{{include:sql/forestquery.sql}}

## Data notes and sources

The analysis uses the included historical project CSVs, whose source and scope are documented in [`data/SOURCES.md`](data/SOURCES.md). They represent World Bank indicators for forest area and land area. The snapshot is fixed to reproduce the assessment-era exercise and may differ from revised live data. The factor **1 square mile = 2.59 square kilometres** follows the assignment. Missing values are excluded, not interpreted as zero. Country change rankings use the **203 countries** with valid forest-area values in both endpoint years; 2016 cover bands use **204 countries** with valid forest- and land-area values.
