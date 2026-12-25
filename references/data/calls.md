# Earnings calls


## Coverage across calls

For a question about several calls of a company, set `rows_per_call` to the
number of top matches needed from each call when this option is available.
This is a sample. `row_count` counts the sample and
`matching_rows` counts the full search. For a count or an exhaustive search, omit it and page
through the results. Check `rows_by_call` for calls with zero rows on this
page and use `quarter_filter` to search a specific period.

If supported, use `compact=true` for quotes. Look up each `transcript_id`
in `sources` for the call and source label. Each row has its own
`source_url` and locator. For the full claim fields use `compact=false`.

## The same months for several companies

`quarter_filter` is the company's own fiscal quarter, and companies number
their quarters in different ways. To compare calls on the same months, pass a
calendar quarter and `quarter_basis="calendar"`. For example, `ticker="SIG,ADBE"`,
`quarter_filter="2026Q3"` and `quarter_basis="calendar"` find Signet's call on
the quarter to 31 October 2026 (its `FY2027Q3`) and Adobe's call on the quarter
to August 2026 (its `FY2026Q3`). With named companies, the note lists the calls
that were read, each with its fiscal quarter and its date.

Without `quarter_basis`, `quarter_filter` takes only the fiscal label
(`FY2026Q3`). In `search_company_filings`, a year with a quarter is the calendar
quarter unless you set `quarter_basis="fiscal"`.

- A quarter belongs to the calendar quarter that holds most of its days, as in
  `search_company_filings`. For a call on a half-year or a full year, the last
  three months count: six months to 31 July 2026 are `2026Q2`.
- The option works with `claims`, `pressure_points` and `transcript_search`,
  also with no company, and with `transcript` for one company.
- A call is left out when FactIQ does not have the end of its period. The note
  gives the number of these calls, and names them when you name the companies.
  Read such a call with its fiscal label and without `quarter_basis`.

## Search the calls of all companies

With no company, `claims` and `pressure_points` read every call held in the
dates that you give, or every stored call. The note of the result says what
was left out:

- **Rows with only some of the words.** When any row holds every query word,
  only such rows are returned. Put OR between the words to get the others too:
  `tariff OR cost`.
- **Earlier calls.** When the words are very common (`demand`), or the query is
  empty, the search reads only the most recent of these calls. The note gives
  their number and dates, and the `date_to` value for earlier calls.

## List the companies that said something

For "which companies said X", pass no company and set `rows_per_company=1`
when this option is available, with `compact=true` and the dates of one
reporting season (`date_from`, `date_to`). The result has one row per company,
its best match. `companies_with_rows` is the number of companies, and
`company_matching_rows` is the number of all matches of one company. Read every
page with `offset=next_offset` for the whole list. When the note says that only
the most recent calls were read, the list is not complete: search again with
the `date_to` value of the note.

- `min_revenue_usd` keeps the companies with at least that yearly revenue, in
  US dollars: 10000000000 is $10 billion. It also covers companies listed
  outside the US, such as Samsung (`005930.KS`), Siemens (`SIE.DE`) and Nestlé
  (`NESN.SW`). `min_market_cap_usd` does the same for the market value, and
  covers only companies with a US listing.
- A size option leaves out the companies whose size FactIQ does not have. The
  note gives their number and names the largest that file with the SEC: search
  them by `ticker` without the size option. When you name the companies
  yourself, the note names each one that was left out and says why.
- `rows_per_company` works with `claims` and `pressure_points`. The size options
  work with `transcript_search` too.
- A company with calls under two tickers (`INFY` and `INFY.NS`) counts as two
  companies, and as one when you set a size option.
- Each row holds every query word. Put OR between options: `tariff OR duty`.
- For amounts, search `tariff million OR tariff billion` first, then `tariff`
  alone for the companies that used other words.
- Many companies give an amount in their report and not on the call. Search
  the report text of all companies with `run_sql` on `filings.filing_passages`,
  50 companies at a time, with a query like the one below.

```sql
SELECT DISTINCT ON (p.ticker) p.ticker, c.company_name, p.form_type,
       p.period_end, p.text, p.source_url
FROM filings.filing_passages p
JOIN screener.companies c ON c.ticker = p.ticker
WHERE p.published_at >= DATE '2026-10-01'
  AND c.revenue_ttm * c.fx_rate_to_usd >= 10000000000
  AND p.search_tsv @@ websearch_to_tsquery('english', 'tariff')
  AND p.text ~* '\$[0-9.,]+ (million|billion).{0,100}tariff|tariff.{0,100}\$[0-9.,]+ (million|billion)'
ORDER BY p.ticker, p.published_at DESC
LIMIT 50
```

Change the word (in both conditions), the date and the revenue limit for each
question, and remove the revenue line when the user sets no size. The query
covers only companies in `screener.companies`: about 3,400 that file with the
SEC. Say so in the answer.

A result with 50 rows is not the whole list. Run the query again with
`AND p.ticker > '<last ticker>'` until a result has fewer than 50 rows.

| Tool | Purpose |
|---|---|
| `search_earnings_transcripts` (`query`, `search_target?`, `ticker?`, `company_name?`, `quarter_filter?`, `quarter_basis?`, `claim_family?`, `section?`, `detail?`, `limit?`, `offset?`, `date_from?`, `date_to?`, `all_companies?`, `rows_per_call?`, `rows_per_company?`, `min_revenue_usd?`, `min_market_cap_usd?`, `compact?`) | Lexical (not semantic) retrieval over atomic, quote-anchored earnings-call rows, plus the stored text of one call in pages (`search_target="transcript"`) and a word search over the stored text of all calls (`search_target="transcript_search"`). Tickers go in `ticker` and company names in `company_name`; pass one of the two, never both (both ignore case; a name in `ticker` is still read as a name, and the response says so). `company_filter` is the old name of `ticker` and still works, and `company` is accepted as another name for `ticker` or `company_name`. Put the company in one of these parameters, not in the query words: with no company, a `claims` or `pressure_points` query that starts with the name of a stored company returns no rows, and the `note` names the company and gives the call that searches its calls (or says that no calls of it are held). Pass `all_companies=true` only when the words are a theme and not a company (`"Target date funds"`): it searches the calls of all companies for the query words. Companies listed in India carry the NSE suffix (`RELIANCE.NS`, `TCS.NS`); a plain NSE symbol is also accepted and reported in `read_as_exchange_symbol`, but a symbol that is also a US ticker (`INFY`) selects the US listing, so pass `INFY.NS` for the NSE one. Companies listed in Switzerland carry `.SW` (`NESN.SW`, `ROP.SW`) and follow the same rules (`ROP` is Roper Technologies; Roche is `ROP.SW`); their half-year calls are Q2 and full-year calls Q4. A ticker of a company's home market (`RIO.L`, `RIO:XLON`, `6758.T`) selects the calls that are stored under its US ticker (`RIO`, `SONY`), and the `note` of the result names the ticker that was used. For a non-empty `query` with `ticker` or `company_name`, strict websearch matches rank above a loose partial-match tier of rows that hold any one query word, so lower-ranked rows may match only some terms. With no company, the search returns the rows that hold all query words; when there are none, it returns the rows that hold the most of them, and the `note` says how many of the words each row holds. With no company and very common words (`"demand"`), only the rows of the most recent calls are ranked: the `note` gives the dates of those calls and the `date_to` value that searches earlier calls; pass `ticker` or `company_name`, or more specific words, to rank the rows of all calls. Trigram fallback (rows of similar spelling) runs only when full-text search returns no rows. With no company it reads only the rows of the most recent calls; the `note` says so and gives the `date_to` value for earlier calls, and such a row can be unrelated to the query. Inspect every row for support and retry concise company-native vocabulary (`"capital expenditure"`, `"capex"`, segment names) before concluding lexical silence. For one-call notes, first use `search_target="coverage"`, choose its exact returned `latest_period`, then browse `claims` with `query=""`, that ticker + `quarter_filter`, `detail=true`, and a deliberate limit; fetch `pressure_points` with the same ticker and quarter. A `claims` or `pressure_points` result is one page of at most `limit` rows: `row_count` gives the number of matching rows (a minimum when `row_count_is_minimum` is true), and while `has_more` is true, call again with the same parameters and `offset=next_offset` (at most 1,000); no row is repeated or left out between pages. `coverage` has no next page. To read the whole call, use `search_target="transcript"` with one ticker and its exact `quarter_filter`: `section` is `qa` (default; up to 10 exchanges per page, each with the asker, the firm, the question and every answer with its speaker and role), `prepared_remarks` or `all` (turns in the order spoken, each with its whole text); while the result says `has_more`, call again with `offset=next_offset`. `date_to` (`YYYY-MM-DD`) keeps only the calls held on or before that date, for a question about a past date. Claim and pressure rows include `transcript_id`, `source_block_index`, `qa_turn_id`, and `source_link`; `source_link.source_label` names the company or ticker, fiscal period, and earnings call transcript, never the ingestion vendor. Quote only `verbatim_quote` or the stored text of a transcript page (`question`, the `text` of an answer, the `text` of a turn), never `canonical_statement`, and give the speaker's name. A transcript page returns no source URL: name the call with its ticker and fiscal period and do not invent a link. Preserve any `[…]` omission marker in `verbatim_quote` exactly; `canonical_statement` is normalized, and neither `analyst_hypothesized` nor `mgmt_declined_to_confirm` is a management assertion. For filed actuals use `search_company_filings`; for formal targets use `sec_guidance`. Full target/filter reference and workflows: `references/report-patterns/earnings-intelligence.md`. |

For full results, place the row's provided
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

- For full earnings results, narrow by ticker, exact fiscal quarter, target, family, and
  (for claims) section. `claims` and `pressure_points` results come in
  pages: while the result says `has_more`, call again with the same
  parameters and `offset=next_offset`. `row_count` gives the number of
  matching rows (a minimum when `row_count_is_minimum` is true). For a
  trend, a count or a comparison, omit `rows_per_call` and read every page. To read the whole text of one call, use
  `search_target="transcript"` and read the next page with
  `offset=next_offset` while the result says `has_more`. `run_sql` cannot
  read earnings calls: never query them in the gated `transcripts` schema.

#### Earnings target/filter quick reference

The table describes full results. With `compact=true`, a page ends sooner
when necessary to keep quotes or transcript exchanges intact.

| Target | Use and applicable arguments |
|---|---|
| `claims` | Lexical search or empty browse; company, exact quarter, family (primary or secondary), claims-only section, detail, limit |
| `pressure_points` | Lexical search or empty browse; company, exact quarter, linked family, detail, limit. `section` is ignored because these rows are Q&A |
| `coverage` | Company inventory and limit; query, quarter, family, section, and detail do not narrow it |
| `transcript` | The stored text of one call, in pages. Needs one company (`ticker` or `company_name`) and the exact `quarter_filter`. `section` is `qa` (default), `prepared_remarks` or `all`; `offset` selects the page. Query, family, detail, and limit are ignored |
| `transcript_search` | Words in the stored text of calls. Needs `query`; each row is one turn (`text`, `speaker`, `role`, `firm`) that holds every query word, newest call first. A long turn comes as exact excerpts around the words (`is_excerpt` true, `[…]` where text is left out). Use double quotes for a phrase and `OR` between options. One company, several, or none for all; exact quarter, `section`, `date_from`, `date_to`, limit, `offset`. For the text around a turn, read that call with `transcript` |

`date_to` (`YYYY-MM-DD`) applies to `claims`, `pressure_points`, and
`coverage`: they use only the calls held on or before that date, and a stored
call with no call date is left out (the note gives the count). `transcript`
does not return a call held after the date or a call with no call date; its
error lists the calls held by the date. `date_from` keeps the calls held on
or after its date in the same way; pass both for a date range.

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
