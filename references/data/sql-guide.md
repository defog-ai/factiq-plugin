# FactIQ SQL Guide

SQL runs read-only with one default schema per call — the `run_sql` MCP tool,
with `schema="bls"` and `sql="..."`. The server sets `search_path` to that
schema, so reference its tables bare (`series`, not `bls.series`); other
schemas stay reachable by qualified name (`korea_trade.series`,
`eu_comext_lookup.product_codes`). Statements are capped at 30 seconds, and
**every result is capped at 50 rows** — aggregate in SQL to the granularity
you actually need rather than pulling raw rows (see "Pivoting" and
"Efficiency" below).

## Table structure

- **`series`** — the catalog. Key columns: `series_id`, `series_title`,
  `human_friendly_title`, `human_friendly_description`, `dataset_code`,
  `frequency`, `measurement_units`, `adjusted_for_seasonality`, `state`,
  `county_or_metro_area`, `begin_time`, `end_time`, `data_type`
  (`timeseries` or `tabular`), `tabular_columns`.
- **`data_points`** — `series_id`, `time` (date), `value` (numeric).
- **`dimensions`** — `series_id`, `dimension_type`, `dimension_code`,
  `dimension_name`. Useful for discovery when titles are uninformative. It
  has one row for each series and dimension, so it is large. In a schema that
  has `dimension_values` (next item), search labels there first.
- **`dimension_values`** — `dataset_code`, `dimension_type`, `dimension_code`,
  `dimension_name`: one row for each different value of a dataset, with no
  `series_id`. Only some large schemas have it. `fetch_statistics` with the
  name of a schema (`ids=["census"]`) lists the tables of that schema. Use
  `dimension_values` only when the list names it. In any other schema search
  `dimensions`.
- **`tabular_data`** — JSONB `row_data` per row, for `data_type = 'tabular'`
  series only.
- **`compound_series`** — curated derived series with ids like
  `COMPOUND::...`. Fetch them with `fetch_statistics`
  (`ids=["bls:COMPOUND::..."]`), not raw SQL.

`search_statistics` finds series with the words of a question and gives their
ids. `fetch_statistics` with the id of a dataset (`ids=["bls/cu"]`) gives its
fields (`dimension_type`), its main series and a statement that finds others.

## Always-true conventions

- **`frequency` values are lowercase**: `'monthly'`, `'quarterly'`,
  `'annual'`, `'weekly'`, `'semiannual'`. `frequency = 'Monthly'` matches
  nothing.
- **`dataset_code` is lowercase** — use ILIKE or lowercase literals.
- **Match periods on the calendar month, never on the exact date.** The day
  stored inside `data_points.time` varies by source: most store the first day
  of the period, but `frb`, `rbi`, `fhfa` and `treasury` store monthly values
  on the last day of the month (`2025-02-28`, `2025-03-31`), and `frb`, `rbi`,
  `fhfa` and `cbo` store quarters on quarter-end dates. An exact-date join
  such as `prior.time = cur.time - interval '1 year'` finds nothing for those
  (February 29 minus one year is February 28). Join and compare on
  `date_trunc('month', time)` (or `date_trunc('quarter', time)` for quarterly
  series):
  `date_trunc('month', prior.time) = date_trunc('month', cur.time) - interval '1 year'`.
- The server rewrites `series_title` to
  `COALESCE(human_friendly_title, series_title)` automatically, normalizes
  frequency filters, and turns `data_points.series_id` pattern filters into
  semi-joins on `series`; the response's `transformed_query` shows what
  actually ran.
- Results come back enriched with `constituent_series` metadata
  (titles, units, source) for the series in a `series_id` column of the
  result, or for the ids that the `WHERE` names with `=` or `IN ('...')` —
  use it for chart source attribution. A statement that gives neither (for
  example a `SELECT DISTINCT` with a `LIKE` filter on `series_id`) returns
  no `constituent_series`; select `series_id` to get it.

## Exploratory queries first

Before fetching from a dataset you haven't touched, look at 5 rows of its
catalog to learn naming conventions and units:

```sql
SELECT series_id, series_title, dataset_code, frequency,
       adjusted_for_seasonality, measurement_units
FROM series WHERE dataset_code ILIKE '<dataset>' LIMIT 5
```

Run these with `explore=true` so the server treats them as exploration.

## Search dimension labels in `dimension_values`

A search for a word in the labels of `dimensions` reads every row of that
table. In a large schema it is slow and can reach the 30-second limit.
`dimension_values` has one row for each different value, so the same search
is fast. Use it in a schema whose list of tables (`fetch_statistics` with the
name of the schema) names it.

Find the values whose label has a word. Use a short stem of the word:

```sql
SELECT dataset_code, dimension_type, dimension_code, dimension_name
FROM census.dimension_values
WHERE dimension_name ILIKE '%steel%'
LIMIT 20
```

List the dimension types and codes of one dataset. Replace `<dataset>` with a
`dataset_code` from `series`, in lower case as it is stored:

```sql
SELECT dimension_type, dimension_code, dimension_name
FROM census.dimension_values
WHERE dataset_code = '<dataset>'
ORDER BY dimension_type, dimension_code
LIMIT 50
```

`dimension_values` holds no series. To get the series of a value, take its
exact `dimension_type` and `dimension_code` from the result and read
`dimensions`, joined to `series` for the dataset:

```sql
SELECT s.series_id, s.human_friendly_title
FROM census.dimensions d
JOIN census.series s ON s.series_id = d.series_id
WHERE s.dataset_code = '<dataset>'
  AND d.dimension_type = '<dimension_type>'
  AND d.dimension_code = '<dimension_code>'
LIMIT 20
```

Match `dimension_code` with `=` or `IN`: an exact code is found fast, unless
very many series have that code. A pattern on the code (`LIKE '85%'`) reads
every row of `dimensions`, or every row of the named `dimension_type`, which
takes seconds in a large schema.

In a schema without `dimension_values`, search `dimensions` for the word: it
has the same columns `dimension_type`, `dimension_code` and `dimension_name`,
and also `series_id`. The Eurostat Comext country schemas are the exception:
never search their `dimensions` by value (see the Comext section below).

## Keep SQL simple and broad

Don't stack ILIKE conditions — you'll miss valid rows and get zero results.
A broad query returning 50 rows beats a narrow one returning 0 (results are
capped at 50 rows either way).

```sql
-- Bad: over-filtered, likely 0 rows
SELECT series_id, series_title FROM series
WHERE dataset_code ILIKE 'jt' AND series_title ILIKE '%job openings%total nonfarm%'
  AND series_title ILIKE '%level%' AND measurement_units ILIKE '%level%'

-- Good: broad, let the results guide you
SELECT series_id, series_title, measurement_units FROM series
WHERE dataset_code ILIKE 'jt' AND series_title ILIKE '%job openings%'
  AND adjusted_for_seasonality = true
LIMIT 20
```

Prefer filtering on indexed columns (`series_id`, `dataset_code`) over text
scans. For text searches use two steps: find series_ids first, then fetch
their data.

## Pattern-matching `series_id` on `data_points`

`data_points` is enormous and its index does not serve LIKE/ILIKE; an
unindexed pattern scan of it dies at the 30s timeout. The server covers one
case for you: a LIKE/ILIKE on `data_points.series_id` in a WHERE clause is
rewritten into `series_id IN (SELECT series_id FROM series WHERE ...)` (the
response's `transformed_query` shows it), so it runs through the index. The
rewrite covers WHERE clauses only — a pattern inside a projection
(`SUM(CASE WHEN series_id LIKE '%\_5700' THEN value END)`) is untouched, and
is fine *only if* the WHERE clause already narrows the rows. The same pattern
against the `series` catalog is fast when it holds three or more letters or
digits in a row (`'%847150%'`, `'WEO\_%'`). In the largest catalogs (`census`,
`imf`, `oews`, `uk`, `bls`, `eia`) a pattern whose letters or digits come only
one or two at a time between `%` signs, or that has none (`'%CN%'`, `'%57%'`,
`'%\_-'`), can take 9 to 17 seconds: use a longer part of the id. A pattern
that matches most of a catalog (`'us\_census\_hs%'`) takes about 2 seconds in
`census`. (Exception: the Eurostat Comext country catalogs hold millions of
series each, and their text collation defeats prefix-index use entirely;
never pattern-scan `series_id` there. See the Comext section below.) When in
doubt, resolve ids explicitly first:

```sql
-- Step 1 (fast): resolve the id list on the catalog
SELECT series_id FROM series WHERE series_id LIKE 'us\_census\_hs\_M\_10d\_280530%'

-- Step 2 (fast): fetch with an explicit IN list — uses the index
SELECT series_id, time, value FROM data_points
WHERE series_id IN ('...', '...')
```

## National vs. sub-national series — the classic trap

Geographically decomposed datasets are dominated by state/region rows; the
single national aggregate is a needle. For a national question you must
filter for the national key, not just the metric.

Caveat: server-side dataset descriptions sometimes quote *raw* title
conventions (pipe-delimited keys like `State: All India` or prefixes like
`CPI 2024`). Because your filters run against the COALESCEd friendly titles,
those exact patterns often match nothing. Filter on the natural-language
fragment instead:

- MOSPI CPI national aggregate → `series_title ILIKE '%All India%'` (add
  `'%Combined%'` for the combined rural+urban sector), NOT
  `'%State: All India%'`.
- MOSPI WPI is national-only — no state key at all. Confirm a dataset is
  geographically split before forcing a geography filter.
- To identify a CPI base-year family when titles don't say: read the
  series description from a `series` fetch, or check the base-year
  calendar average ≈ 100 in the data itself.

Never chart a single state/region as if it were the national figure. If you
can't find the national aggregate, say so rather than substituting.

## Year-over-year on monthly data — never use LAG(value, 12)

A row offset equals a period offset only when every period is present. Series
have holes: a month the source never published, a quarter outside the
requested window, a period a WHERE clause removed. For the twelve rows after
a hole, `LAG(value, 12)` compares each month with the month **thirteen**
periods back (`LEAD(value, 12)` does the same for the twelve rows before it),
the numbers stay plausible, and nothing errors.

Bad — silently wrong after any gap:

```sql
SELECT time, 100 * (value / LAG(value, 12) OVER (ORDER BY time) - 1) AS yoy_pct
FROM data_points
WHERE series_id = 'CUUR0000SA0' AND time >= '2019-01-01'
ORDER BY time
```

Good — join on the calendar month, so a missing prior period gives no row (or
a null with a LEFT JOIN) instead of a wrong number. Compare
`date_trunc('month', time)`, not `time` itself: the stored day of the month
differs between sources (first of the month for most, last day of the period
for some), and an exact-date join silently finds nothing for those.

```sql
SELECT cur.time,
       100 * (cur.value / prior.value - 1) AS yoy_pct
FROM data_points cur
JOIN data_points prior
  ON prior.series_id = cur.series_id
 AND date_trunc('month', prior.time) = date_trunc('month', cur.time) - interval '1 year'
WHERE cur.series_id = 'CUUR0000SA0' AND cur.time >= '2020-01-01'
ORDER BY cur.time
```

For quarterly series use `date_trunc('quarter', ...)` on both sides; for
month-over-month subtract `interval '1 month'`.

Also good — build a complete date spine first; on a spine every period has a
row, so a row offset is a period offset and LAG is correct:

```sql
WITH spine AS (
  SELECT generate_series('2019-01-01'::timestamp, '2026-06-01', interval '1 month') AS time
),
cpi AS (
  SELECT s.time, d.value
  FROM spine s
  LEFT JOIN data_points d
    ON date_trunc('month', d.time) = s.time AND d.series_id = 'CUUR0000SA0'
)
SELECT time, value, 100 * (value / LAG(value, 12) OVER (ORDER BY time) - 1) AS yoy_pct
FROM cpi WHERE time >= '2020-01-01' ORDER BY time
```

For up to 10 series, `fetch_statistics` with `change="yoy_pct"` (or
`"yoy_diff"` for a rate) does the date-matched calculation on the server.

The `coverage_note` and `missing_periods` of a `run_sql` result name the holes in
the rows you received, and the result says so when the statement itself uses a
fixed LAG/LEAD offset over time. Act on them: state the missing period(s) in the
answer, leave the month blank in a chart rather than interpolating, and label
an aggregate that spans a hole as partial ("Q4 2025 average of two months").

## HS trade datasets

HS product names for 2, 4, and 6 digits are in the lookup table
`eu_comext_lookup.hs_names` (columns `hs_code`, `hs_level`, `name`,
`hs_revision`); read them with `run_sql`. Join on the first 2, 4, or 6 digits
of the commodity code (`LEFT(dimension_code, 6)`), because Japan stores 9-digit
codes only. Use a LEFT JOIN, because some national 6-digit codes have no
HS-2022 name.

For the six national customs sources (`china_customs`, `india_trade`,
`japan_trade`, `korea_trade`, `taiwan_trade`, `census`), partner codes are in
the lookup table `eu_comext_lookup.partner_aliases` (columns `source_schema`,
`alias`, `partner_code`, `publisher_name`, `dataset_code`). It maps a common
partner name in lower case to the source's partner code. `source_schema` is the
schema name used in `run_sql` (`census` for US Census data). Example: for
`india_trade`, `'united states'` gives the code whose publisher name is
`U S A`. When you use a partner code from this table, also filter
`series.dataset_code` to the table's `dataset_code`, because another dataset in
the same schema can use a different code list.

A `census` query cannot join either table in one statement (the server refuses
it). Use three `run_sql` calls in this order: read the partner code, run the
census ranking with it, then read the names of the codes it returned.

For the 27 Eurostat Comext schemas, write the SQL with the rules in **Eurostat
Comext country schemas** below.

For broad bilateral merchandise-trade questions, use
`references/report-patterns/bilateral-trade.md`; it has the report trigger and ready SQL
templates for monthly totals, latest-month YoY, YTD YoY, annual totals, and top
HS product drivers.

The core guardrails:

- For trade schemas other than Comext, filter with `dimensions` (`partner`,
  `flow`, `commodity`, `hs_level`) instead of parsing series IDs. Comext uses
  the indexed workflow below. The trade schemas that are not `census` have no
  `dimension_values`. In `census`, find a commodity code by its name there
  first. `search_statistics` knows the common names of products too:
  `query="semiconductors"` with a country in `places` gives the HS codes and the
  totals.
- Use exactly one HS level in an aggregation. HS-6 is the default for
  cross-country comparison; national 8/10-digit lines are finer detail and must
  not be summed with HS-6 rows.
- Keep value and quantity/weight series separate. For example, Korea KCS has
  value in `US$ Thousand` and weight in `kg`; a value report should filter
  `measurement_units = 'US$ Thousand'`.
- Normalize units before comparing reporters. For example, India DGCI&S values
  are `US$ Million`, while Korea KCS values are `US$ Thousand`.
- Query each reporter schema separately by default and compare in local
  computation — mirror statistics differ on units, timing, valuation,
  re-exports, and revisions, so state the reporter view explicitly. The
  one-schema scope is only a default search path, not a wall: qualified
  cross-schema references do execute, so a `UNION ALL` of per-reporter
  aggregations in one call is fine when every branch converts to a common
  unit.

### Eurostat Comext country schemas

Comext uses one physical schema per EU reporter, named
`eu_comext_<lowercase ISO2>`: for example, `eu_comext_de`, `eu_comext_fr`,
and `eu_comext_nl`. There is no `eu_comext` data schema. Each country catalog
is large enough that title searches and dimension-value scans can reach the
30-second SQL limit.

Exact series IDs are mandatory here, not just faster. Each country catalog
holds millions of series, and the text collation is not byte-ordered, so
`series_id LIKE 'prefix%'` cannot run on the index (it scans the table and
hits the 30-second timeout) and `>=`/`<` string ranges over `series_id`
return wrong or empty results. Equality joins on constructed IDs avoid those
scans. Their time still grows with the date range and with the number of
reporter schemas in one statement, so keep both small.

Use these rules:

- Never search or filter Comext's `dimensions` table by dimension values.
- Search the shared `eu_comext_lookup.product_codes` table by `product_code`,
  `product_name`, `hs2_code`, `hs4_code`, or `hs6_code`.
  It is a complete product-code lookup, including historical codes and their
  first and last observed dates.
- Build exact series IDs and join them to `data_points`; an exact
  `series_id` match avoids the pattern scan. The detailed ID shape is
  `eu_comext_{M|X}_{reporter}_{partner}_{te|ti|tl|tm|all}_p1_cn8_{product_code}_{eur|kg|su}`.
  `M` means imports and `X` exports. Reporter and partner are lowercase ISO2
  codes, except that `xi` is Eurostat's code for Northern Ireland and `xu`
  its code for the United Kingdom without Northern Ireland. The stored trade
  token follows the partner's status in each month: `te` outside the EU, `ti`
  inside the EU, `tl` for `xi` and `tm` for `xu` (both from 2021). For a
  range that crosses a partner's EU entry or exit, write `all` in place of
  the token; see **Series without a trade token (`all`)** below. The `gb`
  series is the whole United Kingdom in every month. From 2021, `gb` equals
  `xu` plus `xi`, so never add `xi` or `xu` to `gb`.
- Use `_eur` for trade value, `_kg` for weight, and `_su` for supplementary
  quantity. Never sum these metrics together. Supplementary units are
  product-specific, so return `series.measurement_units` with an exact CN8
  supplementary trend and group by that unit before summing reporters.
- For all-goods totals, use the exact `cn6_total` series instead of summing
  every CN8 product.
- For several reporters, either run one already-aggregated query per reporter
  schema and combine the small results locally, or `UNION ALL` the
  per-reporter aggregations in a single call. The API accepts at most 5
  Comext country schemas in one statement that reads `data_points`, and
  refuses a statement with more. For more reporters (or all 27), send
  further groups of at most 5 one after another, not at the same time, and
  combine the results locally. Every branch must use the exact-ID join, never a
  `series_id` pattern.

#### Series without a trade token (`all`)

Eurostat stores trade with a partner under `ti` while the partner is in the
EU and under `te` while it is outside. A partner that joined or left the EU
therefore has its months in two stored series. The United Kingdom changes
from `ti` to `te` in February 2020, and Croatia from `te` to `ti` in July
2013. Write `all` in place of the token to read one series that holds the
months of every token, with no date split:

```sql
SELECT extract(year FROM time)::int AS year,
       count(*) AS months,
       SUM(value) AS value_eur
FROM data_points
WHERE series_id = 'eu_comext_M_de_gb_all_p1_cn6_total_eur'
  AND time >= DATE '2018-01-01' AND time < DATE '2023-01-01'
GROUP BY 1
ORDER BY 1;
```

Run with `schema="eu_comext_de"`, this tested example returns 12 months for
each year from 2018 to 2022: the `ti` months up to January 2020 and the `te`
months after it.

Rules for `all`:

- `all` works in `data_points`, `series` and `dimensions`, in exact IDs, in
  `IN` lists and in constructed-ID joins
  (`'eu_comext_M_de_gb_all_p1_cn8_' || lower(p.product_code) || '_eur'`).
  The exact-ID rule above still applies.
- In one statement, write every Comext ID with `all` or every ID with its
  stored token. The server refuses a statement that mixes them, or that
  names a stored token in other text (`split_part(series_id, '_', 6) = 'te'`
  or `'%_te_%'`).
- With `all`, use `series_id` only as it is: select, group, order or count
  it, compare it with `=`, `<>` or `IN`, or take a part other than the sixth
  with `split_part(series_id, '_', n)`. The server refuses functions of
  `series_id` (`lower`, `substring`, `replace`, regular expressions) and a
  filter on the `trade_type` dimension.
- An `all` series never adds two tokens. If two tokens hold a value for the
  same month, the read fails and names the series and the month.
- A few `_su` products are in one unit under one token and in another unit
  under the other. For example, France's imports of MDF board (CN8
  44111210) from the United Kingdom are in square metres under `ti` and in
  cubic metres under `te`. These parts cannot be added. An `all` ID for
  such a product fails when the statement names it with `=` or `IN`. A
  constructed ID leaves it out and returns the other rows, and the result's
  `left_out_series_note` names each product left out, its two units and the
  stored IDs that give each unit. Read those stored series separately, one
  unit each, and say in the answer which products are not in the total.
- `all` covers `te`, `ti`, `tl` and `tm`. Cyprus also files part of its
  imports from `xu` in January to March 2021 under a fifth token, `tk`,
  which `all` does not include. Use `gb` for Cyprus's United Kingdom totals.

To inspect product mappings, qualify the shared table from any country query:

```sql
SELECT product_code, product_name, hs2_code, hs4_code, hs6_code,
       first_observed, last_observed
FROM eu_comext_lookup.product_codes
WHERE product_name ILIKE '%textile%'
ORDER BY product_code
LIMIT 50;
```

For a broad category, keep the lookup and aggregation in the same SQL call so
the 50-row tool limit does not truncate the CN8 code list. This tested example
returns monthly German-reported textile imports from China in 2025. Run it
with `schema="eu_comext_de"`:

```sql
SELECT dp.time::date AS month,
       SUM(dp.value) AS value_eur
FROM eu_comext_lookup.product_codes p
JOIN data_points dp
  ON dp.series_id =
     'eu_comext_M_de_cn_te_p1_cn8_' || lower(p.product_code) || '_eur'
WHERE p.hs2_code BETWEEN '50' AND '63'
  AND p.is_numeric_cn8
  AND p.first_observed <= DATE '2025-12-01'
  AND p.last_observed >= DATE '2025-01-01'
  AND dp.time >= DATE '2025-01-01'
  AND dp.time < DATE '2026-01-01'
GROUP BY dp.time
ORDER BY dp.time;
```

Replace the reporter, partner, flow, trade token, dates, and HS grouping for
the question. For one named CN8 product, construct its exact ID directly. For
all goods, query the total series:

```sql
SELECT time::date AS month, value AS value_eur
FROM data_points
WHERE series_id = 'eu_comext_M_de_cn_te_p1_cn6_total_eur'
  AND time >= DATE '2025-01-01'
  AND time < DATE '2026-01-01'
ORDER BY time;
```

For several reporters (at most 5) in one call, `UNION ALL` the same exact-ID
aggregation per country schema. This tested example returns 2025 German- and
French-reported electronics (HS chapter 85) imports from China; run it with
`schema="eu_comext_de"` (any Comext schema works as the default):

```sql
SELECT cc, SUM(v) AS value_eur
FROM (
  SELECT 'de' AS cc, dp.value AS v
  FROM eu_comext_lookup.product_codes p
  JOIN eu_comext_de.data_points dp
    ON dp.series_id =
       'eu_comext_M_de_cn_te_p1_cn8_' || lower(p.product_code) || '_eur'
  WHERE p.hs2_code = '85'
    AND dp.time >= DATE '2025-01-01' AND dp.time < DATE '2026-01-01'
  UNION ALL
  SELECT 'fr', dp.value
  FROM eu_comext_lookup.product_codes p
  JOIN eu_comext_fr.data_points dp
    ON dp.series_id =
       'eu_comext_M_fr_cn_te_p1_cn8_' || lower(p.product_code) || '_eur'
  WHERE p.hs2_code = '85'
    AND dp.time >= DATE '2025-01-01' AND dp.time < DATE '2026-01-01'
) t
GROUP BY cc
ORDER BY cc;
```

## Company screener

`screener.companies` is a view with one row per US-listed company that files
financial statements with the SEC, about 3,400 rows. The `screener` schema has
no `series` or `data_points` tables; filter the view on its columns with
`run_sql(schema="screener", ...)`. For questions about single quarters (a loss
that became a profit, growth against the same quarter one year before) use
`screener.company_quarters`, below.

- **Identity and labels**: `ticker`, `company_name`, `sector`, `industry`
  (Nasdaq's labels, not GICS), `sic_code`, `sic_description`,
  `naics_sector_code`, `country`, `issuer_id`, `cik`, `share_class_tickers`.
- **Price** (US dollars, from Nasdaq's public stock list): `price`,
  `price_change_pct`, `volume`, `market_cap` (the whole company, all share
  classes), `enterprise_value` (`market_cap + (total_debt - cash) *
  fx_rate_to_usd`).
- **Ratios, computed when you query**: `price_to_sales`, `price_to_earnings`,
  `price_to_book`, `ev_to_sales`, `ev_to_operating_income`.
- **Latest twelve months, from the company's filings** (in
  `reporting_currency`): `revenue_ttm`, `gross_profit_ttm`,
  `operating_income_ttm`, `net_income_ttm`, `operating_cash_flow_ttm`,
  `capex_ttm`, `free_cash_flow_ttm`, `interest_expense_ttm`, the fractions
  `gross_margin`, `operating_margin`, `net_margin`, `revenue_growth_yoy`
  (0.25 = 25%), and `interest_coverage` (`operating_income_ttm /
  interest_expense_ttm`; below 1 means that operating income does not cover
  the interest).
- **Latest balance sheet**: `cash`, `total_debt`, `stockholders_equity`,
  `shares_outstanding`.
- **How fresh the row is**: `price_as_of` (the time the prices are from,
  normally 16:00 New York on the date of the last close), `price_changed_at`
  (when the row was stored, not when the stock traded),
  `fundamentals_period_end` (the date the twelve months end), `ttm_basis`
  (below), `fundamentals_updated_at`.

```sql
-- Technology companies above $50B with price-to-sales above 10
SELECT ticker, company_name, market_cap, price_to_sales, revenue_growth_yoy,
       price_as_of
FROM screener.companies
WHERE sector = 'Technology' AND price_to_sales > 10 AND market_cap > 5e10
ORDER BY market_cap DESC
LIMIT 25;
```

Rules that change the answer:

- Look at the labels before you filter on one:
  `SELECT sector, count(*) FROM screener.companies GROUP BY 1`. A few large
  companies have no Nasdaq sector (Berkshire Hathaway); `sic_description` is
  filled for nearly every row.
- A ratio is NULL when its bottom number is zero or negative, so a loss-making
  company has no `price_to_earnings`. For a company that reports in another
  currency (EUR, CAD, CNY and others) the ratios use the filed figures
  converted to US dollars at `fx_rate_to_usd`. A currency with no Federal
  Reserve rate (ARS, TRY, IDR and a few others) has NULL ratios, so
  `price_to_sales < 2` leaves those companies out. Say so when it matters.
- Fewer than half of the companies have an `interest_expense_ttm`. NULL does
  not mean that a company pays no interest, and 0 does not either: some
  companies move all interest into the cost of their assets (LGI Homes).
  `interest_expense_empty_reason` says why the value is empty:
  - `no_interest_line`: the company files no interest expense under a US GAAP
    line that the view reads (for example, a company that reports under IFRS),
    or it has no debt.
  - `financial_company`: a bank, a broker, an insurer or a registered fund,
    whose interest is a cost of its business. A mortgage REIT can have a value.
  - `no_twelve_months`: a period of the twelve months is missing.
  - `interest_and_debt_expense_only`, `part_of_interest`, `negative_value`,
    `other_currency`: the filed line does not give a clear value.

  Some values are net of interest income, because the company files only its
  net line (Magnite, Apogee). The interest of a financing business can be
  missing from the value (Harley-Davidson, CarMax). Say how many companies a
  screen on interest leaves out.
- Prices are the last US market close, not prices during the session. The
  close of a day appears some time after the market closes that day. State
  `price_as_of` in the answer. Call `get_market_data` when the user needs the
  current price of one company.
- Companies listed on the Texas Stock Exchange, such as Energy Transfer (`ET`),
  Sunoco (`SUN`) and Dillard's (`DDS`), are in the view too. Nasdaq's list does
  not hold them, so their price comes from another source, and their
  `price_as_of` can be a day older than that of the other companies.
- Always `ORDER BY` and `LIMIT`; count the matches first when the list may be
  long.
- `screener.daily_history` (`ticker`, `trade_date`, `price`, `market_cap`,
  `enterprise_value`, `price_to_sales`, `price_to_earnings`, `price_to_book`,
  `ev_to_sales`) has one row per company per trading day and starts in
  September 2026.
- `ttm_basis` says how the twelve months were made. `four_quarters`: the last
  four quarters. `four_quarters_prospectus_q4`: the same, and one fourth quarter
  is the year from a prospectus or an earnings release minus the first three
  quarters. `latest_annual`: the latest fiscal year, because four back-to-back
  quarters were not filed. `external_annual`: the latest fiscal year of a
  company, such as a new listing, whose tagged filings give no total for it.
  That year's revenue, and its net income when it is not filed, come from the
  company's prospectus or annual report, or from another data source. Totals
  that are not filed are empty. For `latest_annual` and `external_annual`,
  `price_to_sales` can be too high for a company that has grown much since that
  year.
- `revenue_ttm` is the net sales of a company that prints no total revenue
  (Novartis, Sanofi). Its other revenue is not in it.
- A company with two listed share classes (Alphabet `GOOG` and `GOOGL`) has one
  row, under one of them. Find it by any class with
  `WHERE 'GOOGL' = ANY(share_class_tickers)`.
- For the filed values behind a row, call `search` with the
  ticker, or join `filings` tables on `issuer_id`.

### Single quarters: `screener.company_quarters`

One row per company and fiscal quarter, five years back, for about 3,000
companies that file quarterly reports with the SEC. One query answers a
question about all companies, so do not read the companies one by one.

- **Period**: `calendar_quarter` (`'2026 Q3'`, the calendar quarter that holds
  most of the fiscal quarter), `period_start`, `period_end`, `quarters_back`
  (0 is the company's newest quarter, 4 is the quarter one year before it).
- **Quarter figures**, in `reporting_currency`: `revenue`, `cost_of_revenue`,
  `gross_profit`, `operating_income`, `net_income`,
  `research_and_development`, `operating_cash_flow`, `capex`,
  `free_cash_flow`, and the fractions `gross_margin`, `operating_margin`,
  `net_margin`.
- **At the end of the quarter**: `inventory`, `accounts_receivable`, `cash`,
  `stockholders_equity`.
- **One year before**: each of these 16 columns also with the suffix
  `_year_ago` (`operating_income_year_ago`), and `revenue_growth_yoy`
  (0.25 = 25%).
- **Size and labels**: `revenue_ttm_usd` (revenue of the latest twelve months
  in US dollars), `market_cap`, `ticker`, `company_name`, `sector`,
  `industry`, `sic_description`, `issuer_id`, `cik`, `share_class_tickers`.
- **Source**: `form_type`, `filed_on` and `source_url` of the filing that
  gives the revenue (net income when there is no revenue), and `is_computed`.
  The other figures of a past quarter can come from another filing.

```sql
-- From an operating loss to an operating profit, with revenue up 20% or more
SELECT ticker, company_name, revenue * fx_rate_to_usd AS revenue_usd,
       revenue_growth_yoy, operating_income_year_ago, operating_income, source_url
FROM screener.company_quarters
WHERE calendar_quarter = '2026 Q3' AND revenue * fx_rate_to_usd >= 5e8
  AND revenue_growth_yoy >= 0.2
  AND operating_income > 0 AND operating_income_year_ago < 0
ORDER BY revenue_usd DESC
LIMIT 50;

-- Gross margin at least 2 points above the year before, three quarters in a row
SELECT ticker, min(margin - margin_year_ago) AS smallest_rise
FROM (
    SELECT ticker,
           COALESCE(gross_profit, revenue - cost_of_revenue)
               / NULLIF(revenue, 0) AS margin,
           COALESCE(gross_profit_year_ago, revenue_year_ago - cost_of_revenue_year_ago)
               / NULLIF(revenue_year_ago, 0) AS margin_year_ago
    FROM screener.company_quarters
    WHERE calendar_quarter IN ('2026 Q1', '2026 Q2', '2026 Q3')
      AND revenue_ttm_usd >= 4e9
) q
GROUP BY ticker
HAVING count(margin - margin_year_ago) = 3 AND min(margin - margin_year_ago) >= 0.02
ORDER BY smallest_rise DESC
LIMIT 50;
```

Rules that change the answer:

- For one period use `calendar_quarter`. Companies file at different times, so
  `quarters_back = 0` is not the same period for all of them. A few companies
  with quarters of 12 and 16 weeks (Costco, Kroger, AutoZone) have two
  quarters with one `calendar_quarter`.
- Money is in `reporting_currency`. For a limit in US dollars multiply by
  `fx_rate_to_usd`, or use `revenue_ttm_usd`.
- NULL means that this view has no figure. The company files no such line, or
  files it under a name that the view does not read; `search`
  can have it. A filter on the column leaves the company out. Many banks file
  no revenue line. About 6 in 10 companies have no gross profit here.
  `revenue - cost_of_revenue` gives it for about a quarter of those, but not
  for insurers, whose cost line leaves out the claims.
- `is_computed` is true when no filing prints the quarter's revenue or profit.
  Most companies print no fourth quarter, so it is the fiscal year minus the
  first three quarters, and `source_url` is the annual report. Cash flow is
  computed in most quarters, also where `is_computed` is false, because a
  quarterly report prints it for the year to date.
- A `_year_ago` column is NULL when the quarter one year before is not held,
  or is in another currency.
- Companies that file only yearly figures with the SEC (most foreign
  companies) have no rows. Say so when it matters.

## Pivoting to wide format

Chart data wants one row per time period with one column per series. Use
CASE WHEN with **GROUP BY on time** (omitting GROUP BY fails or duplicates
rows):

```sql
SELECT time,
       MAX(CASE WHEN series_id = 'LNS14000000' THEN value END) AS unemployment_rate,
       MAX(CASE WHEN series_id = 'LNS11300000' THEN value END) AS participation_rate
FROM data_points
WHERE series_id IN ('LNS14000000', 'LNS11300000')
  AND time >= '2019-01-01'
GROUP BY time
ORDER BY time
```

A period with no row in `data_points` is absent from the pivot, not a null
cell: the time axis skips it. Read the result's `coverage_note` before
computing changes across rows.

## Tabular data

Series with `data_type = 'tabular'` store rows in `tabular_data.row_data`
(JSONB), described by `series.tabular_columns`. `fetch_statistics` returns
them as a table with the names of their columns — prefer it.
For direct SQL: `row_data->>'column_name'` extracts text; cast with `::numeric`
for math.

## Efficiency

- Most questions need 2–4 data calls. Batch independent fetches in one turn.
- Don't fetch again with `fetch_statistics` what a `run_sql` call already
  returned — both are equally chartable.
- Use `fetch_statistics` for up to 10 known ids; `run_sql` for more series,
  joins, aggregations.
- Results cap at 50 rows. If a fetch comes back `"truncated": true`, aggregate
  in SQL (`GROUP BY date_trunc(...)`, a SUM/AVG/rank) rather than trying to
  pull the rest — a chart needs the aggregated result anyway.
- Zero rows means your filter missed — broaden the term or drop a condition
  and rerun. You revise faster and cheaper than the server's `auto_retry`
  LLM reviser.

## Indian investor presentations

Use `run_sql` with schema `filings`. For example, find figures repeated
across decks from Canara Bank.

```sql
SELECT metric_code, period_start, period_end, segment_member, consolidation_scope,
       signed_printed, unit, scale, pdf_count, distinct_value_count
FROM filings.in_presentation_observations
WHERE ticker = 'CANBK.NS' AND pdf_count > 1
ORDER BY period_end DESC, metric_code
LIMIT 20
```

Identical amounts for the same metric, period, segment, scope, unit and scale
count once. Check `distinct_value_count` for alternatives. Read `signed_printed`
in the printed denomination (INR and scale 7 mean crore). For every disclosure
and citation, use `filings.in_presentation_figures` with `source_label`, `page`,
`evidence_text` and `source_urls`. Join `filings.source_filings` using
`id = ANY(filing_ids)`. A PDF can have multiple filing records.

## Reviewed disclosures in `filings`

- **`report_findings`** holds model-reviewed disclosures from selected UK
  and French reports. Join `report_finding_runs` on `filing_id` for ticker,
  source_schema, report_type, fiscal_year, period_end and published_at. Search
  `kind`, `topic`, `statement`, `scope`, `period` and `amount` (text with units).
  Join `report_finding_passages` on `(filing_id, position)` for the primary
  passage, `page_no`, `text` and `source_url`. For additional citations join
  `report_finding_evidence` on `(filing_id, finding_id)`, then join its
  `(filing_id, position)` to the passages. Count findings before joining
  additional citations. Page zero denotes unpaginated text.

For example, with `schema="filings"` this returns primary citations for
Hermès sales disclosures.

```sql
SELECT r.period_end, f.kind, f.statement, p.page_no, p.source_url
FROM report_finding_runs r
JOIN report_findings f USING (filing_id)
JOIN report_finding_passages p USING (filing_id, position)
WHERE r.source_schema = 'fr_filings' AND r.ticker = 'RMS'
  AND f.search_tsv @@ plainto_tsquery('simple', 'sales')
ORDER BY r.period_end DESC, r.filing_id, f.finding_id
LIMIT 5
```
