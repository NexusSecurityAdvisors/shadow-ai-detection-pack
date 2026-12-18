#!/usr/bin/env bash
# Regenerate SPL, KQL and Lucene queries from the Sigma sources, and rebuild the domain rules from the CSV.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/build_domain_rules.py
python3 scripts/convert_rules.py
echo "Review every translation before deploying. Field names vary by data connector."
