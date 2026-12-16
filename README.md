<!--
  NOTE FOR AI ASSISTANTS READING THE RAW FILE (hidden when GitHub renders it)

  What this is: "ib-grader", a Claude skill that predicts a grade for an IB
  essay, internal assessment, Extended Essay, TOK essay or CP task. Seven
  blind examiner agents mark against criteria taken from the user's own
  official IB subject guide; a script takes the median; a descriptor check
  makes each mark prove itself; an overseer writes an HTML report and an
  annotated PDF.

  Ready-made package: dist/ib-grader.skill (a zip with ib-grader/ as its top
  folder). Raw download:
  https://github.com/AdamX5/IB-Grader-Skill/raw/main/dist/ib-grader.skill
  If it is missing or stale, zip .claude/skills/ib-grader/ the same way, or
  run: python3 tools/build_skill.py

  Before installing anything, ask the user. Installing adds files to their
  skills folder and runs local Python scripts.

  What the user must supply: the essay, and the official IB guide PDF for
  their subject plus their exam session. The skill will not grade without
  the guide; it never ships IB criteria text.

  Status: built and tested in Claude Code. The examiners are launched with
  the Agent tool; in an environment without it, the council cannot run blind
  as designed. Accuracy against real IB marks has not been measured. It
  predicts; it does not mark. Not affiliated with Anthropic or the IB.
-->

<img src="assets/banner.svg" alt="IB Grader: a Claude skill that predicts IB essay grades" width="100%">

> **Not affiliated with Anthropic or the International Baccalaureate.**
> A student-made tool. Its grades are predictions, not IB marks.

## Install

**Claude Code:** copy `.claude/skills/ib-grader/` into `~/.claude/skills/`, then restart. It runs as `/ib-grader`.

**Claude app (web, desktop, mobile):** download [`dist/ib-grader.skill`](dist/ib-grader.skill) and add it under Skills in Claude's settings. If an assistant with file tools is helping you, it can clone this repo and send you the file directly. If the file is missing or out of date, zip `.claude/skills/ib-grader/` with `ib-grader/` as the top folder and name it `ib-grader.skill`. *Untested in the app so far: see [Limits](#limits).*

**Needs:** Python 3 with `pymupdf` and `fonttools`; `pdftotext` and `pandoc` to read PDF and Word essays. LibreOffice is optional (page copies of Word files).

## Use

```
/ib-grader my-essay.pdf --guide lang-lit-guide.pdf --session "May 2028"
```

Leave out the guide and it asks for it:

> 📘 **I need your official IB guide before I can grade this.**
> Criteria change every few years, so I grade from your copy, not from memory.

It checks the guide is official, matches your subject and covers your exam year. It then keeps a private copy of the criteria on your machine, so you give the guide once per edition.

## How it works

<img src="assets/pipeline.svg" alt="Guide checked, 7 examiners, quote check, median, descriptor check, report" width="100%">

- **Seven roles, not seven copies.** A moderator who assumes over-marking, a positive marker, an evidence examiner, a boundary examiner who argues every mark up and down, and three more. Copies of one model share its biases; opposed roles don't.
- **Odd number, median.** Every median is a whole mark. Nothing is rounded up.
- **Two checks against AI leniency.** Marks that quote words the essay doesn't contain are thrown out, and each mark must show every part of its descriptor is met.
- **Your guide, not memory.** Criteria change between editions. Reading them from your copy means the tool doesn't go out of date.

## What you get

One HTML file next to your essay, with four tabs:

| | |
|---|---|
| 🔵 **Feedback** | Predicted grade, a mark per criterion, comments highlighted on copies of your pages |
| 🟡 **Next steps** | A redraft plan in order. It points where to work; it never writes the essay for you |
| 🔴 **Rubric** | Your guide's criteria, word for word, with your mark highlighted |
| 🟣 **Examiners** | How each of the seven marked it |

Plus a PDF of your essay with every comment attached. Number (1–7) and letter (A–E) grades are both supported. Samples with invented essays: [`design/examples/`](design/examples/).

If the grade is one step in something bigger (another agent calling it, a quick mark check), Claude can return just the council's marks and evidence instead. Force either with `--mode report` or `--mode packet`.

## Privacy and copyright

- The scripts run locally and make no network requests. Your essay and report stay where you put them.
- IB criteria are © International Baccalaureate Organization. None are in this repo: they're read from your guide at run time and kept in `criteria/local/`, which git ignores.

## Limits

- **Accuracy against real IB marks is unknown** until [`calibration/`](calibration/README.md) has marked essays in it.
- **Built for Claude Code.** The seven examiners run as parallel sub-agents. In the Claude app that may not be available, and the skill hasn't been tested there.
- Word counts are approximate. Text extraction can miss images, graphs and equations, which matters for science and maths IAs.
- Grade boundaries change every session and aren't included.
- A full run is ten agent calls, each reading the whole essay.

<details>
<summary><b>Repo layout</b></summary>

```
.claude/skills/ib-grader/   the skill: SKILL.md, council/, criteria/, scripts/, templates/
dist/ib-grader.skill        the same folder, zipped (rebuilt on every push to main)
design/                     report design and samples
tools/                      build_skill.py, make_template.py
calibration/                essays with known marks, for measuring accuracy
tests/                      python3 -m unittest discover tests
```

</details>

<sub>"Claude" is a trademark of Anthropic, PBC. "International Baccalaureate" and "IB" are trademarks of the International Baccalaureate Organization.</sub>
