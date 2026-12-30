# Research for detailed reports

## Subagent orchestration

For report-mode questions that span multiple distinct topics, companies, or data
sources, decompose the work into parallel subagents. This does two things:
each research thread gets a full, focused context instead of competing for
attention in one serial pass, and the report-assembly step gets the spec
loaded directly in its prompt so it never guesses at field names.

Before spawning subagents for a broad or underspecified request, run the
interview described in
`references/report-patterns/interview-step.md` unless the user already gave
clear scope, detail level, audience, and priority lens. Include the interview
answers in every research-agent prompt and in the report-assembler prompt so
the final artifact reflects the user's context instead of only the generic
version of the question.

### The interview runs in the main context

Run the interview yourself, in the main conversation — a background subagent
cannot put questions to the user. Its job is to clarify the decision,
audience, scope, output shape, and success criteria and produce a compact
brief before any data is fetched or chart schemas are chosen. Research
subagents run only after the brief and the relevant report pattern are known.

**Do NOT use subagents** for quick-chart mode or single-topic questions — the
overhead is not worth it. The decision point is right after step 2 of the
orchestration workflow: once you have done initial
dataset discovery, you know whether the question decomposes into 2+ independent
research threads. If it does, fan out.

### Research subagents

Spawn one Agent call per research thread. Each agent inherits the skill's
FactIQ MCP tools, so it can discover, fetch, and compute on its own. Give each
agent a tightly scoped prompt and tell it to return structured findings — not
prose and not a final artifact.

Agent prompt template (adapt the specifics per thread):

```
You are a FactIQ research agent. Answer one sub-question and return structured
findings only. Do not assemble the final chart or report.

Sub-question: {sub_question}

Relevant schemas/datasets (from the initial search): {hints}

Constraints: every tool result is capped at 50 rows, so aggregate in SQL to
the grain the finding needs; compute derived metrics (YoY, ratios, indices)
yourself from the fetched values. Year-over-year is the same period one year
earlier matched by date (fetch_statistics with change="yoy_pct", or
a SQL join on date_trunc('month', time)), never a 12-row offset or an
exact-date comparison. Report in your findings each period without a figure:
“–” in fetch_statistics, coverage_note / missing_periods in run_sql.

Return your findings as a structured block:

FINDINGS:
- sub_question: (echo it back)
- series_used: [{schema, series_id, title}, ...]
- sql_queries: [the exact SQL you ran, formatted multi-line]
- data: [{columns: [...], rows: [...]}, ...] — the actual fetched/computed values
- key_insights: [1-3 sentences stating what the data shows, with numbers]
- chart_suggestion: {chart_type, title, x_column, y_columns, units}
```

Launch the agents in parallel — multiple subagent calls in one turn, each
with its own research prompt and a short name such as
`research-supply-chain`, `research-pricing`, `research-demand`.

Each agent runs independently and returns its findings block. Wait for all of
them before proceeding to assembly.

### Report assembler subagent

After all research is complete, spawn a single report-assembler agent. Its
prompt must contain two things: (1) the full content of `references/output/report-spec.md`,
so the assembler has the spec without needing the plugin path, and
(2) all the research findings from the previous step.

Before spawning the assembler, read `references/output/report-spec.md` yourself with
the Read tool. Then embed its entire content in the assembler's prompt.

Agent prompt template:

```
You are a FactIQ report assembler. Build a complete report object and save it.
Do not do data discovery or fetching; all data is provided below.

USER QUESTION: {original_question}

=== REPORT SPEC (from references/output/report-spec.md) ===
{paste the full content of references/output/report-spec.md here}
=== END REPORT SPEC ===

=== RESEARCH FINDINGS ===
{paste all findings blocks from the research agents, labeled by thread}
=== END RESEARCH FINDINGS ===

Instructions:
1. Design 2-5 sections. Each section makes one claim its chart(s) prove.
2. Chart titles state the finding with numbers, not the topic.
3. Narratives are plain text — no markdown formatting.
4. Every chart must have columns, data (from the findings above), x_column,
   y_columns (for line/bar), sources, and lineage.
5. Lineage code must be formatted multi-line SQL/Python with real newlines.
   series_refs must list every series the step used.
6. Save the full report object to JSON.
7. Return the JSON path and the key findings.
```

Launch the assembler as one subagent (name it `report-assembler`) with the
spec-plus-findings prompt.

The assembler has the full spec in context, so it builds the report object,
saves the JSON, and returns the local path plus the key findings.

### Example decomposition

Question: "How is the US EV market evolving — supply chain, pricing, and demand?"

After step 2 (source discovery), you identify three independent threads:

| Thread | Sub-question | Schemas |
|---|---|---|
| Supply chain | What does US EV battery/component production look like? | `census`, `bea` |
| Pricing | How have EV prices and average selling prices changed? | `bls` (CPI), market data |
| Consumer demand | What are EV sales and registration trends? | `bts`, `bea`, market data |

Spawn three research agents in parallel. When all return, spawn one assembler
agent with the spec and all three findings blocks. The assembler builds a
3-section report, saves it, and returns the path and findings.

### When NOT to use subagents

- Quick-chart mode (single metric, single chart).
- Single-topic questions even in report mode ("How has US unemployment evolved
  since 2020?" — one thread, no decomposition needed).

For these cases, do the research and build the output in the main context.

## Detailed reports

A report is a structured local research output: a bulleted summary, sections
that pair narrative with charts, and methodology notes. Author every chart row
and narrative claim from data fetched in this session. The JSON format and a
worked example are in `references/output/report-spec.md`. For reliable assembly,
load that full file into a dedicated report-assembler subagent.

Ground rules:

- **2–5 sections, 1–2 charts each** is the normal size. The format allows up to 12
  sections, 16 charts). Each section should make one claim its charts prove.
- **Chart titles state the finding** ("Health care added 652k jobs in 2024 —
  triple tech's losses"), not the topic ("Jobs by sector").
- **Narratives are plain text.** Keep them short and direct.
- **Cite sources and lineage.** Every chart must identify the datasets and the
  exact SQL or computation used. Format SQL and Python with real newlines. List
  every series used in `series_refs`.
- **Do not pad.** If the data only supports one chart, build a quick chart
  instead of inflating a report.
- **Broad analytical questions get the dialectic.** Follow the
  thesis → antithesis → synthesis method in
  `references/report-patterns/README.md`: sections that only restate the
  headline reading are an unfinished report. Covered domains (bilateral
  trade, bilateral economic policy, monetary policy, fiscal-policy revenue,
  business formation) must additionally meet the required coverage in the
  playbook the README routes to — do not reduce them to the easiest single
  chart.

Check the report object against `references/output/report-spec.md`, save it to
JSON. Return the report findings and the local JSON path.
