# Criteria index

The skill grades **only from the student's own official IB guide** (SKILL.md
Step 1). It reads the component's criteria from the guide, writes them word
for word to `local/` (git-ignored: the IB's text never enters this
repository), and checks every descriptor against the guide by script.

The files listed here hold no IB text. They are **structure hints**: the
criteria names, maximum marks and grade scale the skill expects, so it can
notice when a guide has changed them. A component with no row here can still
be graded, as long as the student supplies its guide.

| Slug | Component | File | Status | Guide edition it was checked against |
|------|-----------|------|--------|--------------------------------------|
| `english-a-ll-hl-essay` | English A: Language and literature, HL essay | `english-a-ll-hl-essay.md` | structure | Language A: language and literature guide, first assessment 2026 |
| `tok-essay` | Theory of Knowledge essay | `tok-essay.md` | draft (from memory) | none yet |
| `extended-essay` | Extended Essay (all subjects) | `extended-essay.md` | draft (from memory) | none yet |

Status: `structure` means names, maxima and scale were checked against the
named guide; `draft` means written from memory and not checked.

To add a row: copy `_template.md`, fill in the structure from the official
guide (names, maxima, bands, grade scale, which section of the guide), and
leave the descriptors out.

Not covered yet, but gradable with the student's guide: English A
Literature, Paper 2 essays, subject IAs, and Career-related Programme core
components such as the Reflective Project. CP students' DP courses use the
DP guides.
