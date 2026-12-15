---
slug: extended-essay
component: Extended Essay
subject: any (the subject changes how the subject examiner reads the work)
programme: DP
status: draft   # from memory; the guide supplied at run time is what is used
source: "Extended essay guide, first assessment 2027 — reconstructed from memory, NOT checked against the guide"
first_assessment: 2027
last_assessment: current
word_limit: 4000
verified_by: null
---

# Extended Essay

> **Unverified draft — lower confidence than the TOK file.** The EE criteria
> changed for first assessment 2027 (previously A–E out of 34). The criterion
> names and maxima below are my best recollection of the new guide and **may
> be wrong**. Descriptors are deliberately short and must be replaced with the
> guide's markbands before this is relied on. Students sitting May 2028
> should be on the 2027 guide.

## Formal requirements

- Maximum **4,000 words** (what is excluded from the count: check the guide).
- An independent research piece with a focused research question / inquiry
  focus (exact terminology in the new guide: check).
- Reflection is assessed (criterion E below). Whether this draws on a separate
  reflection form or on reflection within the essay: **check the guide**.
- Subject-specific guidance applies on top of the generic criteria.

## Machine-readable spec

```json criteria-spec
{
  "component": "extended-essay",
  "mode": "analytic",
  "total_max": 30,
  "criteria": [
    { "id": "A", "name": "Framework for the essay", "max": 6,
      "bands": [ {"label":"0","min":0,"max":0}, {"label":"1-2","min":1,"max":2}, {"label":"3-4","min":3,"max":4}, {"label":"5-6","min":5,"max":6} ] },
    { "id": "B", "name": "Knowledge and understanding", "max": 6,
      "bands": [ {"label":"0","min":0,"max":0}, {"label":"1-2","min":1,"max":2}, {"label":"3-4","min":3,"max":4}, {"label":"5-6","min":5,"max":6} ] },
    { "id": "C", "name": "Analysis and line of argument", "max": 6,
      "bands": [ {"label":"0","min":0,"max":0}, {"label":"1-2","min":1,"max":2}, {"label":"3-4","min":3,"max":4}, {"label":"5-6","min":5,"max":6} ] },
    { "id": "D", "name": "Discussion and evaluation", "max": 8,
      "bands": [ {"label":"0","min":0,"max":0}, {"label":"1-2","min":1,"max":2}, {"label":"3-4","min":3,"max":4}, {"label":"5-6","min":5,"max":6}, {"label":"7-8","min":7,"max":8} ] },
    { "id": "E", "name": "Reflection", "max": 4,
      "bands": [ {"label":"0","min":0,"max":0}, {"label":"1-2","min":1,"max":2}, {"label":"3-4","min":3,"max":4} ] }
  ],
  "grade_scale": ["E", "D", "C", "B", "A"],
  "grade_boundaries": null,
  "boundaries_indicative": true
}
```

## Criteria (focus only — descriptors to be transcribed)

| ID | Criterion | Max | What it is about (paraphrase, unverified) |
|----|-----------|-----|-------------------------------------------|
| A | Framework for the essay | 6 | Purpose and focus of the inquiry; suitability of method/approach and structure to the research question. |
| B | Knowledge and understanding | 6 | Relevant subject knowledge, terminology and concepts; understanding of sources/materials used. |
| C | Analysis and line of argument | 6 | Quality of analysis of evidence/data; a coherent, developed argument that addresses the research question. |
| D | Discussion and evaluation | 8 | Evaluation of findings, sources and method; consideration of limitations and alternative interpretations; conclusions supported by the discussion. |
| E | Reflection | 4 | Evidence of reflection on the research process and on the student's own learning and decisions. |

Markband descriptors: **not yet transcribed.** Until they are, council
members mark against the focus statements above and the general expectation
that the bands run limited (1–2) → adequate (3–4) → good (5–6) → excellent
(7–8, criterion D only). Treat any resulting mark as low-confidence.

## Clarifications / examiner guidance

None recorded. Add subject-specific EE guidance here or in separate files
(e.g. `extended-essay-history.md`) once sourced.
