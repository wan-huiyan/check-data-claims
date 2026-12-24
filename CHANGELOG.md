# Changelog

## 2.1.0 (2026-12-24)
- Renamed from `external-data-scout` to `check-data-claims`. The marketplace keeps its
  name. Plugin users: run `claude plugin marketplace update wan-huiyan-external-data-scout`,
  then `claude plugin install check-data-claims@wan-huiyan-external-data-scout`.
  A copied skill folder does not move by itself.
- The README table now shows all 15 checked claims: what was said before, what the
  source returned and what was changed.
- Removed an example that the evidence contradicts: Open-Meteo accepts both
  `windgusts_10m_max` and `wind_gusts_10m_max`.

## 2.0.0 (2026-12-23)
- New `scripts/check_sources.py`: pass, fail or cannot check for URLs, series IDs
  and field names, with evidence saved.
- The claim check is now the centre of the skill. Research, report layout and
  endpoint notes moved to `references/`.
- Fixed a wrong claim: ONS `EAFU` is a value series, not a volume index.
- Fixed the clone install, which left SKILL.md nested.

## 1.0.0 (2026-04-15)
- First release: five-phase research, report and verification workflow.
