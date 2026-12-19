import csv
import json
import tempfile
import unittest
from pathlib import Path

from src import assistant, prepare

GOOD = {"document_id": "DOCUMENT-0001", "section": "Access", "text": "Reset in settings.",
        "question": "How do I reset?", "expected_answer": "Use settings."}


def codes(rows):
    return {message.split()[0] for message in prepare.validate(rows)}


class ValidationTests(unittest.TestCase):
    def test_good_record(self):
        self.assertEqual(prepare.validate([GOOD]), [])

    def test_each_constraint(self):
        self.assertEqual(codes([{**GOOD, "text": "  "}]), {"C2"})
        self.assertEqual(codes([{**GOOD, "document_id": "DOC-1"}]), {"C3"})
        self.assertEqual(codes([GOOD, GOOD]), {"C3"})
        self.assertEqual(codes([{**GOOD, "section": "Other"}]), {"C4"})
        self.assertEqual(codes([GOOD, {**GOOD, "document_id": "DOCUMENT-0002", "expected_answer": "No."}]), {"C5"})
        self.assertEqual(codes([{**GOOD, "text": "Mail a@example.com"}]), {"C6"})

    def test_missing_file_and_empty_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "empty.csv"
            with self.assertRaises(prepare.ValidationError):
                prepare.read_records(path)
            path.write_text(",".join(prepare.FIELDS) + "\n", encoding="utf-8")
            with self.assertRaises(prepare.ValidationError):
                prepare.read_records(path)


class OutputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = prepare.read_records(prepare.DEFAULT_INPUT)
        cls.inventory, cls.documents, cls.cases = prepare.build(cls.rows, "practice-data.csv")

    def test_working_copy_matches_original(self):
        self.assertEqual(prepare.DEFAULT_INPUT.read_bytes(), prepare.ORIGINAL_INPUT.read_bytes())

    def test_no_record_dropped(self):
        self.assertEqual([r["document_id"] for r in self.inventory], [r["document_id"] for r in self.rows])

    def test_documents_hold_no_evaluation_fields(self):
        for doc in self.documents:
            self.assertFalse({"question", "expected_answer"} & set(doc))

    def test_every_record_is_linked_to_one_case(self):
        linked = [i for c in self.cases for i in c["source_document_ids"].split(";")]
        self.assertEqual(sorted(linked), sorted(r["document_id"] for r in self.rows))

    def test_supplied_json_matches_csv(self):
        path = prepare.ROOT / "data" / "original" / "mock-input.json"
        self.assertEqual(json.loads(path.read_text(encoding="utf-8-sig")), self.rows)

    def test_assistant_abstains_without_support(self):
        self.assertEqual(assistant.ask("Unrelated weather question", self.documents)[0], "abstain")


if __name__ == "__main__":
    unittest.main()
