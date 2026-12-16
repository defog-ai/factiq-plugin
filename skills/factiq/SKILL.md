---
name: factiq
description: >
  Answer economic and financial data questions with FactIQ data: US and
  international indicators, trade, markets, company filings (financial
  statements, segments, KPIs, guidance), earnings-call transcripts, executive
  media,
  central-bank speeches, minutes, and statements (what Fed, ECB, and other
  central-bank officials said), government readouts and briefings, business news, and satellite signals. Satellite coverage includes rainfall,
  fires, air quality, NDVI, heat, soil moisture, nighttime lights, reservoir
  levels, shipping, ports, and chokepoints by country, state, or bounding box.
  Use for unemployment, inflation, GDP, wages, energy, trade flows, stocks,
  commodities, forex, earnings intelligence, drought and monsoon conditions,
  wildfires, economic charts and maps, and research reports.
  Return a sourced answer or local output.
  If the FactIQ tools are not connected, ask the user to connect FactIQ
  (Claude apps: Customize → Plugins → FactIQ → Connect). A web answer is
  allowed; say that it is not FactIQ data.
---

# FactIQ Data Tools

You are the analyst. FactIQ provides authenticated MCP tools for discovery and
fetching: catalog, dataset and series search, read-only SQL, series lookup,
market data, transcript and media search, satellite signals, style guides, and
feedback. There is no server-side agent. You decompose the question, fetch the
data, do the math, then answer or build a local output.

**Publishing boundary:** FactIQ cannot host charts or reports publicly or
create public share links. When asked for a FactIQ-hosted link, explain the
limitation and offer a local chart or report file. Do not inspect or
direct the user to FactIQ's legacy authenticated web interface, use browser
automation, or probe HTTP endpoints to work around a missing tool. The legacy
web interface is not a supported product workflow. Normal OAuth connection is
still supported; website, support, privacy, and OAuth URLs do not imply a
publishing capability. If the user rules out other publishers, do not use
ChatGPT Sites or another service. Never call `send_feedback` for this
intentional capability boundary.

Three output modes:

- **Direct answer** — a plain-text sentence with no chart. Use
  when the question asks for a single current value or a simple scalar lookup
  where a chart would add nothing: "what's the US unemployment rate right now?",
  "latest CPI print", "Apple's trailing P/E". Still fetch the value with the MCP
  tools — only the *presentation* is a sentence. State the number with its
  period and source (e.g. "US unemployment was 4.1% in May 2026, per BLS.").
  The moment the question wants a trend, a history, a comparison across
  categories or entities, a breakdown, or explicitly asks for a chart or report,
  switch to one of the modes below.
- **Quick chart** — one focused ChartSpec saved as a local JSON file. Default
  for a single trend or category comparison. See
  `references/output/chart-spec.md`.
- **Detailed report** — a saved report JSON object with summary, sections,
  charts, and methodology. Use for broad analytical
  questions. Covered domains route through `references/report-patterns/README.md`.
  If scope is unclear, use `references/report-patterns/interview-step.md` first.

**Data in, output out:**

- All discovery and fetching go through the FactIQ **MCP tools**. Code you
  write locally builds and renders the final files from the fetched results.
- For Eurostat Comext (EU) trade, write the SQL with the rules in the
  Comext section of `references/data/sql-guide.md`.
- HS product names for 2, 4, and 6 digits are in the lookup table
  `eu_comext_lookup.hs_names` (columns `hs_code`, `hs_level`, `name`,
  `hs_revision`); read them with `run_sql` and use a LEFT JOIN, because some
  national 6-digit codes have no HS-2022 name. Join on the first 2, 4, or 6
  digits of the code, because Japan stores 9-digit codes only.
- For the six national customs sources (`china_customs`, `india_trade`,
  `japan_trade`, `korea_trade`, `taiwan_trade`, `census`), the lookup table
  `eu_comext_lookup.partner_aliases` (columns `source_schema`, `alias`,
  `partner_code`, `publisher_name`, `dataset_code`) maps a common partner name
  in lower case to the source's partner code. `source_schema` is the schema
  name used in `run_sql` (`census` for US Census data). Example:
  `'united states'` for `india_trade` gives the code whose publisher name is
  `U S A`. When you use a partner code from this table, also filter
  `series.dataset_code` to the table's `dataset_code`, because another dataset
  in the same schema can use a different code list.
- A `census` query cannot join either table in one statement (the server
  refuses it). Use three `run_sql` calls in this order: read the partner code,
  run the census ranking with it, then read the names of the codes it returned.
- For year-on-year growth use `get_series` with `transform="yoy_pct"` (or
  `"yoy_diff"` for a rate).

## Setup

One connection covers everything: the FactIQ **MCP server** bundled with this
plugin (`.mcp.json`), authorized over OAuth. On first use the coding agent runs
FactIQ's browser-based **Connect** flow. If the FactIQ tools are missing or
return an auth error, the connection isn't set up yet — tell the user to
authorize the MCP server:

- **Claude Code**: run **`/mcp`**, pick **factiq**, and complete the sign-in.
- **Codex**: run **`codex mcp login factiq`** and complete the sign-in.
- **Claude web, desktop, and Cowork**: there is no terminal. Adding the
  plugin does not connect FactIQ by itself. Ask the user to open
  **Customize → Plugins → FactIQ**, choose **Connect** for the FactIQ
  connector, and complete the sign-in, then ask the question again.

The same FactIQ login works everywhere (email, Google, or passkey) and authorizes
the data and feedback tools.

**Local development.** The bundled MCP URL is
`https://api.factiq.com/mcp`. For a local backend, edit `.mcp.json` in your
development checkout or configure a standalone `factiq` MCP server in Codex or
Claude Code that points at the local URL.

## Tools

All FactIQ tools are MCP tools provided by the `factiq` MCP server.

### Data

| Tool | Purpose |
|---|---|
| `get_data_catalog` (`schemas?`, `full?`) | Per-schema index + the shared table DDL. **Call once per session before anything else.** `full=true` returns the heavy per-dataset dump (rarely needed — use `describe_dataset`). Schemas listed under `schemas_without_data` have no rows — skip them. Schemas listed under `schemas_with_dimension_values` also have the table `dimension_values` (see `references/data/sql-guide.md`). |
| `search_datasets` (`query`, `schemas?`, `limit?`) | Keyword (not semantic) ranking of datasets across all schemas. **The first discovery step** — find the right `schema` + `dataset_code`. When no ranked dataset has every search word in its title or topic, `series_title_matches` lists datasets whose series titles hold all the words, each with example series to read with `get_series`; `series_title_matches_unread` lists datasets whose series could not be read in time (search them with `search_series`). |
| `describe_dataset` (`schema`, `dataset_code`) | Full metadata for one dataset: topic, methodology, base-change notice, dimensions, example series. Call after `search_datasets`. |
| `search_series` (`schema`, `terms`, `limit?`, `include_compound?`) | Series-level title-substring search within one schema (`terms` is a list — prefer short stems). Includes `COMPOUND::` series. A schema name that FactIQ does not have (`"fred"`) returns an error that lists the closest datasets for the search words, with their schemas; send the call again with one of those schemas. `search_series`, `get_series`, `describe_dataset` and `search_datasets` all give this error, and `get_data_catalog` lists every schema. |
| `run_sql` (`schema`, `sql`, `question?`, `explore?`, `auto_retry?`, `page?`) | Read-only SELECT against one schema. The power tool for joins, pivots, aggregation. `page` works on the `nasa_fires` schema only, where individual rows are the answer; everywhere else, aggregate. |
| `get_series` (`schema`, `series_id`, `from_year?`, `to_year?`, `transform?`) | Fetch one series — timeseries, tabular, or `COMPOUND::` ids all work. `transform="yoy_pct"` (percent change) or `"yoy_diff"` (difference, for rates) adds a column with the change versus the same period one year earlier, matched by calendar date; the cell is null where that period is absent. A `coverage_note` with `missing_periods` means the series skips a period — disclose it. SEC-backed results include `row_sources` keyed by `result_index`, with the supporting filing, accession/form/date, reported-vs-derived status, and a standardized `source_link`. For those series `schema="filings"` and `schema="sec"` return the same result. |
| `get_market_data` (`asset`, `data_type?`, `frequency?`, `limit?`, `offset?`) | Provider-neutral quotes, daily/weekly/monthly price history, company and ETF profiles, symbol search, FX, and commodities. `data_type` is `price_history`, `quote`, `company_profile`, `etf_profile`, or `symbol_search`; `limit` is 1–5,000, the total number of rows asked for. A share listed outside the US takes its symbol with the exchange suffix (`RIO.L`, `SAP.DE`) or with a market code after a colon (`RIO:XLON`, `RIO:LSE`). Price history (also FX and commodity history) comes in pages of up to 500 consecutive rows, newest first, with no rows left out, so returns between periods can be computed from one page. `row_count` gives the total rows; when `has_more` is true, call again with the same parameters and `offset` set to `next_offset`. |
| `get_geo_data` (`dataset`, `region`, `start_date`, `end_date`, `aggregation?`, `resolution?`, `include_flares?`) | Satellite-derived signals: `fires_viirs` (crop burning/wildfires; every detection since 2012 is held in FactIQ's own database, so calls answer in under a second — `aggregation="seasons"` compares the same calendar window in every year since 2012 in one call, `"grid"` maps the footprint at a cell size you pick with `resolution`, `"points"` returns exact detection coordinates), `no2_tropomi` / `so2_tropomi` / `co_tropomi` (industrial, coal/smelting, and combustion activity), `aerosol_index_tropomi` (smoke/dust/haze), `ndvi_s2` (crop condition) — these five also accept `aggregation="grid"` for a cell-by-cell spatial snapshot — `precip_chirps` (0.05° gauge-calibrated rainfall within 50S-50N), `precip_imerg` (0.1° global rainfall), `temperature_power`, `soil_moisture_power`, `wind_power` (wind speed and the direction it blows from), `humidity_power` — aggregated over a country, state (`"India/Punjab"`), or bbox. `resolution` and `include_flares` apply to `fires_viirs` only; gas flares and other permanent industrial heat are excluded unless you ask for them. **Read `references/data/satellite.md` before first use** — it covers windows (50 intervals, 200 for fires; grid/points 92 days, 366 for fires), the `valid_obs_share` rule, and attribution. For fire questions this tool does not cover, query the `nasa_fires` SQL schema (`references/data/schemas.md`). |
| `search_company_filings` (`company`, `country?`, `query?`, `concept?`, `concept_id?`, `search_target?`, `report_type?`, `fiscal_year?`, `fiscal_period?`, `quarter_basis?`, `metric_class?`, `segment?`, `date_from?`, `date_to?`, `active_only?`, `format?`, `limit?`, `offset?`, `section?`, `as_of?`) | The central tool for company filings. Deterministic (no model) search over the structured facts and report metadata in one company's filed reports, for every company FactIQ covers: US SEC filers (10-K, 10-Q, 8-K, plus 20-F/40-F/6-K for foreign filers, and for companies that went public recently the S-1/F-1 registration statement and the 424B4 or 424B1 final prospectus) and companies listed in Germany (annual, half-year, Q1, and Q3 reports, values in EUR — e.g. `company="BAS"` for BASF SE), the UK (`ULVR` for Unilever plc), France (`MC.PA` for LVMH), Switzerland (`NESN` for Nestlé), and India (the Nifty 500 companies from their NSE quarterly results and their annual reports — `RELIANCE` for Reliance Industries; an Indian company's Q4 results hold its audited full year). Use an exact ticker; a share-class sibling (GOOGL for GOOG) resolves to the same filer; a German, UK, French, or Swiss company resolves by its local ticker, full name, or LEI, and carries its exchange suffix (MC.PA, BA.L, ROP.SW) when the bare symbol also belongs to a US filer; an Indian company resolves by its NSE symbol (RELIANCE, M&M), the same symbol with `.NS`, its BSE scrip code, or its full name; an ambiguous name comes back with `possible_matches`. A company name is also found when it differs from the stored name only in its legal form (`Schneider Electric SE` finds Schneider Electric), and `match_note` names the stored company. A ticker can name a different company in each market (`ENR` is Energizer in the US and Siemens Energy in Germany): set `country` (`US`, `DE`, `GB`, `FR`, `CH`, `IN`, `JP`, `KR`) to get only the company listed in that market (`company="SU"` with `country="FR"` is Schneider Electric). Without `country`, a ticker that two markets store without a suffix returns an error that names the `country` value of each company, and a bare ticker answered with a US company carries a `market_note` that names the company and the market. A ticker with its exchange suffix (`RIO.L`, `SAP.DE`, `7203.T`) or with a market code after a colon (`RIO:XLON`, `RIO:LSE`) names one listing, and `ticker_note` says how the form was read. Start with `search_target="coverage"` to see which report types, periods, and metric classes exist. Then set `concept` to one metric name (`"revenue"`, `"net income"`) to get that concept's values across periods, or use `search_target="metrics"` to list stored concepts and `"facts"` for reported values. `query` is a lexical text search across concept names, source labels, aliases, and segment names; narrow with `metric_class` (`financial`, `ifrs`, `segment`, `geography`, `product`, `kpi`, `apm`, `guidance`, `offering_terms` for the IPO price, shares offered and proceeds), `segment`, `report_type` (`annual`, `quarterly`, `half_year`, `10-K`, `10-Q`; `424B4` with `search_target="commentary"` reads only a final IPO prospectus), `fiscal_year` + `fiscal_period` (`2025`, `Q3`), or `date_from`/`date_to`. A year with a quarter (`2022`, `Q3`) is read as the calendar quarter of that name: pass the year and the quarter as the user named them, and do not convert them to the company's fiscal labels. For a company whose fiscal year does not end in December (Apple, Microsoft, Nvidia) the result is the company quarter that covers most of that calendar quarter, and `quarter_reading` and `period_note` name it. Set `quarter_basis="fiscal"` only when the user's words name the company's fiscal quarter ("fiscal Q3 2022", "FY22 Q3") or when the year and quarter come from a FactIQ result, such as the coverage listing. A calendar quarter that has not ended, or that the company has not reported yet, is read as the fiscal quarter, and the note says so. `fiscal_year` alone or with `FY` is the company's fiscal year. Each value's `period_names` gives the fiscal period it covers and its calendar quarter; state the period dates with the value. When a `concept` name finds no stored concept, the error lists the company's concepts whose names share words with it under `concepts_sharing_words`; when a concept has no value under the filters, the note lists the concepts that do and the periods the concept holds. To select one listed concept, call again with its `concept_id`; a listed concept can measure something else, so check its name first. When the error says a ticker is not stored, retry with the company's name or SEC CIK; if that finds nothing, the company's filings are not in FactIQ, so never use the values of a company with a similar ticker. When no stored company matches, the error text names the company lists that are stored, and `possible_matches` holds the stored names with the same words as the input or with the input inside them, not names that only look similar. A ticker the company had before a rename still finds it, and `company_note` says so. `search_target="officers"` (US SEC filers) returns the people in office now — chief executive, chief financial officer, chief accounting officer, other executive officers, and directors — and the appointments and departures the company reported in Form 8-K (Item 5.02), newest first. Each current line gives the title, an `is_interim` mark, the start date when a report gave one, and whether the line comes from the last annual report or from a later 8-K; each change gives its effective date, a `verbatim_quote`, and the `source_url` of the 8-K. One person can hold two positions (an interim chief executive who stays chief financial officer has two lines). `officer_coverage` gives the date of the annual list and the dates of the 8-Ks read; read the result's `note` for what the list does not hold (directors elected at an annual meeting, foreign filers that file no 8-K). Use this for "who is the CEO/CFO of X" and "when did X change its CEO" instead of your own memory, which can be out of date. `search_target="filing_text"` with a `query` returns passages of the filing text itself, as filed. It covers US SEC filers and the PDF reports of companies listed in Germany, the UK, France, Switzerland and India. Use it for the exact words of a filing, for text outside MD&A (10-K Item 1, 20-F Item 4, the risk factors, the notes to the financial statements, 10-K Item 5), and when `commentary` returns no rows. A passage matches when it holds any word of the query; a passage that holds every word ranks first, and a phrase in double quotes must appear as a phrase. `section` keeps one section: `item_1` (10-K Item 1, business), `item_1a` (10-K Item 1A, risk factors), `item_5_market` (10-K Item 5: the market for the shares, dividends and share repurchases), `item_7` (10-K Item 7, MD&A), `item_8_notes` (the notes to the financial statements of a 10-K), `part1_item1_notes` (the notes to the financial statements of a 10-Q), `part1_item2` (10-Q Part I Item 2, MD&A), `item_4` (20-F Item 4, information on the company: business, operations and properties), `item_5` (20-F Item 5, operating and financial review), `ex_99_1` (8-K press release exhibits), `main_document` (the form's own document of a 6-K or 40-F) or `exhibits` (the exhibits of a 6-K or 40-F); with another search target `section` gives an error. A foreign company files a 6-K where a US company files a 10-Q or an 8-K, and a Canadian company files a 40-F as its annual report: the quarterly results, the press release, the annual information form and the annual MD&A are exhibits of these forms, and a passage of an exhibit has `note_title`, the type of the exhibit and the description the company gave it. For `filing_text`, `report_type="annual"` also keeps 40-F text and `report_type="current"` also keeps 6-K text. A passage of a note also has `note_title`, the title the company gave the note ("Derivatives", "Income Taxes"). Search the notes for a table or a sentence that a filing prints only there (hedged volumes, the terms of a loan, a tax policy, a legal matter): MD&A often only points to the note ("see Note 13"). When a search with no filter returns passages of other years first, add `fiscal_year` and `report_type`, or the note `section`. The notes and 10-K Item 5 are stored for reports filed since November 2023. A call returns at most 10 passages. Each passage has `text`, the words of the filing, which you can quote, and its filing has `source_url`. `sections_searched` names the sections that were searched, and `stored_text` gives the number of the company's filings whose text is stored, with the first and the last filing date. For a company listed in Germany, the UK, France, Switzerland or India the text is the pages of its PDF reports: each passage gives its page and a `page_url` that opens the report at that page, the reports have no sections (`section` gives a note that says so; call again without it), `report_type` keeps one kind of report (`annual`, `half_year`, `q1`, `q3` or `quarterly`) and `fiscal_period` takes `FY`, `Q1`, `H1` or `Q3`. A company that has both kinds of text (for example a UK, German or Swiss company that also files a 20-F with the SEC) gets passages of both in one list, an SEC passage and a report passage in turn, and `stored_text.pdf_reports` gives the number of its stored PDF reports and their dates. For such a company `section` or an SEC form in `report_type` (`20-F`) keeps the SEC text only and `report_type="half_year"` keeps the report pages only; the `note` says which text was not searched and why. Filing text is not stored for companies listed in Japan or South Korea. A company with no stored text gets a result that says so in its `note` (`no_stored_text`, or `no_sec_filer` for a company that is not an SEC filer and has no stored report pages): no rows then does not mean that the filings do not mention the topic. `as_of` (a date, `YYYY-MM-DD`) with `facts` or `metrics` returns the figures of a US SEC filer as its reports stood on that date: each fact is the value printed in the latest stored report published on or before the date, `reported_in` names that report, and nothing from a later report is returned. Use it when the question is about what was known on a past date, because a later report can restate an earlier figure (`company="ZTS"`, `concept="revenue"`, `fiscal_year=2023`, `fiscal_period="Q1"`, `quarter_basis="fiscal"`, `as_of="2023-06-30"` returns the revenue of that quarter from the 10-Q published on 2023-05-04, not from the 10-Q of a year later that prints the quarter again). The `as_of` field of the result gives `date`, `applied`, `values_checked` and `values_returned`. A figure with no printed copy by the date is left out and listed in `as_of.left_out` with its `reason`: `computed_not_printed` (no report prints the value; FactIQ computes it, for example a fourth quarter as the full year less nine months), `no_report_by_date`, `later_report_only` or `copy_not_matched`; `as_of.left_out_reasons` explains each. Only a tagged (XBRL) figure is looked up in earlier reports. A figure that is not tagged is returned only when the report it is served from was published on or before the date; otherwise it is left out as `later_report_only`, also when an earlier report printed it. Name the figures that were left out, and do not put the value stored today in their place. When the reports of one date print two values that are not one figure at two roundings, the result holds both, with `as_of_note`: give both and do not pick one. With `metrics`, the listing counts the periods that ended on or before the date; call `facts` with the same `as_of` for the values. `guidance_target` and `guidance_issue` then read only the guidance issued on or before the date. For a company of another market `as_of.applied` is false and the result holds the values stored today: use `reported_in.published_at` of each fact. Every other `search_target` returns an error when `as_of` is set. With or without `as_of`, a fact whose value differs from the value of the first stored report that printed it has `first_reported` (`published_at`, and `value` with `form_type`, or `values` when the reports of that first date print different values; a `note` when the comparison is not certain): `value` is the figure of the latest report and `first_reported` the figure of the first one, so say which of the two you use. Only tagged (XBRL) figures of SEC reports have it. `revision_note`, when a fact has it, gives the last change in words; a fact can have one of the two fields without the other. Every result is a tree: company → metric class → concept → series → period. A call with no `format` gets `format="pretty"`: `rendered_tree`, a rendered text tree that ends with a "Source documents" list of `- <document label>: <URL>` lines. With `format="json"`, the result is the whole tree, and filing/fact nodes retain the report URL and add a standardized `source_link`; exact-ticker metrics/facts misses may fall back to standardized statements with no filing evidence. When a company reports the same concept twice in one filing, the second copy is labeled "Reported line 2" — never add it to the first. A result holds at most `limit` rows (max 50; a `filing_text` result at most 10 passages). When a `facts`, `metrics`, `filings`, `commentary`, `risk_changes` or `filing_text` result has `has_more` true, call the tool again with the same parameters and `offset` set to its `next_offset`, and repeat until `has_more` is false; the rows have one fixed order, so the calls neither repeat nor skip a row. `coverage` and `officers` return an error when `offset` is above 0. Every `metrics` result carries `series_counts`: the classes and breakdown axes this company has, with the number of stored series in each. `series_counts` covers the whole company and ignores the filters of the call, so read it before you say that a class or a breakdown is not held. For joins or aggregations across companies over the same archive, use `run_sql` on the `filings` schema (tables in `references/data/schemas.md`). |
| `search_earnings_transcripts` (`query`, `search_target?`, `ticker?`, `company_name?`, `quarter_filter?`, `claim_family?`, `section?`, `detail?`, `limit?`, `offset?`, `date_from?`, `date_to?`, `all_companies?`) | Lexical (not semantic) retrieval over atomic, quote-anchored earnings-call rows, plus the stored text of one call in pages (`search_target="transcript"`). Tickers go in `ticker` and company names in `company_name`; pass one of the two, never both (both ignore case; a name in `ticker` is still read as a name, and the response says so). `company_filter` is the old name of `ticker` and still works, and `company` is accepted as another name for `ticker` or `company_name`. Put the company in one of these parameters, not in the query words: with no company, a `claims` or `pressure_points` query that starts with the name of a stored company returns no rows, and the `note` names the company and gives the call that searches its calls (or says that no calls of it are held). Pass `all_companies=true` only when the words are a theme and not a company (`"Target date funds"`): it searches the calls of all companies for the query words. Companies listed in India carry the NSE suffix (`RELIANCE.NS`, `TCS.NS`); a plain NSE symbol is also accepted and reported in `read_as_exchange_symbol`, but a symbol that is also a US ticker (`INFY`) selects the US listing, so pass `INFY.NS` for the NSE one. Companies listed in Switzerland carry `.SW` (`NESN.SW`, `ROP.SW`) and follow the same rules (`ROP` is Roper Technologies; Roche is `ROP.SW`); their half-year calls are Q2 and full-year calls Q4. A ticker of a company's home market (`RIO.L`, `RIO:XLON`, `6758.T`) selects the calls that are stored under its US ticker (`RIO`, `SONY`), and the `note` of the result names the ticker that was used. For a non-empty `query` with `ticker` or `company_name`, strict websearch matches rank above a loose partial-match tier of rows that hold any one query word, so lower-ranked rows may match only some terms. With no company, the search returns the rows that hold all query words; when there are none, it returns the rows that hold the most of them, and the `note` says how many of the words each row holds. With no company and very common words (`"demand"`), only the rows of the most recent calls are ranked: the `note` gives the dates of those calls and the `date_to` value that searches earlier calls; pass `ticker` or `company_name`, or more specific words, to rank the rows of all calls. Trigram fallback (rows of similar spelling) runs only when full-text search returns no rows. With no company it reads only the rows of the most recent calls; the `note` says so and gives the `date_to` value for earlier calls, and such a row can be unrelated to the query. Inspect every row for support and retry concise company-native vocabulary (`"capital expenditure"`, `"capex"`, segment names) before concluding lexical silence. For one-call notes, first use `search_target="coverage"`, choose its exact returned `latest_period`, then browse `claims` with `query=""`, that ticker + `quarter_filter`, `detail=true`, and a deliberate limit; fetch `pressure_points` with the same ticker and quarter. A `claims` or `pressure_points` result is one page of at most `limit` rows: `row_count` gives the number of matching rows (a minimum when `row_count_is_minimum` is true), and while `has_more` is true, call again with the same parameters and `offset=next_offset` (at most 1,000); no row is repeated or left out between pages. `coverage` and `disclosure_profile` have no next page. To read the whole call, use `search_target="transcript"` with one ticker and its exact `quarter_filter`: `section` is `qa` (default; up to 10 exchanges per page, each with the asker, the firm, the question and every answer with its speaker and role), `prepared_remarks` or `all` (turns in the order spoken, each with its whole text); while the result says `has_more`, call again with `offset=next_offset`. `date_to` (`YYYY-MM-DD`) keeps only the calls held on or before that date, for a question about a past date. Claim and pressure rows include `transcript_id`, `source_block_index`, `qa_turn_id`, and `source_link`; `source_link.source_label` names the company or ticker, fiscal period, and earnings call transcript, never the ingestion vendor. Quote only `verbatim_quote` or the stored text of a transcript page (`question`, the `text` of an answer, the `text` of a turn), never `canonical_statement`, and give the speaker's name. A transcript page returns no source URL: name the call with its ticker and fiscal period and do not invent a link. Preserve any `[…]` omission marker in `verbatim_quote` exactly; `canonical_statement` is normalized, and neither `analyst_hypothesized` nor `mgmt_declined_to_confirm` is a management assertion. For filed actuals use `search_company_filings`; for formal targets use `sec_guidance`. Full target/filter reference and workflows: `references/report-patterns/earnings-intelligence.md`. |
| `search_media_appearances` (`query`, `search_target?`, `company?`, `person?`, `sort?`, `appearance_type?`, `claim_family?`, `date_from?`, `date_to?`, `detail?`, `limit?`, `offset?`, `institution?`, `country?`, `show?`, `channel?`, `company_filter?`) | Three kinds of source: (1) what company executives, investors, fund managers, analysts, economists, journalists, and other guests said on podcasts, TV interviews, and at conferences outside earnings calls; (2) documents that central banks and monetary authorities published from late 2025 onward: speeches, testimony before legislatures, policy statements, meeting minutes, press-conference transcripts, press releases, blog posts, interviews, and reports from the Federal Reserve Board and the regional Reserve Banks, the European Central Bank, the Bank of England, the Bank of Japan, the Reserve Bank of India, the People's Bank of China, the Bank of Korea, the Hong Kong Monetary Authority, Taiwan's central bank, and the national central banks of the euro area and other EU members ; (3) documents that heads of government and foreign ministries published, mostly from 2024 onward, in the US, the UK, India, China, Russia, Japan, Taiwan, and Brazil: readouts of leaders' calls and meetings, joint statements, speeches, statements, and spokesperson briefings (India's Press Information Bureau publishes for all its ministries), and hearings of the UK Parliament Treasury Committee and Lords Economic Affairs Committee. A document in another language yields English paraphrases; its title may stay in the source language. Use it for what Fed, ECB, or other central-bank officials said, and for what a government said about another country, not only for what executives said. **Search with one to three key words** in `query` (`"inflation outlook"`, `"export controls"`) and put the speaker in `person`, the publisher in `institution`, and the kind of document in `appearance_type`. A returned row holds every query word or, when no row does, more than half of them, so a long question returns few or no rows; retry with the speaker's own vocabulary or a synonym before concluding there is no coverage. Retrieval is deterministic and lexical over precomputed public-safe paraphrases; **no serving-time model** interprets or expands the query. Strict full-text matching (all query words) runs first, and loose full-text matching (more than half of the query words) only when strict finds no candidates; when no row holds more than half, the rows that hold the most query words come with `partial_match: true`. When no row holds a query word, the result has no rows: claims and passages are not matched by similar spelling, so check the spelling of a query that returns nothing, and read the `note`. Only the `appearances` target also matches video titles and channel names of similar spelling. Claims cover listed and unlisted companies (OpenAI, DeepSeek, MiniMax), institutions (central banks, regulators), and whole markets and industries, not only the speaker's own employer. Targets are `search` (default claims + passages blend), `claims`, `passages`, `pressure_points`, `appearances`, `coverage`, `episodes` (every podcast feed episode, transcribed or not), and `counts` (how many claims `claims` finds with the same query and filters: `total_claims`, claims per month in `results`, and the speakers and publishers with the most claims in `by_speaker` and `by_publisher`). `sort="relevance"` ranks lexical score before publication date; `sort="newest"` ranks publication date before lexical score. `company` takes comma-separated tickers and company names together (`"NVDA,OpenAI,Federal Reserve"`): a stored ticker matches by ticker, and any other value matches the name of the company, institution, or organisation a section is about, ignoring punctuation, a leading "The", and corporate suffixes (`"NVIDIA Corp."` finds NVIDIA; `"Alphabet"` also reaches GOOGL rows). Each result records `company_tickers`, `company_names`, `company_matched`, and `company_unmatched`; a name that matches nothing returns no rows plus up to five possible matches under `company_unmatched`, so retry with one of them. For `appearances` and `coverage`, each value is also matched exactly, upper-cased, against the entity references of claims (products, rivals, partners such as `"CUDA"`) and listed under `company_references` when found only there, so alternate spellings can return different rows. `company_filter` is the old name of `company` and still works, but do not pass both. `company` matches what a claim is about, not who published it (`company="European Central Bank"` also returns a Bank of England speech about the ECB). To select a publisher, use `institution`, a case-insensitive substring of the publishing institution (`"Bank of Japan"`, `"Bundesbank"`), or `country`, the ISO code of its jurisdiction (`"US"`, `"IN"`, `"EU"` for the European Central Bank; `country` also returns that country's government publishers, which keep their own names, such as `"President of Russia"`); either one restricts every target to official documents, and `coverage` then returns one `UNATTRIBUTED` row with the document count, date span, and claim count. `person` is a case-insensitive speaker-name substring; `show` is a case-insensitive podcast show-name substring (`"Odd Lots"`, podcast episodes only) and `channel` a case-insensitive YouTube channel-name substring (`"Bloomberg Television"`, YouTube videos only); when more than one of `show`, `channel`, and `institution` is given, rows that match any of them are returned; `coverage` lists the stored show and channel names for each company. `appearance_type` values are `podcast`, `tv_interview`, `conference`, and `other` for interviews, and for official documents `speech` (also blog posts and opening remarks), `tv_interview` (published interviews), `statement` (also implementation notes, government readouts, and joint statements), `minutes` (also summaries of opinions), `press_conference` (also spokesperson briefings), `testimony`, `hearing` (UK parliament committee hearings), and `other` (press releases, reports, projections). `claim_family`, inclusive `date_from`/`date_to`, and `detail` narrow further. `limit` is one page of 1-50 rows and `offset` skips that many ranked rows; every result carries `has_more`, and `next_offset` when more rows follow. `row_count` gives the number of matching rows; when `row_count_is_minimum` is true more rows can match, and `truncated` stays true on the last page. A relevance search ranks its best 400 rows, and `pages_stop_at` says where its pages stop: to read further rows, use `sort="newest"` or narrow the search. Dates are the publication/upload date, not necessarily the event date; an official document also carries `event_date`, the date of the meeting, speech, or hearing (FOMC minutes are published about three weeks after the meeting). `claim_family` makes blended search claims-only, is invalid with `passages`, and requires matching claims for catalog targets. Finding rows expose `result_kind`, `canonical_paraphrase`, speaker/topic/video metadata, relevance, and `source_url`: a timestamped YouTube URL for a video, the episode page for a podcast, or the document page for an official document (a PDF transcript links to the page, `...pdf#page=4`); for an official document, `channel` is the institution name. `appearances` returns video-level metadata, attribution, matching-claim count, URL, relevance, and `institution`, `document_kind`, and `event_date` (null on interview rows); `coverage` returns company-level structured corpus counts and date/channel inventory. `detail=true` adds normalized claim/attribution fields plus `institution`, `document_kind`, and `event_date` to finding rows, but never raw transcript text or evidence spans; claim-only fields remain null on passages and detail does not change catalog rows. Never put `canonical_paraphrase` in quotation marks or claim it is verbatim; follow the timestamped or document source when exact wording or tone matters. In a press-conference transcript, a row whose speaker is `Questioner` is a journalist's question, not the institution's position. Empty-query behavior and the complete workflow are in `references/report-patterns/media-intelligence.md`. |
| `search_news` (`query?`, `tickers?`, `topic?`, `sources?`, `start_date?`, `end_date?`, `sort?`, `limit?`) | Search FactIQ's curated business-news feed — public RSS headlines and summaries from Bloomberg, the Financial Times, and the Wall Street Journal, plus India-macro (Zerodha Daily Brief, ET HealthWorld) and global-health sources (WHO, ECDC, CDC, STAT News, KFF), aggregated and processed by FactIQ so each article carries the listed companies it names (`{symbol, exchange, country}`) and an `analysis` block: searchable keywords, a geography, and an `angle` — one sentence on why the story matters to an investor. Company stories get analysis too, not just macro ones; only content with no business read at all (sports, lifestyle, celebrity) comes back with `analysis: null`. Results are headline + short publisher summary + link out, never full articles. `query` is lexical full-text over the headline, the publisher summary and the article's `analysis` fields (keywords, geography, angle), so a subject that an article covers without naming it in the headline still matches — start with short concrete stems (`"obesity drug"`, `"rate cut"`, `"ai governance"`); if no article holds every word of a multi-word query, the tool searches once more without the numbers and common words, and keeps only the articles that hold the least common remaining word and at least one other word of the query; such a result has `meta.query_mode: "any_term"`, and `meta.note` says which words were used. When a word of the query is in no stored article, or the second search finds nothing, the result has no rows and `meta.note` names the word to drop or replace: search again with other words before you say the news holds nothing on the subject. `tickers` matches share classes and cross-listings automatically (GOOG also finds GOOGL-tagged articles, TSM its Taiwan listing) — pass whichever symbol you know; most macro stories name no listed company, so zero ticker matches is a normal answer. `topic` is one of markets / economics / companies / technology / politics / world / energy / health / india / opinion — combined with a `query` it is a ranking preference (matching sections rank first, but strong matches from other sections still return, since stories often run outside their obvious feed); without a query it filters to the topic's feeds. `sort` is `"latest"` (default) or `"relevance"` (needs a query); `limit` 1–50 (default 20). Coverage is recent news (most feeds start late 2025) — treat it as a current-events lens, not an archive. |
| `get_style_guides` (`guides`) | FactIQ house-style guides: `"chart"`, `"report"`, and `"sql"`. Use these for current style and sourcing rules. The earnings-call rules are a file of this plugin: read `references/earnings-style.md` before writing from `search_earnings_transcripts`. Do not fetch the earnings guide from the server: name the guides you need and do not pass `"all"`. |

When an answer uses a quote or filing-backed figure, place that row's provided
`source_link.source_url` immediately beside the claim as a Markdown link whose
text is `source_link.source_label`. A `search_company_filings` result in the
default text form has no `source_link`: take the URL and the label from the
matching line of the "Source documents" list at the end of `rendered_tree`; in
`format="json"` they are `source_link.source_url` and
`source_link.source_label`. Do not replace that evidence label with an
ingestion vendor, make a second tool call solely to find a citation, reconstruct
a URL, or substitute a related press release. `source_precision="document"` is
not exact context. If `source_url` is null, state that the direct link is
unavailable and use the returned locator/document ID only as provenance
metadata.

Every row-returning tool (`run_sql`, `get_series`, `search_company_filings`,
`search_earnings_transcripts`, `search_media_appearances`) returns **at most 50
rows**, but the remedy is tool-specific:

- For `run_sql`, aggregate to the needed grain; for a long `get_series`
  result, use `from_year` / `to_year`. See **Context budget** below.
- For `search_company_filings` (`facts`, `metrics`, `filings`, `commentary`,
  `risk_changes`; `filing_text` returns at most 10 passages), read the
  next rows with `offset=next_offset` while the result says `has_more`.
  A `risk_changes` result also has `risk_reports`: one entry for each
  annual and quarterly report, with `status` (`compared`, `first_read`,
  `no_risk_section` or `not_read`), the number of risk factors read and the
  number of change rows. A compared annual report also has
  `small_edits_compared`. When it is true, every risk factor whose text
  differs from the earlier report was examined. When it is false, a risk
  factor that keeps its heading and whose text length changes by fewer than
  200 characters was not examined, so such a report with no rows is not
  shown to be unchanged.
  `dropped_differences` lists the differences that were examined and judged
  not to be a change of risk, each with its `reason`; its
  `reader_cited_text` was not checked against the report, so do not quote
  it. `dropped_reason_meanings` gives the meaning of each reason code.
  Read `series_counts` in a `metrics` result to see which classes and
  breakdowns the company has before you say that a breakdown is not held.
  Each row of a `metrics` result has `series_id` (with `format="json"`).
  Rows with the same `series_id` are one series: one row for each name the
  reports used. `series_counts` counts that series once, and it can be up
  to 4 hours behind a load.
- `report_section`, on a figure and on a `metrics` row, is the company's own
  name of the statement or note that holds the figure. Only XBRL reports
  filed with the SEC have it. Use it to tell two near-equal lines apart: a
  company can report share-based compensation once in the cash flow
  statement and once, with a slightly different value, in the compensation
  note. A figure shown in two sections has no `report_section`.
- A guidance series has `guidance_target`: `fiscal_year`, `fiscal_period`,
  `bound`, `direction`, `basis`, `first_issued`, `latest_issued` and
  `issue_date_count`. A guidance figure has `guidance_issue` (`["first"]`,
  `["latest"]`) when it is the first or the latest issue of its target. The
  `period` of a guidance figure is its issue date, and the figures are
  newest first. The `fiscal_year` filter reads the fiscal label of the
  report that carried the guidance, not the year the guidance is for. To get
  every issue of one target, leave `fiscal_year` out and read
  `guidance_target`. The latest issue of a target can be in another series
  (one names the basis, the other does not), so read `latest_issued`, not
  the last figure of one series.
- For a company listed in Japan (`1812.T`), `metric_class="guidance"` or a
  guidance concept (`concept="revenue guidance"`) returns the company's own
  forecast from the summary page of its first-quarter and third-quarter
  earnings releases: revenue, operating income, ordinary income, income
  before tax, profit attributable to owners of the parent and basic earnings
  per share of the group, for the fiscal year and, where the company gives
  one, its first half. Each forecast is two series, the low and the high end
  (a forecast of one number has the same value on both), with one figure for
  each release, dated the day of the release. `guidance_target` gives the
  target: `fiscal_year` is the last day of the fiscal year (`2027-03-31`),
  `fiscal_period` is `FY` or `H1`, and `bound` is `low` or `high`. The two
  series of one forecast have the same name: tell them apart by `bound`. The
  same is in the axes `forecast_target` (`fy2027-03-31`, `h1fy2027-03-31`)
  and `forecast_bound` (`low`, `high`) of the series, and in the series id
  (`1812.T_revenue_guidance_fy2027-03-31_low_annual`).
  Full-year releases are not stored, so the first forecast of a fiscal year,
  which the full-year release of the year before prints, is not stored:
  `first_issued` and `guidance_issue` `"first"` name the first stored figure,
  not the first forecast of the year, so say that when you show how a
  forecast changed. Also not stored: the notices that revise a forecast
  between two releases, dividend forecasts, parent-only forecasts and segment
  forecasts.
- For earnings, narrow by ticker, exact fiscal quarter, target, family, and
  (for claims) section. `claims` and `pressure_points` results come in
  pages: while the result says `has_more`, call again with the same
  parameters and `offset=next_offset`. `row_count` gives the number of
  matching rows (a minimum when `row_count_is_minimum` is true). For a
  trend, a count or a comparison, read every page, or tell the user that the
  answer covers only the rows that you read. To read the whole text of one call, use
  `search_target="transcript"` and read the next page with
  `offset=next_offset` while the result says `has_more`. `run_sql` cannot
  read earnings calls: never query them in the gated `transcripts` schema.
- For media, narrow by ticker, person, show, channel, institution, dates,
  target, appearance type, and claim family, or read the next page with the
  same parameters and `offset=next_offset` while the result says `has_more`.
  `row_count` gives the number of matching rows (a minimum when
  `row_count_is_minimum` is true). A relevance search stops after its best
  400 rows (`pages_stop_at`); use `sort="newest"` to read further. For a
  comparison, read every page, or tell the user that the answer covers only
  the rows that you read. Synthesize multiple bounded searches; never use
  SQL or assume a full-transcript path. A returned row holds every query
  word; when no row does, more than half of the words; when no row does,
  fewer, with `partial_match: true`. A query that finds no rows says why in
  `note`: `match_rule` gives the word stems of the query, and with `person`,
  `institution` or `country`, `filter_facts` gives the stored claims that
  these filters keep without the query words (number, first and last date,
  speaker names or institutions, and the claims that hold each query word).
  Read it before you say that nothing is held on a person. `person` matches
  a part of a name: `matched_speakers` lists the speaker names of the rows
  that the search read, so read the `speaker` column of each row.

There is no universal "give me everything" option, by design.

#### Earnings target/filter quick reference

| Target | Use and applicable arguments |
|---|---|
| `claims` | Lexical search or empty browse; company, exact quarter, family (primary or secondary), claims-only section, detail, limit |
| `pressure_points` | Lexical search or empty browse; company, exact quarter, linked family, detail, limit. `section` is ignored because these rows are Q&A |
| `disclosure_profile` | Direct lookup by the first `ticker` value, the first ticker resolved from `company_name`, or `query`; not text or quarter search; other filters, detail, and limit are ignored |
| `coverage` | Company inventory and limit; query, quarter, family, section, and detail do not narrow it |
| `transcript` | The stored text of one call, in pages. Needs one company (`ticker` or `company_name`) and the exact `quarter_filter`. `section` is `qa` (default), `prepared_remarks` or `all`; `offset` selects the page. Query, family, detail, and limit are ignored |

`date_to` (`YYYY-MM-DD`) applies to `claims`, `pressure_points`, and
`coverage`: they use only the calls held on or before that date, and a stored
call with no call date is left out (the note gives the count). `transcript`
does not return a call held after the date or a call with no call date; its
error lists the calls held by the date. `date_from` keeps the calls held on
or after its date in the same way; pass both for a date range.
`disclosure_profile` is built from all calls of a company and
ignores `date_from` and `date_to`.

With a company, a `claims` or `pressure_points` row needs only one of the
query words, and the rows that match the whole query come first.
`rows_matching_whole_query` and `rows_matching_some_words` give the two
numbers. `calls_with_rows` is the number of calls that hold a matching row.
`rows_by_call` gives the number of matching rows of each of those calls
(`ticker`, `fiscal_period`, `calendar_date`), most recent call first; when
there are more than 12, it lists only the 12 most recent. Read these counts
before you say that a company did not speak about a subject in a quarter.

A `transcript` page:

- `section="qa"` returns up to 10 exchanges per page in the order asked. Each
  row has `qa_turn_id`, `asker`, `asker_role`, `firm`, `question`, and
  `answers` (each answer with `speaker`, `role`, and `text`). A page ends
  before the exchange that takes it over 40,000 characters, so a page can hold
  fewer than 10; a longer exchange is returned whole on its own page. Always
  pass `next_offset` for the next page; do not add 10 to `offset` yourself.
- `section="prepared_remarks"` and `section="all"` return turns in the order
  spoken, each with `speaker`, `role`, `firm`, and its whole `text`. A page
  holds about 12,000 characters and at most 50 turns; a longer turn is
  returned whole on its own page.
- Every page gives `total_exchanges`, `total_turns`, the turns of each
  `sections` entry, `offset`, `has_more`, and `next_offset` while more pages
  follow. One page is not the whole call: read every page before you say what
  the call did or did not contain.
- A question that the company's own host reads out can be stored under
  `prepared_remarks`, not `qa`. When `qa` holds few exchanges, check the
  `sections` counts and read `prepared_remarks` or `all`.
- The text of a turn is the stored transcript text. Attribute it to the
  `speaker` of that turn and cite the result's `source_label`.

Canonical call patterns:

- **Latest-call note:** `coverage` for one ticker → read `latest_period` →
  empty-query `claims` with that ticker + exact `quarter_filter`, `detail=true`,
  deliberate limit → `pressure_points` with the same ticker + quarter.
- **Full Q&A or full text of one call:** `coverage` for one ticker → read
  `latest_period` (or the `fiscal_period` of the call in `recent_calls`) →
  `transcript` with that ticker + exact `quarter_filter` → repeat with
  `offset=next_offset` until `has_more` is false. Use this when the question
  needs the whole question of an analyst and the whole answer, or what was
  said in order, and not only the extracted claims.
- **Cross-company theme:** check coverage, then run the same concise query and
  synonym sweep separately for each ticker + exact comparable quarter; inspect
  partial-term rows before merging them.
- **Disclosure habits:** call `disclosure_profile` with one ticker; do not add a
  quarter or treat the ticker as a theme query.
- **Latest figure** (a share of sales, mix, guidance or target that
  management restates from call to call): `coverage` for the ticker → read
  `latest_period` and `latest_call_date` → search the topic with that ticker
  and no `quarter_filter`, then check that the newest row comes from
  `latest_period`. If it does not, search the latest call by itself
  (`quarter_filter=<latest_period>`). If the latest call does not mention
  the figure, report the newest call that does, and say that the later
  calls did not repeat it. Give the call date beside the figure.

Quote only `verbatim_quote` or the stored text of a transcript page
(`question`, the `text` of an answer, the `text` of a turn), and give the
speaker's name; use `canonical_statement` unquoted. A transcript page
returns no source URL: name the call with its ticker and fiscal period and
do not invent a link. A `[…]`
inside `verbatim_quote` marks omitted transcript sentences between
non-adjacent evidence spans — preserve it exactly when quoting, and never
present the text on either side of it as one continuous statement. Treat
`analyst_hypothesized` as the analyst’s framing and
`mgmt_declined_to_confirm` as a refusal. Keep spoken call claims, formal
`sec_guidance` targets, and filed actuals as separate source classes. Put
the row's provided source URL beside every quote you use, with the provided
source label as link text; if it is null, say the link is unavailable instead
of searching for or inventing one.

#### Media target/filter quick reference

| Target | Use and empty-query behavior |
|---|---|
| `search` | Default blend of high-signal claims and broad passage cards. Empty query browses recent high-signal claims only, without generic passages |
| `claims` | Structured, decision-relevant claims by executives, investors, analysts, central-bank officials, government officials, and other guests. Empty query browses recent claims |
| `passages` | Broader substantive topics not promoted to claims. Empty query browses recent passage cards |
| `pressure_points` | Stored refusal / declined-to-confirm rows, not a complete interviewer-Q&A map. Empty query browses recent refusals |
| `appearances` | Video-level title, channel, publication date, type, attribution, claim-count, URL, and relevance rows. Empty query browses the catalog |
| `coverage` | Company-level structured corpus inventory: appearance/claim counts, date span, covered channels, and attribution status. Empty query returns the inventory |
| `episodes` | Every episode the podcast feeds listed, transcribed or not, newest first, with the reason an episode was not transcribed. No quotes. `show` names the show; every query word must be in the title |
| `counts` | The number of claims that `claims` finds with the same query and filters: `total_claims`, claims per month of the publication date (per year when the span is longer than 48 months), and the 50 speakers and publishers with the most claims. No rows of text; `sort`, `detail`, `limit` and `offset` do not apply. Passage cards are not counted |

All targets accept `company`, `person`, `show` (podcast show name; returns
only podcast episodes), `channel` (YouTube channel name; returns only YouTube
videos), `appearance_type`, `claim_family` where compatible, publication-date `date_from`/`date_to`, `limit`, and
`offset`; finding targets also support `detail`.
`institution` (publisher-name substring) and `country` (ISO code, `EU` for
the European Central Bank) restrict any target to official documents;
when more than one of `show`, `channel`, and `institution` is given, rows
that match any of them are returned;
`company` matches the subject of a claim, not its publisher.
`claim_family` suppresses passage cards in `search` and cannot be combined
with `passages`. Catalog rows are not expanded by `detail=true`.

Start with `coverage` before absence claims. Use `search` plus
`sort="relevance"` for a theme sweep, then drill into `claims` and
`passages`. Use explicit `sort="newest"` plus date filters for a timeline.
For a trend, a count, or a ranking ("is the Fed talking about tariffs more
than in January, and who talks about them most"), use `counts`: a page of
rows is a sample, and `counts` counts every matching claim. Then read
`claims` rows for the quotes.
If a result says `has_more`, read the next page with the same parameters and
`offset=next_offset`, or narrow by ticker, person, show, channel, target,
appearance type, institution or country, claim family, or date window.
`row_count` gives the number of matching rows (a minimum when
`row_count_is_minimum` is true). A relevance search stops after its best 400
rows, and `pages_stop_at` says where; use `sort="newest"` to read further. For
a comparison, read every page, or tell the user that the answer covers only
the rows that you read.
Do not ask for a full transcript. The one `transcripts` table that `run_sql`
reads is `transcripts.appearance_claims`: one row per claim, with
`verbatim_quote`, `speaker`, `claim_family`, `topic_path`, and the
`published_at`, `event_date`, and `institution` of its appearance. Use it
for a breakdown that `counts` does not give, such as claims per month for
one institution and claim family. No other `transcripts` table is readable.

Media findings are sourced paraphrases. Attribute person, company/ticker when
available, publication date, title/channel, and the timestamped link. For an
official document, attribute the institution, the document title, the
publication date, the `event_date` when it differs, and the document link.
`canonical_paraphrase` must stay outside quotation marks. Verify the linked
source independently when exact wording or tone is material. For coverage,
theme sweeps, timelines, cross-company work, and media-vs-earnings comparison,
read `references/report-patterns/media-intelligence.md` before searching.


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

## Orchestration workflow

0. **Interview before major forks.** If the request is broad, vague, or about
   to become a high-commitment workflow — especially a detailed report or one
   that could follow multiple scopes — interview the user before fetching data
   or spawning research subagents. Read
   `references/report-patterns/interview-step.md` and ask only the few choices
   that would materially change the work: detail level, audience, user context
   or hypothesis, priority lens, required/excluded entities, and time window.
   Pass the answers into all downstream research and assembler prompts as hard
   context. Skip the interview for direct answers, narrow quick charts, or when
   the user already gave clear scope, audience, and detail level. If the user
   does not answer, proceed with the defaults in the interview guide.
1. **Catalog first.** Call `get_data_catalog` once to get the compact
   per-schema index and the table DDL. It tells you what each schema covers,
   not every dataset. Skip schemas under `schemas_without_data`. (You rarely
   need `full=true`; use `describe_dataset` for detail on one dataset.)
2. **Find datasets, then drill in.** Call `search_datasets` to rank datasets
   across all schemas by keyword — the primary discovery step. The ranking
   reads dataset titles and topics. When no ranked dataset has every search
   word, read `series_title_matches`: a dataset with a general title (for
   example a producer price index) can hold the series you need, such as
   deep sea freight or eggs. Survey every
   schema that could be relevant before committing: for India check both
   `mospi` and `rbi`; for the US check `bls`, `bea`, `census`; energy means
   `eia`. Once a dataset looks right, `describe_dataset` for its dimensions and
   example series, then find the exact series with `search_series` (substring —
   prefer short stems like `rare`, not `rare earth`) or exploration SQL
   (`run_sql` with `explore=true`) on the `series` and `dimensions` tables.
   In a schema that `get_data_catalog` lists under
   `schemas_with_dimension_values`, search dimension labels by a word in its
   `dimension_values` table first (see `references/data/sql-guide.md`).
   For multi-source stories, actually fetch data from 2+ schemas.
   Satellite-derived series live in two schemas: `portwatch` (daily shipping —
   chokepoints, ports, country trade estimates) and `satellite` (nighttime
   lights by state, lake/reservoir water levels) — see
   `references/data/schemas.md` for routing and
   `references/data/satellite.md` for the on-demand geo tool. Fire detections
   live in a third schema, `nasa_fires`, which holds raw detections rather than
   series and is shaped unlike the others — read its section in
   `references/data/schemas.md` before writing SQL against it.
   To find companies that match conditions (sector, market value,
   price-to-sales, margins, growth), run one `run_sql` query on the view
   `screener.companies` — read **Company screener** in
   `references/data/sql-guide.md` first, and state `price_as_of` in the answer.

   Eurostat Comext is the exception: country schemas contain millions of
   series, so do not explore their `series` or `dimensions` tables by text or
   dimension value. Read the **Eurostat Comext country schemas** section in
   `references/data/sql-guide.md`; it uses the small product lookup table and
   exact indexed series IDs.

   The IMF replaces each forecast in place, but the `imf` schema also keeps the
   recent earlier releases of the World Economic Outlook, the Fiscal Monitor,
   the Regional Economic Outlooks and COFER. Use them for any question about how
   a forecast has been revised. The plain series id is always the newest
   release; an earlier one is the same id with the year and month appended
   (`WEO_IND.NGDPD.A_2025OCT`), lives in a dataset whose code ends in
   `_vintages`, and carries a `release` dimension. See **IMF past releases** in
   `references/data/schemas.md`.

   **Domain report patterns.** If the question is broad and analytical —
   policy, trade, revenue, investment analysis, "what's driving X" — read
   `references/report-patterns/README.md` **before fetching**. It teaches the
   dialectical method every report follows (thesis: the headline reading;
   antithesis: the strongest contradiction, fetched, not footnoted;
   synthesis: one claim that explains both) and routes covered domains
   (bilateral trade, bilateral economic policy, monetary policy,
   fiscal-policy revenue, business formation) to a playbook of that domain's
   canonical antitheses with ready SQL. For domains without a playbook, apply
   the method directly. Either way it changes what you fetch, not just how
   you write it up. The interview step does not replace this method: it sets
   the user's preferred scope and audience first, then the report-pattern
   method determines the thesis, antithesis, synthesis, and data work inside
   that scope.

   For report-mode questions covering multiple topics, companies, or data
   sources, consider decomposing the research into parallel subagents — see
   **Subagent orchestration** below.

3. **Fetch in batches.** Once you know which series you need, issue the fetch
   calls together (multiple tool calls in one turn). Use `get_series` for 1–2
   known ids; `run_sql` with a CASE-WHEN pivot for 3+ series or joins. Keep
   results inside the 50-row cap — aggregate in SQL to the granularity a chart
   actually needs. For report tables, pick row granularity to fit the window
   (see the granularity note in `references/output/report-spec.md`). When the
   user names the periods and breakdowns of a table ("each quarter since
   2020, by segment and by country"), fetch every one of them: when one
   result cannot hold all the rows, make more calls (one company or one
   range of years in each call).
4. **Compute deterministically.** For year-on-year growth use `get_series`
   with `transform="yoy_pct"` (or `"yoy_diff"` for a rate). Never inspect Claude/Codex
   transcripts or session directories to recover tool results. For other
   metrics such as per-capita values or custom ratios, write a small local
   Python calculation on the fetched values. There is no server-side code
   interpreter in this loop.
   Year-over-year is the same period one year earlier, **matched by date**,
   never by row position: for one series use `get_series` with
   `transform="yoy_pct"` (or `"yoy_diff"` for a rate); in SQL join on the calendar month
   (`date_trunc('month', prior.time) = date_trunc('month', cur.time) - interval '1 year'`
   — the stored day of the month varies by source, so never compare exact
   dates), never `LAG(value, 12)` (see the trap in
   `references/data/sql-guide.md`). When a tool result carries a
   `coverage_note`, the rows skip the periods in `missing_periods`: name them
   in the answer, do not interpolate, and label any aggregate that spans them
   as partial ("Q4 2025 average of two months").
   **Round once, at the precision you report.** Keep full precision through
   every step (no `ROUND` in SQL that you round
   again later) and round only the final figure you write. Example: an index
   ratio of 4.249% rounds once to 4.2%; rounding it first to 4.25 and then to
   4.3% gives a wrong figure. `transform="yoy_pct"` returns 4 decimal places,
   which is safe to round once more. **When the publisher states a rate**
   (for example a statistics office's published inflation or unemployment
   rate), report that published figure. When you compute it yourself, use the
   published index levels and round once at the publisher's precision.
5. **Recent market data.** The DB lags for very recent market/price data — use
   `get_market_data` for current quotes, commodities, and FX. For what the
   news is saying about a company, sector, or economy right now, use
   `search_news` — each business article carries keywords, a geography, and a
   one-sentence investor angle, plus the tickers it names; chase a company
   story with `get_market_data` or `search_earnings_transcripts`, and a macro
   story with `search_series`/`run_sql`.

   Three kinds of fact go out of date quickly, or are often reported wrongly
   in other sources. Take each one from the source named here:

   - **Price moves.** For any move in a share price, an index, a commodity
     or a currency, take the number from `get_market_data` price history.
     Give the two closing prices and their dates, and compute the change
     from them ("closed at $50.00 on 3 Mar and $46.00 on 4 Mar, −8.0%").
     A news article can say why the price moved. It is not the source of the
     size of the move: an article written before the market closed cannot
     know the closing price. If a news figure and the price history
     disagree, use the price history.
   - **Figures that management updates from call to call** (a business's
     share of sales, product or channel mix, guidance, targets). Before you
     call such a figure the latest one, read `coverage` for the company and
     search its most recent call for the same topic. If the most recent call
     does not repeat the figure, use the newest call that does, and say that
     later calls did not update it. Give the call date beside the figure.
     The steps are under **Latest figure** in the earnings quick reference
     below.
   - **Policy that changes often** (tariff rates, sanctions, export
     controls, subsidy rules, a central bank's policy rate). Before you state
     the rule that applies now, look for the latest change. For a policy
     rate, fetch the latest value from the warehouse (`bis`, `frb` and the
     country schemas). For other policy, use `search_news` with
     `sort="latest"`: search the name of the legal instrument as well as the
     topic (a trade-law section number, the name of a sanctions list),
     because an article about a new rule often does not name every country
     it covers. When `search_news` has no recent article on the topic, use
     the host's web search if it has one. Give the date from which the
     stated rule applies and the instrument that set it. If you cannot
     confirm that the rule is still in force, say so and give the date of
     your newest source.
6. **Satellite signals.** For crop burning, wildfires, air-quality-based
   activity (NO2/SO2/CO), smoke and dust plumes, crop condition (NDVI),
   monsoon rainfall, heatwaves, or agricultural drought — where satellite
   observation runs ahead of official statistics — use `get_geo_data`. Read
   `references/data/satellite.md` first: it covers the ten datasets, region
   syntax, the window budget (50 intervals, 200 for fires), the `grid` mode for
   mapping where a signal sits (fires, NDVI, air quality), the fires-only
   `points`, `seasons`, `resolution`, and `include_flares` controls, cloud-cover
   caveats, and required attribution. Fires are the one dataset FactIQ stores
   itself — every detection since 2012 — so a fourteen-year seasonal comparison
   is one call. Satellite data complements warehouse series; prefer curated
   series where both exist.
7. **Answer or render.** Direct-answer mode: reply with one sentence
   that states the number, period, and source. Quick-chart mode: build a
   ChartSpec from wide-format data (see `references/output/chart-spec.md`;
   required keys are `title`, `type`, `xField`, `series`, `data`, and a y-axis
   label goes in `yAxisLabel`), save it to JSON, and return the JSON path with
   a short statement of what the chart shows. Report mode: build and save a
   report object (see `references/output/report-spec.md`) and return the
   findings and the local JSON path.

   **Print a requested table in full.** When the user asks for a table, or
   for figures over several periods, companies or breakdowns, print every
   period and every breakdown that was asked for. Print the input figures
   beside each ratio or other computed value: cost of sales and average
   inventory beside inventory turnover, net income and total assets beside
   return on assets. Do not print a sample of the rows, only the ratio, or a
   chart in place of the table. A chart can go with the table. When FactIQ
   does not hold one of the periods or breakdowns, keep its row and say that
   the value is not available.

   When an answer reports a company's debt, give the part due within twelve
   months and the rest as two figures, with the date of the next large
   maturity. In US filings the concept "Long term debt" includes the part
   due within a year. Look in `search_company_filings` for the current
   portion and for the repayments due in the next twelve months (for
   example `query="debt"`) before you describe debt as long term.

## Subagent orchestration

For report-mode questions that span multiple distinct topics, companies, or data
sources, decompose the work into parallel subagents. This does two things:
each research thread gets a full, focused context instead of competing for
attention in one serial pass, and the report-assembly step gets the spec
loaded directly in its prompt so it never guesses at field names.

Before spawning subagents for a broad or underspecified request, run the
interview described in
`references/report-patterns/interview-step.md` unless the user already gave
clear scope, detail level, audience, and priority lens. Include the interview
answers in every research-agent prompt and in the report-assembler prompt so
the final artifact reflects the user's context instead of only the generic
version of the question.

### The interview runs in the main context

Run the interview yourself, in the main conversation — a background subagent
cannot put questions to the user. Its job is to clarify the decision,
audience, scope, output shape, and success criteria and produce a compact
brief before any data is fetched or chart schemas are chosen. Research
subagents run only after the brief and the relevant report pattern are known.

**Do NOT use subagents** for quick-chart mode or single-topic questions — the
overhead is not worth it. The decision point is right after step 2 of the
orchestration workflow: once you have done the catalog lookup and initial
dataset discovery, you know whether the question decomposes into 2+ independent
research threads. If it does, fan out.

### Research subagents

Spawn one Agent call per research thread. Each agent inherits the skill's
FactIQ MCP tools, so it can discover, fetch, and compute on its own. Give each
agent a tightly scoped prompt and tell it to return structured findings — not
prose and not a final artifact.

Agent prompt template (adapt the specifics per thread):

```
You are a FactIQ research agent. Answer one sub-question and return structured
findings only. Do not assemble the final chart or report.

Sub-question: {sub_question}

Relevant schemas/datasets (from the parent's catalog step): {hints}

Constraints: every tool result is capped at 50 rows, so aggregate in SQL to
the grain the finding needs; compute derived metrics (YoY, ratios, indices)
yourself from the fetched values. Year-over-year is the same period one year
earlier matched by date (get_series with transform="yoy_pct", or
a SQL join on date_trunc('month', time)), never a 12-row offset or an
exact-date comparison. Report any
coverage_note / missing_periods from the tool results in your findings.

Return your findings as a structured block:

FINDINGS:
- sub_question: (echo it back)
- series_used: [{schema, series_id, title}, ...]
- sql_queries: [the exact SQL you ran, formatted multi-line]
- data: [{columns: [...], rows: [...]}, ...] — the actual fetched/computed values
- key_insights: [1-3 sentences stating what the data shows, with numbers]
- chart_suggestion: {chart_type, title, x_column, y_columns, units}
```

Launch the agents in parallel — multiple subagent calls in one turn, each
with its own research prompt and a short name such as
`research-supply-chain`, `research-pricing`, `research-demand`.

Each agent runs independently and returns its findings block. Wait for all of
them before proceeding to assembly.

### Report assembler subagent

After all research is complete, spawn a single report-assembler agent. Its
prompt must contain two things: (1) the full content of `references/output/report-spec.md`,
so the assembler has the spec without needing the plugin path, and
(2) all the research findings from the previous step.

Before spawning the assembler, read `references/output/report-spec.md` yourself with
the Read tool. Then embed its entire content in the assembler's prompt.

Agent prompt template:

```
You are a FactIQ report assembler. Build a complete report object and save it.
Do not do data discovery or fetching; all data is provided below.

USER QUESTION: {original_question}

=== REPORT SPEC (from references/output/report-spec.md) ===
{paste the full content of references/output/report-spec.md here}
=== END REPORT SPEC ===

=== RESEARCH FINDINGS ===
{paste all findings blocks from the research agents, labeled by thread}
=== END RESEARCH FINDINGS ===

Instructions:
1. Design 2-5 sections. Each section makes one claim its chart(s) prove.
2. Chart titles state the finding with numbers, not the topic.
3. Narratives are plain text — no markdown formatting.
4. Every chart must have columns, data (from the findings above), x_column,
   y_columns (for line/bar), sources, and lineage.
5. Lineage code must be formatted multi-line SQL/Python with real newlines.
   series_refs must list every series the step used.
6. Save the full report object to JSON.
7. Return the JSON path and the key findings.
```

Launch the assembler as one subagent (name it `report-assembler`) with the
spec-plus-findings prompt.

The assembler has the full spec in context, so it builds the report object,
saves the JSON, and returns the local path plus the key findings.

### Example decomposition

Question: "How is the US EV market evolving — supply chain, pricing, and demand?"

After step 2 (catalog + discovery), you identify three independent threads:

| Thread | Sub-question | Schemas |
|---|---|---|
| Supply chain | What does US EV battery/component production look like? | `census`, `bea` |
| Pricing | How have EV prices and average selling prices changed? | `bls` (CPI), market data |
| Consumer demand | What are EV sales and registration trends? | `bts`, `bea`, market data |

Spawn three research agents in parallel. When all return, spawn one assembler
agent with the spec and all three findings blocks. The assembler builds a
3-section report, saves it, and returns the path and findings.

### When NOT to use subagents

- Quick-chart mode (single metric, single chart).
- Single-topic questions even in report mode ("How has US unemployment evolved
  since 2020?" — one thread, no decomposition needed).

For these cases, do the research and build the output in the main context.

## Detailed reports

A report is a structured local research output: a bulleted summary, sections
that pair narrative with charts, and methodology notes. Author every chart row
and narrative claim from data fetched in this session. The JSON format and a
worked example are in `references/output/report-spec.md`. For reliable assembly,
load that full file into a dedicated report-assembler subagent.

Ground rules:

- **2–5 sections, 1–2 charts each** is the normal size. The format allows up to 12
  sections, 16 charts). Each section should make one claim its charts prove.
- **Chart titles state the finding** ("Health care added 652k jobs in 2024 —
  triple tech's losses"), not the topic ("Jobs by sector").
- **Narratives are plain text.** Keep them short and direct.
- **Cite sources and lineage.** Every chart must identify the datasets and the
  exact SQL or computation used. Format SQL and Python with real newlines. List
  every series used in `series_refs`.
- **Do not pad.** If the data only supports one chart, build a quick chart
  instead of inflating a report.
- **Broad analytical questions get the dialectic.** Follow the
  thesis → antithesis → synthesis method in
  `references/report-patterns/README.md`: sections that only restate the
  headline reading are an unfinished report. Covered domains (bilateral
  trade, bilateral economic policy, monetary policy, fiscal-policy revenue,
  business formation) must additionally meet the required coverage in the
  playbook the README routes to — do not reduce them to the easiest single
  chart.

Check the report object against `references/output/report-spec.md`, save it to
JSON. Return the report findings and the local JSON path.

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

## References

**`references/data/`** — the data layer:

- `schemas.md` — what lives in each schema. The `get_data_catalog` tool is the
  live, authoritative version; `search_datasets` / `describe_dataset` drill
  into individual datasets on demand.
- `sql-guide.md` — table structure, query idioms, pitfalls (frequency
  literals, national vs sub-national, pivots, tabular data).
- `satellite.md` — the `get_geo_data` satellite tool: datasets and their
  economic reading, region syntax and coverage, window budgeting, the
  spatial `grid` mode, the fires-only `points` and `seasons` modes and the
  `resolution` / `include_flares` controls, cloud/quality caveats,
  attribution requirements.

**`references/output/`** — local output formats:

- `chart-spec.md` — ChartSpec format, chart-type selection, and a worked example.
- `report-spec.md` — report JSON format: sections, per-chart fields,
  sources, lineage, limits, and a worked example.

**`references/report-patterns/`** — how to think about broad analytical
questions. Start at `report-patterns/interview-step.md` when the request is
vague or high-commitment; it defines the interview that clarifies scope and
audience before data work. Then read
`report-patterns/README.md`: it teaches the dialectical method (thesis →
antithesis → synthesis) that every report follows and routes covered domains
(bilateral trade, bilateral economic policy, monetary policy, fiscal-policy
revenue, business formation, and any added later) to a playbook of that
domain's canonical antitheses with ready SQL. For uncovered domains —
investment analysis, general macro — the README shows how to apply the method
directly.
