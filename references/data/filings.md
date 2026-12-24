# Company reports

## Reviewed UK and French disclosures

For selected UK and French reports, `search_target="findings"` returns
model-reviewed summaries and the original supporting passages. Coverage lists
counts by company. Use `query` for a topic or kind such as `guidance`, `risk`,
`driver`, `operating_metric`, `segment` or `accounting_note`. For example, use
`company="RMS.PA"`, `search_target="findings"`, `query="sales"`.
Use `compact=true` to omit passage text and keep citations. The report filters
and `as_of` apply as for filing_text. A missing result cannot rule out a disclosure. Use
`offset=next_offset` for more results. Quote the linked passage text and
attribute the summary to the reader. For comparisons across companies,
see the `filings` tables in `references/data/sql-guide.md`.

## Indian investor presentations

For slides filed on NSE or BSE, use `search_company_filings` with
`company="CANBK.NS"` and `report_type="presentation"`. Keep that report type
for each of these searches.

- Find measures with `search_target="metrics"` and `query="non performing"`.
- Get cited figures with `search_target="facts"` and
  `concept="gross_non_performing_assets"`. Use the returned `metric_code` as
  `concept`. For wording, use `search_target="filing_text"` with a query.
- Use `date_from` and `date_to` for figure period ends. To select the deck's
  fiscal quarter use `fiscal_year=2026`, `fiscal_period="Q4"` and
  `quarter_basis="fiscal"`. With `as_of`, only presentations published by
  that date count. A presentation can report several periods.
- Read `value` in the printed denomination. INR with `scale=7` means crore.
  Cite the PDF and page. Repeated identical disclosures count once.
  Check `distinct_value_count` before using differing amounts. Keep separate
  segments and scopes distinct. The normal statement search excludes decks.

## Filing searches

| Tool | Purpose |
|---|---|
| `search_company_filings` (`company`, `country?`, `query?`, `concept?`, `concept_id?`, `search_target?`, `report_type?`, `fiscal_year?`, `fiscal_period?`, `quarter_basis?`, `metric_class?`, `segment?`, `date_from?`, `date_to?`, `format?`, `limit?`, `offset?`, `section?`, `as_of?`, `compact?`) | The central tool for company filings. Deterministic (no model) search over the structured facts and report metadata in one company's filed reports, for every company FactIQ covers: US SEC filers (10-K, 10-Q, 8-K, plus 20-F/40-F/6-K for foreign filers, and for companies that went public recently the S-1/F-1 registration statement and the 424B4 or 424B1 final prospectus) and companies listed in Germany (annual, half-year, Q1, and Q3 reports, values in EUR — e.g. `company="BAS"` for BASF SE), the UK (`ULVR` for Unilever plc), France (`MC.PA` for LVMH), Switzerland (`NESN` for Nestlé), and India (the Nifty 500 companies from their NSE quarterly results, annual reports and investor presentations — `RELIANCE` for Reliance Industries; an Indian company's Q4 results hold its audited full year). Use an exact ticker; a share-class sibling (GOOGL for GOOG) resolves to the same filer; a German, UK, French, or Swiss company resolves by its local ticker, full name, or LEI, and carries its exchange suffix (MC.PA, BA.L, ROP.SW) when the bare symbol also belongs to a US filer; an Indian company resolves by its NSE symbol (RELIANCE, M&M), the same symbol with `.NS`, its BSE scrip code, or its full name; an ambiguous name comes back with `possible_matches`. A company name is also found when it differs from the stored name only in its legal form (`Schneider Electric SE` finds Schneider Electric), and `match_note` names the stored company. A ticker can name a different company in each market (`ENR` is Energizer in the US and Siemens Energy in Germany): set `country` (`US`, `DE`, `GB`, `FR`, `CH`, `IN`, `JP`, `KR`) to get only the company listed in that market (`company="SU"` with `country="FR"` is Schneider Electric). Without `country`, a ticker that two markets store without a suffix returns an error that names the `country` value of each company, and a bare ticker answered with a US company carries a `market_note` that names the company and the market. A ticker with its exchange suffix (`RIO.L`, `SAP.DE`, `7203.T`) or with a market code after a colon (`RIO:XLON`, `RIO:LSE`) names one listing, and `ticker_note` says how the form was read. Start with `search_target="coverage"` to see which report types, periods, and metric classes exist. Then set `concept` to one metric name (`"revenue"`, `"net income"`, or another name in common use such as `"turnover"` or `"cash from financing"`) to get that concept's values across periods, or use `search_target="metrics"` to list stored concepts and `"facts"` for reported values. `concept_note` names the stored figure that was selected; check it. `query` is a lexical text search across concept names, source labels, aliases, and segment names; narrow with `metric_class` (`financial`, `ifrs`, `segment`, `geography`, `product`, `kpi`, `apm`, `guidance`, `offering_terms` for the IPO price, shares offered and proceeds), `segment`, `report_type` (`annual`, `quarterly`, `half_year`, `10-K`, `10-Q`; `424B4` with `search_target="commentary"` reads only a final IPO prospectus), `fiscal_year` + `fiscal_period` (`2025`, `Q3`), or `date_from`/`date_to`. A year with a quarter (`2022`, `Q3`) is read as the calendar quarter of that name: pass the year and the quarter as the user named them, and do not convert them to the company's fiscal labels. For a company whose fiscal year does not end in December (Apple, Microsoft, Nvidia) the result is the company quarter that covers most of that calendar quarter, and `quarter_reading` and `period_note` name it. Set `quarter_basis="fiscal"` only when the user's words name the company's fiscal quarter ("fiscal Q3 2022", "FY22 Q3") or when the year and quarter come from a FactIQ result, such as the coverage listing. A calendar quarter that has not ended, or that the company has not reported yet, is read as the fiscal quarter, and the note says so. `fiscal_year` alone or with `FY` is the company's fiscal year. Each value's `period_names` gives the fiscal period it covers and its calendar quarter; state the period dates with the value. When a `concept` name finds no stored concept, the error lists the company's concepts whose names share words with it under `concepts_sharing_words`; when a concept has no value under the filters, the note lists the concepts that do and the periods the concept holds. To select one listed concept, call again with its `concept_id`; a listed concept can measure something else, so check its name first. When the error says a ticker is not stored, retry with the company's name or SEC CIK; if that finds nothing, the company's filings are not in FactIQ, so never use the values of a company with a similar ticker. When no stored company matches, the error text names the company lists that are stored, and `possible_matches` holds the stored names with the same words as the input or with the input inside them, not names that only look similar. A ticker the company had before a rename still finds it, and `company_note` says so. `search_target="officers"` (US SEC filers) returns the people in office now — chief executive, chief financial officer, chief accounting officer, other executive officers, and directors — and the appointments and departures the company reported in Form 8-K (Item 5.02), newest first. Each current line gives the title, an `is_interim` mark, the start date when a report gave one, and whether the line comes from the last annual report or from a later 8-K; each change gives its effective date, a `verbatim_quote`, and the `source_url` of the 8-K. One person can hold two positions (an interim chief executive who stays chief financial officer has two lines). `officer_coverage` gives the date of the annual list and the dates of the 8-Ks read; read the result's `note` for what the list does not hold (directors elected at an annual meeting, foreign filers that file no 8-K). Use this for "who is the CEO/CFO of X" and "when did X change its CEO" instead of your own memory, which can be out of date. `search_target="filing_text"` with a `query` returns passages of the filing text itself, as filed. It covers US SEC filers and the PDF reports of companies listed in Germany, the UK, France, Switzerland and India. Use it for the exact words of a filing, for text outside MD&A (10-K Item 1, 20-F Item 4, the risk factors, the notes to the financial statements, 10-K Item 5), and when `commentary` returns no rows. A passage matches when it holds any word of the query; a passage that holds every word ranks first, and a phrase in double quotes must appear as a phrase. `section` keeps one section: `item_1` (10-K Item 1, business), `item_1a` (10-K Item 1A, risk factors), `item_5_market` (10-K Item 5: the market for the shares, dividends and share repurchases), `item_7` (10-K Item 7, MD&A), `item_8_notes` (the notes to the financial statements of a 10-K), `part1_item1_notes` (the notes to the financial statements of a 10-Q), `part1_item2` (10-Q Part I Item 2, MD&A), `item_4` (20-F Item 4, information on the company: business, operations and properties), `item_5` (20-F Item 5, operating and financial review), `ex_99_1` (8-K press release exhibits), `main_document` (the form's own document of a 6-K or 40-F) or `exhibits` (the exhibits of a 6-K or 40-F); with another search target `section` gives an error. A foreign company files a 6-K where a US company files a 10-Q or an 8-K, and a Canadian company files a 40-F as its annual report: the quarterly results, the press release, the annual information form and the annual MD&A are exhibits of these forms, and a passage of an exhibit has `note_title`, the type of the exhibit and the description the company gave it. For `filing_text`, `report_type="annual"` also keeps 40-F text and `report_type="current"` also keeps 6-K text. A passage of a note also has `note_title`, the title the company gave the note ("Derivatives", "Income Taxes"). Search the notes for a table or a sentence that a filing prints only there (hedged volumes, the terms of a loan, a tax policy, a legal matter): MD&A often only points to the note ("see Note 13"). When a search with no filter returns passages of other years first, add `fiscal_year` and `report_type`, or the note `section`. The notes and 10-K Item 5 are stored for reports filed since November 2023. A call returns at most 10 passages. Each passage has `text`, the words of the filing, which you can quote, and its filing has `source_url`. `sections_searched` names the sections that were searched, and `stored_text` gives the number of the company's filings whose text is stored, with the first and the last filing date. For a company listed in Germany, the UK, France, Switzerland or India the text is the pages of its PDF reports: each passage gives its page and a `page_url` that opens the report at that page, the reports have no sections (`section` gives a note that says so; call again without it), `report_type` keeps one kind of report (`annual`, `half_year`, `q1`, `q3` or `quarterly`) and `fiscal_period` takes `FY`, `Q1`, `H1` or `Q3`. A company that has both kinds of text (for example a UK, German or Swiss company that also files a 20-F with the SEC) gets passages of both in one list, an SEC passage and a report passage in turn, and `stored_text.pdf_reports` gives the number of its stored PDF reports and their dates. For such a company `section` or an SEC form in `report_type` (`20-F`) keeps the SEC text only and `report_type="half_year"` keeps the report pages only; the `note` says which text was not searched and why. Filing text is not stored for companies listed in Japan or South Korea. A company with no stored text gets a result that says so in its `note` (`no_stored_text`, or `no_sec_filer` for a company that is not an SEC filer and has no stored report pages): no rows then does not mean that the filings do not mention the topic. `as_of` (a date, `YYYY-MM-DD`) with `facts` or `metrics` returns the figures of a US SEC filer as its reports stood on that date: each fact is the value printed in the latest stored report published on or before the date, `reported_in` names that report, and nothing from a later report is returned. Use it when the question is about what was known on a past date, because a later report can restate an earlier figure (`company="ZTS"`, `concept="revenue"`, `fiscal_year=2023`, `fiscal_period="Q1"`, `quarter_basis="fiscal"`, `as_of="2023-06-30"` returns the revenue of that quarter from the 10-Q published on 2023-05-04, not from the 10-Q of a year later that prints the quarter again). The `as_of` field of the result gives `date`, `applied`, `values_checked` and `values_returned`. A figure with no printed copy by the date is left out and listed in `as_of.left_out` with its `reason`: `computed_not_printed` (no report prints the value, and it could not be computed from the reports of the date: `not_computed` says why), `no_report_by_date`, `later_report_only` or `copy_not_matched`; `as_of.left_out_reasons` explains each. A tagged (XBRL) figure and a company operating metric (KPI) are looked up in earlier reports. Any other figure is returned only when the report it is served from was published on or before the date, or when it is a quarter of the whole company that a report of the date prints, or that FactIQ computes from those reports; otherwise it is left out as `later_report_only`, also when an earlier report printed it. Name the figures that were left out, and do not put the value stored today in their place. When the reports of one date print two values that are not one figure at two roundings, the result holds both, with `as_of_note`: give both and do not pick one. With `metrics`, the listing counts the periods that ended on or before the date; call `facts` with the same `as_of` for the values. `guidance_target` and `guidance_issue` then read only the guidance issued on or before the date. Indian presentation searches filter by publication date. For other non-SEC figures `as_of.applied` is false and the result holds the values stored today: use `reported_in.published_at` of each fact. For `coverage`, `filings`, `findings` and `filing_text`, `as_of` limits results to reports published by that date. The other targets reject `as_of`. With or without `as_of`, a fact whose value differs from the value of the first stored report that printed it has `first_reported` (`published_at`, and `value` with `form_type`, or `values` when the reports of that first date print different values; a `note` when the comparison is not certain): `value` is the figure of the latest report and `first_reported` the figure of the first one, so say which of the two you use. Only tagged (XBRL) figures of SEC reports have it. `revision_note`, when a fact has it, gives the last change in words; a fact can have one of the two fields without the other. Every result is a tree: company → metric class → concept → series → period. A call with no `format` gets `format="pretty"`: `rendered_tree`, a rendered text tree that ends with a "Source documents" list of `- <document label>: <URL>` lines. With `format="json"`, the result is the whole tree, and filing/fact nodes retain the report URL and add a standardized `source_link`; exact-ticker metrics/facts misses may fall back to standardized statements with no filing evidence. When a company reports the same concept twice in one filing, the second copy is labeled "Reported line 2" — never add it to the first. A result holds at most `limit` rows (max 50; a `filing_text` result at most 10 passages). When a `facts`, `metrics`, `filings`, `commentary`, `risk_changes`, `findings` or `filing_text` result has `has_more` true, call the tool again with the same parameters and `offset` set to its `next_offset`, and repeat until `has_more` is false; the rows have one fixed order, so the calls neither repeat nor skip a row. `coverage` and `officers` return an error when `offset` is above 0. Every `metrics` result carries `series_counts`: the classes and breakdown axes this company has, with the number of stored series in each. `series_counts` covers the whole company and ignores the filters of the call, so read it before you say that a class or a breakdown is not held. For joins or aggregations across companies over the same archive, use `run_sql` on the `filings` schema (tables in `references/data/schemas.md`). |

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

Many figures have a place in their report. In the text form the line of the
figure then has a # part, such as `#page=12`. Add it to the address of the same
report in the "Source documents" list, and the link opens the report at the
figure. When a report has two addresses there, use the first address, not that
of the .zip file. For Nestlé's revenue in the first half of 2026:

- the line: `2026-01-01 to 2026-06-30: 43,109,000,000 CHF … · #page=12`
- the link: `https://www.nestle.com/sites/default/files/2026-07/half-year-report-2026-en.pdf#page=12`

Do not add a # part to the address of another report, and do not make one up.
In `format="json"` the `source_url` of the figure has the # part already, and
`source_precision` is `page` or `element` (the figure itself). A PDF opens at
the page of the file, which is often not the number printed on the page. When
a figure has no # part, the link opens the whole report. A quarter that FactIQ
computed has none.

A UK or French annual report that was filed as a .zip file has the link of a
page that shows the report, when there is one. `source_package_url` is then
the address of the file. `source_url_note` says when a link only downloads a
file.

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
- A report whose publish date is not known has no `published_at`. `public_by`,
  when given, is a day by which the report was public: it was published on that
  day or earlier. With `as_of`, such a report is included when `public_by` is on
  or before the date, and `as_of.undated_reports_included` counts them.
  `as_of.undated_reports_left_out` counts the reports that were left out because
  FactIQ cannot tell whether they were public by the date.
- `complete_name`, on a figure and on a `metrics` row, is given when another
  figure of the company has the same name. The words in brackets tell them apart.
  On a tagged figure they are the words of its XBRL tag: Microsoft has
  `Net income [Net Income Loss]`, its net income, and
  `Net income [Business Acquisitions Pro Forma Net Income Loss]`. On a figure of
  an earnings release they are words of the release, such as the heading over the
  figure or the total that it adjusts: AMD has
  `Accounts payable [Current liabilities]`, the balance, and
  `Accounts payable [Changes in operating assets and liabilities]`, the change in
  the period. The field holds only the words in brackets when a row shown has
  another label than the stored name of the figure. Only US SEC filers have it,
  and some shared names have none.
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

## Quarters that no report prints

Most annual reports give the full year and not the fourth quarter. Many
quarterly reports give cash flows only for the year to date. FactIQ computes
such a quarter from the longer period. The line of the figure then says
`computed` and gives the rule, such as "full year minus first nine months"
(`computed_from` in `format="json"`). Say in the answer that the value is
computed.

With `as_of`, FactIQ computes the quarter from the figures that the reports of
that time print. The result gives each of these figures with its period, value,
report and publication date: cite those reports. For example, `company="COST"`,
`concept="depreciation and amortization"`, `date_from="2022-08-28"`,
`date_to="2022-08-28"` and `as_of="2022-10-20"` give 594 million USD for
Costco's quarter to 28 August 2022. That is 1,900 million for the year (10-K of
5 October 2022) less 1,306 million for the first nine months (10-Q of 2 June
2022).

The quarter stays in `as_of.left_out` when one of its figures was not published
by the date, or when the figures are not on one basis, for example when the
company sold a business and restated the year without it. `not_computed` then
gives the reason.

A quarter that only a later report prints is computed in the same way, for
example a fourth quarter that the company first printed in its earnings release
one year later. Bank of America's net income for the fourth quarter of 2024 is
6,665 million USD with `as_of="2025-03-01"`: 27,132 million for the year less
6,674, 6,897 and 6,896 million. Without a date limit it is 6,806 million, the
figure of the later release. When the later report prints the quarter of a
segment, or a figure that does not add up over the year, such as earnings per
share, the quarter is left out.

The company's earnings release of that time can print another figure than the
computed one, when the company moved amounts between lines in its last quarter.
When FactIQ has read that release, the `note` of the quarter (`evidence_note` in
`format="json"`) gives its date and link: open it before you say what the
company first reported for the quarter.

## Passage search

When the tool offers `compact`, set it to true for `filing_text` to read
exact excerpts around the query terms. A passage can start or end outside
the excerpt. The excerpt of a long passage is the part with the query words
and, where possible, the numbers. For the entire passage repeat the same search with its
`passage_offset` as `offset`, `limit=1` and `compact=false`. Check that the filing, section and
passage number still match. Preserve the date and URL with each citation. For a series of facts use the
period and concept filters and follow `next_offset`. A compact page holds up to
about 16,000 characters; pass a lower `limit` for a shorter page.

### Repeated passages

A compact page of filing text shows different passages. When a company prints
the same table or nearly the same paragraph in several reports, and a copy has
no number that the shown passage does not have, the page shows one of them and
lists the others in `repeated_passages.passages`. The next different passages
fill the free places. Each entry of the list has:

- `passage_offset`: where the copy is. To read it, use the same parameters with
  `offset=passage_offset`, `limit=1` and `compact=false`.
- `same_numbers_as`: the `passage_offset` of the passage shown in its place.
- `form_type`, `filing_date` and `period_end` of the report that holds the copy.
- `other_words`: words that only the copy has. `only_in_shown`: words and
  numbers that only the shown passage has. Read both before you say that two
  reports make the same statement: one word such as "not" changes the meaning.
  When both are absent, the two texts have the same words and numbers.

`result_count` and `next_offset` count the copies too, so `result_count` can be
higher than `limit`. Continue with `offset=next_offset`.

## When a search finds nothing

When the search finds no figure of that name, no row, or nothing that holds all
the words of the query, `stored_documents_note` (in an error, the end of the
text) says how to go on:

- how to look for the figure under another name, for example with
  `search_target="metrics"` and one word of the figure;
- which kinds of report of the company FactIQ has read, and the date of the
  newest one when it is known;
- which kinds of document are not stored, such as presentations that only the
  company's website has.

When the company itself is not stored, the answer also says whether FactIQ has
earnings calls of it, and names the stored companies whose name begins with the
same word.

A figure that FactIQ does not have can still have been published. Say that
FactIQ does not have it, not that the company did not report it.
