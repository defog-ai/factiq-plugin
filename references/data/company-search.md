# Companies: `search` and `fetch`

`search` looks in the stored figures, filings, earnings calls and interviews of
companies at the same time, and needs no other call before it. It also has what
people, central banks and governments said, also when no company is part of the
question. `fetch` opens one document of a result.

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
| What analysts pressed on in calls, and how management answered | `sources=["pressure_points"]` |
| Changes of the risk factors from report to report | `sources=["risk_changes"]` |
| Officers and directors, and their changes | `sources=["officers"]` |
| Figures beside a filter on the texts | `sources=["figures", "filings"]` with `document_type="annual"`. The filters `document_type`, `section`, `claim_family`, `person` and `publisher` do not limit figures. Without `sources` they can leave the figures out |
| The list of stored reports and calls | `sources=["documents"]`, with `filings`, `calls` or `interviews` for one kind |
| A period | `calendar_period="2026Q3"`, or `fiscal_period="2026Q3"` for the company's own quarter. `2021Q1 to 2023Q4` is a range |
| What was public on a day | `as_of="2025-06-30"` |
| Texts of some days only | `date_from="2026-01-01"`, `date_to="2026-06-30"`: the day of publication. They do not limit figures. For a report whose day is not known, `date_from` compares the end of its period |
| Investor presentations of Indian companies | `document_type="presentation"` |
| The final prospectus of an IPO in the US (424B4 or 424B1) | `document_type="prospectus"` |
| The text of the questions and answers of a call | `section="qa"` |
| Statements of one family | `claim_family`: `driver_attribution`, `forward_conviction`, `prior_view_revision`, `strategic_agreement`, `pricing_mechanics`, `demand_magnitude`, `capacity_milestone`, `competitive_positioning`, `cohort_behavior`, `cost_margin_bridge`, `capital_allocation`, `stated_risk_constraint`, `qa_dynamics`, `regulatory_policy`, `pipeline_backlog`, `commodity_hedging`, `ma_deal` or `labor_org` |
| One speaker | `person="Colette Kress"` |
| One central bank, government office, show or channel | `publisher="Federal Reserve"`, `publisher="Odd Lots"` |
| One type of interview or official document | `document_type="podcast"`, `document_type="minutes"` |
| The newest first | `newest_first=true` |
| More passages | `max_characters`, 8,000 to 45,000. The default for one company is 20,000 |
| The next figures, passages, statements or records | The same search for one kind only (`sources=["figures"]`, `["filings"]`, `["calls", "interviews"]` or `["pressure_points"]`) with the `offset` that the result gives |
| The main figures and the newest statements | `companies` alone, with no `query` |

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

## People, central banks, governments and shows

A search without companies and with a `person`, a `publisher`, a type of interview
or `sources=["interviews"]` reads the podcasts, TV interviews, conference talks and
official documents:

```
search(query="balance sheet runoff", person="Christopher Waller")
search(query="services inflation", publisher="Bank of England", document_type="minutes")
search(publisher="Odd Lots", date_to="2019-12-31")
```

- With a topic in `query`, the result has the best quotes and passages. Without
  one, it is the list of the newest documents, or the newest quotes of the person.
  Dates limit both.
- `person` gives the interviews and official documents in which the person speaks,
  and then the companies in whose earnings calls the person speaks. With
  `countries=["US"]` the official documents and the calls are those of the country.
  A podcast, TV interview or conference talk has no country: all of the person stay.
- `publisher` takes a part of the name or a short form: `Fed` is the board and the
  reserve banks, `State Department` is the US Department of State. Shows and
  channels are publishers too. An unknown name gives the stored ones.
- `document_type` is `podcast`, `tv_interview`, `conference` or `interview` (all of
  these), or for official documents `speech`, `statement`, `minutes`,
  `press_conference`, `testimony`, `hearing`, `readout`, `press_briefing` or
  `joint_statement`. A type that is not stored gives the stored ones.
- `sources=["official"]` has only the documents of central banks and governments,
  and `countries=["IN"]` keeps those of a country.
- `sources=["documents", "interviews"]` lists the documents of a `person`, a
  `publisher` or a `document_type`. It looks for the words of `query` in the
  names, publishers and speakers of the documents, not in their text.
- A company is a filter here too: `companies=["NVDA"], publisher="CNBC"`.
- Two notes can stand behind a quote: that it is a spoken translation, or that the
  words are those of a government which reports what the speaker said. Say so when
  you quote it. The words of all other quotes are the speaker's own.
- The day of a document is the day on which it was published. `event date` stands
  beside it when the meeting or the speech was on another day: minutes come out
  weeks after their meeting.

## Which companies say something

Without `companies`, and with no company named in `query`, any other search gives
a list of the companies whose texts hold the words, with their number and one
passage for each. `list_companies=true` gives this list also when `query` names a
company, or when `sources` is only `interviews`.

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

## Pressure points, risk changes and officers

These records come only when `sources` names them, for the companies in
`companies`. They can stand beside other sources.

```
search(companies=["NKE"], sources=["pressure_points"], query="tariffs", calendar_period="2025Q1 to 2026Q4")
```

- **`pressure_points`**: each question that an analyst pressed on, who asked, and
  how management answered: `confirmed`, `partial`, `deflected` or `declined`.
  "not given" names the number that management did not give. `person` takes an
  analyst, a bank or a manager.
- **`risk_changes`**: a risk factor that is new, changed or removed since the
  report before, with the words of both reports. `document_type="10-Q"` or
  `"annual"` limits the reports. The result also names the reports without a
  stored change, and why.
- **`officers`**: who holds a position today, from the newest annual report and
  the 8-K reports after it, and then each change. For a day in the past, only
  the changes up to that day are stored, not the list.
- `query` is the topic. Records with one of its words come, those that match it
  as a whole first. Without a topic all come, the newest first. It does not
  limit `officers`. Put a topic with a small word in quotation marks to keep
  all of it: `query='"change of control"'`.
- Periods and days limit them as they limit the texts. The day of a report is
  its publication.
- For more than three companies, ask for these records in a search of their own.
  Beside all other sources they can be too late, and the result says so.
- Risk changes and officers are read from reports to the SEC, so other companies
  have none.

## Official statistics

A search with `query` alone that names no company and asks for a statistic, such
as "US unemployment rate", also gives official series with their newest figures.
`fetch(id="bls:LNS14000000")` opens one. `search_statistics` finds more series,
also by place and product: see [tools.md](tools.md).

## More

- The figures and the text of reports: [filings.md](filings.md).
- Earnings calls: [calls.md](calls.md).
- Interviews, speeches and official documents: [media.md](media.md).
