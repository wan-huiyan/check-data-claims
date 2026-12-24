# External Data Scout: check data-source claims before you build on them

[![license](https://img.shields.io/github/license/wan-huiyan/external-data-scout)](LICENSE) [![Claude Code](https://img.shields.io/badge/Claude_Code-skill-orange)](https://claude.com/claude-code)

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

| Claimed | Result | What the live source returned |
|---|---|---|
| ONS series `EAFU` is a clothing and footwear **volume** series | FAIL | `textiles, clothing & footwear (val nsa)`: it is value. This skill's own notes had it wrong |
| ONS has a retail series `EAFP` | FAIL | 404, nothing at that series address |
| The ONS Beta API serves `EAFU` | FAIL | 404, `No API is defined` |
| Nationwide's index is at `/about/house-price-index` | FAIL | 404. `/house-price-index` passes |
| Open-Meteo accepts `wind_gust_max_10m` (planted) | FAIL | 400, invalid value |
| FRED's API returns `CPIAUCSL` observations | CANNOT CHECK | it wants an API key |
| FRED `GBRPRCNTO01IXOBSAM` is UK PPI non-food | CANNOT CHECK | FRED did not answer within the time limit |
| GOV.UK bank holidays JSON has `england-and-wales.events` | PASS | key is there |
| DESNZ fuel prices are at the oil-and-petroleum page | PASS | redirected: update the address |

All 15 rows: [examples/evidence/results.md](examples/evidence/results.md). Claims
file: [examples/public-claims.csv](examples/public-claims.csv). One file of evidence
per claim is in [examples/evidence/](examples/evidence/). The script also saves each
full response under `bodies/`, which stays out of git.

```bash
python3 plugins/external-data-scout/scripts/check_sources.py examples/public-claims.csv --out evidence/
```

Your results may differ: sources change, and some refuse or rate limit a client.
Those come out as CANNOT CHECK, never as a pass.
In this run FRED answered none of the three series requests; its official API,
with your own key, is the route for those. The script needs Python 3 and no
packages. Behind a proxy that inspects TLS, point `SSL_CERT_FILE` at your
certificate bundle.

## Install

```bash
/plugin marketplace add wan-huiyan/external-data-scout
/plugin install external-data-scout@wan-huiyan-external-data-scout
```

Or copy the skill folder:

```bash
git clone --depth 1 https://github.com/wan-huiyan/external-data-scout.git /tmp/external-data-scout
mkdir -p ~/.claude/skills && cp -R /tmp/external-data-scout/plugins/external-data-scout ~/.claude/skills/external-data-scout
```

For Cursor, copy the same folder to `~/.cursor/skills/external-data-scout`.

## Use

- "Verify these field names."
- "Fact-check this data report."
- "Find data sources for this model and check them."

It also scouts sources and writes a data dictionary (triggers: "find data
sources", "what APIs are available", "scout enrichment sources", "data
dictionary", "catalog our data stack", "what open data can we use"). That part is
ordinary research; see
[references/research-and-report.md](plugins/external-data-scout/references/research-and-report.md).

## Limits

- It checks that an address answers and that a key, column or title is there. It
  does not check that the numbers are right, the units, the licence or how fresh
  the data is.
- It reads only what a plain HTTP request returns: no logins, no JavaScript pages.
- Licensed platforms mostly come out as CANNOT CHECK.

History: [CHANGELOG.md](CHANGELOG.md). Licence: [MIT](LICENSE).
