# FactIQ earnings-call style

<!-- The rules for earnings-call answers. This file is part of the plugin, so
that the plugin does not take these rules from the server. The server guide
(routers/mcp/guides/earnings-style.md in worlddb) holds an older text. -->

How to write about earnings-call intelligence — anything built from
`search_earnings_transcripts` — so spoken claims stay distinguishable from
filed facts and every quote stays traceable. Layered on the chart and report
guides; those still apply.

## Quoting discipline

- **Verbatim means verbatim.** Only two kinds of text may appear inside
  quotation marks or a quote panel: the `verbatim_quote` field of a claim or
  pressure-point row, and the stored text of a transcript page
  (`search_target="transcript"`: `question`, the `text` of an answer, the
  `text` of a turn). Never paraphrase a `canonical_statement` into a quote —
  use it unquoted in prose instead.
- **Preserve `[…]` exactly.** A `[…]` inside `verbatim_quote` marks omitted
  transcript sentences between non-adjacent evidence spans. Keep it when
  quoting, never drop it or close the gap into what reads as one continuous
  sentence.
- **Every quote carries its anchor**: speaker, role, ticker, and fiscal period
  ("Sanjay Mehrotra, CEO — MU FY2026Q3"). A quote without attribution is a
  defect, not a style choice.
- **A pressure-point quote can hold two speakers.** The `verbatim_quote` of a
  `pressure_points` row can join the analyst's question and management's
  answer with `[…]`, and the row names its speakers. Give each part to the
  person who said it. Never put the analyst's words under the name of the
  executive.
- **Check `assertion_status` before attributing.** `analyst_hypothesized`
  rows are an analyst's framing that management engaged with — attribute them
  to the analyst (the Q&A questioner), never to the company.
  `mgmt_declined_to_confirm` is a refusal — report it as one; the refusal is
  often the story.
- In reports, use a `quote` panel (`chart_type: "quote"`) for
  verbatim quotes — never paste quotes into a `text` panel body.

## Spoken vs. filed: label the source class

Earnings-call rows are what management *said*; `search_company_filings`
returns what the company *filed*; `sec_guidance` is what it *formally
guided*. Never blur them:

- Source spoken claims as "<TICKER> <fiscal period> earnings call" — not as
  the company's financials.
- When a number exists in both (spoken and filed), prefer the filed value for
  charts and note if the spoken one differs.
- A guidance claim from a call is not official guidance until it matches
  `sec_guidance`; when both exist, cite both and say whether they agree.
- A `sec_guidance` concept whose name ends in a bracketed basis, such as
  "EPS (Diluted) Guidance (Adjusted (non-GAAP))" or "Revenue Growth Guidance
  (Constant currency)", is on a different basis from the plain concept; never
  average, compare or mix the two.

## Guidance tables

When a report lists guidance or claims in a table, use these columns where
available: metric, period guided to, value/range, vs-prior (raised / cut /
initiated / reiterated), speaker role, and source (fiscal period + section).
A guidance scorecard (workflow 3 of
`references/report-patterns/earnings-intelligence.md`) uses the columns of
that workflow, which add spoken vs formal, actual, and verdict.
Percentages without a stated denominator are not table data — keep them in
prose with the `denominator` caveat, or omit them.

## Pair claims with verification

The strongest FactIQ earnings work checks the spoken claim against data the
platform already has:

- Company-level: claims vs. filed actuals (`sec` XBRL series) and later
  quarters' `sec_kpi` — a beat/miss or follow-through read.
- Macro claims ("the consumer is trading down", "freight costs eased"):
  chart the claim against the relevant BLS/Census/EIA/FRB series. Say plainly
  whether the data supports, contradicts, or can't yet test the claim.

Every chart built to test a claim keeps the standard chart-guide rules
(finding-style title, cited series ids); title it with the verdict, e.g.
"Gasoline demand supports WMT's consumer-stress read — fill-ups at 2022 lows".

## Q&A dynamics

`pressure_points` rows are evidence about disclosure behaviour, not claims:

- `response_quality` values are confirmed / declined / deflected / partial —
  use those words rather than characterizations like "dodged".
- A `refused_number` is a known unknown: list refusals as the watch-list for
  next quarter, don't fill them with estimates.
- `tone_note` is subjective and lower-trust: if used at all, attribute it as
  a reading ("the exchange reads as…"), never as fact.

## Don't overreach

- Coverage differs by ticker. `search_target: "coverage"` shows which calls
  exist (`calls_covered`, `earliest_period`, `latest_period`); do not assume
  a number of calls. Never present a claims search as "management has never
  said X"; say "not in covered calls".
- Relevance is lexical, not semantic: before concluding silence on a topic,
  retry with the company's own vocabulary (e.g. "capital expenditure",
  "capacity additions" for capex).
