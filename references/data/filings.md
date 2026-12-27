# Company reports

[company-search.md](company-search.md) says how to call `search` and `fetch`,
and how to read and cite a result. This page says which reports FactIQ has, how
to find a figure or a passage in them, and what to check before you use it.

## Companies and reports

| Companies | Ticker | Reports |
|---|---|---|
| That file with the SEC | `MSFT` | 10-K, 10-Q and 8-K. For foreign companies 20-F, 40-F and 6-K. For companies that went public recently also the registration statement (S-1 or F-1) and the final prospectus (424B4 or 424B1) |
| Listed in Germany, the UK, France or Switzerland | `SAP.DE`, `ULVR.L`, `MC.PA`, `NESN.SW` | Annual, half-year and quarterly reports |
| Listed in India (Nifty 500) | `RELIANCE.NS` | Quarterly results, annual reports and investor presentations. The results of the fourth quarter hold the audited full year |
| Listed in Japan | `7203.T` | Securities reports, and the results releases of the first and the third quarter |
| Listed in South Korea | `005930.KS` | Annual, half-year and quarterly reports |

- A full company name works too. The heading of each part of a result names the
  company that was read.
- One ticker can name a different company in each market. `ENR` is Energizer in
  the US, and `ENR.DE` is Siemens Energy. `ROP` is Roper Technologies, and
  `ROP.SW` is Roche. The first lines of a result name the other companies that
  the same name fits, with the ticker that finds them.
- `sources=["documents", "filings"]` lists the stored reports of a company with
  their dates and links.
- When a company is not stored, do not use the values of a company with a
  similar ticker.

## Figures

```
search(companies=["MU"], figures=["revenue", "capital expenditures"], fiscal_period="2026Q3 to 2027Q1")
```

Each line is one measure:

```
- Revenue [Revenue] | USD million | quarterly: Q1 FY2027 (calendar Q4 2026) 63,613 [1]; Q4 FY2026 54,229* [2]; Q3 FY2026 41,456 [3] || annual: FY2026 133,188 [2]
```

- The first name is the name in the company's reports. The name in brackets is
  the standard name. It tells apart two lines with the same first name. Check
  that the line measures what the question asks.
- A name after a dash is one part of the company: "Revenue — NAND". Do not add
  it to the total.
- `[2]` is the number of the source. `*` means that FactIQ computed the value.
- `(159,000 before 2026-02-12)` after a value is the value in the reports before
  that day. Say which of the two you use.
- "+12 not printed, 2020-09 to 2023-09" means that more values are stored. Ask
  for them with a period.
- Names in common use work, such as "turnover" for revenue. When no line fits,
  the result names the nearest stored names. Search again with one of them.
- `metric_class` keeps one kind of figure: `financial` for the financial
  statements, `segment`, `kpi` for the operating measures of the company, or
  `guidance`. Some companies also have `geography`, `product`, `apm` for
  adjusted figures, and `offering_terms` for the price, the shares and the
  proceeds of an IPO.
- For all stored figures of a company, search with the company alone and
  `sources=["figures"]`, and go on with the `offset` that the result gives. Do
  this before you say that a breakdown is not held.

### Signs

- Figures from reports to the SEC, and from reports in Japan and South Korea, have
  the sign of the tag in the report. It can differ from the page: share
  repurchases printed as (94,949) are 94,949.
- Figures read from the pages of reports in Germany, the UK, France and
  Switzerland have the sign of what their name says: a liability printed as
  (5,423) is 5,423, and a loss printed as (3.2) is -3.2.
- Figures from India have the sign of the page. Only an amount paid out, such as
  interest, dividends or tax, is positive.
- One line can still mix the two signs for the same kind of amount. When the
  direction matters and the name does not say it, open the report.

## Periods

- For most companies FactIQ names a fiscal year after the calendar year in which
  it ends. For a year that ends on 31 March, fiscal 2027 runs from 1 April 2026
  to 31 March 2027. Many Japanese companies call that year "FY2026".
- Some companies whose year ends in January or early February name it after the
  year before, and FactIQ does the same. Target's year to 31 January 2026 is
  FY2025 (so at Home Depot, Lowe's and Macy's); Walmart's year to the same day is
  FY2026. Take the name of the year from a result, and give the dates with the
  value.
- A quarter that the user names with a year ("Q3 2022") is the calendar quarter
  of that name: `calendar_period="2022Q3"`. Use `fiscal_period="2022Q3"` when
  the words name the fiscal quarter ("fiscal Q3 2022", "FY22 Q3"), or when the
  label comes from a FactIQ result.
- A fiscal quarter belongs to the calendar quarter that holds most of its days.
  When the two names differ, a line gives the calendar name once, in brackets:
  `Q1 FY2027 (calendar Q4 2026)`. It moves with the fiscal quarter for the values
  after it, so Q4 FY2026 on this line is calendar Q3 2026.
- Most annual reports print the full year and not the fourth quarter. Many
  quarterly reports print cash flows only for the year to date. FactIQ computes
  such a quarter from the longer period and marks it with `*`. Say in the answer
  that the value is computed. The earnings release of that time can print
  another figure, when the company moved amounts between lines in its last
  quarter. Open the release before you say what the company first reported.

## What was known on a day

`as_of="2022-10-20"` uses only what was published by that day: the figures as
the reports of that time printed them, and the texts up to that day. Use it for
a question about the past, because a later report can restate a figure.

- The result says how many documents and values it leaves out. Name what is left
  out. Do not put the value of today in its place.
- A report is left out when FactIQ does not know whether it was public by that
  day.
- Before you use a value with `*`, check that the quarters add up to the year.

## Guidance

`metric_class="guidance"` gives the targets that a company printed in its
reports and earnings releases.

- The low end and the high end of a range are two lines. A target of one number
  has the same value on both.
- The period of a value is the period that the target is for. Its source is the
  report that gave the target.
- A name that ends in brackets, such as "(Adjusted (non-GAAP))" or "(Constant
  currency)", is on another basis than the plain name. Do not mix the two.
- For a company listed in Japan the lines are its own forecast for the fiscal
  year and, where it gives one, for the first half. FactIQ reads them from the
  results releases of the first and the third quarter. It does not have the
  first forecast of a year, which stands in the release for the year before. It
  also does not have the notices between two releases, and no forecasts of
  dividends, segments or the parent company alone. Say so when you show how a
  forecast changed.
- What management said about its outlook on a call: [calls.md](calls.md).

## The words of a report

```
search(query="price swaps volume weighted average price", companies=["DVN"], sources=["filings"], section="part1_item1_notes", newest_first=true)
```

- `document_type` takes a form (`10-K`, `10-Q`, `8-K`, `20-F`, `40-F`, `6-K`) or a
  type (`annual`, `quarterly`, `half_year`, `presentation`, `prospectus`).
- `section` keeps one part of an SEC filing:

| `section` | Part |
|---|---|
| `item_1`, `item_1a`, `item_7` | 10-K: business, risk factors, discussion by management |
| `item_5_market` | 10-K: dividends and share repurchases |
| `item_8_notes`, `part1_item1_notes` | Notes to the financial statements of a 10-K and of a 10-Q |
| `part1_item2` | 10-Q: discussion by management |
| `item_4`, `item_5` | 20-F: the company, operating and financial review |
| `whole_report` | 20-F without an Item 5: the whole report |
| `ex_99_1`, `ex_99_other` | 8-K: the press release, and the other exhibits |
| `main_document`, `exhibits` | 6-K or 40-F: the form itself, and its exhibits |
| `prospectus` | Final prospectus of an IPO (424B4 or 424B1) |

- A foreign company files a 6-K where a US company files a 10-Q or an 8-K. A
  Canadian company files a 40-F as its annual report. The results and the
  discussion by management are exhibits of these forms.
- The reports of companies listed in Germany, the UK, France, Switzerland and
  India are PDF files. They have no sections. The heading of a passage gives the
  page of the file, which is often not the number printed on the page.
- The reports of companies listed in Japan and South Korea have a text since
  2024, in Japanese or Korean. Only words of that language find it:
  `query="価格改定 メキシコ"` (price revision, Mexico), `query="가격 인상"` (price
  increase). Their figures have English names.
- `search` compares words, not meanings. Try the words that the company uses,
  and a synonym, before you say that a report does not mention a topic.

## Changes in risk factors, and officers

Both are for companies that file with the SEC, and come only when `sources`
names them.

- `sources=["risk_changes"]` gives what changed in the risk factors from one
  annual report to the next, and the changes that a quarterly report states.
  `query` keeps a topic, and `document_type="10-K"` the annual reports. The first
  lines name the reports without an entry, and why. Such a report is not shown to
  be unchanged. For all risk factors of a 10-K use `section="item_1a"`.
- `sources=["officers"]` gives the officers and directors in office, from the
  last annual report or prospectus with the later changes, and the list of the
  changes that the company reported in an 8-K, newest first, also older ones.
  Use it for "who is the CFO" and "when did the CEO change".
  The list is of today. For a day in the past only the changes up to it come.
  Directors elected at an annual meeting are not in these 8-Ks, and a foreign
  company that files a 20-F files no 8-K.

## Indian investor presentations

`document_type="presentation"` keeps the slides that companies listed in India
filed with their exchange:

```
search(query="gross NPA ratio", companies=["CANBK.NS"], document_type="presentation")
```

- The heading of each passage gives the page of the PDF. Cite the PDF and the
  page. One presentation can show several periods.
- The figures that FactIQ read from the slides are not in the figures of
  `search`. Read them with `run_sql`, for example `metric_code =
  'gross_non_performing_assets'` in `filings.in_presentation_observations`. See
  "Indian investor presentations" in [sql-guide.md](sql-guide.md). A value stands
  as printed: INR with `scale` 7 means crore. Check `distinct_value_count`
  before you use an amount that differs between presentations.

## Reviewed UK and French disclosures

For some UK and French reports FactIQ has short summaries by a model with the
original passages. Read them with `run_sql`: see "Reviewed disclosures in
`filings`" in [sql-guide.md](sql-guide.md). Quote the passage, not the summary.
A missing summary does not show that the report says nothing.

## When a figure is not found

- "NOT HELD" names the figure or company, and the nearest stored names. Try one
  of them, or one word of the figure.
- A figure that FactIQ does not have can still have been published. Say that
  FactIQ does not have it, not that the company did not report it.
- For one question about many companies use `run_sql` on the `filings` schema
  ([schemas.md](schemas.md)) or the [company screener](sql-guide.md).
