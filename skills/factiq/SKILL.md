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
evidence. Start with the tool that answers the question: `search` for what
companies reported and what people and governments said, `search_statistics`
for official numbers. No list of sources is needed before them.

## Choose the tool

Read the relevant reference below only when you need its details. Paths
are relative to the plugin root, two directories above this file.

- **Companies** — `search`. One call with the question in `query` and all
  companies in `companies` reads their figures, filings, calls and interviews.
  `fetch` opens a document by the id in a result. Without a company, `search`
  lists the companies whose texts hold the words. The parameter for each kind
  of question is in `references/data/company-search.md`.
- **Reported figures** — `search` with `figures=["revenue"]`, and
  `fiscal_period` or `calendar_period` for the periods. A value with `*` was
  computed by FactIQ. Use `metric_class="guidance"` for the targets of the
  company. For exact wording use `sources=["filings"]` with a query. For Indian
  investor slides set `document_type="presentation"`, and check scale, unit and
  PDF page. For changes in risk factors use `sources=["risk_changes"]`, and for
  the people in office `sources=["officers"]`. See `references/data/filings.md`
  for markets, periods, guidance and sources.
- **Earnings calls** — `search` with `sources=["calls"]`. The result names the
  newest call and its id. `fetch` with this id reads the whole call, in parts.
  To compare companies on the same months, use `calendar_period="2026Q3"`. For
  the questions that analysts pressed on, use `sources=["pressure_points"]`. To
  list the companies that said something, use `must_have` and no company, and
  `min_revenue_usd` for large companies only or `countries` for some countries.
  For details see `references/data/calls.md`.
- **Interviews, podcasts, central banks and governments** — `search` without a
  company. Put one to three key words in `query`, and the rest in `person`,
  `publisher`, `document_type` and `countries`. `fetch` reads the whole text.
  See `references/data/media.md`. Use `search_news` for recent news.
- **Prices and profiles** — `get_market_data` (`asset`, `data_type?`, `frequency?`, `limit?`, `offset?`).
  Use `data_type="price_history"` for historical prices. For the **company screener**
  query `screener.companies` with `run_sql`; for single quarters of all companies
  query `screener.company_quarters`. See `references/data/sql-guide.md`.
- **Official statistics and trade in goods** — `search_statistics` with what is
  measured in `query` and the countries in `places`. For trade add `partners`
  and `flow`. Each line of the result has an id, the newest figures and the
  publisher's page. Then `fetch_statistics` with up to 10 ids gives the figures
  side by side by period.
  Use `run_sql` for joins, rankings and totals, and read
  `references/data/sql-guide.md` before you query trade data with it.
  `references/data/schemas.md` says what each source has.
- **Satellite data** — `get_geo_data`. See `references/data/satellite.md`.
- **Other parameters, errors and access** — `references/data/tools.md`. When a
  tool named here is not in your tool list, see **Older tool names** there.

## Check the evidence

- Use calendar quarters for a year and quarter unless the user specifies
  fiscal quarters or the calendar quarter has not ended. Give the dates
  of fiscal periods. For what was known on a day use `as_of` in `search`. The
  result says how many documents and values it leaves out.
- Match periods by calendar date. Use `fetch_statistics` with
  `change="yoy_pct"` for growth or `"yoy_diff"` for a rate.
  Never compare by row position. Name the missing periods: they stand as “–” in
  `fetch_statistics` and in the `coverage_note` of `run_sql`.
- Most results hold up to 50 rows. Market prices can return 500.
  Use `compact=true` for long price histories.
  Aggregate in SQL or narrow the dates for long series. For paged data
  repeat the same request with the `offset` that the result gives until you
  have the evidence requested. Read every page for a total or exhaustive list.
  State any gaps. A `search` result says how many more statements, passages or
  figures are stored. Do not count its first page as all matches.
- Of a `search` result quote only the words in quotation marks of a statement,
  or the text of a document. Preserve `[…]` and identify the speaker. Say when a
  quote is a spoken translation, or the report of a government on what was said.
  An analyst's premise and a refusal to confirm it give no management guidance.
  Keep reported figures, guidance and spoken estimates separate.
- Cite the exact returned source beside each claim. Use the name of the source
  as Markdown link text and the supplied URL. The number in brackets after a
  figure is the number of its source in the list at the end of the result. If
  no URL is available, name the source and say so. Never invent a link.
- Check units, scale and signs. State any missing data or access limit.
  Report a concrete defect with `send_feedback` and continue the task.
  Never include credentials or private information.

## Answer the question

Give a single value with its period and source directly. For a table,
show every requested period and breakdown and the inputs to each ratio.
For a chart or report, state the finding with its numbers in each title.
Give each section one claim. Plot at most eight series on one chart. For
more, show the top seven and "Other", or split them over several charts.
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
plugin (`.mcp.json`), authorized over OAuth.

In Claude Code and Codex, `search_statistics` and `fetch_statistics` can work
for official statistics before the user signs in. The other tools need a FactIQ
account. When a result says that a tool or its data needs a sign-in, answer what
the open tools can answer, and tell the user what needs the sign-in and how to
do it. If the FactIQ tools are missing or return an auth error, the user also
needs to sign in:

- **Claude Code**: run **`/mcp`**, pick **factiq**, and complete the sign-in.
- **Codex**: run **`codex mcp login factiq`** and complete the sign-in.
- **Claude web, desktop, and Cowork**: there is no terminal. Adding the
  plugin does not connect FactIQ by itself. Ask the user to open
  **Customize → Plugins → FactIQ**, choose **Connect** for the FactIQ
  connector, and complete the sign-in, then ask the question again.

The same FactIQ login works everywhere (email, Google, or passkey) and authorizes
the data and feedback tools. If Claude shows an authorization error, reconnect
through Customize → Plugins → FactIQ → Connect.
