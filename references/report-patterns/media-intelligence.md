# Media-Appearance Intelligence

Use this playbook for questions about what was said outside earnings calls
on podcasts, television interviews, and at conferences, and about what
central banks and monetary authorities published: speeches, interviews, blog
posts, policy statements, press releases, meeting minutes, press-conference
transcripts, testimony before legislatures, and reports, and about what
governments said: readouts of leaders' calls and meetings, joint statements,
speeches, and spokesperson briefings. The speakers are company executives,
investors, fund managers, analysts, economists, journalists, central-bank and
government officials, and other guests, and their claims cover
listed and unlisted companies (OpenAI, DeepSeek, MiniMax), institutions (the
Federal Reserve, the European Central Bank, regulators), and whole markets and
industries, not only the speaker's own employer. It covers coverage checks,
theme sweeps, timelines, cross-company comparisons, media-vs-earnings
comparisons, central-bank position checks, and government position checks.

The corpus is a structured evidence source. Start with a search, and read the
full text of one appearance with `search_target="transcript"` when the wording
or the context of a statement matters. Search calls perform deterministic lexical retrieval over precomputed
public-safe claims and passage cards. No serving-time model interprets the
question, invents synonyms, or reads a video on demand.

## Retrieval Contract

For a non-empty query, retrieval stops at the first tier that returns
candidates:

1. strict full-text search (every query word);
2. loose full-text search (more than half of the query words) if strict
   search is empty;
3. the rows that hold the most query words, with `partial_match: true`, if no
   row holds more than half.

When no row holds a query word, the result has no rows, and its `note` says
why. `match_rule` gives the word stems that the search made from the query
and `words_required`, the fewest of them that a returned row holds. With
`person`, `institution` or `country`, `filter_facts` gives the stored claims
that these filters keep without the query words: their number, their first
and last publication date, the speaker names or institutions with the most
claims, and the number of claims that hold each query word. When the call
has a date filter and the date range holds no such claim, or no claim in it
holds a query word, `all_dates` gives the same counts without the date
filters. A result of 1 to 4 rows has the same fields when the call has one of
those three filters and either two or more query words or `company`. Read
these counts before you tell the user that nothing is held on a person or an
institution. A `counts` call with no matching claim returns `total_claims: 0`
with the same fields.

`person` matches a part of a name, so a family name can return the rows of
several people. `matched_speakers` lists the speaker names of the rows that
the search read, each with its number of rows. When `every_matching_row_read`
is false, the search stopped at its row limit and the rows that it did not
read can be under other names. Read the `speaker` column of each row.

Claims and passages are not
matched by similar spelling, so check the spelling of a query that returns
nothing, and read the result's `note`: it says when the query holds only common
words that the search leaves out. Only the `appearances` target also matches
video titles and channel names of similar spelling.

A returned row holds every query word or, when no row does, more than half
of them, so a long natural-language question returns few or no rows. Search with one to three key
words, such as `export controls` or `inflation outlook`, and move the rest of
the question into filters: the speaker in `person`, the publisher in
`institution`, and the kind of document in `appearance_type`. A lower-tier row
may still match only part of a multi-word query. When recall matters, retry a
bounded synonym sweep using the speaker's own vocabulary, then inspect each row
for actual support before combining results.

Default `sort="relevance"` orders lexical score first and publication date
second. Explicit `sort="newest"` orders publication date first and lexical
score second. Do not invert that default when describing unsorted calls.

`date_from` and `date_to` are inclusive bounds on the video's stored
publication/upload date. That date may differ from the recording, conference,
or broadcast date. Label it as the publication date unless the linked source
independently establishes the event date. An official document also carries
`event_date`, the date of the meeting, speech, or hearing it belongs to. FOMC
minutes are published about three weeks after the meeting, so a minutes row
dated 2026-08-19 describes the meeting of 2026-07-29: report the meeting date
for what the Committee discussed and the publication date for when it became
public. A press-conference transcript is dated by its publication, and its
`event_date` is the day of the press conference.

## Official Documents

The same tool searches documents published by central banks and monetary
authorities from late 2025 onward: the Federal Reserve Board and the regional
Reserve Banks, the European Central Bank (including its banking-supervision
arm), the Bank of England, the Bank of Japan, the Reserve Bank of India, the
People's Bank of China, the Bank of Korea, the Hong Kong Monetary Authority,
Taiwan's central bank, and the national central banks of the euro area and
other EU members (the Bundesbank, the Banque de France, the Banca d'Italia,
the Banco de España, De Nederlandsche Bank, the Riksbank, the Czech National
Bank, Eesti Pank, and others). The testimony rows are central-bank officials
speaking before a legislature.

It also searches documents that governments published, mostly from 2024
onward:

- Heads of government: the White House, 10 Downing Street, India's Prime
  Minister's Office, the President of Russia (Kremlin), and Brazil's
  Presidência da República.
- Foreign ministries: the US Department of State, the UK Foreign,
  Commonwealth and Development Office, India's Ministry of External Affairs,
  and the foreign ministries of China, Russia, Japan, Taiwan, and Brazil
  (Ministério das Relações Exteriores).
- India's Press Information Bureau, which publishes for all of India's
  ministries.
- Hearings of two UK parliament committees: the Treasury Committee and the
  Lords Economic Affairs Committee. Other parliamentary debates and hearings
  are not included.

Government publishers keep their own names: `"President of Russia"`, not
"Kremlin"; `"Prime Minister's Office, 10 Downing Street"`; `"Ministry of
Foreign Affairs of Japan"`. Use `country` (`"US"`, `"GB"`, `"IN"`, `"CN"`,
`"RU"`, `"JP"`, `"TW"`, `"BR"`) to get every publisher of one country,
including its central bank; `coverage` with `country` lists their names. A
readout is one government's record of a call or meeting: say whose readout
it is, and do not present it as the other side's words.

- A document written in another language yields English paraphrases. Its
  title may stay in the source language.
- In result rows, `channel` is the institution name, `video_title` the
  document title, and
  `speaker` the official who spoke or wrote; an institutional statement or
  press release names the institution as its speaker.
- In a press-conference transcript, a row whose speaker is `Questioner` is a
  journalist's question, not the institution's position.
- `institution` (a case-insensitive substring of the publisher, such as
  `"Bank of Japan"` or `"Bundesbank"`) and `country` (the ISO code of the
  publisher's jurisdiction: `"US"`, `"IN"`, `"EU"` for the European Central
  Bank) each restrict every target to official documents. The `channel`
  filter matches YouTube channels only, so use `institution` to select a
  publisher.
- `company` matches what a claim is about, not who published it:
  `company="European Central Bank"` also returns a Bank of England speech
  about the ECB. Use `institution` to select the publisher and `company` to
  select the subject.
- Official documents carry no ticker, so `coverage` with `institution` or
  `country` returns one `UNATTRIBUTED` row with the document count, date
  span, and claim count for that filter.
- `appearance_type` for official documents: `speech` (also blog posts and
  opening remarks), `tv_interview` (published interviews), `statement` (also
  implementation notes), `minutes` (also summaries of opinions),
  `press_conference` (also spokesperson briefings), `testimony`, `hearing`
  (UK parliament committee hearings), and `other` (press releases, reports,
  projections). Government readouts and joint statements are under
  `statement`. `document_kind` keeps the finer kind (`interview`,
  `press_release`, `report`, `blog`, `summary_of_opinions`, `readout`,
  `joint_statement`, `press_briefing`).

## Targets and Result Shapes

Use the canonical `search_target` values:

| Target | Use | Result shape | Empty `query` |
|---|---|---|---|
| `search` | Default theme discovery across high-signal claims and broad passage cards | Structured finding rows | Recent high-signal claims only; generic passages are excluded |
| `claims` | Normalized, decision-relevant executive claims | Structured finding rows with claim semantics | Recent claims |
| `passages` | Substantive topics that were not promoted to claims | Structured finding rows with claim-only fields null | Recent passage cards |
| `pressure_points` | Stored refusal and declined-to-confirm rows | Structured refusal rows | Recent refusal rows |
| `appearances` | Browse the video-level catalog | Video metadata rows | Recent catalog rows |
| `coverage` | Test company-level structured-corpus coverage | Company inventory rows | Company inventory |
| `counts` | Count the claims that `claims` finds, for trends, counts, and rankings | `total_claims`, claims per month, `by_speaker`, `by_publisher` | Counts every claim that matches the filters |
| `transcript` | Read the stored full text of one appearance or document | The text in pages, one row per speaker turn | Not used; needs `appearance_id` |

`pressure_points` is not a complete map of interviewer questions or every
Q&A exchange. It contains the structured refusal/declined-to-confirm subset.

The public shapes differ:

- `search`, `claims`, `passages`, and `pressure_points` return
  `result_kind`, `canonical_paraphrase`, speaker, primary ticker, topic
  labels, video title/channel/publication metadata, lexical relevance, and
  `source_url`: a timestamped YouTube deep link for a video, the episode page
  for a podcast, or the document page for an official document (a PDF
  transcript links to the page the finding is on, `...pdf#page=4`). With
  `detail=true` they also carry `institution`, `document_kind`, and
  `event_date`, null on interview rows.
- `appearances` returns video-level title/channel/publication/type metadata,
  primary ticker, attribution fields, matching-claim count, URL, relevance,
  and `institution`, `document_kind`, and `event_date` (null on interview
  rows).
- `coverage` returns company-level appearance count, publication-date span,
  covered channels, structured-claim count, and low-confidence-attribution count.
- `transcript` returns the title, channel, dates and `source_url` of one
  appearance, and rows with `turn`, `speaker`, `role`, `start_s`, `text` and
  `source_url`. `total_characters` gives the length of the whole text. A long
  turn comes as several rows with the same `turn` number. `start_s` is null
  for an official document. A null `source_url` on a row means that the
  `source_url` of the result applies.

## Parameters and Applicability

| Parameter | Guidance |
|---|---|
| `query` | One to three key words; a row must contain most of them. Empty strings browse according to the target table above |
| `search_target` | One of the values in the table above |
| `company` | Comma-separated tickers and company names, mixed freely (`"NVDA,OpenAI,Federal Reserve"`). A stored ticker matches the appearance's company or a section subject with that ticker; any other value is matched as the name of a company, institution, or organisation a section is about, ignoring punctuation, a leading "The", and corporate suffixes (`"NVIDIA Corp."` finds NVIDIA; `"open ai"` finds OpenAI; `"Alphabet"` also reaches GOOGL rows). The result records `company_tickers`, `company_names`, `company_matched`, and `company_unmatched`; a value that matches nothing returns no rows and up to five possible matches under `company_unmatched`, not an error. The `appearances` and `coverage` targets also match every value, upper-cased, against the entity references of claims (products, rivals, partners such as `"CUDA"` or `"ChatGPT"`); a value found only there still filters those targets and is listed under `company_references`. Alternate spellings can return different `appearances` or `coverage` rows because reference names are matched exactly (`"open ai"` and `"OpenAI"` select the same subject but not the same references); the claims rows are the same |
| `company_filter` | Old name of `company`, still accepted with the same behaviour; the response note asks for a plugin update. Do not pass both |
| `person` | Case-insensitive name substring over finding and/or appearance speaker metadata |
| `sort` | `relevance` (default) or `newest`, with the exact ordering described above |
| `appearance_type` | Interviews: `podcast`, `tv_interview`, `conference`, or `other`. Official documents: `speech`, `tv_interview`, `statement`, `minutes`, `press_conference`, `testimony`, `hearing`, or `other` (see Official Documents). Applies to every target |
| `institution` | Case-insensitive substring of the institution that published an official document (`"Bank of Japan"`, `"Federal Reserve"`). Returns only official documents; interview rows have no institution. Combines with `show` and `channel`: when more than one of the three is given, rows that match any of them are returned |
| `country` | ISO code of the publishing institution's jurisdiction (`"US"`, `"IN"`, `"EU"` for the European Central Bank). Restricts every target to official documents of that jurisdiction |
| `claim_family` | Claim-ontology code; invalid values return the vocabulary |
| `date_from`, `date_to` | Inclusive YYYY-MM-DD publication/upload-date bounds |
| `detail` | Adds normalized claim and attribution fields to finding targets; does not expose source text |
| `show` | Case-insensitive substring of a podcast show name (`"Odd Lots"`). Returns only podcast episodes. The exact stored show names for a company are listed by `coverage`, so read it first when the name is unknown |
| `channel` | Case-insensitive substring of a YouTube channel name (`"Bloomberg Television"`). Returns only YouTube videos. When more than one of `show`, `channel`, and `institution` is given, rows that match any of them are returned: `show="Bloomberg", channel="Bloomberg"` returns Bloomberg podcast episodes and Bloomberg YouTube videos in one call. The exact stored channel names for a company are listed by `coverage` |
| `appearance_id` | For `transcript` only: the `video_id` of an `appearances` row, or the `result_id` of a claim or passage row |
| `limit` | One page of 1-50 rows; default 15. Does not apply to `transcript` |
| `offset` | Ranked rows to skip before the page; default 0. `limit=15, offset=15` returns rows 16-30 of the same ranking. Every result carries `has_more` and, when more rows follow, `next_offset`; pass that as `offset` for the next page, with the other parameters unchanged. `row_count` is the number of matching rows; when `row_count_is_minimum` is true more rows can match, and `truncated` stays true on the last page |

Detail does not change catalog rows.
A `claim_family` filter suppresses passage-card retrieval from blended
`search`, is incompatible with `search_target="passages"`, and requires
matching structured claims for `appearances` or `coverage`. With
`detail=true`, passage rows still have null claim-only fields. Detail never
returns the full text (use `transcript`), caption/evidence spans, extraction
prompts, or other internal provenance.

Every call returns at most 50 rows in one page. A relevance search ranks its
best 400 rows, and `pages_stop_at` says where its pages stop; to read further
rows, use `sort="newest"` or a narrower search. For a comparison, read every
page, or tell the user that the answer covers only the rows that you read.
When the result says `has_more`, read the next page with the same parameters
and `offset=next_offset`, or narrow with
`company`, `person`, `show`, `channel`, target, `appearance_type`,
`institution`, `country`, `claim_family`, or a smaller publication-date
window and synthesize bounded calls.

A `transcript` page holds up to 50 rows and about 12,000 characters. A long
interview or a long set of minutes has many pages. Read every page before you
summarize the whole text or say that a subject is not in it, or tell the user
which part you read.

For a breakdown that `counts` does not give, `run_sql` can count the rows
of `transcripts.appearance_claims`, the one `transcripts` table it reads.
Each claim has the `published_at`, `event_date`, and `institution` of its
appearance, with `speaker`, `claim_family`, and `topic_path`; `event_date`
and `institution` are null for podcasts and videos. An `institution` value
is the full name of one publisher ("Federal Reserve Bank of New York" is not
"Federal Reserve"), so list the names before you filter:

```sql
SELECT date_trunc('month', published_at)::date AS month, claim_family, count(*)
FROM transcripts.appearance_claims
WHERE institution = 'Federal Reserve'
  AND published_at >= DATE '2026-01-01'
  AND search_tsv @@ websearch_to_tsquery('english', 'tariffs')
GROUP BY 1, 2
ORDER BY 1, 3 DESC;
```

A `search_tsv` condition is checked claim by claim after the other
conditions, so give it an `institution` or a short `published_at` range. To
count the claims that hold some words across all publishers, use
`search_target="counts"`.

## Evidence Discipline

`canonical_paraphrase` is a normalized public-safe paraphrase, not a
transcript quotation. Never put it in quotation marks or claim it preserves
the speaker's exact words. Every reported finding should include:

- person and role when returned;
- company/ticker when available;
- video publication date, and `event_date` for an official document when it
  differs;
- video title and channel, or document title and institution;
- timestamped YouTube link, or the document page link.

Use phrasing such as “In a video published on 2026-05-12, X said that ...” or
“In the minutes of the FOMC meeting of 2026-07-29, published 2026-08-19, the
Committee ...” and cite the link. If exact wording, tone, hedging, or rhetorical emphasis is
load-bearing, quote only the row's `verbatim_quote` or the text of a
`transcript` page, and follow the timestamped link to independently verify the
source before making a tone claim. The text of a podcast or video comes from
speech recognition or captions, so names and numbers in it can be misheard.
`detail=true` does not relax this rule.

Absence must be scoped: “No matching structured row appeared in these bounded
lexical searches over the covered companies and publication dates.” It does
not prove the person never discussed the subject. Before drawing even that
limited conclusion, inspect `coverage`, retry company-native synonyms, and
disclose the targets, filters, date window, and row cap.

## Five Workflows

### 1. Coverage and date-window selection

1. Call `search_target="coverage"`, usually with one or more exact tickers.
   For a central bank, pass `institution` or `country` instead and read the
   single `UNATTRIBUTED` row it returns.
2. Read the company-level appearance count, publication-date span, show and
   channel inventory, structured-claim count, and attribution count.
3. If attribution is material, inspect `appearances` for the relevant company
   or person rather than treating an acquired-video count as structured
   coverage.
4. Choose a publication-date window supported by both coverage and the user's
   question. State that publication date may differ from event date.

Coverage is an inventory check, not evidence that a topic was or was not
discussed.

### 2. Broad theme sweep and drill-down

1. Check `coverage` for any named companies.
2. Run a concise theme query with `search_target="search"` and
   `sort="relevance"`.
3. Inspect `result_kind` and match quality. Do not silently treat a loose
   result as support for every query term.
4. Retry one or two company-native synonyms when recall matters.
5. Drill down with `claims` for normalized decision-relevant positions and
   `passages` for broader context. Use `pressure_points` only for refusals.
6. Deduplicate repeated cards from the same timestamp and keep claim versus
   passage evidence labeled.

### 3. Person or company timeline

1. Check `coverage`, then choose explicit `date_from` and `date_to`.
2. Filter by ticker and/or `person`, by `show` or `channel` for one podcast
   or YouTube channel, or by `institution` for a central bank's own
   timeline; use `appearances` first when identity or attribution
   needs confirmation.
3. Search the theme with explicit `sort="newest"`.
4. If the window is large, split it into non-overlapping date ranges, or
   page through one ranking with `offset=next_offset` until `has_more` is
   false, rather than relying on one page.
5. Order findings by publication date and preserve venue, audience, and topic
   context. A wording difference between paraphrases is not evidence of a tone
   or position change.

### 4. Cross-company theme comparison

1. Run `coverage` for all tickers and choose a comparable publication window.
2. Use the same concise query, synonyms, target, sort, and date bounds for each
   company, preferably in separate calls so a prolific company cannot consume
   the shared row cap.
3. Compare only like result kinds. Separate a structured claim from a broad
   passage card or refusal.
4. Report unequal coverage and lexical misses. Do not convert more returned
   rows into “greater executive emphasis” without a denominator and sampling
   argument. For counts by month, speaker, or publisher, call
   `search_target="counts"` with the same query and filters: it counts every
   matching claim, not one page of rows.

### 5. Media versus earnings

1. Check `search_media_appearances(search_target="coverage")` and
   `search(companies=[...], sources=["documents", "calls"])` first.
2. Align ticker, person, theme, and comparable dates/fiscal periods. A video's
   publication date is not automatically an earnings-call period.
3. Search media using the theme sweep above. Search earnings calls with
   `search`, the same concise vocabulary, the comparable `fiscal_period` or
   `calendar_period`, and `sources=["calls"]` or `["pressure_points"]`.
4. Keep evidence classes separate. The words in quotation marks of a call
   statement may support a quotation, and so may a media `verbatim_quote` or
   the text of a media `transcript` page; media `canonical_paraphrase` supports
   only a paraphrase.
5. Describe media as statements made “outside an earnings call.” Do not imply
   the appearance was necessarily unprepared.
6. Do not infer a tone shift from paraphrase wording alone. Separate a real
   change in position from differences in venue, audience, question, and date.

The synthesis should identify what is genuinely consistent or changed across
the two evidence sets, name the contextual alternatives, and state what further
source verification would falsify the interpretation.
