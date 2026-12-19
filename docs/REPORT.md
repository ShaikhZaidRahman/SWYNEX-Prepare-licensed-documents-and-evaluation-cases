# Short report

## Workflow: original to output
```mermaid
flowchart LR
  A[data/original] -->|unchanged copy| B[data/working]
  B --> C{Validate C0-C6}
  C -->|any failure| D[Reject, write nothing]
  C -->|pass| E[Inventory]
  C -->|pass| F[Documents]
  C -->|pass| G[Evaluation cases]
  F --> H[Demo assistant]
  G --> I[Compare behaviour and source]
  H --> I
```

1. `data/original/practice-data.csv` (24 records, as supplied) is copied to `data/working/`
2. `src/prepare.py` validates against C0-C6 (see DECISIONS.md)
3. It writes:
   - `output/document_inventory.csv`: one row per supplied record
   - `output/documents.csv`: 3 unique texts, without questions or answers
   - `output/evaluation_cases.csv`: 3 cases, each linked to its source record IDs
   - `output/inventory_summary.md`: readable summary
4. `run_all.py` runs T01-T03 and the demo, and records what it observed in `validation/`.

## What changed from the original
No supplied value was edited. Derived columns were added (content ID, canonical ID, duplicate flag,
copy count, word count, SHA-256 of the text, source, origin, licence status, expected behaviour).

## Main finding
The 24 records contain 3 distinct texts and 3 distinct question/answer pairs, 8 copies of each.
The set is far too small to measure how good an assistant is.

## Limitations
- The demo matches keywords. It is not a language model, and paraphrased questions can fail.
- The matching rules were written with these three questions in view, so the demo passing shows
  that the pipeline works end to end. It is not an accuracy result.
- The demo checks behaviour (answer or abstain) and source document, not answer wording.
- The evaluation questions were supplied alongside the texts; they are stored separately
  but are not an independent held-out set.
- Abstaining on privacy is a fixed section rule, not an access-control system.
- The C6 screen catches only obvious emails and credentials.
- No licence text was supplied, so licence status is recorded, not verified.
