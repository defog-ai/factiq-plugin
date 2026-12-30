# Interviews, speeches and official documents

`search` has what people and institutions said outside earnings calls, and needs
no company for it. `fetch` opens the full text of one document. The steps for a
timeline, a comparison of companies or of governments are in
[media-intelligence.md](../report-patterns/media-intelligence.md).

## What is stored

- **Podcasts, TV interviews and conference talks** of executives, investors,
  analysts and economists. They speak about listed companies, about others
  (OpenAI) and about markets.
- **Central banks and monetary authorities**, from late 2025: speeches,
  testimony, policy statements, minutes and press conferences of the Federal
  Reserve, the ECB, the Bank of England, the Bank of Japan, the Reserve Bank of
  India and others.
- **Heads of government and foreign ministries** of the US, the UK, India,
  China, Russia, Japan, Taiwan and Brazil, from 2024: records of calls and
  meetings, joint statements, speeches and press briefings. Also India's Press
  Information Bureau, and the hearings of two UK parliament committees (the
  Treasury Committee and the Lords Economic Affairs Committee).
- **US presidents from January 1993**: the Compilation of Presidential
  Documents, with remarks, news conferences, letters, executive orders and
  proclamations.

A search without `query` lists the documents that are stored, the newest first:
`search(publisher="Bank of Japan")`.

## Ask

```
search(query="rate cuts", person="Christopher Waller")
search(query="services inflation", publisher="Bank of England", document_type="minutes")
search(query="trade agreement", sources=["official"], countries=["IN"])
search(query="OpenAI compute", sources=["interviews"], date_from="2026-06-01")
```

- One to three key words in `query` find more than a long question. Put the rest
  in `person`, `publisher`, `document_type`, `countries` and the dates. Try a
  synonym before you say that nothing was found.
- `countries` with `sources=["official"]` selects the government and the central
  bank of a country. The ECB is `"EU"`.
- Write a company that is not listed in `query`, not in `companies`.
- `companies` keeps the interviews in which a listed company speaks or is spoken
  about. A speech of another central bank about the ECB is not a document of the
  ECB: for that use `publisher`.
- For a timeline set `newest_first=true` and dates, and read on with `offset`.

The section "People, central banks, governments and shows" of
[company-search.md](company-search.md) has all values of these filters.

## Read a document

Each quote and passage has an id. `fetch` with that id reads the document from
there, and with the number before the dot from its start. When the text goes on,
the result gives the id to read on. The text of a podcast or video is made by
speech recognition, which can mishear words and names. The text of an official
document comes from the page or file of its publisher.

## Quote

- Quote only the words in “ ” and the text of documents. The short form before a
  quote is FactIQ's summary: never put it in quotation marks.
- “a spoken translation” behind a quote means that these are not the exact words
  of the speaker. “words of …, which reports what the speaker said” means that a
  government reports what was said in a meeting or a call. Say so.
- A record of a meeting is the view of one government. Say whose record it is,
  and do not give it as the words of the other side.
- In a press conference the speaker `Questioner` is a journalist. The question is
  not the position of the institution.
- Give the speaker, the publisher or show, the date and the link. The day of a
  document is the day of its publication. `event date` is the day of the meeting,
  speech or hearing when that was another day: "In the minutes of the FOMC
  meeting of 2026-07-29, published on 2026-08-19, …".
- "No matching text was found in these searches" is correct. "They never said it"
  is not: a person can say it in a place that is not stored.

## Count

A result of `search` is a choice of the best texts, not a count. For a trend or a
ranking ("does the Fed speak more about tariffs than in January, and who does?")
count the statements with `run_sql` in `transcripts.appearance_claims`, when the
plan of the account includes it: by month, `institution`, `speaker`,
`claim_family` or `topic_path`.

```sql
SELECT date_trunc('month', published_at)::date AS month, speaker, count(*)
FROM transcripts.appearance_claims
WHERE institution = 'Federal Reserve'
  AND published_at >= DATE '2026-01-01'
  AND translation_of IS NULL
  AND search_tsv @@ websearch_to_tsquery('english', 'tariffs')
GROUP BY 1, 2
ORDER BY 1, 3 DESC;
```

- `translation_of IS NULL` counts an event that was published in two languages
  once.
- `institution` is the full name of one publisher: "Federal Reserve Bank of New
  York" is not "Federal Reserve". List the names before you filter. It is empty
  for podcasts and videos.
- A condition on `search_tsv` is checked statement by statement. Give it an
  `institution` or a short range of `published_at`.
- The Compilation of Presidential Documents and other texts without statements
  are not in that table.
