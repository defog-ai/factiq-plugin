# FactIQ earnings-call style

<!-- This file is part of the plugin, so that the plugin does not take these
rules from the server. -->

How to write about earnings-call intelligence — anything built from the calls
in a `search` or `fetch` result — so spoken claims stay distinguishable from
filed facts and every quote stays traceable. Layered on the chart and report
guides; those still apply.

## Quoting discipline

- **Verbatim means verbatim.** Only two kinds of text may appear inside
  quotation marks or a quote panel: the words in quotation marks of a statement
  or an analyst question in a `search` result, and the text of the call itself
  (a text passage, or a part from `fetch`). Never turn the short form before
  the quotation marks into a quote — use it unquoted in prose instead.
- **Preserve `[…]` exactly.** A `[…]` inside a quote marks omitted
  transcript sentences between non-adjacent evidence spans. Keep it when
  quoting, never drop it or close the gap into what reads as one continuous
  sentence.
- **Every quote carries its anchor**: speaker, role, ticker, and fiscal period
  ("Sanjay Mehrotra, CEO — MU FY2026Q3"). A quote without attribution is a
  defect, not a style choice.
- **A pressure-point quote can hold two speakers.** The quote of a
  `pressure_points` entry can join the analyst's question and management's
  answer with `[…]`. Give each part to the person who said it. Never put the
  analyst's words under the name of the executive.
- **Check who speaks before attributing.** `(analyst)` after a name marks an
  analyst's framing — attribute it to the analyst (the Q&A questioner), never
  to the company, also when the short form reads like a statement by the
  company. When management declined to confirm it, report the refusal as one;
  the refusal is often the story.
- In reports, use a `quote` panel (`chart_type: "quote"`) for
  verbatim quotes — never paste quotes into a `text` panel body.

## Spoken vs. filed: label the source class

In a `search` result the statements from calls are what management *said*, the
figures are what the company *reported*, and the figures with
`metric_class="guidance"` are what it *formally guided*. Never blur them:

- Source spoken claims as "<TICKER> <fiscal period> earnings call" — not as
  the company's financials.
- When a number exists in both (spoken and filed), prefer the filed value for
  charts and note if the spoken one differs.
- A guidance claim from a call is not official guidance until it matches the
  published target; when both exist, cite both and say whether they agree.
- A guidance figure whose name ends in a bracketed basis, such as
  "EPS (Diluted) Guidance (Adjusted (non-GAAP))" or "Revenue Growth Guidance
  (Constant currency)", is on a different basis from the plain name; never
  average, compare or mix the two.

## Guidance tables

When a report lists guidance or claims in a table, use these columns where
available: metric, period guided to, value/range, vs-prior (raised / cut /
initiated / reiterated), speaker role, and source (fiscal period + section).
A guidance scorecard (workflow 3 of
`references/report-patterns/earnings-intelligence.md`) uses the columns of
that workflow, which add spoken vs formal, actual, and verdict.
Percentages without a stated denominator are not table data — keep them in
prose and say what they are a share of, or omit them.

## Pair claims with verification

The strongest FactIQ earnings work checks the spoken claim against data the
platform already has:

- Company-level: claims vs. the reported figures of the quarter, and the
  operating measures of later quarters — a beat/miss or follow-through read.
- Macro claims ("the consumer is trading down", "freight costs eased"):
  chart the claim against the relevant BLS/Census/EIA/FRB series. Say plainly
  whether the data supports, contradicts, or can't yet test the claim.

Every chart built to test a claim keeps the standard chart-guide rules
(finding-style title, cited series ids); title it with the verdict, e.g.
"Gasoline demand supports WMT's consumer-stress read — fill-ups at 2022 lows".

## Q&A dynamics

The entries of `sources=["pressure_points"]` are evidence about disclosure
behaviour, not claims:

- The answers are confirmed / declined / deflected / partial —
  use those words rather than characterizations like "dodged".
- A number that management refused to give is a known unknown: list refusals as
  the watch-list for next quarter, don't fill them with estimates.

## Don't overreach

- Coverage differs by ticker. The line "NEWEST DOCUMENTS HELD" of a result gives
  the newest call and the first year, and `sources=["documents", "calls"]` lists
  the calls; do not assume a number of calls. Never present a search as
  "management has never said X"; say "not in the stored calls".
- `search` compares words, not meanings: before concluding silence on a topic,
  retry with the company's own vocabulary (e.g. "capital expenditure",
  "capacity additions" for capex).
