-- ForestQuery: deforestation analysis, 1990-2016
-- Run from the project root against a fresh PostgreSQL database:
--   psql -d deforestation -f sql/forestquery.sql

CREATE TABLE forest_area (
    country_code VARCHAR(6) NOT NULL,
    country_name VARCHAR(100) NOT NULL,
    year SMALLINT NOT NULL,
    forest_area_sqkm NUMERIC
);

CREATE TABLE land_area (
    country_code VARCHAR(6) NOT NULL,
    country_name VARCHAR(100) NOT NULL,
    year SMALLINT NOT NULL,
    total_area_sq_mi NUMERIC
);

CREATE TABLE regions (
    country_name VARCHAR(100) NOT NULL,
    country_code VARCHAR(6) NOT NULL,
    region VARCHAR(100),
    income_group VARCHAR(100)
);

\copy forest_area FROM 'data/forest_area.csv' WITH (FORMAT csv, HEADER true, NULL '')
\copy land_area FROM 'data/land_area.csv' WITH (FORMAT csv, HEADER true, NULL '')
\copy regions FROM 'data/regions.csv' WITH (FORMAT csv, HEADER true, NULL '')

CREATE VIEW forestation AS
SELECT
    fa.country_code AS forest_country_code,
    fa.country_name AS forest_country_name,
    fa.year AS forest_year,
    fa.forest_area_sqkm,
    la.country_code AS land_country_code,
    la.country_name AS land_country_name,
    la.year AS land_year,
    la.total_area_sq_mi,
    r.country_name AS region_country_name,
    r.country_code AS region_country_code,
    r.region,
    r.income_group,
    100.0 * fa.forest_area_sqkm
        / NULLIF(la.total_area_sq_mi * 2.59, 0) AS pct_forest
FROM forest_area AS fa
JOIN land_area AS la
  ON fa.country_code = la.country_code
 AND fa.year = la.year
JOIN regions AS r
  ON fa.country_code = r.country_code;

-- 1. Global forest area, net change, and percent change.
WITH world AS (
    SELECT
        MAX(forest_area_sqkm) FILTER (WHERE forest_year = 1990) AS forest_1990_sqkm,
        MAX(forest_area_sqkm) FILTER (WHERE forest_year = 2016) AS forest_2016_sqkm
    FROM forestation
    WHERE forest_country_name = 'World'
)
SELECT
    forest_1990_sqkm,
    forest_2016_sqkm,
    forest_2016_sqkm - forest_1990_sqkm AS change_sqkm,
    ROUND((
        100.0 * (forest_2016_sqkm - forest_1990_sqkm)
            / NULLIF(forest_1990_sqkm, 0)
    )::numeric, 2) AS change_pct
FROM world;

-- 1e. Find the country whose 2016 land area is closest to the global forest loss.
WITH world AS (
    SELECT
        MAX(forest_area_sqkm) FILTER (WHERE forest_year = 1990)
            - MAX(forest_area_sqkm) FILTER (WHERE forest_year = 2016) AS forest_loss_sqkm
    FROM forestation
    WHERE forest_country_name = 'World'
)
SELECT
    f.forest_country_name AS country_name,
    f.region,
    f.total_area_sq_mi * 2.59 AS land_area_sqkm,
    w.forest_loss_sqkm,
    w.forest_loss_sqkm - (f.total_area_sq_mi * 2.59) AS area_gap_sqkm
FROM forestation AS f
CROSS JOIN world AS w
WHERE f.forest_year = 2016
  AND f.forest_country_code <> 'WLD'
  AND f.region <> 'World'
  AND f.total_area_sq_mi * 2.59 < w.forest_loss_sqkm
ORDER BY area_gap_sqkm ASC, country_name ASC
LIMIT 1;

-- 2. Forest-cover percentage by region in 1990 and 2016.
-- The World record is the global aggregate; the other rows are country-based regions.
SELECT
    region,
    ROUND((
        100.0 * SUM(forest_area_sqkm) FILTER (WHERE forest_year = 1990)
            / NULLIF(SUM(total_area_sq_mi) FILTER (WHERE forest_year = 1990) * 2.59, 0)
    )::numeric, 2) AS pct_forest_1990,
    ROUND((
        100.0 * SUM(forest_area_sqkm) FILTER (WHERE forest_year = 2016)
            / NULLIF(SUM(total_area_sq_mi) FILTER (WHERE forest_year = 2016) * 2.59, 0)
    )::numeric, 2) AS pct_forest_2016
FROM forestation
WHERE forest_year IN (1990, 2016)
GROUP BY region
ORDER BY pct_forest_2016 DESC, region ASC;

-- 2a. Rank regional forest cover in 2016, highest to lowest.
SELECT
    region,
    ROUND((
        100.0 * SUM(forest_area_sqkm)
            / NULLIF(SUM(total_area_sq_mi) * 2.59, 0)
    )::numeric, 2) AS pct_forest_2016
FROM forestation
WHERE forest_year = 2016
GROUP BY region
ORDER BY pct_forest_2016 DESC, region ASC;

-- 2b. Rank regional forest cover in 1990, highest to lowest.
SELECT
    region,
    ROUND((
        100.0 * SUM(forest_area_sqkm)
            / NULLIF(SUM(total_area_sq_mi) * 2.59, 0)
    )::numeric, 2) AS pct_forest_1990
FROM forestation
WHERE forest_year = 1990
GROUP BY region
ORDER BY pct_forest_1990 DESC, region ASC;

-- 3. Regional forest-area and forest-cover changes, 1990 to 2016.
WITH region_year AS (
    SELECT
        region,
        forest_year AS year,
        SUM(forest_area_sqkm) AS forest_area_sqkm,
        SUM(total_area_sq_mi) * 2.59 AS land_area_sqkm
    FROM forestation
    WHERE forest_year IN (1990, 2016)
      AND region <> 'World'
    GROUP BY region, forest_year
),
region_change AS (
    SELECT
        region,
        MAX(forest_area_sqkm) FILTER (WHERE year = 1990) AS forest_1990_sqkm,
        MAX(forest_area_sqkm) FILTER (WHERE year = 2016) AS forest_2016_sqkm,
        MAX(land_area_sqkm) FILTER (WHERE year = 1990) AS land_1990_sqkm,
        MAX(land_area_sqkm) FILTER (WHERE year = 2016) AS land_2016_sqkm
    FROM region_year
    GROUP BY region
)
SELECT
    region,
    forest_1990_sqkm,
    forest_2016_sqkm,
    forest_2016_sqkm - forest_1990_sqkm AS forest_change_sqkm,
    100.0 * forest_1990_sqkm / NULLIF(land_1990_sqkm, 0) AS pct_forest_1990,
    100.0 * forest_2016_sqkm / NULLIF(land_2016_sqkm, 0) AS pct_forest_2016
FROM region_change
ORDER BY pct_forest_2016 DESC, region ASC;

-- 4. Country forest-area changes. The two rankings below share this paired-year cohort.
CREATE TEMP VIEW country_change AS
SELECT
    baseline.forest_country_code AS country_code,
    baseline.forest_country_name AS country_name,
    baseline.region,
    baseline.forest_area_sqkm AS forest_1990_sqkm,
    latest.forest_area_sqkm AS forest_2016_sqkm
FROM forestation AS baseline
JOIN forestation AS latest
  ON baseline.forest_country_code = latest.forest_country_code
WHERE baseline.forest_year = 1990
  AND latest.forest_year = 2016
  AND baseline.forest_country_code <> 'WLD'
  AND baseline.forest_area_sqkm IS NOT NULL
  AND latest.forest_area_sqkm IS NOT NULL;

-- 4a. Five largest absolute forest-area decreases (negative changes are losses).
WITH ranked_losses AS (
    SELECT
        country_name,
        region,
        forest_2016_sqkm - forest_1990_sqkm AS change_sqkm,
        ABS(forest_2016_sqkm - forest_1990_sqkm) AS forest_area_lost_sqkm,
        ROW_NUMBER() OVER (
            ORDER BY ABS(forest_2016_sqkm - forest_1990_sqkm) DESC, country_name ASC
        ) AS loss_rank
    FROM country_change
    WHERE forest_2016_sqkm < forest_1990_sqkm
)
SELECT country_name, region, change_sqkm, forest_area_lost_sqkm
FROM ranked_losses
WHERE loss_rank <= 5
ORDER BY loss_rank ASC;

-- 4b. Five largest percentage decreases.
SELECT
    country_name,
    region,
    ROUND((
        100.0 * (forest_2016_sqkm - forest_1990_sqkm)
            / NULLIF(forest_1990_sqkm, 0)
    )::numeric, 2) AS change_pct
FROM country_change
WHERE forest_1990_sqkm > 0
ORDER BY change_pct ASC
LIMIT 5;

-- 4c. Five largest absolute and percentage increases (success-story analysis).
SELECT
    country_name,
    region,
    forest_2016_sqkm - forest_1990_sqkm AS change_sqkm,
    ROUND((
        100.0 * (forest_2016_sqkm - forest_1990_sqkm)
            / NULLIF(forest_1990_sqkm, 0)
    )::numeric, 2) AS change_pct
FROM country_change
ORDER BY change_sqkm DESC
LIMIT 5;

SELECT
    country_name,
    region,
    forest_2016_sqkm - forest_1990_sqkm AS change_sqkm,
    ROUND((
        100.0 * (forest_2016_sqkm - forest_1990_sqkm)
            / NULLIF(forest_1990_sqkm, 0)
    )::numeric, 2) AS change_pct
FROM country_change
WHERE forest_1990_sqkm > 0
ORDER BY change_pct DESC
LIMIT 5;

-- 5. Fixed forest-cover bands for 2016 (the assessment's "quartiles").
WITH country_2016 AS (
    SELECT forest_country_code, forest_country_name, region, pct_forest
    FROM forestation
    WHERE forest_year = 2016
      AND forest_country_code <> 'WLD'
      AND pct_forest IS NOT NULL
),
bands AS (
    SELECT
        forest_country_code,
        forest_country_name,
        region,
        pct_forest,
        CASE
            WHEN pct_forest <= 25 THEN 'Q1: <=25%'
            WHEN pct_forest <= 50 THEN 'Q2: >25-50%'
            WHEN pct_forest <= 75 THEN 'Q3: >50-75%'
            ELSE 'Q4: >75%'
        END AS forest_cover_band
    FROM country_2016
)
SELECT forest_cover_band, COUNT(*) AS country_count
FROM bands
GROUP BY forest_cover_band
ORDER BY forest_cover_band ASC;

-- 5a. All countries above 75% forest cover in 2016.
SELECT forest_country_name, region, ROUND(pct_forest::numeric, 2) AS pct_forest
FROM forestation
WHERE forest_year = 2016
  AND forest_country_code <> 'WLD'
  AND pct_forest > 75
ORDER BY pct_forest DESC;

-- 5b. Number of eligible countries with greater 2016 forest cover than the United States.
WITH us AS (
    SELECT pct_forest
    FROM forestation
    WHERE forest_country_code = 'USA'
      AND forest_year = 2016
)
SELECT COUNT(*) AS countries_above_us
FROM forestation AS f
CROSS JOIN us
WHERE f.forest_year = 2016
  AND f.forest_country_code <> 'WLD'
  AND f.pct_forest > us.pct_forest;
