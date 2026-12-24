# Check Data Claims: test data-source claims before you build on them

[![license](https://img.shields.io/github/license/wan-huiyan/check-data-claims)](LICENSE) [![Claude Code](https://img.shields.io/badge/Claude_Code-skill-orange)](https://claude.com/claude-code)

AI invents convincing series IDs and API fields. This Claude Code skill checks each
one against the live source: **pass, fail or cannot check**,
with the live response saved to disk. For data scientists and analysts
scoping outside data.

## The check

15 claims about public sources, run live on 2026-12-23: 6 passed, 5 failed, 4
could not be checked. The claims are mostly ones this skill's earlier notes made
from memory or from an April 2026 check, plus some wrong versions of them; one is
planted and says so. The sample was picked to include known mistakes, so the
ratio says nothing about how often AI is wrong.

"Notes" below means the notes [version 1.0.0](https://github.com/wan-huiyan/check-data-claims/blob/c800c10/plugins/external-data-scout/SKILL.md)
shipped after that April check. The April check counted 19 claims, but its full
table was not saved, so only what the notes and this run show is listed.

| What was said before | What the live source returned (2026-12-23) | What was changed |
|---|---|---|
| Notes: ONS `EAFU` is a clothing and footwear **volume** index | **FAIL.** `textiles, clothing & footwear (val nsa)`: it is value | The notes now say value |
| Notes: ONS series `EAFP` had been listed, and does not exist | **FAIL** (the claim that it exists). 404 | Already dropped in April; now worded as "no such series at its retail sales address" |
| Notes: FRED `GBRPRCNTO01IXOBSAM` had been labelled "PPI Non-Food" | **CANNOT CHECK.** FRED did not answer within the time limit | The notes now say the title is unconfirmed |
| Notes: that same ID is UK construction production | **CANNOT CHECK.** No answer | The notes now say the title is unconfirmed |
| Notes: the ONS Beta API was retired | **FAIL** (the claim that it serves `EAFU`). 404, `No API is defined` | Nothing to change |
| Notes: the ONS website JSON address still works | **PASS.** `description.cdid` is `EAFU` | Nothing to change |
| Notes: Nationwide's index moved from `/about/house-price-index` | **FAIL** (the old address). 404 | Nothing to change |
| Notes: it is now at `/house-price-index` | **PASS.** 200 | Nothing to change |
| Notes: Open-Meteo accepts `windgusts_10m_max` | **PASS.** Key is there | Nothing to change |
| Notes: it also accepts `wind_gusts_10m_max` | **PASS.** Key is there | An example elsewhere in the notes treated one spelling as wrong; removed |
| Planted for this run: it accepts `wind_gust_max_10m` | **FAIL.** 400, invalid value | Nothing (planted) |
| Notes: GOV.UK bank holidays JSON has `england-and-wales.events` | **PASS.** Key is there | Nothing to change |
| Notes: DESNZ fuel prices are at the oil-and-petroleum-products page, a stable address | **PASS**, but redirected to `/government/statistics/weekly-road-fuel-prices` | The notes now give the new address |
| Written for this run: FRED `CPIAUCSL` downloads as CSV without a key | **CANNOT CHECK.** No answer | Nothing |
| Notes list FRED's observations API as stable; written for this run without a key | **CANNOT CHECK.** 400, the API wants a key | Nothing |

The script's own output for the same 15: [examples/evidence/results.md](examples/evidence/results.md). Claims
file: [examples/public-claims.csv](examples/public-claims.csv). One file of evidence
per claim is in [examples/evidence/](examples/evidence/). The script also saves each
full response under `bodies/`, which stays out of git.

```bash
python3 plugins/check-data-claims/scripts/check_sources.py examples/public-claims.csv --out evidence/
```

Your results may differ: sources change, and some refuse or rate limit a client.
Those come out as CANNOT CHECK, never as a pass.
In this run FRED answered none of the three series requests; its official API,
with your own key, is the route for those. The script needs Python 3 and no
packages. Behind a proxy that inspects TLS, point `SSL_CERT_FILE` at your
certificate bundle.

## Install

```bash
/plugin marketplace add wan-huiyan/check-data-claims
/plugin install check-data-claims@wan-huiyan-external-data-scout
```

Or copy the skill folder:

```bash
git clone --depth 1 https://github.com/wan-huiyan/check-data-claims.git /tmp/check-data-claims
mkdir -p ~/.claude/skills && cp -R /tmp/check-data-claims/plugins/check-data-claims ~/.claude/skills/check-data-claims
```

For Cursor, copy the same folder to `~/.cursor/skills/check-data-claims`.

This skill was called `external-data-scout` until version 2.1.0. If you installed
the plugin then, run these two commands (the marketplace keeps its old name):

```bash
claude plugin marketplace update wan-huiyan-external-data-scout
claude plugin install check-data-claims@wan-huiyan-external-data-scout
```

The update rewrites your settings to the new name. In a test with Claude Code
2.1.339, `claude plugin list` then showed the old name as disabled until the
second command, which installs and enables `check-data-claims`.
If you copied the folder, delete the old one and copy again.

## Use

- "Verify these field names."
- "Fact-check this data report."
- "Find data sources for this model and check them."

It also scouts sources and writes a data dictionary (triggers: "find data
sources", "what APIs are available", "scout enrichment sources", "data
dictionary", "catalog our data stack", "what open data can we use"). That part is
ordinary research; see
[references/research-and-report.md](plugins/check-data-claims/references/research-and-report.md).

## Limits

- It checks that an address answers and that a key, column or title is there. It
  does not check that the numbers are right, the units, the licence or how fresh
  the data is.
- It reads only what a plain HTTP request returns: no logins, no JavaScript pages.
- Licensed platforms mostly come out as CANNOT CHECK.

History: [CHANGELOG.md](CHANGELOG.md). Licence: [MIT](LICENSE).
