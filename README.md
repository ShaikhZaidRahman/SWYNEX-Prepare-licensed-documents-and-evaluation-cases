# Document assistant (simulated)

Task 01: prepare licensed documents and evaluation cases. Fictional practice project; all data is
supplied practice data or clearly labelled synthetic test data.

## Run it
Needs Python 3.10 or newer. Nothing to install. On Windows 11, open a terminal in this folder
(the one containing `run_all.py`):

```
py run_all.py
py -m unittest -v
py -m src.assistant "How can I review an invoice?"
```

On macOS/Linux use `python3` instead of `py`.
`run_all.py` should end with `ALL CHECKS PASSED`, and the unit tests with `OK`.
It recreates `output/` and rewrites the T01-T03 and demo results in `validation/`.

## Deliverables
| Requirement | Where |
|---|---|
| Document inventory | [output/document_inventory.csv](output/document_inventory.csv), [summary](output/inventory_summary.md) |
| Separate evaluation cases | [output/evaluation_cases.csv](output/evaluation_cases.csv) |
| Validation (expected, observed, evidence) | [validation/validation-results.csv](validation/validation-results.csv), [logs](validation/evidence) |
| Demonstration | [validation/evidence/demo.log](validation/evidence/demo.log) |
| Assumptions and decisions | [docs/DECISIONS.md](docs/DECISIONS.md) |
| Workflow and limitations | [docs/REPORT.md](docs/REPORT.md) |
| Output column meanings | [docs/OUTPUT_FIELDS.md](docs/OUTPUT_FIELDS.md) |
| Submission checklist with evidence | [docs/CHECKLIST.md](docs/CHECKLIST.md) |
| Proof of execution (Windows 11, Python 3.14.10) | [proof/README.md](proof/README.md), [screenshots](proof/screenshots) |
| Original input | [data/original](data/original), [sources](data/SOURCES.md) |

## Results
| Check | Result |
|---|---|
| Records inventoried | 24 of 24 |
| Unique document texts / evaluation cases | 3 / 3 |
| T01 normal input | PASS |
| T02 missing value rejected | PASS |
| T03 duplicate ID rejected | PASS |
| Demo (behaviour and source document) | 4 of 4 |

The 24 records repeat 3 texts 8 times each. See [docs/REPORT.md](docs/REPORT.md) for what this means.

## Data and licence
All data is fictional. The supplied files carry no licence text, so no licence is claimed or granted
for them. See [data/SOURCES.md](data/SOURCES.md).

## Layout
```
data/original/       supplied files, unchanged
data/working/        working copy the pipeline reads
data/test_fixtures/  synthetic bad inputs
src/                 prepare.py (pipeline), assistant.py (demo)
tests/               unit tests
output/              generated working output
validation/          test results and logs
proof/               screenshots of the run on Windows 11
docs/                decisions and report
```

## Tools
Python standard library (`csv`, `hashlib`, `re`, `unittest`). No network, accounts or API keys.

## What I learned
- Counting rows can overstate the data: 24 records held only 3 unique texts, so I flagged the
  duplicates and built 3 evaluation cases instead of 24.
- Evaluation cases should be kept apart from the documents, so the assistant can't see the
  expected answers.
- Bad input should be rejected before any output is written, and each rule needs a test that
  proves it.
- A passing demo isn't the same as accuracy. My keyword demo only shows the workflow runs, and
  real measurement needs more varied documents and unseen questions.
