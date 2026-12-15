---
name: ib-grader
description: Grade an IB essay or internal assessment (Diploma Programme or Career-related Programme: Extended Essay, TOK essay, English A essays, subject IAs, the CP Reflective Project, or any component with a criteria file) against the official IB assessment criteria, on a number (1-7) or letter (A-E) grade scale. Runs a requirements pre-check and a blind council of 7 examiner agents with different marking roles, aggregates their marks deterministically, and either returns the raw council packet to the calling agent or, when invoked bare, has an overseer agent produce a structured grade report. Use when asked to grade, mark, predict a grade for, or assess an IB essay/IA/EE/TOK piece.
argument-hint: "<essay file | pasted essay> [--guide <guide.pdf>] [--session \"May 2028\"] [--component <slug>] [--mode auto|packet|report]"
---

# IB Grader

You are the **orchestrator**. You do not mark the essay yourself. You get the
official criteria from the student's own guide, run the council, aggregate,
check, and route the result.

Skill root (`$SKILL` below): the directory containing this file.
Scratch (`<scratch>` below): the session scratchpad if there is one, else a
new temp directory.

## Step 0 — Parse the invocation

- **Essay**: a file (`.pdf`, `.docx`/`.doc`/`.odt`/`.rtf`, `.txt`, `.md`) or
  pasted text. Keep the original file: the report shows its pages. Pasted text
  is saved to `<scratch>/essay.txt`.
- **Component** (`--component`): which IB task it is (HL essay, Paper 2,
  Extended Essay, a subject IA, the CP Reflective Project...). Infer it from
  the essay; if two are plausible, **ask**.
- **Subject** (EE and IAs): infer; ask if unclear.
- **Exam session** (`--session`): e.g. "May 2028". Often on the cover page.
- **Guide** (`--guide`): the official IB guide PDF for the subject.
- **Mode** (`--mode`): `report` (the full HTML report), `packet` (the
  council's data, for you or a calling agent to use), or `auto` (default):
  decide what serves the student best in this chat.
  - `report` when the student will want to see and reflect: a bare request,
    "grade my essay", "what would I get", before a redraft, or any time the
    page copies, comments and redraft plan would help them more than a
    paragraph in chat. The report is the skill's main output; prefer it when
    in doubt.
  - `packet` when the grade is a step in something else and the student needs
    no report: another agent or skill called this one, or the chat needs just
    the numbers ("quick check of my mark before I send it", "compare my two
    drafts' marks"). Use the data in your answer, following the same rules
    (no rewriting the essay, the guide gate still applies).
  - Both: if unsure and the student is clearly working on the essay, build
    the report and use the packet data in your reply too.
  Say which you chose in one line.

## Step 1 — The guide (do not skip)

The grade is only as good as the criteria, and the IB replaces guides every
few years. So the skill **never grades from memory or from a criteria file in
this repository**. It grades from the official guide, checked first.

**1a. Use a saved guide if it still fits.** Look in `$SKILL/criteria/local/`
for `<slug>--<year>.md` (made from a guide in an earlier run). If one exists
and `python3 $SKILL/scripts/guide.py session <its first_assessment> "<session>"`
prints `ok`, use it, tell the student in one line which guide you are using
("Using your Language A: language and literature guide, first exams 2026."),
and go to Step 3.

**1b. Otherwise, ask for it.** Send exactly this, with the subject filled in,
and nothing else in that message:

> 📘 **I need your official IB guide before I can grade this.**
>
> Criteria change every few years, so I grade from your copy, not from memory.
>
> 1. Upload the **[subject] guide** (PDF). Your teacher or IB coordinator has it.
> 2. Tell me your **exam session** (e.g. May 2028).

Do not grade until you have both. If the student asks to go ahead without
the guide, say once that the result may use the wrong criteria; continue only
if they confirm, and then mark every criterion and the report **unverified**
(Step 7's warning). In `packet` mode with no guide, return
`{"status": "needs_guide", "message": "<the box above>"}` to the caller and stop.

**1c. Check the guide before accepting it.** Run
`python3 $SKILL/scripts/guide.py inspect <guide.pdf>` and use common sense:

- `official_ib` must be true. A summary, a teacher's handout, a revision
  site's copy or a screenshot is **not** the guide: say so in one line and ask
  for the official PDF.
- The title must be the right subject (a Biology guide cannot grade a
  History IA), and `criteria_headings` must include the component (e.g. under
  "Higher level essay"). If not, say which guide is needed.
- `python3 $SKILL/scripts/guide.py session <first_assessment> "<session>"`
  must print `ok`. If it does not, show its one-line reason and ask for the
  right guide (or, for the "may be replaced" case, ask the student to confirm
  this is the current guide; accept their confirmation).
- If the repository has a structure file for the component
  (`$SKILL/criteria/<slug>.md`, listed in `criteria/index.md`) and its
  criteria names or maxima differ from the guide, **the guide wins**: tell
  the student the IB has changed the criteria, and use the guide.

## Step 2 — Make the criteria file from the guide

1. Read the component's assessment pages:
   `python3 $SKILL/scripts/guide.py text <guide.pdf> <first>-<last>` (pages
   from `criteria_headings`, plus the task description pages for the formal
   requirements).
2. Write `$SKILL/criteria/local/<slug>--<first_assessment>.md` in the format
   of `$SKILL/criteria/_template.md`: front matter (`status: verified`,
   `source` with the guide title, edition and pages, `guide_file`), formal
   requirements, the `criteria-spec` JSON (from the guide; grade scale `1-7`
   for subjects, `E`-`A` for TOK, the EE and CP core; boundaries `null`
   unless the student supplies published ones), then one
   `## Criterion X: name (0-max)` section per criterion with its guiding
   questions as `- ` bullets and a `| Marks | Descriptor |` table. **Copy the
   descriptors word for word.** Use the guide's mark labels (`3-4`) as rows.
3. Run `python3 $SKILL/scripts/guide.py verify <that file> <guide.pdf>`. It
   must exit 0 (every descriptor and question found in the guide). If it
   lists mismatches, fix the transcription and run it again. Never edit the
   check.
4. This file holds the IB's text: it stays in `criteria/local/` (git-ignored)
   and is never committed or published.

## Step 3 — Prepare the essay text

Write one plain-text copy to `<scratch>/essay.txt` (every examiner reads the
same text):

- `.pdf` → `pdftotext -layout <in> <scratch>/essay.txt`
- Word-type files → `pandoc <in> -t plain -o <scratch>/essay.txt`
- `.txt` / `.md` / pasted → as is

Run `python3 $SKILL/scripts/wordcount.py <scratch>/essay.txt`. The count is
approximate (the IB excludes some material); say so wherever it is reported.
If conversion lost images, tables or equations, tell the student which parts
the council could not see.

## Step 4 — Pre-check and council (8 agents, in parallel, blind)

Spawn the pre-check and all seven examiners in **one message** with the Agent
tool (`subagent_type: general-purpose`), so none sees another's output.

| # | File | Lens |
|---|------|------|
| 1 | `01-chief-examiner.md` | Best-fit, markband-led holistic judgement |
| 2 | `02-moderator.md` | Assumes the essay is over-marked; looks for reasons to mark down |
| 3 | `03-positive-marker.md` | Credits everything the descriptors allow; brackets the top of the range |
| 4 | `04-evidence-examiner.md` | Every mark must rest on a quoted passage; checks claims and citations |
| 5 | `05-argument-examiner.md` | Focus (line of inquiry, RQ or title), structure, line of argument, evaluation |
| 6 | `06-subject-examiner.md` | Subject knowledge, terminology, register, methodological and factual accuracy |
| 7 | `07-boundary-examiner.md` | Argues each criterion one band up and one band down, then rules |

Each examiner's prompt contains, in order: `council/_shared.md`; its role
file; the local criteria file; component, subject, approximate word count and
its caveat; the path to `<scratch>/essay.txt` with an instruction to read it
in full; its output path `<scratch>/council/<NN>-<role>.json`.

The pre-check (`council/precheck.md`) gets the same inputs and writes
`<scratch>/precheck.json`, **outside** `council/`, so it is never counted. It
does not mark.

Never include another member's output, your own view of the essay, or what
the student expects to get: anchoring defeats the council.

If an agent fails or writes invalid JSON, re-run it once; if it fails again,
continue without it and record the gap.

## Step 5 — Quote check (script)

```
python3 $SKILL/scripts/verify_quotes.py <scratch>/essay.txt <scratch>/council
```

Exit 3 lists members who quoted words the essay does not contain. Re-run each
once (fresh agent, same prompt). If it happens again, move its file out of
`council/` and record that it was left out.

## Step 6 — Aggregate, then make each mark prove itself

1. `python3 $SKILL/scripts/aggregate.py --criteria <local criteria file> --council-dir <scratch>/council --out <scratch>/aggregate.json`
   (validates every file; median, spread and contested flag per criterion).
   With seven members every median is a whole mark.
2. Spawn one agent with `council/descriptor-check.md`, the local criteria
   file, `<scratch>/essay.txt`, and for each criterion the rounded median and
   the pooled evidence quotes from all members (no marks, no names). It
   writes `<scratch>/check.json`.
3. Run the aggregate again with `--check <scratch>/check.json`. Its
   `final` marks, `total_final` and `grade_final` are the result. Do no
   arithmetic by hand.

## Step 7 — Route the result

If the criteria are unverified (the student declined to give the guide), put
this line first in whatever you return:

> ⚠️ **Not checked against your guide.** The criteria may be out of date, so treat this grade as a rough guess.

### 7a. `packet` mode

Return one fenced JSON block, then one or two plain sentences (total, grade,
most contested criterion):

```json
{
  "component": "<slug>",
  "subject": "<subject or null>",
  "session": "<exam session>",
  "criteria_status": "verified | unverified",
  "criteria_source": "<guide title, edition, pages>",
  "word_count_approx": 0,
  "precheck": { "...": "precheck.json" },
  "quote_check": { "...": "verify_quotes output" },
  "aggregate": { "...": "aggregate.json after --check" },
  "descriptor_check": { "...": "check.json" },
  "council": [ { "...": "each member's JSON, unchanged" } ],
  "warnings": ["..."]
}
```

### 7b. `report` mode

1. Spawn the overseer (`council/overseer.md`) with: the local criteria file,
   `<scratch>/essay.txt`, `aggregate.json` (after `--check`), `check.json`,
   every council file, `precheck.json`, and `templates/report-data.md`. It
   writes `<scratch>/report.json`.
2. `python3 $SKILL/scripts/build_report.py <scratch>/report.json <original essay file> <report path>`
   where the report path is next to the essay (or in the working directory):
   `<essay name> - grade report.html`. If it refuses the data, send the
   overseer its error list and run it again.
3. Reply in three lines at most: the predicted grade and mark, the single
   biggest thing to fix, and the report's path. Say once that it is a
   prediction, not an IB mark.

## Rules that apply throughout

- **No invented criteria, boundaries or rules.** If something isn't in the
  criteria file, say it is unknown.
- **This is a prediction, not a mark.** IB marks come from trained examiners
  and moderation. The council's accuracy against real moderated marks is
  unknown until calibrated (see `calibration/README.md` at the repo root). Say
  this once in every report; don't repeat it everywhere.
- **Do not rewrite the student's essay** in this skill. Feedback can quote and
  point; rewriting is the caller's decision.
- **Academic integrity**: if a council member flags possible plagiarism or AI
  generation, report it as "flagged for the student's attention", with the
  reason, never as a finding.
