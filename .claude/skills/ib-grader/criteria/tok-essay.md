---
slug: tok-essay
component: Theory of Knowledge essay
subject: any
programme: DP
status: draft   # from memory; the guide supplied at run time is what is used
source: "TOK guide, first assessment 2022 — reconstructed from memory, NOT checked against the guide"
first_assessment: 2022
last_assessment: current
word_limit: 1600
verified_by: null
---

# Theory of Knowledge essay

> **Unverified draft.** Structure and band labels are believed correct;
> descriptor wording below is a paraphrase from memory. Replace it with the
> guide's wording and set `status: verified`.

## Formal requirements

- Responds to one of the six **prescribed titles** for the student's session,
  stated exactly as issued. The title must not be altered.
- Maximum **1,600 words**. (Which parts are excluded from the count, and the
  consequence of exceeding it: check the guide — not recorded here.)
- Assessed with a single holistic assessment instrument, marked out of 10.
- Combined with the TOK exhibition for the TOK grade, and with the EE via the
  core points matrix. Those are outside this skill's scope.

## Machine-readable spec

```json criteria-spec
{
  "component": "tok-essay",
  "mode": "holistic",
  "total_max": 10,
  "criteria": [
    {
      "id": "TOK",
      "name": "Clear, coherent and critical exploration of the essay title",
      "max": 10,
      "bands": [
        { "label": "0", "min": 0, "max": 0 },
        { "label": "1-2 Rudimentary", "min": 1, "max": 2 },
        { "label": "3-4 Basic", "min": 3, "max": 4 },
        { "label": "5-6 Satisfactory", "min": 5, "max": 6 },
        { "label": "7-8 Good", "min": 7, "max": 8 },
        { "label": "9-10 Excellent", "min": 9, "max": 10 }
      ]
    }
  ],
  "grade_scale": ["E", "D", "C", "B", "A"],
  "grade_boundaries": null,
  "boundaries_indicative": true
}
```

## Assessment question

Does the student provide a clear, coherent and critical exploration of the
essay title?

| Marks | Level | Descriptor (paraphrased, unverified) |
|-------|-------|--------------------------------------|
| 9–10 | Excellent | Sustained focus on the title; effectively linked to areas of knowledge. Arguments are clear, coherent and effectively supported by specific examples. Implications of the arguments are considered. Clear awareness and evaluation of different points of view. |
| 7–8 | Good | Focused on the title; linked effectively to areas of knowledge. Arguments are clear, coherent and supported by examples. Some awareness and evaluation of different points of view. |
| 5–6 | Satisfactory | Focus on the title with some links to areas of knowledge. Some arguments are supported by examples. Some awareness of different points of view. |
| 3–4 | Basic | Brief consideration of knowledge questions related to the title; links to areas of knowledge are limited or ineffective. Arguments are limited and not always clear; examples are few or unconvincing. |
| 1–2 | Rudimentary | Weak connection to the title. Some links to areas of knowledge, but not effective. Largely descriptive, with few supporting examples. Little or no awareness of different points of view. |
| 0 | — | Does not reach the standard described above. |

## Clarifications / examiner guidance

- The essay is marked holistically: examiners judge the whole against the
  levels, not a checklist. Council members should use the descriptor as a
  best-fit guide.
- Real-life examples should be specific and relevant; generic or hypothetical
  examples are typically weaker (paraphrase — verify against guide).
