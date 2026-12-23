# Checking what the script cannot

Downloads, licensed platforms, units and freshness need a person or an agent.

## What to verify

This is what separates a good report from a great one. Every factual claim in
the report should be checked against reality.

**Verification strategy by source type:**

| Source type | Verification method |
|---|---|
| REST API (free, no auth) | `curl` the endpoint, compare response to report |
| REST API (needs API key) | Use the library (e.g., `fredapi`), check series IDs exist |
| File download (free) | Download the file, read headers, compare to report |
| Licensed platform | Check public documentation; if unresolvable, add ⚠️ badge |
| Manual lookup | Visit the page, confirm data is where the report says |

**What to verify for each source:**
- [ ] Endpoint responds (200, not 404/403)
- [ ] Field names match exactly (spelling, casing, underscores)
- [ ] Data format matches (JSON structure, CSV columns)
- [ ] Units match (index vs percentage vs absolute)
- [ ] Latest data point date → actual lag matches claimed lag
- [ ] Licensing terms are as described

**Verification agents**: Launch a review panel or parallel verification agents.
Suggested panel:
- **API Verifier** — hits every REST endpoint with `curl`
- **Download Verifier** — downloads files, reads headers
- **Freshness Auditor** — checks latest data point for each source
- **Series Auditor** — verifies database/series IDs exist (FRED, ONS CDIDs, etc.)

**For claims that can't be verified** (e.g., licensed platform fields without
access), add a warning to the source card:
```html
<div class="callout amber">
  <strong>⚠️ Unverified:</strong> [specific claim] could not be confirmed
  without platform access. Verify with [who has access].
</div>
```
