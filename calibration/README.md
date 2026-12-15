# Calibration set

The council's accuracy is **unknown** until it is compared with real marks.
This folder holds essays with known marks so we can measure that.

## What to add

One folder per essay:

```
calibration/<component>/<short-id>/
  essay.pdf | essay.docx | essay.txt
  truth.json
```

`truth.json`:

```json
{
  "component": "tok-essay",
  "session": "M25",
  "source": "IB moderated | IB final | teacher predicted | published exemplar",
  "criteria": { "TOK": 7 },
  "total": 7,
  "notes": ""
}
```

Prefer, in order: IB final/moderated marks, published IB exemplars with
examiner marks, then teacher marks (label these clearly — they are weaker
ground truth).

## Privacy

Only add essays you have the right to store. Do not add other students' work
without their permission. Keep this repository private if it contains real
student essays or verbatim IB material.

## Measuring

Planned: a script that runs the skill in `packet` mode over the set and reports
mean absolute error per criterion, bias (does the council mark high or low?),
and how often the true mark falls inside the predicted range.
