# ForestQuery deforestation analysis

This submission analyzes World Bank forest-area and land-area data for 1990–2016. It includes the completed executive report, the source CSVs, and PostgreSQL setup and analysis queries.

## Deliverables

- `final_report.pdf` — submission-ready report.
- `final_report.docx` — editable report.
- `final_report.md` — report source.
- `final_report.html` — browser-ready report.
- `sql/forestquery.sql` — table setup, `forestation` view, and report queries.
- `data/forest_area.csv`, `data/land_area.csv`, `data/regions.csv` — the assessment-era source snapshot.
- `data/SOURCES.md` — data provenance, definitions, and limitations.
- `sqlwidget/dbs/forest_query.sql` — supplied SQL widget database dump used to verify the CSV snapshot.
- `scripts/render_report.py` — dependency-free renderer for the DOCX, HTML, and PDF deliverables.

To rebuild the document deliverables after editing the Markdown source or SQL script, run:

```powershell
python scripts\render_report.py
```

The renderer expands the SQL include marker in the report Markdown, so the exported report appendix contains the complete executable SQL script.

## Reproduce the analysis

With PostgreSQL and `psql` installed, run these commands from the project root:

```powershell
createdb deforestation
psql -d deforestation -f sql/forestquery.sql
```

The script uses `\copy` to load the included CSVs, creates the source tables and `forestation` view, then runs the analysis queries. It is intended for a fresh database; do not rerun it on a database containing tables with the same names unless you first back up that database.

## Key conventions

- Forest area is in square kilometres; land area is converted from square miles using the assignment's factor of 2.59.
- A change is calculated as 2016 minus 1990. Negative values mean a decrease.
- Country change rankings require a non-null value for both years. The 2016 forest-cover bands use all countries with valid 2016 forest and land-area values.
- “Quartiles” in the assignment are implemented as the requested fixed forest-cover bands: at most 25%, over 25% through 50%, over 50% through 75%, and over 75%. These are not equal-count statistical quartiles.
- Regional `SUM` calculations follow the supplied SQL data and standard null handling; missing forest and land values are excluded independently, so some regional ratios use different row coverage in numerator and denominator.
- The report describes net change in forest area, not gross tree-cover loss or the causes of change.
