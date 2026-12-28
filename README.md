# Agentic Digital PR Outreach

![Project cover composed from actual browser capture](assets/cover.png)

**Turn citable evidence into qualified, human-reviewed editorial pitches.**

## What it solves
A new domain needs relevant referring sources and original evidence, not mass unsolicited outreach. This pipeline extracts hooks, evaluates prospect context and prepares a review queue using validated Pydantic models.

## Architecture
```mermaid
flowchart LR
  A[Brief or approved URL] --> B[Extract and verify quotes]
  C[Prospect CSV] --> D[Read excerpts or opt-in public pages]
  B --> E[Assess topical fit]
  D --> E
  E --> F{Meets threshold?}
  F -->|No| G[Reject with rationale]
  F -->|Yes| H[Draft tailored pitch]
  H --> I[Validate and queue]
  I --> J[Human factual and editorial review]
```

## Quickstart

Python 3.11+.

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python agent.py --dry-run
```

[Sample queue](outreach_queue.json) is reproducible and synthetic: fictional domains, hypothetical inputs, no emails sent. To use live OpenAI or Anthropic calls, populate .env using .env.example and run `python agent.py --live --provider openai --brief brief.txt --prospects prospects.csv`. For Anthropic specify a supported model and use --provider anthropic. Live calls may incur charges. Supply real, operator-approved excerpts or opt in to fetching with --fetch-prospects; --target-url supports public HTTPS only. No automatic prospect discovery, contact harvesting, or sending.

## Proof / sample output
Two relevant fictional prospects qualify at the default threshold; an unrelated travel site is rejected. Dry-run uses deterministic keyword scoring; live mode uses an LLM assessment and JSON output validated by Pydantic. Quotes must match the source verbatim. Errors are recorded per prospect; no fabricated fallback output is used in live mode.

### Run and inspect the interface

After dependency installation, run:

```sh
python dashboard.py --port 8766
```

Open http://127.0.0.1:8766. The local-only dashboard runs the same CLI in deterministic fixture mode; it requires no keys and makes no live provider calls. Change the qualification threshold and inspect generated draft pitches. It never sends outreach.

### Actual browser captures

The following PNGs show the functioning local implementation, not mockups. **Synthetic demo inputs and outputs are explicitly labeled; no client or live-provider results are presented.**

**Prospect pipeline — actual fixture qualification**

![Prospect pipeline — actual fixture qualification](assets/01-opportunity-pipeline.png)

**Outreach draft — generated from fixture context, never sent**

![Outreach draft — generated from fixture context, never sent](assets/02-outreach-draft.png)


## How this scales a 0→1 domain
Use the AEO tracker to prioritize relevant editorial domains, develop defensible primary research, review pitches against publisher guidelines, and measure earned mentions, referring traffic and qualified conversions. A reviewed queue can feed n8n/Make via a separately implemented authenticated webhook.

## Operational boundaries
Web content is untrusted and model outputs need factual review. The CLI respects robots.txt, rejects redirects and non-public resolved hosts, caps response sizes, and runs sequentially. Use only operator-approved URLs. DNS checks alone are not a hardened SSRF defense: isolate outbound traffic with network controls before exposing this as a service. Review permissions and opt-out rules before contacting anyone. No guaranteed backlinks or authority uplift.
