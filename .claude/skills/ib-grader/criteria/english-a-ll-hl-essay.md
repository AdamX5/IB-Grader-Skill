---
slug: english-a-ll-hl-essay
component: English A Language and literature HL essay
subject: Language A: language and literature
programme: DP
status: structure
source: "Language A: language and literature guide, first assessment 2026, section \"Higher level essay\" (External assessment criteria, HL)"
first_assessment: 2026
last_assessment: current
word_limit: 1500
guide_title: "Language A: language and literature guide"
guide_component_heading: "Higher level essay"
structure_checked: "Against the first assessment 2026 guide, 15 Dec 2026"
---

# English A: Language and literature, HL essay

Higher level only. Weighting: 20%. Four criteria, 5 marks each, 20 in total.
The guide gives no level names (such as "good" or "excellent") for this
component, only the mark and its descriptor, and no grade boundaries.

## Formal requirements

In our words, from the guide's description of the task:

- A **1,200-1,500-word** formal essay developing a **line of inquiry** of the
  student's own choice, on one literary work or one non-literary body of work
  studied in the course. The guide does not say here what happens below or
  above the range.
- The essay must state **at the beginning**: the line of inquiry (which may be
  a question), and the work or body of work, identified by text type and
  author or creator, plus the title when it is a single extended text
  (e.g. "Graphic novel, Alison Bechdel, Fun Home: A Family Tragicomic").
- The work may not be one used for the internal assessment or one the student
  plans to use in Paper 2. (The grader cannot check this; mention it only as a
  reminder.)
- It is a broad literary or linguistic investigation, not a narrow stylistic
  commentary: the essay should show knowledge of the work **as a whole**, not
  one section. For short texts (poems, short stories, adverts, photographs),
  it should refer to more than one text from the same work or author.
- The formal framework of an academic essay, **with citations and
  references**. Secondary sources are optional; any used must be cited.
- The essay must be the student's own work. Teachers may comment on one
  complete draft (questions and prompts, in the margins) but never edit or
  rewrite it. The grader's feedback follows the same rule.

## Machine-readable spec

Every criterion is marked 0-5 in single marks; each mark is its own band.

```json criteria-spec
{
  "component": "english-a-ll-hl-essay",
  "mode": "analytic",
  "total_max": 20,
  "criteria": [
    {
      "id": "A",
      "name": "Knowledge, understanding and interpretation",
      "max": 5,
      "bands": [
        {
          "label": "0",
          "min": 0,
          "max": 0
        },
        {
          "label": "1",
          "min": 1,
          "max": 1
        },
        {
          "label": "2",
          "min": 2,
          "max": 2
        },
        {
          "label": "3",
          "min": 3,
          "max": 3
        },
        {
          "label": "4",
          "min": 4,
          "max": 4
        },
        {
          "label": "5",
          "min": 5,
          "max": 5
        }
      ]
    },
    {
      "id": "B",
      "name": "Analysis and evaluation",
      "max": 5,
      "bands": [
        {
          "label": "0",
          "min": 0,
          "max": 0
        },
        {
          "label": "1",
          "min": 1,
          "max": 1
        },
        {
          "label": "2",
          "min": 2,
          "max": 2
        },
        {
          "label": "3",
          "min": 3,
          "max": 3
        },
        {
          "label": "4",
          "min": 4,
          "max": 4
        },
        {
          "label": "5",
          "min": 5,
          "max": 5
        }
      ]
    },
    {
      "id": "C",
      "name": "Focus, organization and development",
      "max": 5,
      "bands": [
        {
          "label": "0",
          "min": 0,
          "max": 0
        },
        {
          "label": "1",
          "min": 1,
          "max": 1
        },
        {
          "label": "2",
          "min": 2,
          "max": 2
        },
        {
          "label": "3",
          "min": 3,
          "max": 3
        },
        {
          "label": "4",
          "min": 4,
          "max": 4
        },
        {
          "label": "5",
          "min": 5,
          "max": 5
        }
      ]
    },
    {
      "id": "D",
      "name": "Language",
      "max": 5,
      "bands": [
        {
          "label": "0",
          "min": 0,
          "max": 0
        },
        {
          "label": "1",
          "min": 1,
          "max": 1
        },
        {
          "label": "2",
          "min": 2,
          "max": 2
        },
        {
          "label": "3",
          "min": 3,
          "max": 3
        },
        {
          "label": "4",
          "min": 4,
          "max": 4
        },
        {
          "label": "5",
          "min": 5,
          "max": 5
        }
      ]
    }
  ],
  "grade_scale": ["1", "2", "3", "4", "5", "6", "7"],
  "grade_boundaries": null,
  "boundaries_indicative": true
}
```

## Criteria

Descriptors are **not stored here**: they are the IB's text. At run time the
skill reads them from the student's own copy of the guide into
`criteria/local/` (never committed), and checks them word for word.

| ID | Criterion | Max |
|----|-----------|-----|
| A | Knowledge, understanding and interpretation | 5 |
| B | Analysis and evaluation | 5 |
| C | Focus, organization and development | 5 |
| D | Language | 5 |

## Clarifications / examiner guidance

The guide gives no "and/or" clarification for the HL essay (unlike Paper 2).
Note that criterion B here names "textual features **and** the author's
broader choices", where Paper 1 and Paper 2 say "and/or". Do not import the
Paper 2 clarification.
