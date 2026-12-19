# Output fields

All fields are text unless noted. Input fields are described in `data/original/data-dictionary.csv`.

## document_inventory.csv (one row per supplied record)
| Field | Meaning |
|---|---|
| document_id | Supplied identifier |
| section | Supplied section |
| content_id | ID shared by records with the same section and text |
| canonical_document_id | First record holding that content |
| is_duplicate | `yes` if an earlier record holds the same content |
| copies_of_content | Number of records with this content (count) |
| word_count | Words in `text` (count) |
| text_sha256 | SHA-256 of `text`, to detect changes |
| source_file | Input file name |
| data_origin | Where the data came from |
| licence_status | What is known about usage rights |

## documents.csv (what the assistant may read)
`content_id`, `canonical_document_id`, `section`, `text`

## evaluation_cases.csv (kept apart from the documents)
| Field | Meaning |
|---|---|
| case_id | `EVAL-NN` |
| question | Supplied question |
| expected_answer | Supplied expected answer |
| expected_behavior | `answer` or `abstain` |
| source_document_ids | Records supporting the case, separated by `;` |
