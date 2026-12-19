"""One command: build outputs, run validation cases T01-T03, run the demo, write evidence.

Usage: py run_all.py
"""
import contextlib
import csv
import io
import shutil
import sys
import tempfile
from pathlib import Path

from src import assistant, prepare

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "validation" / "evidence"
FIXTURES = ROOT / "data" / "test_fixtures"


def capture(input_path, out_dir):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = prepare.main(["--input", str(input_path), "--out", str(out_dir)])
    return code, buffer.getvalue().strip()


def log(name, text):
    (EVIDENCE / name).write_text(text + "\n", encoding="utf-8", newline="\n")


def validation_cases():
    with open(ROOT / "data" / "original" / "validation-template.csv", newline="", encoding="utf-8-sig") as handle:
        template = {row["test_id"]: row for row in csv.DictReader(handle)}
    plan = {
        "T01": (prepare.DEFAULT_INPUT, 0, "OK - 24 records, 3 unique texts, 3 evaluation cases"),
        "T02": (FIXTURES / "SYNTHETIC_missing_value.csv", 1, "C2 line 3: missing value in text"),
        "T03": (FIXTURES / "SYNTHETIC_duplicate_id.csv", 1, "C3 line 3: duplicate document_id"),
    }
    results = []
    for test_id, (path, want_code, want_text) in plan.items():
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "out"
            code, printed = capture(path, out)
            written = len(list(out.glob("*"))) if out.exists() else 0
        want_files = 4 if want_code == 0 else 0
        passed = code == want_code and want_text in printed and written == want_files
        observed = f"exit {code}; {written} files written; {' | '.join(s.strip() for s in printed.splitlines())}"
        log(f"{test_id}.log", f"test: {test_id}\ninput: {path.relative_to(ROOT).as_posix()}\n"
                              f"exit code: {code}\nfiles written: {written}\noutput:\n{printed}")
        row = template[test_id]
        row["expected"] = f"exit {want_code}; {want_files} files written; message contains '{want_text}'"
        row["observed"] = observed
        row["pass_fail"] = "PASS" if passed else "FAIL"
        row["evidence"] = f"validation/evidence/{test_id}.log"
        results.append(row)
    prepare.write_csv(ROOT / "validation" / "validation-results.csv", results)
    return results


def demo():
    documents = assistant.load_documents()
    with open(prepare.DEFAULT_OUTPUT / "evaluation_cases.csv", newline="", encoding="utf-8") as handle:
        cases = list(csv.DictReader(handle))
    out_of_scope = {"case_id": "EXTRA-01 (synthetic)", "question": "What is the weather today?",
                    "expected_behavior": "abstain", "source_document_ids": ""}
    lines, passed = [], 0
    for case in cases + [out_of_scope]:
        behavior, doc, reply = assistant.ask(case["question"], documents)
        supported = case["source_document_ids"].split(";")
        source_ok = doc is None if not case["source_document_ids"] else (
            doc is not None and doc["canonical_document_id"] in supported)
        ok = behavior == case["expected_behavior"] and source_ok
        passed += ok
        lines.append(f"{case['case_id']} {'PASS' if ok else 'FAIL'}\n  Q: {case['question']}\n  A: {reply}")
    total = len(cases) + 1
    lines.append(f"\n{passed}/{total} passed (checks behaviour and source document, not answer wording)")
    text = "\n".join(lines)
    log("demo.log", text)
    return passed == total, text


def main():
    shutil.rmtree(prepare.DEFAULT_OUTPUT, ignore_errors=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)

    prepare.DEFAULT_INPUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(prepare.ORIGINAL_INPUT, prepare.DEFAULT_INPUT)

    print("== 1. Build inventory, documents and evaluation cases")
    if prepare.main([]) != 0:
        return 1
    print("\n== 2. Validation cases")
    results = validation_cases()
    for row in results:
        print(f"{row['test_id']} {row['pass_fail']}  {row['test_case']}")
    print("\n== 3. Demo")
    demo_ok, text = demo()
    print(text)
    success = demo_ok and all(row["pass_fail"] == "PASS" for row in results)
    print("\nALL CHECKS PASSED" if success else "\nSOME CHECKS FAILED")
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
