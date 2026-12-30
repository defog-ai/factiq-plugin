# Statements Outside Earnings Calls

Use this playbook for questions about what was said outside earnings calls: by
company executives, investors, analysts and economists in podcasts, television
interviews and conference talks; by central banks in speeches, statements,
minutes, press conferences and testimony; and by governments in readouts, joint
statements, speeches and press briefings. It covers what is held, theme sweeps,
timelines, comparisons of companies or governments, and comparisons with
earnings calls.

`references/data/media.md` says which documents are stored, which filters
`search` has for them, and how to quote and count. Read it first. This page
gives the steps.

## Before You Search

- **Take the question apart.** The topic goes in `query`, in one to three key
  words. The speaker goes in `person`, the bank, office, show or channel in
  `publisher`, the kind of document in `document_type`, the country in
  `countries`, and the period in `date_from` and `date_to`.
- **Use the speaker's own words.** A company says "accelerators" where a reader
  says "AI chips". When a search finds little, try one or two synonyms, one
  search for each.
- **Read each text before you use it.** A text can hold the words of the query
  and speak about another subject.
- **Dates are the days of publication.** The minutes of a meeting come out weeks
  after it. Give the `event date` for what was discussed and the day of
  publication for when it became public.

## Five Workflows

### 1. What is held, and for which dates

```
search(publisher="Bank of Japan")
search(companies=["NVDA"], sources=["documents", "interviews"])
search(person="Jensen Huang")
```

1. A search without `query` gives the newest documents of a publisher, a show or
   a company, or the newest quotes of a person.
2. Choose a period in which there are documents and which fits the question.
3. State the period in the answer. The list says what is stored, not what was
   said on a topic.

### 2. A theme across speakers

```
search(query="data center power", sources=["interviews"], date_from="2026-06-01")
```

1. Search the theme without a person or a company.
2. Repeat it with one or two synonyms, and with `sources=["official"]` when
   central banks or governments can speak about it.
3. Read on with the `offset` that the result gives until the new texts no longer
   add a point.
4. Open the two or three documents that carry the answer with `fetch`, and read
   the words around the quote.
5. Group the statements by position, not by speaker, and name who holds each.

### 3. The timeline of a person or an institution

```
search(query="rate cuts", person="Christopher Waller", newest_first=true)
search(query="inflation outlook", publisher="Bank of Japan", document_type="press_conference", newest_first=true)
```

1. Search the topic with `newest_first=true` and explicit dates.
2. For a long period send one search for each part of it. One result then does
   not hold only the newest months.
3. Order the statements by date, with the place and the audience of each.
4. Two different wordings are not a change of position. Compare the same topic,
   in the same kind of document, and quote both.

### 4. A comparison of companies or governments

```
search(query="export controls", companies=["NVDA"], sources=["interviews"], date_from="2026-01-01")
search(query="tariffs", sources=["official"], countries=["CN"], date_from="2026-01-01")
```

1. Send the same search, with the same words and dates, once for each side. In
   one shared result the side with the most documents takes the most places.
2. Say how many documents each side has in the period when the numbers differ
   much.
3. A readout is the record of one government. Put the two readouts of a meeting
   beside each other, and name what only one of them says.
4. More texts are not more emphasis. For numbers by month, speaker or publisher
   count with SQL: see **Count** in `references/data/media.md`.

### 5. Statements beside earnings calls

```
search(query="capacity", companies=["MU"], sources=["interviews"], date_from="2026-06-01")
search(query="capacity", companies=["MU"], sources=["calls"], calendar_period="2026Q3 to 2026Q4")
```

1. Match the company, the person, the topic and the dates. The publication date is
   not automatically an earnings-call period: an interview in October can speak
   about the quarter before it.
2. Use the same words in both searches. For the questions that analysts pressed
   on add a search with `sources=["pressure_points"]`.
3. Keep the two kinds of evidence apart in the answer, with a quote and a link
   for each.
4. Say "outside an earnings call". Do not say that the person spoke without
   preparation.
5. Do not infer a change of tone from the wording alone. First name the
   differences in venue, audience, question, and date.

## Evidence Discipline

- Quote only the words in “ ” of a result and the text of a document. Give the
  person and role, the show or publisher, the date and the link.
- The text of a podcast or video comes from speech recognition. Check a name or a
  number that carries the answer against the recording.
- "No matching text was found in these searches, over these dates" is a correct
  sentence. "They never discussed it" is not. Before you write the first one, look
  at what is held (workflow 1) and try synonyms.
- The answer says what agrees and what differs between the sources, which other
  reading is possible, and which document would change the conclusion.
