---
name: check-data-claims
description: "Check data-source claims against the live source before anything is built on them: URLs, series IDs and field names, each returned as pass, fail or cannot check, with the response saved. Also scouts and documents external data sources, open or paid, with field-level schemas, code snippets and freshness rankings. Use whenever the user wants to verify or fact-check claims about data schemas, field names, API structures or series IDs, or asks what external data is available and how to access it. Triggers on: 'find data sources', 'what APIs are available', 'scout enrichment sources', 'data dictionary', 'catalog our data stack', 'check data claims', 'verify these field names', 'fact-check this data report', 'what open data can we use'."
---

# Check data claims

Until version 2.1.0 this skill was called `external-data-scout`.

AI writes convincing series IDs, field names and API paths. Some are invented,
some are real but mean something else, some have moved. Check each one against
the live source before anyone builds on it.

## Check claims

**1. List every claim** in a CSV: one row per URL, series ID or field name, from
the report, the code or your own research.

```text
id,claim,url,check,expect
cpi-col,FRED CPIAUCSL downloads as CSV,fred:CPIAUCSL,field,CPIAUCSL
cons,GBRPRCNTO01IXOBSAM is construction output,fred:GBRPRCNTO01IXOBSAM,title,Construction
meteo,Open-Meteo returns daily max temperature,https://archive-api.open-meteo.com/v1/archive?latitude=51.5&longitude=-0.12&start_date=2026-01-01&end_date=2026-01-02&daily=temperature_2m_max,field,daily.temperature_2m_max
```

| check | passes when |
|---|---|
| `page` | a web page is there |
| `field` | the JSON key path or CSV column named in `expect` is there |
| `value` | a JSON key holds a value: `description.cdid=EAFU` |
| `title` | the page or series title contains the text |

For a series ID, check the `title` too. An ID that exists can still be the wrong
series. FRED's website may not answer a script (CANNOT CHECK); then check the
series through FRED's official API with the user's own key, and keep that key out
of committed files.

**2. Run it** (Python 3, no packages):

```bash
python3 scripts/check_sources.py claims.csv --out evidence/
```

The script sits in this skill's folder. It saves one file per claim (status, final
address, SHA-256, a short excerpt), `results.md`, and each full response under
`evidence/bodies/`, which ignores itself in git.

**3. Report the verdicts as they are.**

| Verdict | Meaning | Do |
|---|---|---|
| PASS | the live source agrees | keep the claim |
| FAIL | the source says otherwise, or nothing is there | correct or remove it, then re-run |
| CANNOT CHECK | blocked, rate limited, down, needs a key, or not data | say it is unverified. Never turn it into a pass |

A 200 response is not proof: the key, column or title must match.

**Keys.** Never put a key in a claims file that will be committed. Values of URL
parameters named like keys or tokens are removed from saved results, also where the
source repeats them. A key inside the path or under another name is not recognised.

**What the script cannot test** (file contents beyond CSV headers, units,
freshness, licensed platforms): [references/verify-by-hand.md](references/verify-by-hand.md).

## Finding and documenting sources

When the user wants sources found or a data dictionary written, follow
[references/research-and-report.md](references/research-and-report.md): agree the
scope, research each source, write the report, **check every claim as above**,
correct it.

Licensed platforms usually hide their field names. Say what is public and what
needs platform access. Do not invent column names.

Known fragile and stable addresses:
[references/known-endpoints.md](references/known-endpoints.md).
