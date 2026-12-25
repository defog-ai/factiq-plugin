# Earnings-Intelligence Report Pattern

Company and earnings analysis from what management said live, what the company
filed and what it formally guided (all three through `search`; for joins across
companies `run_sql` on the `filings` schema), how the market priced it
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

## Before Anything Else: Which Calls Are Stored

`search(companies=["MU"], sources=["documents", "calls"])` lists the stored
calls of a company, newest first, each with its fiscal quarter, date, id and
link. Every other `search` about a company names its newest call in the line
"NEWEST DOCUMENTS HELD" and the first year of its calls. Take the exact quarter
from there. Do not rely on a static assumption about how many calls exist.

If a company has no stored call, say so and fall back to its reports in
`search` plus `get_market_data`; never silently substitute filed data for
spoken remarks. A quarter with no stored call, an empty result, or a partial
result is never evidence management did not discuss a topic.

How to name companies outside the US, Indian and Swiss fiscal quarters, and all
parameters: `references/data/calls.md` and `references/data/company-search.md`.

## How the Search Finds Statements

`search` compares words, not meanings. It puts the texts with more words of the
query first, so a lower result can hold only some of the words.

1. Start with concise, company-native terms rather than a long question.
2. Read the statement; do not infer topical support from rank alone. Read the
   first lines of the result: they name the words that were looked for.
3. Sweep genuine vocabulary alternatives (for example `capex`, `capital
   expenditure`, `capacity investment`) and segment/product names.
4. Read on while the result says that more statements match (`offset`). For a
   trend, a count or a comparison read all of them, or tell the user that the
   answer covers only the ones that you read.
5. Say "no matching statement in the stored calls" rather than "management
   never discussed it."

## The Six Workflows

### 1. Single-call earnings note ("what did MU say?")

1. The newest call first: `search(companies=["MU"], sources=["documents",
   "calls"])`. Choose one exact fiscal quarter (usually the newest) and record
   its date and id.
2. The statements of that call: `search(companies=["MU"], sources=["calls"],
   fiscal_period="<the quarter, such as 2027Q1>")`. Never omit `fiscal_period`:
   without it the result can mix calls. Go on with `offset` while more
   statements match. Even all of them together are a selection, not the whole
   call. When the note needs the whole question of an analyst and the whole
   answer, or every exchange, read the call with `fetch` and its id, part by
   part, until no id is given.
3. The same call's Q&A dynamics: the same search with
   `sources=["pressure_points"]`. How management answered (confirmed, partial,
   deflected, declined) and any number that it refused to give are the "what the
   Street couldn't get" section.
4. Antithesis pass: pair the 3–5 most checkable claims with filed data —
   `figures=[...]` for reported figures and operating measures,
   `metric_class="guidance"` for formal targets — and the call-window price
   move (`get_market_data` with `data_type="price_history"`,
   `frequency="daily"`, and a deliberate `limit`).
5. Report: summary (the synthesis, not a recap) → guidance table → quote
   panels for the load-bearing verbatim statements → verification charts →
   watch-list from the refusals. State the fiscal quarter, the date of the
   call, and whether you read all statements. Put the link of the call beside
   its quotes as a Markdown link. Its text names the company or ticker, the
   fiscal period, and that it is an earnings call.

### 2. Claim-vs-data verification (the FactIQ edge)

Management routinely makes macro claims — "the consumer is trading down",
"freight costs have eased", "power constraints gate datacenter builds".
Every such claim names a government series FactIQ has:

| Claim family heard on calls | Verify against |
|---|---|
| Consumer health / trading down / cohort behavior (`cohort_behavior`) | `census` retail sales, `bls` CPI + real earnings, `frb` G.19 consumer credit |
| Input costs, freight, energy (`cost_margin_bridge`, `stated_risk_constraint`) | `bls` PPI, `eia` energy prices, `bts` freight, `portwatch` shipping |
| Demand magnitude / industry TAM (`demand_magnitude`) | `census` shipments/orders, trade schemas for the import/export view, operating measures of peers (`metric_class="kpi"`) |
| Hiring, wage pressure (`labor_org`) | `bls` payrolls/JOLTS/ECI |
| Tariffs, policy, regulation (`regulatory_policy`) | customs/trade schemas, `policy` communications |

`claim_family` in `search` keeps the statements of one family. Chart the claim
and the series together; title the chart with the verdict
("Gasoline demand supports WMT's consumer-stress read"). Say plainly when
the data contradicts or cannot yet test the claim.

### 3. Guidance scorecard (beat/miss/follow-through)

1. Select each exact fiscal quarter first. For every quarter, fetch the spoken
   targets with the same company, `sources=["calls"]`, `fiscal_period`, and
   `claim_family="forward_conviction"`, then `"prior_view_revision"` (it says
   what changed against the earlier view). Do not combine quarters.
2. Formal targets: `search(companies=[...], metric_class="guidance")`. The low
   and the high end are two lines, and the period is the one that the target is
   for. Check whether the spoken and the published guidance agree.
3. Actuals as they land: the same period with `figures=[...]`.
4. Output: one table — metric, guided value/range, vs-prior, spoken vs
   formal, actual, verdict. A claim that a later figure can prove wrong is a row
   of this table.

### 4. Cross-company theme sweep ("who's saying what about <theme>?")

When the user names no companies, start with the list of companies that said
something: `search` with `must_have` and `sources=["calls"]`, no company, the
dates of one reporting season and, for large companies only, `min_revenue_usd`
(see `references/data/calls.md`). Go on with `offset` for the whole list. Then
use the steps below for the companies that you report on in detail.

1. Compare the same months: `calendar_period`, not `fiscal_period`. The same
   fiscal label can map to different calendar windows, and the same calendar
   quarter to different fiscal labels. Keep the date of each call.
2. Run the same concise theme terms and synonym sweep for all companies: up to
   10 in one search, or one search for each when a company needs more room.
   Each company has its own part of the result, so a prolific company does not
   crowd out peers. Inspect each statement and merge only the ones that support
   the theme.
3. Group the statements by company and theme. Keep the words of an `(analyst)`
   apart: they are the Street's framing, not the companies'.
4. `section` matters: a theme confined to `qa` is one analysts force;
   a theme in `prepared_remarks` is one management leads with.

### 5. Multi-quarter change ("how did management's view evolve?")

1. List the stored calls, and select the quarters that the user names or the
   last ones.
2. For each quarter, send the same search with one `fiscal_period`, the same
   filters and the same synonym sweep. Fetch the analyst questions in the same
   way with `sources=["pressure_points"]`. One search over the whole range can
   give most results from one call.
3. Compare the short forms of the statements in prose, but quote only the words
   in quotation marks, or the text of the call. Keep the quarter and the speaker
   attached to every statement and every quote.
4. Distinguish a changed claim from a retrieval gap: "no matching statement in
   the FY2026Q2 call" is not "management stopped discussing it." Say which calls
   you searched, and read every statement that matches in each quarter.

### 6. Q&A pressure analysis ("what is the Street trying to find out?")

For one company and call, take the exact quarter and search with
`sources=["pressure_points"]`; add a concise `query` only when the question
names a theme. Read the entries as a map of information asymmetry: the topic
that was pressed, and how management answered. The declined and deflected
questions with a number that management refused to give are known unknowns — list
them as the watch-list for next quarter.

## Data Source Ladder

1. `search` with `sources=["calls"]` or `["pressure_points"]`, and `fetch` —
   spoken claims and Q&A.
2. `search` with `figures` or `metric_class`, and with `sources=["filings"]` —
   reported segment/product/geography detail, formal targets, operating
   measures, and the text of reports. For joins or aggregations across
   companies, `run_sql` on the `filings` schema (see
   `references/data/schemas.md`).
3. `get_market_data` — quotes, company/ETF profiles, and price history for
   reaction windows.
4. Macro schemas (`bls`/`census`/`eia`/`frb`/trade/`policy`) — the
   verification layer for any macro claim.
5. Never `run_sql` for the text of a call — `search` and `fetch` are the only
   supported access.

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

- The role after a name is load-bearing: the words of an `(analyst)` belong to
  the analyst, also when the short form reads like a statement by the company.
  A refusal to confirm is a refusal, and often the finding.
- Only the words in quotation marks and the text of the call may appear
  in quotation marks or quote panels. A `[…]` inside a quote
  marks omitted transcript sentences between non-adjacent
  evidence spans; keep the marker exactly as returned and never close the gap
  into one continuous sentence. The short form of a statement is for synthesis,
  not a quotation.
- Put the source link beside every quote or filing-backed figure, with the name
  of the call or report as the Markdown link text. Do not make another tool call
  just to find the citation, build a URL, or substitute a related press release.
  When there is no link, say it is unavailable.
- Retrieval is lexical. A broad/partial hit is not proof of the full theme,
  and an empty result is not proof of silence — inspect the statements, sweep
  the company's own vocabulary, and say which calls are stored.
- A % claim that does not say what it is a share of does not go in a table.
- Spoken ≠ filed ≠ formal guidance: label each, and when two disagree, that
  disagreement is content, not noise.
- Do not turn a refusal to answer into an affirmative claim.
- Do not build a multi-period scorecard from one quarter. State the exact fiscal
  periods actually compared.
- A figure that management restates from call to call (a share of sales,
  product or channel mix, guidance, a target) is only "the latest" after you
  have searched the newest call for the same topic. Search the topic with
  `newest_first=true`, and if the first statement is not from the newest call,
  search that call by itself. When the latest call does not repeat the figure,
  report the newest call that does and say that the later calls did not update
  it. Always give the call date beside the figure.

## Methodology Language To Include

"Earnings-call statements are extracted from live-call transcripts; quotes are
verbatim, attributed to speaker and fiscal period. Spoken statements are
distinguished from filed financials and formally issued guidance. Calls read:
<companies, quarters and dates>."
