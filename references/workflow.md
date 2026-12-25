# Research and output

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
1. **Choose the source.** Go directly to company, market or media tools
   for those searches. Use `get_data_catalog` only for a schema index or
   table definitions. Skip schemas under `schemas_without_data`.
2. **Find datasets, then drill in.** Call `search_datasets` to rank datasets
   across all schemas by keyword — the primary discovery step. The ranking
   reads dataset titles and topics. Also read `series_title_matches`: a
   dataset with a general title (for example a producer price index) can
   hold the series you need, such as deep sea freight or eggs. For a traded
   product, `trade_products` gives the HS codes and the customs datasets to
   read. `other_tools` names the tool to use when the data is not in a
   dataset, such as market prices or satellite rainfall. Survey every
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
   For single quarters of all companies (a loss that became a profit, inventory
   that grew faster than revenue) use the view `screener.company_quarters`.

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
   story with `get_market_data` or `search`, and a macro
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
     call such a figure the latest one, search the topic with
     `sources=["calls"]` and `newest_first=true`, and check that the first
     statement comes from the newest call, which the result names. If the most
     recent call does not repeat the figure, use the newest call that does, and
     say that later calls did not update it. Give the call date beside the
     figure. The steps are under **The newest statement on a topic** in
     `references/data/calls.md`.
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
   due within a year. Look in `search` for the current portion and for the
   repayments due in the next twelve months (for example
   `figures=["current portion of long-term debt", "long-term debt maturities next twelve months"]`)
   before you describe debt as long term.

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
