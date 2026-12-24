# Earnings-Intelligence Report Pattern

Company and earnings analysis from what management said live
(`search_earnings_transcripts`), what the company filed
(`search_company_filings`, or `run_sql` on the `filings` schema), what it
formally guided (`sec_guidance`), how the market priced it
(`get_market_data`), and — FactIQ's edge — whether the macro data agrees.

The dialectic here: the **thesis** is the story management tells on the call
and the consensus narrative around it. The **antithesis** is the variant
perception fetched from data management doesn't control — filed actuals,
disclosure behavior (what they stopped breaking out, what they refused to
quantify), the analyst pressure map, and the government statistics behind
every macro claim. The **synthesis** is the claim that explains both: what
the narrative gets right, where it flatters, and what would falsify it.

## Trigger Phrases

"What did <company> say", "summarize the earnings call", "earnings note on
X", "did they guide up or down", "what is the Street worried about",
"compare what <A> and <B> said about <theme>", "is management's story
consistent with the data", "who mentioned <theme> this quarter".

## Before Anything Else: Coverage

`search_earnings_transcripts(search_target="coverage")` — with
`ticker` (tickers) or `company_name` (company names) when the
question names companies. Pass one of the two, never both; each takes a
comma-separated list and ignores case. `ticker="NVDA"` selects that
ticker exactly. `company_name="NVIDIA Corporation"` resolves the name to
every stored ticker that fits it best (a name shared by two listings selects
both), and the response reports the resolution in `company_name_matched`. A
value that resolved to nothing is listed under `company_unmatched` with
possible matches. A company name passed in `ticker` is still read as
a name; the response lists it under `read_as_company_name` and the
note asks for `company_name` next time. `company_filter` is the old name of
`ticker`; the tool still accepts it, but new calls should use `ticker`.
`company` is accepted as another name for `ticker` or `company_name`.

`company_name` also finds a company by the name in its filings and by a former
name. `company_name="Pure Storage"` finds the calls of `P`, which is now named
Everpure, and the `note` says so. Give a former name in full. A former name is
not used when another company has that name today.

Companies listed in India are stored under the NSE symbol with the `.NS`
suffix: `ticker="RELIANCE.NS"`, `ticker="TCS.NS"`, `ticker="M&M.NS"`. Use that
form. A plain NSE symbol (`ticker="TCS"`) is also read as the `.NS` company;
the response reports it in `read_as_exchange_symbol`. Two cases need care:

- A symbol that is also a stored US ticker selects the US listing alone.
  `ticker="INFY"` is Infosys's US-listed shares and `ticker="INFY.NS"` is its
  NSE listing; the two carry separate calls, and the note names the other one.
- A plain symbol that also fits the name of another company
  (`ticker="RELIANCE"` fits Reliance Inc., `RS`) selects every company it
  fits, and `company_tickers` and the note list them. Check `company_tickers`
  and repeat the call with the full `.NS` ticker to get one company.

FactIQ holds the earnings calls of the companies in India's Nifty 500 index.
For most of them the calls start with the October to December 2024 quarter
(`FY2025Q3`); for the Nifty 50 companies they go back further. BSE Ltd. and
CDSL have no calls, and some other companies held no call or published no
recording for a quarter, so start with `search_target="coverage"` to see the
calls of one company.

Indian fiscal years end in March, so `FY2026Q1` of an Indian company is
April to June 2025.

Companies listed in Switzerland (the SMI and SMI Mid, 47 companies) are
stored under their SIX symbol with the `.SW` suffix: `ticker="NESN.SW"` for
Nestlé, `ticker="ROP.SW"` for Roche, `ticker="NOVN.SW"` for Novartis. Use that
form. A plain Swiss symbol (`ticker="NESN"`) is also read as the `.SW`
company and reported in `read_as_exchange_symbol`, under the same two rules
as NSE symbols. Several Swiss symbols are also US tickers: `ticker="ROP"` is
Roper Technologies and `ticker="CFR"` is Cullen/Frost Bankers, so pass
`ROP.SW` for Roche and `CFR.SW` for Richemont. Most Swiss companies hold two
calls a year: the half-year call is stored as Q2 and the full-year call as
Q4, so `FY2025Q2` is the January to June 2025 half year. A Swiss company's
fiscal year is named after the calendar year in which it ends; Logitech,
Richemont and Sonova end theirs in March and Barry Callebaut in August.

Take the exact period labels from `coverage`.
Treat its live
`calls_covered`, `earliest_period`, `latest_period`, and `latest_call_date` as
the authoritative coverage window; do not rely on a static assumption about
how many calls exist. If a ticker is not covered, say so and fall back to
`search_company_filings` plus `get_market_data`; never silently substitute
filed data for spoken remarks.
An uncovered period, an empty lexical result, or a partial result is never
evidence management did not discuss a topic.

## Target and Filter Reference

| `search_target` | What `query` does | Applicable filters and returned detail |
|---|---|---|
| `claims` | Ranked lexical search; `query=""` browses rows | `ticker` or `company_name`, exact `quarter_filter`, `claim_family` (primary or secondary family), `section`, `detail`, `limit`, and `offset`. Every row includes `transcript_id`, `source_block_index`, `qa_turn_id`, and `source_link`; `detail=true` adds `structured_fields`, secondary families, period/horizon, conviction, denominator, and the `falsifiable` flag. |
| `pressure_points` | Ranked lexical search; `query=""` browses Q&A pressure rows | `ticker` or `company_name`, exact `quarter_filter`, `claim_family` (the linked family), `detail`, `limit`, and `offset`. Every row includes the same transcript locator and source-link fields. `section` is ignored because every row is Q&A. `detail=true` adds `tone_note`. |
| `coverage` | No theme search: corpus inventory | `ticker` or `company_name`, and `limit`, apply. `query`, `quarter_filter`, `claim_family`, `section`, and `detail` do not narrow the inventory. |
| `transcript` | No text search: the stored text of one call, in pages | One company (`ticker` or `company_name`) and the exact `quarter_filter` are required. `section` is `qa` (default: up to 10 exchanges per page, each whole with `qa_turn_id`, `asker`, `asker_role`, `firm`, `question`, and `answers` with `speaker`, `role`, and `text`; a page ends before the exchange that takes it over 40,000 characters), `prepared_remarks`, or `all` (turns in the order spoken, each with `speaker`, `role`, `firm`, and its whole `text`; about 12,000 characters and at most 50 turns per page). `offset` selects the page. `query`, `claim_family`, `detail`, and `limit` are ignored. |

`date_to` (`YYYY-MM-DD`) limits `claims`, `pressure_points`, and `coverage` to
the calls held on or before that date; use it when the question is about a
past date. A stored call with no call date is then left out, and the note
gives the count. `transcript` does not return a call held after the date or a
call with no call date; its error lists the calls held by the date.
`date_from` (`YYYY-MM-DD`) keeps the calls held on or after its date in the
same way; pass both for a date range.

With a company, a `claims` or `pressure_points` row needs only one of the
query words, and the rows that match the whole query come first. The result
counts both (`rows_matching_whole_query`, `rows_matching_some_words`).
`calls_with_rows` is the number of calls that hold a matching row.
`rows_by_call` gives the number of matching rows of each of those calls
(`ticker`, `fiscal_period`, `calendar_date`), most recent call first; when
there are more than 12, it lists only the 12 most recent. When
`rows_by_call` has as many entries as `calls_with_rows`, a call that is not
in it has no matching row: say that, and do not say that the call is not
held. When it has fewer entries, a call earlier than its last entry can hold
matching rows; pass `date_to` or `quarter_filter` to count them.

`claims` and `pressure_points` return one page of at most `limit` rows (50 or
fewer). Each page gives `row_count`, the number of matching rows; with no
company and more rows to come it is a minimum, and `row_count_is_minimum` is
true. While `has_more` is true, call again with the same parameters and
`offset=next_offset` (`offset` can be at most 1,000). No row is repeated or
left out between pages. For a trend, a count or a comparison, read every
page, or tell the user that the answer covers only the rows that you read.
`coverage` returns at most 50 rows and has no next
page. `coverage` counts are inventory metadata, not a count of the claims
that a search returns. Never use `run_sql` on `transcripts`; that schema is
gated. To read the whole text of one call, use `search_target="transcript"`:
every page gives `total_exchanges`, `total_turns`, the turns of each section
under `sections`, `has_more`, and `next_offset`. Call again with
`offset=next_offset` while `has_more` is true. One page is not the whole call.
A question that the company's own host reads out can be stored under
`prepared_remarks`, not `qa`; when `qa` holds few exchanges, read
`prepared_remarks` or `all`. Attribute the text of a turn to its `speaker`
and cite the result's `source_label`.

### How lexical retrieval behaves

For a non-empty claims or pressure-points query with `ticker` or
`company_name`, strict `websearch_to_tsquery` matches receive a ranking boost
above a loose partial-match full-text tier of rows that hold any one query
word. A returned row can therefore match only part of a multi-term query.

With no company, the search returns the rows that hold all query words. When
no row holds them all, it returns the rows that hold the most of them, and the
result's `note` says how many of the words each row holds. The `note` also says
when rows with fewer of the words were left out, and gives the query with OR
between the words that returns them too. With no company and
very common words (`demand`) or no words at all, the search ranks only the rows
of the most recent calls. The `note` then gives the dates of those calls and the
`date_to` value that searches earlier calls. A search with `ticker` or `company_name`, or with
more specific words, ranks the rows of all calls.

Put a company in `ticker` or `company_name`, not in the query words. Most
claims do not hold the name of their company, so a company name in the query
does not select that company. With no company, a claims or pressure-points
query that starts with the name of a stored company
(`query="GoPro camera units shipped"`) returns no rows. The result has the
field `query_names_company` (`name`, `tickers`, `calls_stored`), and its
`note` gives the next call: `ticker="GPRO"` when calls of the company are
held, or `search_company_filings` when only its filings are held. When the
words are a theme and not a company (a query that starts with "Target" or
"Next"), call again with `all_companies=true` to search the calls of all
companies for the query words. `all_companies` has no effect with a company
or on the other search targets.

If full-text search yields no rows, a trigram fallback catches typos and
sub-word variants. With `ticker` or `company_name` it reads all calls of the
company. With no company it reads only the rows of the most recent calls: the
`note` says so, gives the dates of those calls and the `date_to` value for
earlier calls. A row of similar spelling can be unrelated to the query (the
name of a company that is not covered returns rows on other words), so read
each row. This is lexical, not semantic retrieval:

1. Start with concise, company-native terms rather than a long question.
2. Read the returned statement or pressure row; do not infer topical support
   from rank alone. Read the result's `note`: it says when the rows hold only
   some of the query words or come from the most recent calls only.
3. Sweep genuine vocabulary alternatives (for example `capex`, `capital
   expenditure`, `capacity investment`) and segment/product names.
4. Check coverage before describing an empty result. Say "no matching row in
   the covered calls" rather than "management never discussed it."

## The Six Workflows

### 1. Single-call earnings note ("what did MU say?")

1. Coverage first: `query=""`, `search_target="coverage"`,
   `ticker="MU"`. Choose one exact returned fiscal period (usually
   `latest_period`) and record the full coverage window.
2. Browse that call's bounded claim rows: `query=""`,
   `search_target="claims"`, `ticker="MU"`,
   `quarter_filter="<exact FY...Q...>"`, `detail=true`, `limit=50`. Never omit
   `quarter_filter`: an unpinned browse can mix calls. A pinned empty browse
   returns rows in spoken/source order. While `has_more` is true, read the next
   page with `offset=next_offset`; even every page together is a claim-graph
   view, not a raw or guaranteed-complete transcript. When the note needs the
   whole question of an analyst and the whole answer, or every exchange of the
   call, read `search_target="transcript"` for the same ticker and quarter,
   page by page.
3. Fetch the same call's Q&A dynamics: `query=""`,
   `search_target="pressure_points"`, with the same ticker and exact quarter,
   `detail=true`, `limit=50`, and read every page the same way. The
   `response_quality` distribution and any `refused_number` rows are the
   "what the Street couldn't get" section.
4. Antithesis pass: pair the 3–5 most checkable claims with filed data —
   filed XBRL actuals, `sec_kpi` operating metrics, and `sec_guidance`
   formal targets, all through `search_company_filings` — and the
   call-window price move
   (`get_market_data` with `data_type="price_history"`,
   `frequency="daily"`, and a deliberate `limit`).
5. Report: summary (the synthesis, not a recap) → guidance table → quote
   panels for the load-bearing verbatim statements → verification charts →
   watch-list from the refusals. State the pinned fiscal period, coverage
   window, and whether either bounded browse hit 50 rows. Put each used row's
   provided `source_link.source_url` beside its quote as a Markdown link, using
   `source_link.source_label` as the link text; if it is null, state that the
   direct transcript link is unavailable. The label must identify the company
   or ticker, fiscal period, and earnings call transcript—not an ingestion
   vendor.

### 2. Claim-vs-data verification (the FactIQ edge)

Management routinely makes macro claims — "the consumer is trading down",
"freight costs have eased", "power constraints gate datacenter builds".
Every such claim names a government series FactIQ has:

| Claim family heard on calls | Verify against |
|---|---|
| Consumer health / trading down / cohort behavior (`cohort_behavior`) | `census` retail sales, `bls` CPI + real earnings, `frb` G.19 consumer credit |
| Input costs, freight, energy (`cost_margin_bridge`, `stated_risk_constraint`) | `bls` PPI, `eia` energy prices, `bts` freight, `portwatch` shipping |
| Demand magnitude / industry TAM (`demand_magnitude`) | `census` shipments/orders, trade schemas for the import/export view, sector KPIs across `sec_kpi` peers |
| Hiring, wage pressure (`labor_org`) | `bls` payrolls/JOLTS/ECI |
| Tariffs, policy, regulation (`regulatory_policy`) | customs/trade schemas, `policy` communications |

Chart the claim and the series together; title the chart with the verdict
("Gasoline demand supports WMT's consumer-stress read"). Say plainly when
the data contradicts or cannot yet test the claim.

### 3. Guidance scorecard (beat/miss/follow-through)

1. Check coverage and select each exact fiscal period first. For every period,
   fetch spoken targets with the same ticker + `quarter_filter`,
   `claim_family="forward_conviction"` and `claim_family="prior_view_revision"`
   (`vs_prior` is the revision payload). Do not combine unpinned quarters.
2. Formal targets: `sec_guidance` series
   (`{TICKER}_{metric}[_growth]_guidance_{period}_{bound}_*`) — check
   whether the spoken and filed guidance agree.
3. Actuals as they land: `search_company_filings` for filed company results.
4. Output: one table — metric, guided value/range, vs-prior, spoken vs
   formal, actual, verdict. `falsifiable=true` claims (in `detail` output)
   are the rows this table is made of.

### 4. Cross-company theme sweep ("who's saying what about <theme>?")

When the user names no companies, start with the list of companies that said
something: `rows_per_company=1` with no company, the dates of one reporting
season and, for large companies only, `min_revenue_usd` (see
`references/data/calls.md`). Read every page. Then use the steps below for the
companies that you report on in detail.

1. Check coverage for all named tickers. Use each company’s returned
   `latest_period`, or verify another named exact period, and retain
   `calendar_date`; the same fiscal label can map to different calendar
   windows, while the same calendar quarter can map to different fiscal labels.
   To compare calls on the same months, pass the calendar quarter with
   `quarter_basis="calendar"` (see `references/data/calls.md`).
2. Run the same concise theme terms, filters, and synonym sweep separately for
   each ticker + exact quarter. Do not depend on one 50-row multi-ticker result:
   a prolific company can crowd out peers. Strict matches rank above loose
   partial-term matches, so inspect each row and merge only rows that support
   the theme.
3. Group hits by `reporting_ticker` and `claim_family`; split
   `company_asserted` from `analyst_hypothesized` (the latter is the
   Street's framing, not the companies').
4. `section` matters: a theme confined to `qa` is one analysts force;
   a theme in `prepared_remarks` is one management leads with.

### 5. Multi-quarter change ("how did management's view evolve?")

1. Use coverage to establish `calls_covered`, `earliest_period`, and
   `latest_period`; it does not enumerate every intermediate quarter. Select
   user-named periods or test candidate fiscal periods with exact
   `quarter_filter` calls, and compare only periods that return rows. Never use
   one unpinned empty browse.
2. For each quarter, issue the same bounded claims calls with ticker,
   `quarter_filter`, target, family/section filters, synonym sweep, detail, and
   limit. Fetch pressure points separately with the same ticker and quarter.
3. Compare normalized `canonical_statement` content in prose, but quote only
   each row's `verbatim_quote` or the stored text of a transcript page
   (`question`, the `text` of an answer, the `text` of a turn), never
   `canonical_statement`. Keep period and speaker attached to every row and
   every quote. A transcript page returns no source URL: name the call with
   its ticker and fiscal period and do not invent a link.
4. Distinguish a changed claim from a retrieval gap: "no matching extracted
   row in FY2026Q2" is not "management stopped discussing it." Disclose the
   coverage window for every quarter, and read every page of each quarter.

### 6. Q&A pressure analysis ("what is the Street trying to find out?")

For one company/call, check coverage and pin the exact ticker + quarter before
calling `search_target="pressure_points"`; add a concise lexical `query` only
when the question names a theme. Read the rows as a map of information
asymmetry: `topic_pressed` × `response_quality`. The `declined`/`deflected`
rows with a `refused_number` are known unknowns — list them as the watch-list
for next quarter. `linked_claim_id` ties a refusal back to the claim it guards.
`tone_note` (in `detail` output) is subjective — attribute it as a reading if
used at all.

## Data Source Ladder

1. `search_earnings_transcripts` — spoken claims and Q&A.
2. `search_company_filings` — filed XBRL segment/product/geo detail,
   `sec_guidance` formal targets, `sec_kpi` operating metrics. For joins or
   aggregations across companies, `run_sql` on the `filings` schema (see
   `references/data/schemas.md`).
3. `get_market_data` — quotes, company/ETF profiles, and price history for
   reaction windows.
4. Macro schemas (`bls`/`census`/`eia`/`frb`/trade/`policy`) — the
   verification layer for any macro claim.
5. Never `run_sql` on the `transcripts` schema — it is bespoke and gated;
   the tool is the only supported access.

## Default Report Shape

Summary states the synthesis with numbers. Then: (1) what management said —
guidance table + quote panels; (2) what the data says — verification charts,
filed vs. spoken; (3) what the Street pressed on — pressure points and
refusals; (4) watch-list — the falsifiers and when they print (next earnings
date, next macro release). Read the earnings-call style rules in
`references/earnings-style.md` and follow them: verbatim-only quotes with
speaker/role/ticker/period, spoken-vs-filed source labels, quote panels not
quote-filled text panels.

## Guardrails

- `assertion_status` is load-bearing: `analyst_hypothesized` belongs to the
  analyst; `mgmt_declined_to_confirm` is a refusal, and often the finding.
- Only `verbatim_quote` and the stored text of a transcript page may appear
  in quotation marks or quote panels. A `[…]` inside a `verbatim_quote`
  marks omitted transcript sentences between non-adjacent
  evidence spans; keep the marker exactly as returned and never close the gap
  into one continuous sentence.
  `canonical_statement` is normalized content for synthesis, not a quotation.
- Put the exact row's provided source URL beside every quote or filing-backed
  figure, using its provided source label as the Markdown link text. Do not
  replace the evidence label with an ingestion vendor, make another tool call
  just to find the citation, reconstruct a URL, or substitute a related press
  release. A document-precision URL is not an exact-context link. When
  `source_url` is null, say it is unavailable.
- Retrieval is lexical. A broad/partial hit is not proof of the full theme,
  and an empty result is not proof of silence — inspect rows, sweep the
  company's own vocabulary, and report the coverage boundary.
- A % claim without its `denominator` does not go in a table.
- Spoken ≠ filed ≠ formal guidance: label each, and when two disagree, that
  disagreement is content, not noise.
- Do not turn a pressure-point refusal (`response_quality="declined"` or a
  `refused_number`) into an affirmative claim.
- Do not build a multi-period scorecard from one quarter of coverage. State
  the live coverage window and the exact fiscal periods actually compared.
- A figure that management restates from call to call (a share of sales,
  product or channel mix, guidance, a target) is only "the latest" after you
  have searched the call at `latest_period` for the same topic. Search the
  topic with the ticker and no `quarter_filter`, and if the newest row is not
  from `latest_period`, search that call by itself. When the latest call does
  not repeat the figure, report the newest call that does and say that the
  later calls did not update it. Always give the call date beside the figure.

## Methodology Language To Include

"Earnings-call claims are extracted from live-call transcripts into
quote-anchored structured rows; quotes are verbatim, attributed to speaker
and fiscal period. Spoken statements are distinguished from filed financials
(SEC XBRL) and formally issued guidance (sec_guidance). Coverage:
<tickers/quarters from the coverage call>."


## Coverage across calls

For a question about several calls of a company, set `rows_per_call` to the
number of top matches needed from each call when this option is available.
This is a sample. For a count or an exhaustive search, omit it and page
through the results. Check `rows_by_call` for calls with zero rows on this
page and use `quarter_filter` to search a specific period.

To list the companies that said something, pass no company and set
`rows_per_company=1` when this option is available. `min_revenue_usd` and
`min_market_cap_usd` keep the companies of at least that size, in US dollars.
See `references/data/calls.md`.

If supported, use `compact=true` for quotes. Look up each `transcript_id`
in `sources` for the call and source label. Each row has its own
`source_url` and locator. For the full claim fields use `compact=false`.
