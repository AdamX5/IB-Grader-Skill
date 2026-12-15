# report.json — the data behind the HTML report

The overseer writes this file; `scripts/build_report.py` checks it and puts it
into `templates/report.html`. Every field below is required unless marked
optional. Text fields are plain text; `**bold**` and `*italic*` work in the
fields marked *rich*. Page numbers are pages of the student's file as the
report shows it (for a typed or pasted essay, the A4 pages the grader made).

A "point" is a two-item list: `["sentence", [page, page...]]`. The report adds
the page link after the sentence.

```jsonc
{
  "title": "English A Lang & Lit · HL essay",   // component, short
  "session": "May 2028",                          // the student's exam session
  "criteriaFor": "May 2028",                      // the session the criteria were checked for
  "grade": 6,                                     // a number (1-7), a letter ("B"), or null when no boundaries are loaded
  "gradeScale": ["1","2","3","4","5","6","7"],    // from the criteria spec, lowest first
  "gradeMax": 7,                                  // optional, numeric scales only
  "total": 16, "max": 20,                         // aggregate total_final, and the criteria's total_max
  "boundaries": null,                             // the spec's grade_boundaries, or null

  "rubric": {                                     // from the LOCAL (word-for-word) criteria file
    "source": "Language A: language and literature guide, first assessment 2026, pp. 51-53",
    "criteria": { "A": { "qs": ["guiding question", "..."], "desc": ["descriptor for 0", "for 1", "..."] } }
    // desc has one entry per mark, 0..max. For a band such as "5-6", repeat the band's
    // descriptor for each mark in it. Word for word: never paraphrase.
  },

  "criteria": [{
    "id": "A", "name": "Knowledge, understanding and interpretation",
    "mark": 4, "max": 5,                          // the final mark (aggregate "final")
    "band": [3, 5],                               // lowest and highest mark the examiners gave
    "level": "4 of 5",                            // short label; use the guide's level name if it has one, else "<mark> of <max>"
    "strand": {
      "sum": "rich: two or three sentences on why this mark",
      "not": "rich: why it is not the mark above (or what secured the top mark)",
      "meet": ["rich: what would reach the mark above", "..."]   // may be empty at the top mark
    },
    "fb":  [["point", [2, 4]]],                   // feedback, two to four points
    "yes": [["what works", [1]]],                 // may be empty
    "no":  [["what holds it back", [4]]]          // may be empty
  }],

  "general": [["point", [2, 4]]],                 // three points: main strength, second strength, biggest weakness
  "flags": [{ "t": "Quotations have no page numbers", "p": [2] }],   // optional: requirement and mechanical problems ("Check before you submit")

  "annotations": [{
    "id": "a1", "c": "A",                         // unique id; criterion id
    "type": "strength | suggestion | weakness | question",
    "page": 2,                                    // where the quote is
    "quote": "exact words from the essay, 4 to 25 words, on one page",
    "text": "the comment: what is happening here and what to do about it"
  }],

  "plan": [{                                      // Next steps, in the order to do them
    "c": "A",                                     // criterion, or null for the "Before you submit" section
    "t": "Before you submit",                     // only when c is null
    "why": "one sentence: what this section fixes and why it comes here",
    "steps": [{
      "id": "s1",                                 // unique
      "t": "short imperative title",
      "gain": 1,                                  // realistic marks gained; 0 for requirement steps
      "min": 60,                                  // effort estimate, minutes
      "req": true,                                // optional: a requirement step
      "fixes": ["a2", "a3"],                      // annotation ids this step resolves
      "how": [{ "p": 4, "t": "the action, two or three sentences (see overseer step 6)", "fix": ["listner", "listener"] }]
      // "fix" is optional, only for small mechanical corrections
    }]
  }],

  "examiners": [{                                 // one per council member, in role order
    "name": "Moderator",
    "does": "one sentence: the role's lens",
    "marks": { "A": 3, "B": 4 },
    "catches": [{ "page": 2, "text": "Noticed that ..." }]   // what this member caught that others did not; may be empty
  }]
}
```

`build_report.py` refuses the file if: a criterion's mark is outside 0..max,
`total` is not the sum of the marks, an annotation names an unknown criterion
or has an empty quote, a step's `fixes` names an unknown annotation, a
`desc` list does not have one entry per mark, or an id is repeated. Fix the
data; never edit the HTML.
