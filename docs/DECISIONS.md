# Assumptions and decisions

## Input assumptions
1. `practice-data.csv` is the authoritative input. It is fictional practice data.
2. All five fields are text. None has a unit. `document_id` is kept as text.
3. `mock-input.json` is the same data in JSON form. A unit test confirms it matches; the pipeline does not read it.
4. The supplied files contain no licence text. They are treated as usable for this assignment only.
   No right to redistribute them is assumed.

## Constraints (any failure rejects the whole file and writes nothing)
| Code | Rule |
|---|---|
| C0 | File exists, is UTF-8 and has at least one record |
| C1 | Header is exactly `document_id,section,text,question,expected_answer`; no extra values |
| C2 | No missing or blank values (never filled in automatically) |
| C3 | `document_id` matches `DOCUMENT-NNNN` and is unique |
| C4 | `section` is Access, Billing or Privacy (the values present in the supplied data) |
| C5 | The same question always has the same expected answer |
| C6 | No email address or `password=` / `api_key:` style string (basic screen only) |

## Decisions
| Decision | Reason |
|---|---|
| Keep all 24 records in the inventory | Removing rows would hide what was supplied |
| Mark repeated texts as duplicates, not errors | Their IDs are unique, but the content repeats |
| Separate `documents.csv` from `evaluation_cases.csv` | The assistant must not read expected answers |
| 3 evaluation cases, not 24 | 24 rows hold only 3 distinct question/answer pairs; repeats add no coverage |
| Python standard library only | Nothing to install, easy to reproduce |
| Keyword-matching demo, no language model | No API key or account needed; results are repeatable |
| Privacy section always abstains | Follows the supplied expected answer for the privacy question |
