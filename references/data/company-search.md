# Companies: `search` and `fetch`

`search` looks in the stored figures, filings, earnings calls and interviews of
companies at the same time, and needs no other call before it. `fetch` opens one
document of a result.

`search_company_filings` and `search_earnings_transcripts` are two older tools
for the same data. Newer tool lists do not have them, and calls to them still
work. When your tool list has these two and no `search`, it is an old list: use
them, and ask the user to reconnect FactIQ to get the new one.

## One question, one call

Put the topic in `query` and all companies of the question in `companies`: up to
10 names or tickers. To a ticker outside the US add its market: `MRK.DE`. The
result has a part for each company.

```
search(query="capital spending on data centers", companies=["MSFT", "GOOGL", "AMZN"])
```

| To get | Set |
|---|---|
| Named figures | `figures=["net sales", "capex"]`. A segment or product can be part of a name |
| One kind of figure | `metric_class`: `financial`, `segment`, `kpi` or `guidance` |
| Some sources only | `sources`: `figures`, `filings`, `calls`, `interviews`, `official` |
| Figures beside a filter on the texts | `sources=["figures", "filings"]` with `report_type="annual"`. The filters `report_type`, `section`, `claim_family` and `person` do not limit figures. Without `sources` they can leave the figures out |
| The list of stored reports and calls | `sources=["documents"]`, with `filings`, `calls` or `interviews` for one kind |
| The questions that analysts pressed on, and how management answered | `sources=["pressure_points"]` |
| The changes of the risk factors between SEC reports | `sources=["risk_changes"]` |
| The officers and directors of a company that files with the SEC, and their changes | `sources=["officers"]` |
| A period | `calendar_period="2026Q3"`, or `fiscal_period="2026Q3"` for the company's own quarter. `2021Q1 to 2023Q4` is a range |
| What was public on a day | `as_of="2025-06-30"` |
| Texts of some days only | `date_from="2026-01-01"`, `date_to="2026-06-30"`: the day of publication. They do not limit figures. For a report whose day is not known, `date_from` compares the end of its period |
| Investor presentations of Indian companies | `report_type="presentation"` |
| The final prospectus of an IPO in the US (424B4 or 424B1) | `report_type="prospectus"` |
| Answers to analysts | `section="qa"` |
| One speaker | `person="Colette Kress"` |
| A central bank or government office | `institution="Federal Reserve"` |
| The newest first | `newest_first=true` |
| More passages | `max_characters`, up to 45,000. The default for one company is 20,000 |
| The next figures, passages, statements or entries | The same search for one kind only (`sources=["figures"]`, `["filings"]`, `["calls", "interviews"]` or `["pressure_points"]`) with the `offset` that the result gives |
| The main figures and the newest statements | `companies` alone, with no `query` |

`pressure_points`, `risk_changes` and `officers` come only when `sources` names
them, for up to 10 companies that you name. Each is a part of its own in the
result, so it can stand beside others: `sources=["calls", "pressure_points"]`.

The top of a result says what was read from the question. When it read a name or
a period in another way than you meant, set the parameter.

## Read a result

- **Figures** stand in a table with the unit in each row. The number in brackets
  after a value is the number of its source. The list of sources with links is
  at the end. A value with `*` was computed by FactIQ from reported figures.
  Say so when you use it.
- **Statements** from calls and interviews have a short form and then the exact
  words in quotation marks. Quote only the words in quotation marks.
- **Text** passages are the words of the document. You can quote them. For a
  part of an earnings call, name the speaker.
- **NOT HELD** and similar lines name what FactIQ does not have. Say so in the
  answer. Do not fill the gap with the figure of another company or period.
- A result says when more figures, values, passages or statements are stored and
  which parameter gives them.

## Cite

Use the link that stands with a source, a statement or a passage. A call has one
link, at its first text or at one of its quotes. It opens that quote with the
words around it, or the page of the whole call. Never build a link from an id.

## Open a document

Each passage has an id such as `48211.17`. `fetch(id="48211.17")` reads the
document from there. `fetch(id="48211")` reads it from the start. When the text
continues, the result gives the id to read on.

Most earnings calls are longer than one result. For a whole call, read on until
no id is given. Do not present one part as the complete call.

## Which companies say something

Without `companies`, and with no company named in `query`, the result is a list of
the companies whose texts hold the words, with their number and one passage for
each. `list_companies=true` gives this list also when `query` names a company.

```
search(must_have=["tariff", "price increase"], sources=["calls"], date_from="2026-10-01", min_revenue_usd=1e9)
```

- Set a period, and `sources` where you can. A list over all years can take too
  long. The result then says that the list was not made.
- `must_have` (up to 8 words or phrases) keeps companies with a text that has
  all of them. Use it when the number of companies matters. Without it,
  companies with more words of `query` come first.
- `countries=["IN"]` keeps the companies of a country. Names work too:
  `["Germany", "FR"]`, `["Europe"]`, `["EU"]`. `["not US"]` leaves a country out.
  The country is often that of the registered office: Medtronic is Irish.
- `OR` in capital letters means one of the parts beside it, in `query` and in a
  value of `must_have`: `query='"low income" OR "lower income"'`. A text needs
  all words of its part, so keep each part short.
- A phrase counts only with its small first or last word: "trading down",
  "cyberattack on". Leave out one that does not matter: "supplier", not "at a
  supplier".
- The lines above the list say what the number counts: the words that were used,
  a word that no text has, the days of the texts, and a source that was not read
  in full. Give these limits with the number.
- `limit` goes up to 50. Use `offset` for the next rows.
- A match shows that the words are in the text, not what the company meant. Read
  the passage before you count a company as a yes.

For a list by numbers, such as revenue growth or valuation, use the
[company screener](sql-guide.md) with `run_sql`. Share prices are in
`get_market_data`.

More on the figures and the text of reports: [filings.md](filings.md). More on
earnings calls: [calls.md](calls.md).
