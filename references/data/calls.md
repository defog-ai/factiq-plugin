# Earnings calls

[company-search.md](company-search.md) says how to call `search` and `fetch`,
and how to read and cite a result. This page says how to find a call, read it,
compare calls and quote from them. The rules for writing about calls are in
[earnings-style.md](../earnings-style.md).

## Find a call and read it

Each result about a company has a line "NEWEST DOCUMENTS HELD". It names the
newest call with its fiscal quarter, its date and its id, and the first year of
the stored calls. For the list of calls:

```
search(companies=["MU"], sources=["documents", "calls"])
```

`fetch(id="17195")` reads the call with this id from its start. Take the id from
the result, and do not build one from the ticker and the quarter. Each turn has
the name and the role of the speaker. Most calls are longer than one result: go
on with the id at the end of the text until no id is given. Use
`max_characters=45000` for longer parts. Read the whole call before you say that
something was not said on it.

## What was said on one call

Name the quarter of the call in `fiscal_period`: for the call "MU FY2027Q1" it is
`2027Q1`.

```
search(companies=["MU"], sources=["calls"], fiscal_period="2027Q1")
```

This gives the statements of the call, and the `offset` for the next ones. With
these parameters a search keeps a part of them:

| To keep | Set |
|---|---|
| A topic | `query="capital spending"`. The passages of the call on it come too |
| The questions and answers, or the opening remarks | `section="qa"` or `section="prepared_remarks"` |
| One speaker | `person="Mark Murphy"` |
| One kind of statement | `claim_family`, see below |

A question that the company's own host reads out can be stored under
`prepared_remarks`.

| `claim_family` | Statements on |
|---|---|
| `forward_conviction` | the outlook: direction, length and strength of a trend |
| `prior_view_revision` | a changed expectation, or a change in how the company guides |
| `driver_attribution` | what moved a reported figure |
| `demand_magnitude` | the size of demand: content for each unit, share of adoption, market size |
| `pricing_mechanics` | prices, price increases, promotions |
| `cost_margin_bridge` | costs, and what moves the margin |
| `capital_allocation` | dividends, share repurchases, debt |
| `capacity_milestone` | dates of plants, stores, ramps |
| `cohort_behavior` | how groups of customers behave |
| `competitive_positioning` | competitors and market share |
| `stated_risk_constraint` | risks and bottlenecks that management named |
| `strategic_agreement`, `ma_deal` | long contracts; acquisitions |
| `regulatory_policy` | rules, tariffs, legal matters |
| `pipeline_backlog`, `commodity_hedging`, `labor_org` | orders and backlog; hedges; jobs and organization |

## The questions that analysts pressed on

```
search(companies=["MU"], sources=["pressure_points"], fiscal_period="2027Q1")
```

Each entry has the question, who asked it, and how management answered:
confirmed, partial, deflected or declined. When management refused to give a
number, the entry names it. Then come the exact words. The call and its link
stand above its entries.

- Without a topic the newest call comes first. With a topic in `query`, the
  entries with all of its words come first.
- `person` takes an analyst, a bank or a manager.
- For a topic over time give a range: `fiscal_period="2026Q1 to 2027Q1"`.

These are the questions that an analyst pressed on, not all questions of a call.
For all of them read the call with `fetch`.

## The newest statement on a topic

Management repeats some figures from call to call: a share of sales, a mix, a
target. To get the newest one:

1. Search the topic with `sources=["calls"]` and `newest_first=true`.
2. Check that the first statement comes from the call in the line "NEWEST
   DOCUMENTS HELD". If it does not, search that call alone with `fiscal_period`.
3. If the newest call does not have the figure, give the figure of the newest
   call that does, and say that the later calls did not repeat it.

Always give the date of the call beside the figure.

## The same months for several companies

Companies number their fiscal quarters in different ways. To compare calls on
the same months, use a calendar quarter:

```
search(query="tariffs", companies=["SIG", "COST"], sources=["calls"], calendar_period="2026Q3")
```

- For Signet this is the call on the quarter to 31 October 2026, its FY2027Q3.
  For Costco it is the quarter to 30 August 2026, its FY2026Q4. A quarter belongs
  to the calendar quarter that holds most of its days.
- For a call on a half-year or a full year, its last three months count: six
  months to 31 July 2026 are 2026Q2.
- When FactIQ does not have the end of the period of a call, the call is left
  out and the result gives the number of these calls. Find them with
  `fiscal_period`, or with `date_from` and `date_to`.

## Several quarters of one company

A search over a range puts the best matches first, so one call can give most of
them. To follow a topic from quarter to quarter, send the same search once for
each quarter, with one `fiscal_period`. A quarter with no match is not proof
that management said nothing: read the call or try other words.

## Which companies said something

Leave `companies` out, and name the words that a text must have:

```
search(must_have=["tariff", "price increase"], sources=["calls"], date_from="2026-10-01", min_revenue_usd=1e10)
```

- Set `date_from` and `date_to` to the dates of one reporting season.
- `min_revenue_usd` keeps companies with at least that yearly revenue in US
  dollars, also those listed outside the US. `min_market_cap_usd` keeps those
  with at least that market value, and covers only companies with a US listing.
  Companies whose size FactIQ does not have are left out, and the result says how
  many.
- `countries` keeps the companies of some countries: `["IN"]`, `["Europe"]`,
  `["not US"]`.
- The lines above the list say what the number of companies counts. Give these
  limits with the number.
- Many companies give an amount in their report and not on the call. Use
  `sources=["calls", "filings"]` for both.
- A match shows that the words were said. Read the passage before you count a
  company as a yes.

## Quote and attribute

- Quote only the words in quotation marks, or the text of the call from `fetch`.
  The short form before the quotation marks is a summary by FactIQ. Use it
  without quotation marks.
- `[…]` in a quote marks sentences that were left out. Keep it.
- Give the speaker, the role, the company, the fiscal quarter and the date of the
  call.
- "(analyst)" after a name marks the words of an analyst. They are not a
  statement by the company, also when the short form reads like one. A refusal
  to confirm them is a refusal.
- Put the link of the call beside the quote. A call has one link in a result, at
  its first text or at one of its quotes.
- Keep apart what was said on a call, the targets that the company printed
  (`metric_class="guidance"`) and the reported figures.
- `search` compares words, not meanings. Try the words that the company uses
  ("capital expenditure", "capex", the name of a segment) before you say that a
  topic did not come up. Then say "not in the stored calls", not "never said".

## Which calls FactIQ has

- Calls of companies listed in the US, and of companies listed in India (`TCS.NS`),
  Switzerland (`NESN.SW`) and other countries. The line "NEWEST DOCUMENTS HELD"
  gives the first year. When this line names no call, FactIQ has no call of the
  company.
- The fiscal year of most Indian companies ends in March, so FY2026Q1 is April to
  June 2025.
- Most Swiss companies hold two calls a year. The call on the half-year has the
  name Q2, and the call on the full year Q4.
- A former name of a company finds its calls too.
- The text of calls comes only from `search` and `fetch`. `run_sql` does not read
  it.
