"""Validate the supplied records and build the inventory, documents and evaluation cases.

Usage: py -m src.prepare [--input FILE] [--out DIR]
"""
import argparse
import csv
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORIGINAL_INPUT = ROOT / "data" / "original" / "practice-data.csv"
DEFAULT_INPUT = ROOT / "data" / "working" / "practice-data.csv"
DEFAULT_OUTPUT = ROOT / "output"

FIELDS = ["document_id", "section", "text", "question", "expected_answer"]
SECTIONS = {"Access", "Billing", "Privacy"}
ID_PATTERN = re.compile(r"DOCUMENT-\d{4}")
EMAIL_PATTERN = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
SECRET_PATTERN = re.compile(r"(password|api[_-]?key|secret|token)\s*[:=]", re.IGNORECASE)


class ValidationError(Exception):
    def __init__(self, errors):
        super().__init__("\n".join(errors))
        self.errors = errors


def read_records(path):
    try:
        with open(path, newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            header = reader.fieldnames
            rows = list(reader)
    except FileNotFoundError:
        raise ValidationError([f"C0 input file not found: {Path(path).name}"])
    except UnicodeDecodeError:
        raise ValidationError(["C0 input file is not valid UTF-8"])
    if header != FIELDS:
        raise ValidationError([f"C1 header must be {FIELDS}, got {header}"])
    if not rows:
        raise ValidationError(["C0 input file has no records"])
    return rows


def validate(rows):
    """Return a list of errors. An empty list means every constraint holds."""
    errors = []
    seen_ids = set()
    answers = {}
    for line, row in enumerate(rows, start=2):
        if None in row:
            errors.append(f"C1 line {line}: more values than columns")
            continue
        empty = [f for f in FIELDS if not (row[f] or "").strip()]
        if empty:
            errors.append(f"C2 line {line}: missing value in {', '.join(empty)}")
            continue
        doc_id = row["document_id"]
        if not ID_PATTERN.fullmatch(doc_id):
            errors.append(f"C3 line {line}: document_id '{doc_id}' is not DOCUMENT-NNNN")
        if doc_id in seen_ids:
            errors.append(f"C3 line {line}: duplicate document_id '{doc_id}'")
        seen_ids.add(doc_id)
        if row["section"] not in SECTIONS:
            errors.append(f"C4 line {line}: unknown section '{row['section']}'")
        previous = answers.setdefault(row["question"], row["expected_answer"])
        if previous != row["expected_answer"]:
            errors.append(f"C5 line {line}: conflicting expected_answer for the same question")
        joined = " ".join(row[f] for f in FIELDS)
        if EMAIL_PATTERN.search(joined) or SECRET_PATTERN.search(joined):
            errors.append(f"C6 line {line}: possible email address or credential")
    return errors


def build(rows, source_name):
    """Split records into an inventory, unique documents and unique evaluation cases."""
    by_content = {}
    for row in rows:
        by_content.setdefault((row["section"], row["text"]), []).append(row["document_id"])

    content_ids = {key: f"CONTENT-{n:02d}" for n, key in enumerate(by_content, start=1)}

    inventory = []
    for row in rows:
        key = (row["section"], row["text"])
        canonical = by_content[key][0]
        inventory.append({
            "document_id": row["document_id"],
            "section": row["section"],
            "content_id": content_ids[key],
            "canonical_document_id": canonical,
            "is_duplicate": "no" if row["document_id"] == canonical else "yes",
            "copies_of_content": len(by_content[key]),
            "word_count": len(row["text"].split()),
            "text_sha256": hashlib.sha256(row["text"].encode("utf-8")).hexdigest(),
            "source_file": source_name,
            "data_origin": "supplied fictional practice data",
            "licence_status": "supplied for this assignment; no licence text provided",
        })

    documents = [
        {"content_id": content_ids[key], "canonical_document_id": ids[0],
         "section": key[0], "text": key[1]}
        for key, ids in by_content.items()
    ]

    by_case = {}
    for row in rows:
        by_case.setdefault((row["question"], row["expected_answer"]), []).append(row["document_id"])
    cases = [
        {"case_id": f"EVAL-{n:02d}",
         "question": question,
         "expected_answer": answer,
         "expected_behavior": "abstain" if answer.startswith("Abstain") else "answer",
         "source_document_ids": ";".join(ids)}
        for n, ((question, answer), ids) in enumerate(by_case.items(), start=1)
    ]
    return inventory, documents, cases


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def summarise(source_name, inventory, documents, cases):
    lines = [
        "# Document inventory summary",
        "",
        f"- Source file: `{source_name}`",
        f"- Records inventoried: {len(inventory)}",
        f"- Unique document texts: {len(documents)}",
        f"- Records that repeat an earlier text: {sum(r['is_duplicate'] == 'yes' for r in inventory)}",
        f"- Unique evaluation cases: {len(cases)}",
        "",
        "| Content | Section | Canonical ID | Copies | Text |",
        "|---|---|---|---|---|",
    ]
    for doc in documents:
        copies = sum(r["content_id"] == doc["content_id"] for r in inventory)
        lines.append(f"| {doc['content_id']} | {doc['section']} | {doc['canonical_document_id']} "
                     f"| {copies} | {doc['text']} |")
    return "\n".join(lines) + "\n"


def run(input_path=DEFAULT_INPUT, out_dir=DEFAULT_OUTPUT):
    """Validate first; write nothing unless every record passes."""
    rows = read_records(input_path)
    errors = validate(rows)
    if errors:
        raise ValidationError(errors)
    name = Path(input_path).name
    inventory, documents, cases = build(rows, name)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(out_dir / "document_inventory.csv", inventory)
    write_csv(out_dir / "documents.csv", documents)
    write_csv(out_dir / "evaluation_cases.csv", cases)
    (out_dir / "inventory_summary.md").write_text(
        summarise(name, inventory, documents, cases), encoding="utf-8", newline="\n")
    return inventory, documents, cases


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", default=DEFAULT_INPUT)
    parser.add_argument("--out", default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)
    try:
        inventory, documents, cases = run(args.input, args.out)
    except ValidationError as error:
        print("REJECTED - no output written")
        for message in error.errors:
            print(f"  {message}")
        return 1
    print(f"OK - {len(inventory)} records, {len(documents)} unique texts, {len(cases)} evaluation cases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
