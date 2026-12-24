# Report layout: tiers and source cards

## Freshness-Based Tier Classification

When the user hasn't specified their own tier system, use this default for
data source projects:

| Tier | Criteria | Auto-apply? |
|---|---|---|
| **L0 Foundation** | Core data the product can't work without | Always on |
| **L2 Always-On** | Daily frequency + free API/library + exogenous | Auto-apply |
| **L3 Optional** | Weekly/monthly, may need downloads, analyst chooses | Opt-in |

The key insight: **daily frequency + programmatic access = always-on**. If you can
fetch it in one line of Python with no auth, it should probably be auto-applied.
Weekly/monthly sources that require file downloads or have >2 week lag are optional
enrichments the analyst enables when relevant.

## Source Card Template

Each source card should follow this structure. **"What it is" and "Why it matters"
lead the card** — readers need to understand what a source IS and why it's relevant
before seeing endpoint URLs and field names. The field grid and schema are reference
material that follows.

```html
<div class="source-card" style="border-top: 3px solid [tier-color];">
  <div class="card-top">
    <div>
      <h3><a href="[source-url]" target="_blank">[Source Name] ↗</a></h3>
      <div class="card-meta">[Provider] · [Frequency] · [Lag] · [License]</div>
    </div>
    <span class="tier-badge">[TIER]</span>
  </div>
  <div class="card-body">
    <strong>What it is:</strong> [One-liner explaining the data source for someone
    who has never heard of it. Factual, no jargon.]<br><br>
    <strong>Why it matters:</strong> [How this source helps the user's specific
    models. Name the model types explicitly (e.g., "In causal impact, it controls
    for X. In MMM, it captures Y. In elasticity, it moderates Z.")]
  </div>
  <div class="field-grid">
    [Key metadata: provider, endpoint, frequency, lag, depth, licensing]
  </div>
  <div class="schema-block">
    [Exact field names, data types, sample values]
  </div>
  <div class="card-footer">
    [Effort badge] [License badge] [Other tags]
  </div>
</div>
```

**Card description guidelines:**

- **"What it is"** should be understandable by someone who has never heard of the
  source. "FRED is a free macroeconomic database maintained by the US Federal Reserve"
  — not "FRED API series IDs for UK macro."
- **"Why it matters"** should connect the source to the user's specific modelling
  use cases, not just state generic economic facts. "In causal impact, CPI controls
  for inflation that would otherwise inflate revenue estimates" — not "CPI measures
  inflation."
- For **licensed/gated platforms**, "What it is" should note the access model and
  what's publicly known vs gated. "API docs are behind the customer portal at
  help.sensortower.com" is useful context.
- For **discontinued sources**, lead with a callout before the descriptions:
  `<div class="callout" style="background: var(--red-bg);">Discontinued [date]...</div>`
