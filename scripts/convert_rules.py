#!/usr/bin/env python3
"""Convert every Sigma rule in rules/sigma to each supported SIEM query language.

Targets (pySigma backends, no vendor processing pipelines applied):
  Splunk SPL                -> rules/spl/
  Kusto / KQL               -> rules/kql/   (skipped where a hand-written manual_*.kql exists)
  Lucene / Elasticsearch    -> rules/lucene/ (Elastic, OpenSearch)

A failed conversion removes its output file, so no empty query is committed.
Validation status: the Kusto and Lucene output is syntax-checked by pySigma only. None of
the output has been run against a live SIEM. Field names need mapping to your connector.
Install: pip install -r requirements-convert.txt
Run:     python3 scripts/convert_rules.py
"""
import pathlib
import sys

from sigma.collection import SigmaCollection
from sigma.backends.splunk import SplunkBackend
from sigma.backends.kusto import KustoBackend
from sigma.backends.elasticsearch import LuceneBackend

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGETS = {
    "spl": ("rules/spl", SplunkBackend, "spl"),
    "kql": ("rules/kql", KustoBackend, "kql"),
    "lucene": ("rules/lucene", LuceneBackend, "txt"),
}


def convert(rule_path, backend_cls):
    collection = SigmaCollection.from_yaml(rule_path.read_text(encoding="utf-8"))
    queries = backend_cls().convert(collection)
    return "\n\n".join(queries)


def main():
    failures = 0
    for rule_path in sorted((ROOT / "rules" / "sigma").glob("*.yml")):
        for key, (folder, backend_cls, ext) in TARGETS.items():
            if key == "kql" and (ROOT / "rules" / "kql" / f"manual_{rule_path.stem}.kql").exists():
                continue  # hand-written KQL exists; generated output would duplicate and can be invalid
            out_dir = ROOT / folder
            out_dir.mkdir(parents=True, exist_ok=True)
            out = out_dir / f"{rule_path.stem}.{ext}"
            try:
                out.write_text(
                    "// Generated from rules/sigma/" + rule_path.name + ". Do not edit; edit the Sigma source.\n"
                    if ext == "kql" else
                    "# Generated from rules/sigma/" + rule_path.name + ". Do not edit; edit the Sigma source.\n"
                    if ext in ("spl", "txt") else "",
                    encoding="utf-8")
                body = convert(rule_path, backend_cls)
                out.write_text(out.read_text(encoding="utf-8") + body + "\n", encoding="utf-8")
            except Exception as exc:  # any backend error: report and leave no partial file
                out.unlink(missing_ok=True)
                failures += 1
                print(f"{key}: FAILED for {rule_path.name}: {type(exc).__name__}: {exc}", file=sys.stderr)
    print("Conversion complete." if not failures else f"{failures} conversion(s) failed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
