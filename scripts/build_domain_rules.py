#!/usr/bin/env python3
"""Generate the domain selections in the Sigma rules from domains/ai-services.csv.

The CSV is the single source of truth. Edit the CSV, then run:
    python3 scripts/build_domain_rules.py          # rewrite the rules
    python3 scripts/build_domain_rules.py --check  # CI: fail if rules are out of date

Suffix domains match the apex host and any subdomain; exact domains match the host only.
"""
import csv
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / "domains" / "ai-services.csv"
BEGIN, END = "  # BEGIN GENERATED: domains", "  # END GENERATED: domains"

# rule file -> (selection name, Sigma field, CSV categories it covers)
RULES = {
    "rules/sigma/dns_ai_service_lookup.yml": ("selection_dns", "QueryName",
        ["chat", "api", "coding", "model_hub", "note_taker"]),
    "rules/sigma/proxy_ai_api_call.yml": ("selection_host", "cs-host", ["api"]),
    "rules/sigma/proxy_ai_large_upload.yml": ("selection_host", "cs-host", ["chat", "api"]),
    "rules/sigma/net_ai_api_non_browser.yml": ("selection_host", "DestinationHostname", ["api", "coding"]),
}


# hand-written KQL: only the host array inside dynamic([...]) is generated
MANUAL_KQL = {
    "rules/kql/manual_dns_ai_service_lookup.kql": ["chat", "api", "coding", "model_hub", "note_taker"],
    "rules/kql/manual_proxy_ai_api_call.kql": ["api"],
    "rules/kql/manual_proxy_ai_large_upload.kql": ["chat", "api"],
}
KQL_ARRAY = re.compile(r"(dynamic\(\[)(.*?)(\]\))", re.DOTALL)


def render_kql(text, categories, rows):
    domains = [r["domain"] for r in rows if r["category"] in categories]
    lines = []
    for i in range(0, len(domains), 5):
        lines.append('  ' + ','.join(f'"{d}"' for d in domains[i:i + 5]) + ',')
    body = "\n" + "\n".join(lines).rstrip(",") + "\n"
    body = "\n" + "\n".join(lines)[:-1] + "\n"
    new, n = KQL_ARRAY.subn(lambda m: m.group(1) + body + m.group(3), text, count=1)
    if n != 1:
        raise SystemExit("manual KQL: no dynamic([...]) array found")
    return new


def load_rows():
    with SOURCE.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def build_block(sel, field, categories, rows):
    exact, suffix = [], []
    for row in rows:
        if row["category"] not in categories:
            continue
        exact.append(row["domain"])
        if row["match"] == "suffix":
            suffix.append("." + row["domain"])
    lines = ["  # Generated from domains/ai-services.csv. Edit the CSV, then run scripts/build_domain_rules.py.",
             f"  {sel}:",
             f"    - {field}:"]
    lines += [f"        - '{d}'" for d in exact]
    if suffix:
        lines.append(f"    - {field}|endswith:")
        lines += [f"        - '{d}'" for d in suffix]
    return lines


def render(path, text, rows):
    sel, field, cats = RULES[path]
    start = text.find(BEGIN)
    end = text.find(END)
    if start == -1 or end == -1 or end < start:
        raise SystemExit(f"{path}: missing '{BEGIN.strip()}' / '{END.strip()}' markers")
    body = "\n".join(build_block(sel, field, cats, rows)) + "\n"
    return text[:start] + BEGIN + "\n" + body + END + text[end + len(END):]


def main():
    check = "--check" in sys.argv[1:]
    rows = load_rows()
    stale = []
    for rel in RULES:
        path = ROOT / rel
        old = path.read_text(encoding="utf-8")
        new = render(rel, old, rows)
        if new != old:
            stale.append(rel)
            if not check:
                path.write_text(new, encoding="utf-8")
    for rel, cats in MANUAL_KQL.items():
        path = ROOT / rel
        old = path.read_text(encoding="utf-8")
        new = render_kql(old, cats, rows)
        if new != old:
            stale.append(rel)
            if not check:
                path.write_text(new, encoding="utf-8")
    if check and stale:
        print("Out of date (run scripts/build_domain_rules.py):", *stale, sep="\n  ")
        return 1
    print("Rules are in sync with the CSV." if check else f"Rewrote {len(stale)} rule(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
