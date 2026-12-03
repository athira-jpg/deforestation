# Data sources and scope

## Included data

The three CSVs are the assessment-era project tables included in this workspace. They were checked against the supplied SQL widget dump at [`sqlwidget/dbs/forest_query.sql`](../sqlwidget/dbs/forest_query.sql); all 5,886 forest-area rows, 5,886 land-area rows, and 219 region records match.

- [forest_area.csv](https://github.com/TM-Kow/Deforestation-Exploration/blob/main/db_files/forest_area.csv) — country code, country name, year, and forest area in km².
- [land_area.csv](https://github.com/TM-Kow/Deforestation-Exploration/blob/main/db_files/land_area.csv) — country code, country name, year, and total land area in square miles.
- [regions.csv](https://github.com/TM-Kow/Deforestation-Exploration/blob/main/db_files/regions.csv) — country code, country name, World Bank region, and income group.

The tables are based on World Bank data. Their corresponding World Development Indicators are [Forest area (AG.LND.FRST.K2)](https://data.worldbank.org/indicator/AG.LND.FRST.K2) and [Land area (AG.LND.TOTL.K2)](https://data.worldbank.org/indicator/AG.LND.TOTL.K2). This snapshot is retained so the figures can be reproduced against the assessment's historical dataset; it is not a live feed and may differ from subsequently revised World Bank values.

## Analysis scope

The CSVs contain 5,886 forest-area rows, 5,886 land-area rows, and 219 region records. The period is 1990–2016. The `World` aggregate is used for global totals and global forest cover. Regional figures are calculated from the country rows mapped to each region; the `World` aggregate is not added into a regional sum. As in standard SQL `SUM`, null forest and land values are excluded independently, so some regional ratios have numerator and denominator coverage differences.

Forest-cover percentage is:

```text
forest_area_sqkm / (total_area_sq_mi * 2.59) * 100
```

Country change comparisons include countries with valid forest-area values in both 1990 and 2016. The 2016 cover-band and United States comparisons use countries with valid 2016 forest and land-area values. Missing values are excluded rather than treated as zero.
