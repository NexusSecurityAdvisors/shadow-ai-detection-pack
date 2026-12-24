# Shadow AI Detection Pack

<p align="center"><img src="docs/img/how-it-works.gif" alt="Animated walkthrough: one DNS event moves through logs, detection, triage, decision and the AI inventory" width="85%"></p>

**Find shadow AI with the logs you already collect.** Vendor-neutral detection content for security teams: Sigma rules with KQL and SPL translations, a starter list of AI service domains, hunts for OAuth grants and SaaS AI features, and a one-page triage rubric that tells you which findings deserve an hour and which deserve a conversation.

Companion material for the talk *"You Already Have Shadow AI: Finding It With the Logs You Already Own."* Part of the [CTI Hunt Loop Kit](https://github.com/NexusSecurityAdvisors/cti-hunt-loop-kit) family. See [Sync with the CTI Hunt Loop](#sync-with-the-cti-hunt-loop).

> **Status: v0.1 draft (November 2026).** Not yet tested against production telemetry. Expect to tune field names and thresholds for your environment. Treat every rule as a hunt until it has passed the promotion criteria in [`detections/`](https://github.com/NexusSecurityAdvisors/cti-hunt-loop-kit/tree/main/detections).

---

## Why this exists

Most organizations already have the telemetry to see AI use. DNS, proxy, EDR, identity and SaaS audit logs record it. What they lack is content that knows what to look for, and a way to decide which findings matter. This pack supplies both.

![Five steps from existing logs to an AI inventory](docs/img/pipeline.svg)

## Use cases

| Team | Question | Start with |
|---|---|---|
| **Security operations** | Are staff sending files to unsanctioned AI services? | `proxy_ai_large_upload` · the 30-day large-upload hunt |
| **Identity and IT** | Which AI apps have mail or file access to our tenant? | [`hunts/oauth_ai_consent.md`](hunts/oauth_ai_consent.md) |
| **Endpoint and engineering** | Are developers running local models or agents that hold API keys? | `proc_local_llm_runtime` · `net_ai_api_non_browser` · `secrets/` |
| **GRC and AI governance** | Do we have an inventory of AI systems we can show an auditor? | Triage rubric + the monthly leadership metrics |
| **Finance and procurement** | Which teams are paying for AI seats on personal cards? | [`hunts/expense_data.md`](hunts/expense_data.md) |
| **Leadership** | How much shadow AI exposure is high-risk, and is it shrinking? | Tier counts by month and time-to-resolve for High findings |

## Where to use it

| Platform | Format in this repo | Notes |
|---|---|---|
| Microsoft Defender XDR / Sentinel | `rules/kql/` | Generated for process and file rules; DNS and proxy queries are hand-written |
| Splunk | `rules/spl/` | Generated from the Sigma sources; review field names per data source |
| Any Sigma-capable SIEM | `rules/sigma/` | Source of truth. Convert with `sigma-cli` |
| Microsoft Entra ID, Google Workspace | `hunts/` | Log-based hunts with example queries |
| Browser management, Zoom / Teams / Slack, SaaS admin consoles | `hunts/` | Inventory and admin-setting checks, not alerts |
| Code repos and CI | `secrets/ai-provider-keys.toml` | Gitleaks rules for AI provider keys |

## What the pack covers

![Coverage by data source](docs/img/coverage.svg)

| Data source | Detects | Rule |
|---|---|---|
| DNS (Sysmon EID 22, resolver logs) | Lookups of AI chat, API and note-taker services | [`dns_ai_service_lookup.yml`](rules/sigma/dns_ai_service_lookup.yml) |
| Web proxy / SWG | Large uploads to AI services | [`proxy_ai_large_upload.yml`](rules/sigma/proxy_ai_large_upload.yml) |
| Web proxy / SWG | Direct API calls to AI providers | [`proxy_ai_api_call.yml`](rules/sigma/proxy_ai_api_call.yml) |
| EDR process creation | Local model runtimes (Ollama, LM Studio, llama.cpp, KoboldCpp, Jan) | [`proc_local_llm_runtime.yml`](rules/sigma/proc_local_llm_runtime.yml) |
| EDR network connection | Non-browser processes calling AI APIs (scripts, unsanctioned apps, agents) | [`net_ai_api_non_browser.yml`](rules/sigma/net_ai_api_non_browser.yml) |
| EDR file events | Model weight files written to disk | [`file_model_weights_written.yml`](rules/sigma/file_model_weights_written.yml) |
| Entra ID / Google Workspace | OAuth consent grants to AI apps and agents | [`hunts/oauth_ai_consent.md`](hunts/oauth_ai_consent.md) |
| SaaS admin audit logs | Embedded AI features switched on | [`hunts/saas_ai_features.md`](hunts/saas_ai_features.md) |
| Browser management | AI extensions with broad permissions | [`hunts/browser_extensions.md`](hunts/browser_extensions.md) |
| Code repos | AI provider API keys in code and config | [`secrets/ai-provider-keys.toml`](secrets/ai-provider-keys.toml) |
| Expense / procurement | Paid AI seats on personal or corporate cards | [`hunts/expense_data.md`](hunts/expense_data.md) |

Domain list: [`domains/ai-services.csv`](domains/ai-services.csv) (40 entries, each tagged by category and vendor).

## Triage: decide what to act on

Each finding gets three scores. Multiply them.

![Triage tier by data sensitivity and access, per autonomy level](docs/img/triage-matrix.svg)

The full rubric, response targets and leadership metrics are in [`rubric/triage-rubric.md`](rubric/triage-rubric.md). Most findings land in Low. That is the point: it frees time for the few High ones.

## Quick start

1. **Start with the DNS rule.** It has the widest coverage and the fewest dependencies.
2. **Run the hunts for 30 days of history** before alerting on anything. Shadow AI is a baseline problem first, an alerting problem second.
3. **Score what you find** with the triage rubric. Spend your time on findings that combine sensitive data, broad access and autonomy.
4. **Offer a sanctioned alternative before blocking.** Blocking without one moves usage to phones and personal accounts.

## Sync with the CTI Hunt Loop

This pack is the **detection and inventory** side of the same loop the [CTI Hunt Loop Kit](https://github.com/NexusSecurityAdvisors/cti-hunt-loop-kit) runs for intrusions. Each stage maps to a kit artifact:

| Hunt Loop stage | Shadow AI pack equivalent |
|---|---|
| 1. Collect & prioritize | Set a PIR such as "Where is regulated data leaving through AI services?" (`templates/pir-worksheet.md`) |
| 2. Hypothesize | One hypothesis per use case, written on a hypothesis card (`templates/hypothesis-card.md`) |
| 3. Hunt | Sigma, KQL and SPL in `rules/`, hunts in `hunts/` |
| 4. Analyze & triage | Triage rubric and hunt report (`templates/hunt-report.md`) |
| 5. Operationalize | Promote tuned rules to `detections/` once they pass the promotion criteria |
| 6. Feed back | Inventory decisions and metrics feed `metrics/` and the intel feedback template |

Related kit playbooks, to read alongside the rules:

| Shadow AI topic | Kit playbook |
|---|---|
| OAuth grants to AI apps | [HL-0011 OAuth illicit consent grant](https://github.com/NexusSecurityAdvisors/cti-hunt-loop-kit/blob/main/playbooks/HL-0011-T1528-oauth-consent-abuse.md) |
| Unapproved MCP servers in AI clients | [HL-0015 Unapproved MCP server](https://github.com/NexusSecurityAdvisors/cti-hunt-loop-kit/blob/main/playbooks/HL-0015-T1195.002-unapproved-mcp-server.md) |
| Agent host spawning shells | [HL-0016 Agent host shell spawn](https://github.com/NexusSecurityAdvisors/cti-hunt-loop-kit/blob/main/playbooks/HL-0016-T1059-agent-host-shell-spawn.md) |
| Credential files uploaded from developer endpoints | [HL-0017 API key exfiltration](https://github.com/NexusSecurityAdvisors/cti-hunt-loop-kit/blob/main/playbooks/HL-0017-T1552.001-api-key-exfiltration.md) |
| Mailbox rules after token use | [HL-0020 Mailbox forwarding after token use](https://github.com/NexusSecurityAdvisors/cti-hunt-loop-kit/blob/main/playbooks/HL-0020-T1114.003-saas-token-mailbox-abuse.md) |

**Gap:** AI features enabled inside approved SaaS and paid AI seats on expense data have no playbook yet. They are candidates for a new HL playbook.

## Platforms and query languages

Sigma is the source of truth. Each rule converts to the query language of your SIEM.

| Target | Output | Status |
|---|---|---|
| Splunk SPL | `rules/spl/` | Converted with pySigma. Not run on a live Splunk instance. Wildcard lists in `IN` need checking. |
| Microsoft Sentinel / Defender XDR (Kusto) | `rules/kql/` | Converted with pySigma. Hand-written `manual_*.kql` files cover the proxy and DNS rules and are generated from the CSV. |
| Elastic / OpenSearch (Lucene) | `rules/lucene/` | Converted with pySigma. Not run on a live cluster. |
| Other SIEMs | Any pySigma backend | Add a backend in `scripts/convert_rules.py`. |

Operating systems:

| Platform | Rule | Telemetry needed |
|---|---|---|
| Windows | `proc_local_llm_runtime.yml`, `net_ai_api_non_browser.yml`, `file_model_weights_written.yml` | Sysmon or EDR process, network and file events |
| Linux | `proc_local_llm_runtime_linux.yml` | auditd `execve`, Sysmon for Linux, or EDR process events |
| macOS | Same Linux rule, adapted | macOS EDR process events. Not yet tested. |
| Cloud (AWS) | `cloud_ai_api_invocation_aws.yml` | CloudTrail. Verify event names against your export. |
| Cloud (Azure, Google Cloud) | Not yet written | Planned: Azure OpenAI diagnostics, Vertex AI audit logs |
| Network, any OS | DNS, proxy and large-upload rules | Resolver, proxy or SWG logs |

## Before you deploy

- **Policy basis.** Monitoring employee AI use needs a notice and a basis in your acceptable-use policy, and it varies by jurisdiction. Get HR and legal review before any individual action.
- **Expect noise.** Every rule is `experimental`. Run hunts for 30 days before alerting. Use the promotion criteria in the CTI Hunt Loop kit.
- **Check the field names.** Connector field names differ. The converted queries are a starting point, not a deployment.

## Known limits

- **Not yet tested** against production telemetry or an atomic test set.
- **Domain sources are blank.** `domains/ai-services.csv` has `source` and `last_verified` columns, unfilled. Cite a vendor source for each row before treating the list as authoritative.
- **Domain lists are generated** from the CSV by `scripts/build_domain_rules.py`. CI fails if a rule or a manual KQL file drifts.
- **Suffix matching** now anchors on the dot, so `read.ai` does not match `thread.ai`. Exact hosts are matched exactly.
- **Model weights** cover GGUF, GGML, safetensors and ONNX. The last two also appear in ordinary ML pipelines, so expect noise.
- **Triage rubric** multiplies three scores, so regulated data pasted into a chat tool with no integrations scores Low. Read the rubric's escalation note.
- **Framework identifiers** should be checked against current primary releases before you cite them in audit material.

## Framework mapping

- **OWASP Top 10 for LLM Applications 2025:** LLM02 Sensitive Information Disclosure, LLM06 Excessive Agency
- **MITRE ATLAS:** exfiltration via ML inference API; LLM data leakage
- **NIST AI RMF:** GOVERN 1.6 (inventory of AI systems), MAP 1.1 and MAP 4.1
- **ISO/IEC 42001:** A.4 (resources for AI systems), A.6 (inventory and lifecycle controls)
- **NIST CSF 2.0:** ID.AM-02 (software and services inventory), DE.CM (continuous monitoring)

Verify control numbers against the current versions of each framework before citing them in audit material.

## Regenerating translations

```bash
pip install -r requirements-convert.txt
./scripts/convert.sh          # rebuilds domain rules from the CSV, then converts every rule
python3 scripts/build_domain_rules.py --check   # CI check
```

## Contributing

Pull requests welcome, especially new domains (with a source), false-positive notes, and translations for other SIEMs.

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE). Use, modify and redistribute freely, including commercially; keep the NOTICE file and credit in redistributions.

Maintained by Dan Sorensen, Nexus Security Advisors.
