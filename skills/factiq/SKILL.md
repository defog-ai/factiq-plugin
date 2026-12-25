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

Use FactIQ MCP tools to fetch data. Calculate the answer and cite the
evidence. Start with the tool that answers the question.
**Skip `get_data_catalog` for a named company.** Use the catalog only
when you need a list of sources or the shared table definitions.

## Choose the tool

Read the relevant reference below only when you need its details. Paths
are relative to the plugin root, two directories above this file.

- **Companies** — `search`, when it is in the tool list. One call with the
  question in `query` and all companies in `companies` reads their figures,
  filings, calls and interviews. `fetch` opens a document by the id in a
  result. Without a company, `search` lists the companies whose texts hold the
  words. Values with `*` are computed by FactIQ. See
  `references/data/company-search.md`. The next two tools hold what `search`
  does not: officers, changes in risk factors, the full list of measures, and
  analysts' `pressure_points`.
- **Reported figures** — `search_company_filings` with the company ticker
  and `concept` for one measure, such as revenue. Use `coverage` for available
  periods, `metrics` for labels and segments, `facts` for values. Inspect
  `series_counts` before saying a breakdown is missing. For exact wording,
  search `filing_text` with a query. If the tool offers `compact`, use
  `compact=true` for excerpts and expand the relevant passages. See
  `references/data/filings.md` for filters, signs, guidance and sources.
  For selected UK and French reports, `search_target="findings"` returns
  model-reviewed summaries and cited passages. Check `coverage` for counts.
  For Indian investor slides, set `report_type="presentation"` with `metrics`,
  `facts` or `filing_text`. Check scale, unit and PDF page.
- **Earnings calls** — `search_earnings_transcripts`. For the latest call
  use `coverage`, then set `quarter_filter` to `latest_period`. To compare
  companies on the same months, pass a calendar quarter (`2026Q3`) with
  `quarter_basis="calendar"`. Use `claims`
  for statements, `pressure_points` for analyst questions, `transcript`
  for the call text. When available, use `compact=true` for quotes and
  `rows_per_call` for a sample across calls. Check which calls have no
  rows on the page. To list the companies that said something, use
  `rows_per_company=1` with no company, and `min_revenue_usd` for large
  companies only. For details see `references/data/calls.md`.
- **Interviews, podcasts, government and central bank documents** —
  `search_media_appearances`. See `references/data/media.md`.
  Use `search_news` for recent news.
- **Prices and profiles** — `get_market_data` (`asset`, `data_type?`, `frequency?`, `limit?`, `offset?`).
  Use `data_type="price_history"` for historical prices. For the **company screener**
  query `screener.companies` with `run_sql`; for single quarters of all companies
  query `screener.company_quarters`. See `references/data/sql-guide.md`.
- **Official statistics** — `search_datasets` across sources, then
  `describe_dataset` or `search_series`. Search short stems and synonyms.
  Skip `schemas_without_data`. Use `get_series` for one series or
  `run_sql` for joins and aggregates. See `references/data/sql-guide.md`
  before querying trade data and `references/data/schemas.md` for coverage.
- **Satellite data** — `get_geo_data`. See `references/data/satellite.md`.
- **Other parameters, errors and access** — `references/data/tools.md`.

## Check the evidence

- Use calendar quarters for a year and quarter unless the user specifies
  fiscal quarters or the calendar quarter has not ended. Give the dates
  of fiscal periods. For values known by a date use `as_of` on supported
  filings and `date_to` for calls. Check the returned exclusions.
- Match periods by calendar date. Use `get_series` with
  `transform="yoy_pct"` for growth or `"yoy_diff"` for a rate.
  Never compare by row position. Name missing periods in `coverage_note`.
- Most results hold up to 50 rows. Market prices can return 500.
  Use `compact=true` when available for short pages of facts, prices and
  transcript text. Aggregate in SQL or narrow the dates for long series. For paged data
  repeat the same request with `offset=next_offset` until you have the
  evidence requested. Read every page for a total or exhaustive list.
  State any gaps. Do not count a per-call sample as all matches.
- Quote only `verbatim_quote`, transcript text, filing passages, or the words
  in quotation marks of a statement in a `search` result.
  Preserve `[…]` and identify the speaker. An analyst's premise and a
  refusal to confirm it give no management guidance. Keep reported
  figures, guidance and spoken estimates separate.
- Cite the exact returned source beside each claim. Use the source label
  as Markdown link text and the supplied URL. In compact results check
  `sources` for the label and use the row's own URL. In pretty filings
  use the matching Source documents entry. When the line of a figure has
  a # part (`#page=12`), add it to that URL to open the report at the
  figure. If no URL is available, name the source and say so. Never
  invent a link or a # part.
- Check units, scale and signs. State any missing data or access limit.
  Report a concrete defect with `send_feedback` and continue the task.
  Never include credentials or private information.

## Answer the question

Give a single value with its period and source directly. For a table,
show every requested period and breakdown and the inputs to each ratio.
For a chart or report, state the finding with its numbers in each title.
Give each section one claim. Plot at most eight series on one chart. For
more, show the top seven and "Other", or use small multiples.
See `references/output/chart-spec.md` for quick charts and
`references/output/report-spec.md` for reports. For call analysis read the local
`references/earnings-style.md`.

For broad research start with `references/report-patterns/README.md`.
Use `references/workflow.md` for detailed research steps and
`references/output/research.md` for coordinating a multi-part report.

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
the data and feedback tools. If Claude shows an authorization error, reconnect
through Customize → Plugins → FactIQ → Connect.
