---
slug: <kebab-case-slug>
component: <human name, e.g. "Biology internal assessment">
subject: <subject, or "any" for EE/TOK>
programme: <DP | CP | DP, CP>   # CP students also take DP courses, so DP subject files serve them too
status: <verified | structure>   # verified: a local/ file made word for word from a guide and passed guide.py verify
                                 # structure: a repository file with names, maxima and scale only (no IB text)
source: <exact guide title and edition, with pages, e.g. "Biology guide, first assessment 2025, pp. 80-86">
guide_file: <file name of the guide it was made from (local files only)>
first_assessment: <YYYY>
last_assessment: <YYYY or "current">
word_limit: <number or null>
verified_by: <"guide.py verify passed", date>
---

# <Component name>

## Formal requirements

List only what the guide states: word/page limit and what counts towards it,
mandatory components (RQ, prescribed title, forms, bibliography), and what
happens if a requirement is not met — **only if the guide says**.

## Machine-readable spec

Bands must cover 0..max for each criterion with no gaps or overlaps.
`grade_boundaries` may be null. If present, set `boundaries_indicative`
to true unless they are the published boundaries for a specific session.
`grade_scale` lists the grades lowest first: `["1","2","3","4","5","6","7"]`
for Diploma subjects, `["E","D","C","B","A"]` for TOK, the Extended Essay
and CP core components. Boundary grades must be on the scale. With no
boundaries the report shows the total mark and no grade.

```json criteria-spec
{
  "component": "<slug>",
  "mode": "analytic",
  "total_max": 0,
  "criteria": [
    {
      "id": "A",
      "name": "<criterion name>",
      "max": 0,
      "bands": [
        { "label": "0", "min": 0, "max": 0 }
      ]
    }
  ],
  "grade_scale": ["1", "2", "3", "4", "5", "6", "7"],
  "grade_boundaries": null,
  "boundaries_indicative": true
}
```

## Criterion A — <name> (0–<max>)

Local files only (repository structure files stop at a table of names and maxima):
the guiding questions as "- " bullets, then the descriptors, word for word.

| Marks | Descriptor |
|-------|------------|
| 0 | The work does not reach a standard described by the descriptors below. |
| ... | ... |

## Clarifications / examiner guidance

Anything in the guide's clarifications or examiner notes that changes how a
descriptor is applied.
