# Researching sources and writing a report

Use this when the user asks for more than a check: finding sources, or a data
dictionary. Run the claim check in SKILL.md on everything before you hand it over.

### Phase 1: Brainstorm (scope the research)

Before launching any research, align with the user on exactly what to investigate.
This prevents wasted agent work and ensures the report covers what matters.

**Steps:**
1. Ask the user what domain they're documenting (e.g., "retail enrichment
   sources", "marketing attribution data stack", "climate data for agriculture")
2. List sources you already know about from the project context (memory files,
   existing docs, code imports)
3. Ask the user to confirm/edit the list and add any they know about
4. Agree on evaluation criteria — what makes a source worth including? Common
   criteria for data sources:
   - **Freshness**: How recent is the latest data point? (daily > weekly > monthly)
   - **Access method**: API vs browser download vs manual
   - **Cost**: Free vs registration vs paid
   - **Licensing**: Open vs restricted vs commercial
   - **Relevance**: How directly does it help the use case?
5. Agree on the tier/layer architecture — how should sources be grouped? Examples:
   - By freshness (daily / weekly / monthly)
   - By layer (foundation / always-on / optional enrichment)
   - By domain (weather / macro / sentiment / market)
6. Ask if there are specific unknowns to investigate (e.g., "is Pathmatics daily
   or weekly?", "does the ONS API require auth?")

**Output**: A shared understanding of scope, a source list, and evaluation criteria.
Do not proceed to Phase 2 until the user confirms the scope.

### Phase 2: Research (parallel deep-dives)

Launch one research subagent per source (or per category of sources). Each agent
gathers field-level detail that the report will need.

**What each agent should return:**
- Provider name and URL
- Access method (REST API endpoint, download URL, Python library)
- Authentication requirements (none, API key, OAuth, login)
- Exact field names / column headers
- Data format (JSON structure, CSV columns, Excel sheet layout)
- Units and value ranges (index 100 = baseline, percentage, absolute)
- Date range (historical depth)
- Update frequency (daily, weekly, monthly)
- Lag (how many days/weeks behind is the latest data point?)
- Licensing terms
- Sample data snippet or API response
- How it helps the use case (what does it control for? why include it?)

**For discovering NEW sources** (not just documenting known ones), launch an
additional research agent with the brief: "Find sources I don't already know about.
Focus on [freshness criteria]. Areas to explore: [list of domains]."

**Agent types:** general-purpose agents with web search work. If you have
research agent types installed (for example from the `voltagent-research`
plugin), use them; this skill does not ship them.

**Important**: Research agents often rely on training knowledge when web tools
are unavailable. Mark any claim that wasn't verified against a live endpoint
as needing verification in Phase 4.

**Parallelism**: Launch all agents simultaneously. While they run, start
scaffolding the HTML structure (Phase 3 prep).

### Phase 3: Build (assemble the report)

Synthesize all agent findings into a structured HTML report.

**Report structure:**

```
1. Header (title, subtitle, meta chips with counts)
2. Freshness ranking table (all sources sorted by lag, with badges)
3. Layer/tier architecture diagram (clickable, links to detail sections)
4. Source detail sections (grouped by tier):
   For each source:
   - Card title + tier badge
   - "What it is" — one-liner explaining the data source (lead with this!)
   - "Why it matters" — how it helps the user's specific models/use cases
   - Field grid with provider, access, frequency, lag, depth, licensing
   - Schema block with exact field names
   - Sample API response (JSON) or file structure
   - Footer tags (effort, status, licensing)
5. Code snippets section (copy-paste Python for each source)
6. Action items table (prioritised implementation roadmap)
7. Footer (version, date, source documents)
```

**Styling guidance:**
- If the project has an existing design system (check for prior HTML deliverables
  in `deliverables/`), match it
- Otherwise use a clean default: system fonts, cream background (#faf8f4),
  dark table headers, colored tier/effort/lag badges
- Every source card title should be a clickable link (target="_blank") to the
  source's main page, with a ↗ indicator
- Use `<pre>` blocks for API responses with dark background for contrast
- Mobile-responsive (test at 768px breakpoint)

**Output format priority:**
1. HTML (preferred — best for visual quality and interactivity)
2. Markdown (fallback for simpler needs or when HTML isn't appropriate)
3. PDF (via HTML → print. Beware page breaks: add `page-break-inside: avoid`
   to source cards; test with a print preview before delivering)

**Verify in browser**: Always start a preview server and check the report renders
correctly. Check: no console errors, all sections visible, badges colored, links
clickable, code blocks formatted, tables not overflowing.

### Phase 5: Correct (update the report)

For each verification finding:

1. **Confirmed** — no change needed
2. **Wrong** — update the source card with the correct information
3. **Unverifiable** — add ⚠️ warning badge to the specific claim
4. **Source defunct** — remove the card, note in a "Removed sources" section

After corrections:
- Update the footer version (e.g., "v1" → "v1.1 — fact-checked")
- Re-verify in browser
- Produce a summary table: `Claim | Status (✓/✗/⚠️) | Correction`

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

## Anti-Patterns

- **Don't fabricate field names.** If you can't verify a field name, say so.
  A report with "⚠️ unverified" badges is more trustworthy than one with
  confident-but-wrong column names. For licensed platforms, document the
  *concepts* (estimated spend, SOV, channel breakdown) and note that exact
  column names require platform access — this is more useful than plausible
  but potentially wrong names like `competitor_spend_display`.
- **Don't skip the verification phase.** Training knowledge is often close but
  not exact (e.g., ONS `EAFU` is a value series, remembered as a volume index).
  One wrong series or parameter name wastes an engineer's afternoon.
- **Don't list sources without field-level detail.** "ONS has retail data" is
  useless. "ONS series `EAFU` is retail sales of textiles, clothing and footwear,
  value, not seasonally adjusted, monthly, from the ONS website JSON address" is
  actionable.
- **Don't mix up frequency and lag.** Frequency = how often new data appears.
  Lag = how far behind the latest point is. A monthly source with 2-week lag
  is fresher than a weekly source with 4-week lag.
- **Don't forget licensing.** An engineer who builds a pipeline on data they
  can't legally use commercially has wasted more than their time.
- **Don't trust OECD-sourced FRED series IDs from memory.** Always verify
  against FRED's live catalog. These IDs rotate when OECD restructures.

## Tips

- **Start the preview server early** — verify the HTML as you build, not just
  at the end
- **Use the freshness table as the executive summary** — stakeholders scan this
  first to understand what's available
- **Make every source title a clickable link** — this is the single most useful
  thing for verification (someone can click and check immediately)
- **Include code snippets** — the report should be actionable, not just
  informational. A 3-line Python fetch function eliminates "how do I use this?"
- **Group by tier, then by frequency within tier** — this gives the report a
  natural reading order from most important to least

Report layout: [report-layout.md](report-layout.md). Claims the script cannot
test: [verify-by-hand.md](verify-by-hand.md).
