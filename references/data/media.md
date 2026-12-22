# Media appearances

| Tool | Purpose |
|---|---|
| `search_media_appearances` (`query`, `search_target?`, `company?`, `person?`, `sort?`, `appearance_type?`, `claim_family?`, `date_from?`, `date_to?`, `detail?`, `limit?`, `offset?`, `institution?`, `country?`, `show?`, `channel?`, `company_filter?`, `appearance_id?`) | Three kinds of source: (1) what company executives, investors, fund managers, analysts, economists, journalists, and other guests said on podcasts, TV interviews, and at conferences outside earnings calls; (2) documents that central banks and monetary authorities published from late 2025 onward: speeches, testimony before legislatures, policy statements, meeting minutes, press-conference transcripts, press releases, blog posts, interviews, and reports from the Federal Reserve Board and the regional Reserve Banks, the European Central Bank, the Bank of England, the Bank of Japan, the Reserve Bank of India, the People's Bank of China, the Bank of Korea, the Hong Kong Monetary Authority, Taiwan's central bank, and the national central banks of the euro area and other EU members ; (3) documents that heads of government and foreign ministries published, mostly from 2024 onward, in the US, the UK, India, China, Russia, Japan, Taiwan, and Brazil: readouts of leaders' calls and meetings, joint statements, speeches, statements, and spokesperson briefings (India's Press Information Bureau publishes for all its ministries), and hearings of the UK Parliament Treasury Committee and Lords Economic Affairs Committee. A document in another language yields English paraphrases; its title may stay in the source language. Use it for what Fed, ECB, or other central-bank officials said, and for what a government said about another country, not only for what executives said. **Search with one to three key words** in `query` (`"inflation outlook"`, `"export controls"`) and put the speaker in `person`, the publisher in `institution`, and the kind of document in `appearance_type`. A returned row holds every query word or, when no row does, more than half of them, so a long question returns few or no rows; retry with the speaker's own vocabulary or a synonym before concluding there is no coverage. Retrieval is deterministic and lexical over precomputed public-safe paraphrases; **no serving-time model** interprets or expands the query. Strict full-text matching (all query words) runs first, and loose full-text matching (more than half of the query words) only when strict finds no candidates; when no row holds more than half, the rows that hold the most query words come with `partial_match: true`. When no row holds a query word, the result has no rows: claims and passages are not matched by similar spelling, so check the spelling of a query that returns nothing, and read the `note`. Only the `appearances` target also matches video titles and channel names of similar spelling. Claims cover listed and unlisted companies (OpenAI, DeepSeek, MiniMax), institutions (central banks, regulators), and whole markets and industries, not only the speaker's own employer. Targets are `search` (default claims + passages blend), `claims`, `passages`, `pressure_points`, `appearances`, `coverage`, `episodes` (every podcast feed episode, transcribed or not), `counts` (how many claims `claims` finds with the same query and filters: `total_claims`, claims per month in `results`, and the speakers and publishers with the most claims in `by_speaker` and `by_publisher`), and `transcript` (the stored full text of one appearance or document, named by `appearance_id`, in pages). `sort="relevance"` ranks lexical score before publication date; `sort="newest"` ranks publication date before lexical score. `company` takes comma-separated tickers and company names together (`"NVDA,OpenAI,Federal Reserve"`): a stored ticker matches by ticker, and any other value matches the name of the company, institution, or organisation a section is about, ignoring punctuation, a leading "The", and corporate suffixes (`"NVIDIA Corp."` finds NVIDIA; `"Alphabet"` also reaches GOOGL rows). Each result records `company_tickers`, `company_names`, `company_matched`, and `company_unmatched`; a name that matches nothing returns no rows plus up to five possible matches under `company_unmatched`, so retry with one of them. For `appearances` and `coverage`, each value is also matched exactly, upper-cased, against the entity references of claims (products, rivals, partners such as `"CUDA"`) and listed under `company_references` when found only there, so alternate spellings can return different rows. `company_filter` is the old name of `company` and still works, but do not pass both. `company` matches what a claim is about, not who published it (`company="European Central Bank"` also returns a Bank of England speech about the ECB). To select a publisher, use `institution`, a case-insensitive substring of the publishing institution (`"Bank of Japan"`, `"Bundesbank"`), or `country`, the ISO code of its jurisdiction (`"US"`, `"IN"`, `"EU"` for the European Central Bank; `country` also returns that country's government publishers, which keep their own names, such as `"President of Russia"`); either one restricts every target to official documents, and `coverage` then returns one `UNATTRIBUTED` row with the document count, date span, and claim count. `person` is a case-insensitive speaker-name substring; `show` is a case-insensitive podcast show-name substring (`"Odd Lots"`, podcast episodes only) and `channel` a case-insensitive YouTube channel-name substring (`"Bloomberg Television"`, YouTube videos only); when more than one of `show`, `channel`, and `institution` is given, rows that match any of them are returned; `coverage` lists the stored show and channel names for each company. `appearance_type` values are `podcast`, `tv_interview`, `conference`, and `other` for interviews, and for official documents `speech` (also blog posts and opening remarks), `tv_interview` (published interviews), `statement` (also implementation notes, government readouts, and joint statements), `minutes` (also summaries of opinions), `press_conference` (also spokesperson briefings), `testimony`, `hearing` (UK parliament committee hearings), and `other` (press releases, reports, projections). `claim_family`, inclusive `date_from`/`date_to`, and `detail` narrow further. `limit` is one page of 1-50 rows and `offset` skips that many ranked rows; every result carries `has_more`, and `next_offset` when more rows follow. `row_count` gives the number of matching rows; when `row_count_is_minimum` is true more rows can match, and `truncated` stays true on the last page. A relevance search ranks its best 400 rows, and `pages_stop_at` says where its pages stop: to read further rows, use `sort="newest"` or narrow the search. Dates are the publication/upload date, not necessarily the event date; an official document also carries `event_date`, the date of the meeting, speech, or hearing (FOMC minutes are published about three weeks after the meeting). `claim_family` makes blended search claims-only, is invalid with `passages`, and requires matching claims for catalog targets. Finding rows expose `result_kind`, `canonical_paraphrase`, speaker/topic/video metadata, relevance, and `source_url`: a timestamped YouTube URL for a video, the episode page for a podcast, or the document page for an official document (a PDF transcript links to the page, `...pdf#page=4`); for an official document, `channel` is the institution name. `appearances` returns video-level metadata, attribution, matching-claim count, URL, relevance, and `institution`, `document_kind`, and `event_date` (null on interview rows); `coverage` returns company-level structured corpus counts and date/channel inventory. `detail=true` adds normalized claim/attribution fields plus `institution`, `document_kind`, and `event_date` to finding rows, but not the full text (use `search_target="transcript"` for it) or evidence spans; claim-only fields remain null on passages and detail does not change catalog rows. Never put `canonical_paraphrase` in quotation marks or claim it is verbatim; when exact wording matters, quote `verbatim_quote` or the text of a `transcript` page, and follow the timestamped or document source to check tone. In a press-conference transcript, a row whose speaker is `Questioner` is a journalist's question, not the institution's position. Empty-query behavior and the complete workflow are in `references/report-patterns/media-intelligence.md`. |

- For media, narrow by ticker, person, show, channel, institution, dates,
  target, appearance type, and claim family, or read the next page with the
  same parameters and `offset=next_offset` while the result says `has_more`.
  `row_count` gives the number of matching rows (a minimum when
  `row_count_is_minimum` is true). A relevance search stops after its best
  400 rows (`pages_stop_at`); use `sort="newest"` to read further. For a
  comparison, read every page, or tell the user that the answer covers only
  the rows that you read. Synthesize multiple bounded searches; do not use
  SQL to read text. For the full text of one appearance, use
  `search_target="transcript"`. A returned row holds every query
  word; when no row does, more than half of the words; when no row does,
  fewer, with `partial_match: true`. A query that finds no rows says why in
  `note`: `match_rule` gives the word stems of the query, and with `person`,
  `institution` or `country`, `filter_facts` gives the stored claims that
  these filters keep without the query words (number, first and last date,
  speaker names or institutions, and the claims that hold each query word).
  Read it before you say that nothing is held on a person. `person` matches
  a part of a name: `matched_speakers` lists the speaker names of the rows
  that the search read, so read the `speaker` column of each row.

#### Media target/filter quick reference

| Target | Use and empty-query behavior |
|---|---|
| `search` | Default blend of high-signal claims and broad passage cards. Empty query browses recent high-signal claims only, without generic passages |
| `claims` | Structured, decision-relevant claims by executives, investors, analysts, central-bank officials, government officials, and other guests. Empty query browses recent claims |
| `passages` | Broader substantive topics not promoted to claims. Empty query browses recent passage cards |
| `pressure_points` | Stored refusal / declined-to-confirm rows, not a complete interviewer-Q&A map. Empty query browses recent refusals |
| `appearances` | Video-level title, channel, publication date, type, attribution, claim-count, URL, and relevance rows. Empty query browses the catalog |
| `coverage` | Company-level structured corpus inventory: appearance/claim counts, date span, covered channels, and attribution status. Empty query returns the inventory |
| `episodes` | Every episode the podcast feeds listed, transcribed or not, newest first, with the reason an episode was not transcribed. No quotes. `show` names the show; every query word must be in the title |
| `counts` | The number of claims that `claims` finds with the same query and filters: `total_claims`, claims per month of the publication date (per year when the span is longer than 48 months), and the 50 speakers and publishers with the most claims. No rows of text; `sort`, `detail`, `limit` and `offset` do not apply. Passage cards are not counted |
| `transcript` | The stored full text of one podcast, video or official document, in pages. Needs `appearance_id`; no text search, and every other parameter except `offset` is ignored |

All targets accept `company`, `person`, `show` (podcast show name; returns
only podcast episodes), `channel` (YouTube channel name; returns only YouTube
videos), `appearance_type`, `claim_family` where compatible, publication-date `date_from`/`date_to`, `limit`, and
`offset`; finding targets also support `detail`.
`institution` (publisher-name substring) and `country` (ISO code, `EU` for
the European Central Bank) restrict any target to official documents;
when more than one of `show`, `channel`, and `institution` is given, rows
that match any of them are returned;
`company` matches the subject of a claim, not its publisher.
`claim_family` suppresses passage cards in `search` and cannot be combined
with `passages`. Catalog rows are not expanded by `detail=true`.

Start with `coverage` before absence claims. Use `search` plus
`sort="relevance"` for a theme sweep, then drill into `claims` and
`passages`. Use explicit `sort="newest"` plus date filters for a timeline.
For a trend, a count, or a ranking ("is the Fed talking about tariffs more
than in January, and who talks about them most"), use `counts`: a page of
rows is a sample, and `counts` counts every matching claim. Then read
`claims` rows for the quotes.
If a result says `has_more`, read the next page with the same parameters and
`offset=next_offset`, or narrow by ticker, person, show, channel, target,
appearance type, institution or country, claim family, or date window.
`row_count` gives the number of matching rows (a minimum when
`row_count_is_minimum` is true). A relevance search stops after its best 400
rows, and `pages_stop_at` says where; use `sort="newest"` to read further. For
a comparison, read every page, or tell the user that the answer covers only
the rows that you read.
To read one appearance or document in full, for example a speech, the minutes
of a meeting or an interview, call `search_target="transcript"` with
`appearance_id`: the `video_id` of an `appearances` row, or the `result_id` of
a claim or passage row. Each row holds `turn`, `speaker`, `role`, `start_s`,
`text` and `source_url`. A page holds up to 50 rows and about 12,000
characters, so a long interview has many pages: read the next one with
`offset=next_offset` while `has_more` is true, and search first when only one
topic is needed. A long turn comes as several rows with the same `turn`
number. A null `source_url` on a row means that the `source_url` of the result
applies. The text of a podcast or video comes from speech recognition or
captions, so names and numbers in it can be misheard. The one
`transcripts` table that `run_sql`
reads is `transcripts.appearance_claims`: one row per claim, with
`verbatim_quote`, `speaker`, `claim_family`, `topic_path`, and the
`published_at`, `event_date`, and `institution` of its appearance. Use it
for a breakdown that `counts` does not give, such as claims per month for
one institution and claim family. No other `transcripts` table is readable.

Media findings are sourced paraphrases; only `verbatim_quote` and the text of
a `transcript` page can be quoted. Attribute person, company/ticker when
available, publication date, title/channel, and the timestamped link. For an
official document, attribute the institution, the document title, the
publication date, the `event_date` when it differs, and the document link.
`canonical_paraphrase` must stay outside quotation marks. Verify the linked
source independently when exact wording or tone is material. For coverage,
theme sweeps, timelines, cross-company work, and media-vs-earnings comparison,
read `references/report-patterns/media-intelligence.md` before searching.
