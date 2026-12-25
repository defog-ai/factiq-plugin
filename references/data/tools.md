## Tools

All FactIQ tools are MCP tools provided by the `factiq` MCP server.

### Data

For questions about companies start with [`search` and `fetch`](company-search.md).
More on [company reports](filings.md) and [earnings calls](calls.md).

For the slides of Indian companies `search` takes `report_type="presentation"`.
The figures of these slides are in the `filings` schema: see
[SQL](sql-guide.md).

| Tool | Purpose |
|---|---|
| `search` (`query?`, `companies?`, `figures?`, `sources?`, `as_of?`, `date_from?`, `date_to?`, `fiscal_period?`, `calendar_period?`, `list_companies?`, `must_have?`, `metric_class?`, `concept_id?`, `report_type?`, `section?`, `claim_family?`, `person?`, `institution?`, `newest_first?`, `min_revenue_usd?`, `min_market_cap_usd?`, `countries?`, `limit?`, `offset?`, `max_characters?`) | Figures, filings, earnings calls and interviews of up to 10 companies in one call, or the list of companies whose texts hold the words. `sources` takes `figures`, `filings`, `calls`, `interviews`, `official` (documents of central banks and governments), `documents` (the list of stored reports and calls), `pressure_points` (questions that analysts pressed on), `risk_changes` (changes of the risk factors of SEC reports) and `officers` (officers and directors of a company that files with the SEC). |
| `fetch` (`id`, `max_characters?`) | The text of one document of a `search` result, in reading order. |
| `get_data_catalog` (`schemas?`, `full?`) | Per-schema index + the shared table DDL. Use only for the list of sources or table definitions. `full=true` returns the heavy per-dataset dump (rarely needed — use `describe_dataset`). Schemas listed under `schemas_without_data` have no rows — skip them. Schemas listed under `schemas_with_dimension_values` also have the table `dimension_values` (see `references/data/sql-guide.md`). |
| `search_datasets` (`query`, `schemas?`, `limit?`) | Keyword (not semantic) ranking of datasets across all schemas. **The first discovery step** — find the right `schema` + `dataset_code`. `series_title_matches` lists datasets with series that match the search, each with example series to read with `get_series`; `words_not_matched` on an example names the search words that the series does not cover; `series_title_matches_unread` lists datasets whose series could not be read in time (search them with `search_series`). When the query is the name of a traded product, `trade_products` gives its HS codes and the customs datasets that hold trade by HS code. `other_tools` names the tool that returns the data when it is not in a dataset (market prices, satellite weather, filings, calls, documents), with example parameters. |
| `describe_dataset` (`schema`, `dataset_code`) | Full metadata for one dataset: topic, methodology, base-change notice, dimensions, example series. Call after `search_datasets`. |
| `search_series` (`schema`, `terms`, `limit?`, `include_compound?`) | Series-level title-substring search within one schema (`terms` is a list — prefer short stems). Includes `COMPOUND::` series. A schema name that FactIQ does not have (`"fred"`) returns an error that lists the closest datasets for the search words, with their schemas; send the call again with one of those schemas. `search_series`, `get_series`, `describe_dataset` and `search_datasets` all give this error, and `get_data_catalog` lists every schema. |
| `run_sql` (`schema`, `sql`, `question?`, `explore?`, `auto_retry?`, `page?`) | Read-only SELECT against one schema. The power tool for joins, pivots, aggregation. `page` works on the `nasa_fires` schema only, where individual rows are the answer; everywhere else, aggregate. |
| `get_series` (`schema`, `series_id`, `from_year?`, `to_year?`, `transform?`) | Fetch one series — timeseries, tabular, or `COMPOUND::` ids all work. `transform="yoy_pct"` (percent change) or `"yoy_diff"` (difference, for rates) adds a column with the change versus the same period one year earlier, matched by calendar date; the cell is null where that period is absent. A `coverage_note` with `missing_periods` means the series skips a period — disclose it. SEC-backed results include `row_sources` keyed by `result_index`, with the supporting filing, accession/form/date, reported-vs-derived status, and a standardized `source_link`. For those series `schema="filings"` and `schema="sec"` return the same result. |
| `get_market_data` (`asset`, `data_type?`, `frequency?`, `limit?`, `offset?`) | Provider-neutral quotes, daily/weekly/monthly price history, company and ETF profiles, symbol search, FX, and commodities. `data_type` is `price_history`, `quote`, `company_profile`, `etf_profile`, or `symbol_search`; `limit` is 1–5,000, the total number of rows asked for. A share listed outside the US takes its symbol with the exchange suffix (`RIO.L`, `SAP.DE`) or with a market code after a colon (`RIO:XLON`, `RIO:LSE`). Price history (also FX and commodity history) comes in pages of up to 500 consecutive rows, newest first, with no rows left out, so returns between periods can be computed from one page. `row_count` gives the total rows; when `has_more` is true, call again with the same parameters and `offset` set to `next_offset`. |
| `get_geo_data` (`dataset`, `region`, `start_date`, `end_date`, `aggregation?`, `resolution?`, `include_flares?`) | Satellite-derived signals: `fires_viirs` (crop burning/wildfires; every detection since 2012 is held in FactIQ's own database, so calls answer in under a second — `aggregation="seasons"` compares the same calendar window in every year since 2012 in one call, `"grid"` maps the footprint at a cell size you pick with `resolution`, `"points"` returns exact detection coordinates), `no2_tropomi` / `so2_tropomi` / `co_tropomi` (industrial, coal/smelting, and combustion activity), `aerosol_index_tropomi` (smoke/dust/haze), `ndvi_s2` (crop condition) — these five also accept `aggregation="grid"` for a cell-by-cell spatial snapshot — `precip_chirps` (0.05° gauge-calibrated rainfall within 50S-50N), `precip_imerg` (0.1° global rainfall), `temperature_power`, `soil_moisture_power`, `wind_power` (wind speed and the direction it blows from), `humidity_power` — aggregated over a country, state (`"India/Punjab"`), or bbox. `resolution` and `include_flares` apply to `fires_viirs` only; gas flares and other permanent industrial heat are excluded unless you ask for them. **Read `references/data/satellite.md` before first use** — it covers windows (50 intervals, 200 for fires; grid/points 92 days, 366 for fires), the `valid_obs_share` rule, and attribution. For fire questions this tool does not cover, query the `nasa_fires` SQL schema (`references/data/schemas.md`). |
| `search_news` (`query?`, `tickers?`, `topic?`, `sources?`, `start_date?`, `end_date?`, `sort?`, `limit?`) | Search FactIQ's curated business-news feed — public RSS headlines and summaries from Bloomberg, the Financial Times, and the Wall Street Journal, plus India-macro (Zerodha Daily Brief, ET HealthWorld) and global-health sources (WHO, ECDC, CDC, STAT News, KFF), aggregated and processed by FactIQ so each article carries the listed companies it names (`{symbol, exchange, country}`) and an `analysis` block: searchable keywords, a geography, and an `angle` — one sentence on why the story matters to an investor. Company stories get analysis too, not just macro ones; only content with no business read at all (sports, lifestyle, celebrity) comes back with `analysis: null`. Results are headline + short publisher summary + link out, never full articles. `query` is lexical full-text over the headline, the publisher summary and the article's `analysis` fields (keywords, geography, angle), so a subject that an article covers without naming it in the headline still matches — start with short concrete stems (`"obesity drug"`, `"rate cut"`, `"ai governance"`); if no article holds every word of a multi-word query, the tool searches once more without the numbers and common words, and keeps only the articles that hold the least common remaining word and at least one other word of the query; such a result has `meta.query_mode: "any_term"`, and `meta.note` says which words were used. When a word of the query is in no stored article, or the second search finds nothing, the result has no rows and `meta.note` names the word to drop or replace: search again with other words before you say the news holds nothing on the subject. `tickers` matches share classes and cross-listings automatically (GOOG also finds GOOGL-tagged articles, TSM its Taiwan listing) — pass whichever symbol you know; most macro stories name no listed company, so zero ticker matches is a normal answer. `topic` is one of markets / economics / companies / technology / politics / world / energy / health / india / opinion — combined with a `query` it is a ranking preference (matching sections rank first, but strong matches from other sections still return, since stories often run outside their obvious feed); without a query it filters to the topic's feeds. `sort` is `"latest"` (default) or `"relevance"` (needs a query); `limit` 1–50 (default 20). Coverage is recent news (most feeds start late 2025) — treat it as a current-events lens, not an archive. |
| `get_style_guides` (`guides`) | FactIQ house-style guides: `"chart"`, `"report"`, and `"sql"`. Use these for current style and sourcing rules. The earnings-call rules are a file of this plugin: read `references/earnings-style.md` before writing about earnings calls. Do not fetch the earnings guide from the server: name the guides you need and do not pass `"all"`. |

Every row-returning tool (`run_sql`, `get_series`, `search_media_appearances`)
returns **at most 50 rows**, but the remedy is tool-specific:

- For `run_sql`, aggregate to the needed grain; for a long `get_series`
  result, use `from_year` / `to_year`. See **Context budget** below.
- `search` returns text of a fixed size, not rows. The result says when more is
  stored and which `offset` gives it.

## Context budget — the 50-row cap

Every row-returning MCP tool (`run_sql`, `get_series`) returns **at most 50
rows**, and there is no "give me everything" option — by design. The cap keeps
results context-sized, so you do **not** stage data to disk to protect your
context; you take the tool result directly.

There is one exception. In the `nasa_fires` schema a row is a single satellite
fire detection, which belongs to no series and carries no value to average, so
the rows themselves can be the answer. There `run_sql` accepts `page` and walks
the result 50 rows at a time. Give the query an `ORDER BY`, or the pages will
not line up. No other schema accepts `page`.

When a result comes back `"truncated": true`, there is more data and your move
is to **aggregate or compute it in SQL**, not to try to fetch the raw rows:

- Roll a long daily/monthly series up with `GROUP BY date_trunc('month', time)`
  (or quarter/year) — a chart wants a few hundred points at most, and 50
  aggregated points usually says everything.
- Return a SUM / AVG / rank / ratio instead of the underlying rows.
- For one series, window it with `get_series(..., from_year=, to_year=)`, or
  make a few windowed calls and stitch them.

Whatever you chart or report has to be the aggregated result you bring back —
which is also all it needs.

## Errors and limits

- **MCP tool unavailable / auth error** — the FactIQ MCP is not connected. Tell
  the user to authorize it (Claude Code: `/mcp` → factiq; Codex:
  `codex mcp login factiq`; Claude web, desktop, and Cowork:
  Customize → Plugins → FactIQ → Connect).
- **429** — either the 1 request/second rate limit or the monthly tool-call
  limit. The error states when it resets. At the monthly limit, stop calling:
  tell the user the date and answer with the data you already have. A result can
  also carry a sentence with the calls used so far this month; pass it on to
  the user.
- **403** — this account's access does not include that schema; drop it.
- **"This account's access does not include ..."** — FactIQ holds the data, but
  the account cannot read it. The sentence comes as an error, or as a `note` on
  a result that leaves those rows out. Do not retry, and do not say that FactIQ
  lacks the data. Answer with the data you can read, name what is left out, and
  tell the user that [factiq.com/settings](https://www.factiq.com/settings)
  lists what the account includes. This is not a fault, so do not send a report
  with `send_feedback`.
- **SQL errors** come back in the tool result as an `error` (syntax errors,
  timeouts, bad column names). Revise the query and rerun.
- **Zero rows** — your filter was too narrow. Broaden it yourself (see
  `references/data/sql-guide.md`). `auto_retry=true` opts into a server-side LLM
  reviser, but you can usually revise better and cheaper yourself.
- **`coverage_note` on a result** — not an error: the rows skip the periods in
  `missing_periods` (a month the source never published, or one the query
  window cut off). Any period-over-period figure built with a fixed row
  offset (`LAG(value, 12)`, `shift(12)`, "the row 12 back") over those rows
  is wrong for the 12 rows after each gap (a forward offset: the 12 rows
  before it). Recompute by matching dates, name the missing periods in the
  answer, and label partial aggregates as partial.
- **SQL timeout** — statements are capped at 30s. Filter on indexed columns
  (`series_id`, `dataset_code`) instead of scanning titles, and never
  pattern-match `series_id` on `data_points` — resolve ids from `series` first
  (see the pitfall in `references/data/sql-guide.md`). For `eu_comext_*`, do
  not retry a dimension scan; use `eu_comext_lookup.product_codes` and exact
  IDs as described in the Comext section of that guide.
- **Anything that looks broken on FactIQ's side** — a value that contradicts
  the official source, wrong units, missing periods, an advertised dataset
  that returns nothing, a tool that keeps erroring — report it with
  `send_feedback` (see **Feedback** above), then work around it and continue.
  The FactIQ team reviews every report and fixes what it can.


### Feedback

| Tool | Purpose |
|---|---|
| `send_feedback` (`message`, `category?`) | Report a problem to the FactIQ team: `category` is `"data_issue"` (a value that contradicts the official source, wrong units/scale, duplicated or missing periods), `"tool_error"` (a tool that errors or returns malformed results), `"missing_data"` (advertised but empty, or coverage ends too early), or `"other"`. Returns an acknowledgment. |

Call this when a tool result looks broken. Write one short, specific message with the concrete
identifiers (schema, `dataset_code` / `series_id`, the SQL you ran, expected
vs. observed, the official source's value or URL if you have one). Don't
include the user's personal details or your conversation. It's one-way — the
team reviews every report, but nothing comes back — so file it and continue
with the task; never block on it.
