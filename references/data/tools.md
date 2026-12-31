## Tools

All FactIQ tools are MCP tools provided by the `factiq` MCP server.

### Data

There are two pairs of tools. [`search` and `fetch`](company-search.md) read what
companies reported and what people and governments said. `search_statistics` and
`fetch_statistics` read official statistics and trade in goods. `run_sql` is for
joins, rankings and totals over the same statistics.

More on [company reports](filings.md), [earnings calls](calls.md) and
[interviews and official documents](media.md).

For the slides of Indian companies `search` takes `document_type="presentation"`.
The figures of these slides are in the `filings` schema: see
[SQL](sql-guide.md).

| Tool | Purpose |
|---|---|
| `search` (`query?`, `companies?`, `figures?`, `sources?`, `as_of?`, `date_from?`, `date_to?`, `fiscal_period?`, `calendar_period?`, `list_companies?`, `must_have?`, `metric_class?`, `concept_id?`, `document_type?`, `section?`, `claim_family?`, `person?`, `publisher?`, `newest_first?`, `min_revenue_usd?`, `min_market_cap_usd?`, `countries?`, `limit?`, `offset?`, `max_characters?`) | What companies reported, and what people and governments said. With `companies`: the figures, filings, earnings calls and interviews of up to 10 companies in one call. With a `person`, a `publisher` or `sources=["interviews"]` or `["official"]`: podcasts, TV interviews, conference talks, and the documents of central banks and governments. In other cases: the list of companies whose texts hold the words. `sources` takes `figures`, `filings`, `calls`, `interviews`, `official` (documents of central banks and governments), `documents` (the list of what is stored), `pressure_points` (questions that analysts pressed on), `risk_changes` (changes of the risk factors of SEC reports) and `officers` (officers and directors of a company that files with the SEC). |
| `fetch` (`id`, `max_characters?`) | The text of one document of a `search` result, in reading order: a report, a call, an interview, a speech or the minutes of a meeting. |
| `search_statistics` (`query?`, `places?`, `sources?`, `partners?`, `flow?`, `limit?`) | Finds series of official statistics and of trade in goods, over all publishers. `query` is what is measured (`"unemployment rate"`), a product or its HS code, a series id or a code of FRED. `places` takes up to 10 countries, states or cities; for trade it is who reports, `partners` the other side and `flow` the direction. `sources` keeps publishers or datasets (`["bls"]`, `["uk/ons_macro"]`). The result has one line for each series, the best first: id, title, unit, how often, first period, the three newest figures and the publisher's page. Without `query` it lists the sources, or what the named sources hold. `limit` is 15 by default and 50 at most. |
| `fetch_statistics` (`ids`, `date_from?`, `date_to?`, `change?`, `offset?`) | The figures of up to 10 series side by side by period, the newest first, with the link to the publisher's page when there is one. `ids` come from `search_statistics` (`bls:LNS14000000`, `trade:KR.exports.8542.CN`); codes of FRED (`DGS10`), the EIA (`MCRFPUS2`) and the Federal Reserve work too. An id of trade with `.quantity` at its end (`trade:JP.imports.271111.all.quantity`) gives tonnes, items or litres in place of the value. Dates are `2024`, `2024Q3`, `2024-07` or `2024-07-31`. `change` adds a column beside each series: `yoy_pct` (from one year earlier in percent), `yoy_diff` (the difference, for rates), `previous_pct` or `previous_diff` (from the period before), matched by calendar date. A period without a figure is shown as “–”: name it in the answer. The id of a dataset (`bls/cu`) or of a source (`bls`) gives what it holds: method, breaks, fields, main series, and SQL for `run_sql`. |
| `run_sql` (`schema`, `sql`, `question?`, `explore?`, `auto_retry?`, `page?`) | Read-only SELECT against one schema. The power tool for joins, pivots, aggregation. `page` works on the `nasa_fires` schema only, where individual rows are the answer; everywhere else, aggregate. |
| `get_market_data` (`asset`, `data_type?`, `frequency?`, `limit?`, `offset?`) | Provider-neutral quotes, daily/weekly/monthly price history, company and ETF profiles, symbol search, FX, and commodities. `data_type` is `price_history`, `quote`, `company_profile`, `etf_profile`, or `symbol_search`; `limit` is 1–5,000, the total number of rows asked for. A share listed outside the US takes its symbol with the exchange suffix (`RIO.L`, `SAP.DE`) or with a market code after a colon (`RIO:XLON`, `RIO:LSE`). Price history (also FX and commodity history) comes in pages of up to 500 consecutive rows, newest first, with no rows left out, so returns between periods can be computed from one page. `row_count` gives the total rows; when `has_more` is true, call again with the same parameters and `offset` set to `next_offset`. |
| `get_geo_data` (`dataset`, `region`, `start_date`, `end_date`, `aggregation?`, `resolution?`, `include_flares?`) | Satellite-derived signals: `fires_viirs` (crop burning/wildfires; every detection since 2012 is held in FactIQ's own database, so calls answer in under a second — `aggregation="seasons"` compares the same calendar window in every year since 2012 in one call, `"grid"` maps the footprint at a cell size you pick with `resolution`, `"points"` returns exact detection coordinates), `no2_tropomi` / `so2_tropomi` / `co_tropomi` (industrial, coal/smelting, and combustion activity), `aerosol_index_tropomi` (smoke/dust/haze), `ndvi_s2` (crop condition) — these five also accept `aggregation="grid"` for a cell-by-cell spatial snapshot — `precip_chirps` (0.05° gauge-calibrated rainfall within 50S-50N), `precip_imerg` (0.1° global rainfall), `temperature_power`, `soil_moisture_power`, `wind_power` (wind speed and the direction it blows from), `humidity_power` — aggregated over a country, state (`"India/Punjab"`), or bbox. `resolution` and `include_flares` apply to `fires_viirs` only; gas flares and other permanent industrial heat are excluded unless you ask for them. **Read `references/data/satellite.md` before first use** — it covers windows (50 intervals, 200 for fires; grid/points 92 days, 366 for fires), the `valid_obs_share` rule, and attribution. For fire questions this tool does not cover, query the `nasa_fires` SQL schema (`references/data/schemas.md`). |
| `search_news` (`query?`, `tickers?`, `topic?`, `sources?`, `start_date?`, `end_date?`, `sort?`, `limit?`) | Search FactIQ's curated business-news feed — public RSS headlines and summaries from Bloomberg, the Financial Times, and the Wall Street Journal, plus India-macro (Zerodha Daily Brief, ET HealthWorld) and global-health sources (WHO, ECDC, CDC, STAT News, KFF), aggregated and processed by FactIQ so each article carries the listed companies it names (`{symbol, exchange, country}`) and an `analysis` block: searchable keywords, a geography, and an `angle` — one sentence on why the story matters to an investor. Company stories get analysis too, not just macro ones; only content with no business read at all (sports, lifestyle, celebrity) comes back with `analysis: null`. Results are headline + short publisher summary + link out, never full articles. `query` is lexical full-text over the headline, the publisher summary and the article's `analysis` fields (keywords, geography, angle), so a subject that an article covers without naming it in the headline still matches — start with short concrete stems (`"obesity drug"`, `"rate cut"`, `"ai governance"`); if no article holds every word of a multi-word query, the tool searches once more without the numbers and common words, and keeps only the articles that hold the least common remaining word and at least one other word of the query; such a result has `meta.query_mode: "any_term"`, and `meta.note` says which words were used. When a word of the query is in no stored article, or the second search finds nothing, the result has no rows and `meta.note` names the word to drop or replace: search again with other words before you say the news holds nothing on the subject. `tickers` matches share classes and cross-listings automatically (GOOG also finds GOOGL-tagged articles, TSM its Taiwan listing) — pass whichever symbol you know; most macro stories name no listed company, so zero ticker matches is a normal answer. `topic` is one of markets / economics / companies / technology / politics / world / energy / health / india / opinion — combined with a `query` it is a ranking preference (matching sections rank first, but strong matches from other sections still return, since stories often run outside their obvious feed); without a query it filters to the topic's feeds. `sort` is `"latest"` (default) or `"relevance"` (needs a query); `limit` 1–50 (default 20). Coverage is recent news (most feeds start late 2025) — treat it as a current-events lens, not an archive. |

The earnings-call writing rules are a file of this plugin: read
`references/earnings-style.md` before writing about earnings calls.

## Find a statistic

```
search_statistics(query="unemployment rate", places=["Japan", "Germany"])
search_statistics(query="semiconductors", places=["South Korea"], partners=["China"], flow="exports")
fetch_statistics(ids=["bls:LNS14000000", "bls:CUUR0000SA0"], date_from="2024-01", change="yoy_diff")
search_statistics(sources=["census"])
fetch_statistics(ids=["bls/cu"])
```

- Name what is measured in `query`, in a few words, and the country in `places`.
  The question itself is not needed.
- The newest figures stand in each line. For a single value no second call is
  needed: give the figure with its period, its source and the title of the
  series. The line ends with the publisher's page when there is one: link it.
- Read the title and the unit before you use a line: seasonally adjusted or not,
  a level or a rate, a country or a part of it.
- One series can be stored for more than one frequency. The line names the ids
  of the others.
- “projections to 2031” at the end of a line means that the series also has
  figures for years to come. `fetch_statistics` gives them.
- A line of trade in a product is the total over all codes and partners that you
  asked for, from the records of the country that reports. The records of the
  other side differ: do not add or compare the two without saying so. It is a
  value, or a quantity when the query names a unit (`"LNG imports in tonnes"`).
  The United Kingdom's own records are by chapter, the first two digits of a
  code.
- A result says when the figure that you asked for is not stored, and what is
  near it. Say so in the answer. Try another word before you say that FactIQ
  does not have something.

## Context budget — the 50-row cap

`run_sql` returns **at most 50 rows** and `fetch_statistics` 50 periods, and there
is no "give me everything" option — by design. The cap keeps results
context-sized, so you do **not** stage data to disk to protect your context; you
take the tool result directly. `search` returns text of a fixed size, not rows:
the result says when more is stored and which `offset` gives it.

There is one exception. In the `nasa_fires` schema a row is a single satellite
fire detection, which belongs to no series and carries no value to average, so
the rows themselves can be the answer. There `run_sql` accepts `page` and walks
the result 50 rows at a time. Give the query an `ORDER BY`, or the pages will
not line up. No other schema accepts `page`.

When a result of `run_sql` comes back `"truncated": true`, there is more data and
your move is to **aggregate or compute it in SQL**, not to try to fetch the raw
rows:

- Roll a long daily/monthly series up with `GROUP BY date_trunc('month', time)`
  (or quarter/year) — a chart wants a few hundred points at most, and 50
  aggregated points usually says everything.
- Return a SUM / AVG / rank / ratio instead of the underlying rows.
- For the periods of known series use `fetch_statistics` with `date_from` and
  `date_to`. When there are more periods, the result gives the `offset` for the
  next ones.

Whatever you chart or report has to be the aggregated result you bring back —
which is also all it needs.

## Errors and limits

- **MCP tool unavailable / auth error** — the FactIQ MCP is not connected. Tell
  the user to authorize it (Claude Code: `/mcp` → factiq; Codex:
  `codex mcp login factiq`; Claude web, desktop, and Cowork:
  Customize → Plugins → FactIQ → Connect).
- **429** — the error says which limit it is. For a limit of calls a second or a
  minute, wait and send the call again. For a daily or a monthly limit on calls, stop
  calling: tell the user when it resets and answer with the data you already
  have. When the credits are used up, only data that costs credits is refused:
  data that costs zero credits still answers, and the error lists it. Answer
  with that, name what is left out, and give the user the link in the error. A
  result can also carry a sentence with the credits used and left; pass it on
  to the user.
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
- **`coverage_note` on a result of `run_sql`** — not an error: the rows skip the
  periods in `missing_periods` (a month the source never published, or one the
  query window cut off). Any period-over-period figure built with a fixed row
  offset (`LAG(value, 12)`, `shift(12)`, "the row 12 back") over those rows
  is wrong for the 12 rows after each gap (a forward offset: the 12 rows
  before it). Recompute by matching dates, name the missing periods in the
  answer, and label partial aggregates as partial. `fetch_statistics` shows a
  period without a figure as “–” and computes its changes by date.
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

## Older tool names

FactIQ replaced its older search tools with the two pairs of tools above. Newer
tool lists do not have the older ones, and calls to them still work. When your
list has a tool of the left column and not the one beside it, it is an old list:
use the older tool, and ask the user to reconnect FactIQ to get the new list.

| Older tool | Now |
|---|---|
| `search_company_filings`, `search_earnings_transcripts` | `search` |
| `search_media_appearances` | `search`, and `fetch` for the whole text |
| `get_data_catalog`, `search_datasets`, `search_series` | `search_statistics` |
| `describe_dataset`, `get_series` | `fetch_statistics` |
