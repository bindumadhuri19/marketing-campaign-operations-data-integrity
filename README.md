# Marketing Campaign Operations & Data Integrity System

An independent Streamlit portfolio prototype for campaign operations and data
quality workflows. It uses fictional sample data only and does not connect to
external systems or real data sources.

## Five sections

1. **UTM Builder & Campaign QA** — build approved links, validate pasted links,
   auto-fix naming, filter the campaign registry, and download it as CSV.
2. **ICP Audience & Contact Quality** — score 50 fictional contacts, filter
   quality flags, upload a matching CSV, and download qualified or flagged lists.
3. **Enrichment Data Integrity** — simulate a provider waterfall, protect
   existing CRM values, quarantine risky matches, and download an integrity report.
4. **Campaign Performance Dashboard** — compare sessions and conversions,
   call out untagged traffic, review top campaigns, and download reporting data.
5. **Launch Checklist** — complete five pre-launch checks, track readiness,
   and download a markdown readiness report.

## Rules enforced

- UTMs use lowercase letters, numbers, and hyphens.
- Source and medium values come from approved lists.
- Campaign names use `2027-qN-short-name`.
- Personal data is not allowed in UTM values.
- Enrichment never overwrites a non-empty value with a blank.
- Email domains, subsidiary ownership, title downgrades, and confidence levels
  are checked before records reach the CRM.

## Fictional data

The app uses generic `Company 001`-style labels, example.com email addresses,
fictional contacts, fictional campaign links, and fictional performance
numbers. No specific company names or real customer data are used.

## Run locally

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown by Streamlit, normally `http://localhost:8501`.
