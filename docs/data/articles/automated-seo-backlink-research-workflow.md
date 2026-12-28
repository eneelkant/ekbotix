## Research is a pipeline

Off-page SEO work often stalls in spreadsheets rebuilt by hand. An automated research workflow should discover candidates, enrich them, and queue human review — not publish spam. This demonstration article outlines a responsible architecture. It does not promise rankings or traffic gains.

## Define the job

Typical jobs:

- Competitor backlink discovery for analysis.
- Event / directory opportunity research.
- Mentions monitoring for brand terms.

Separate **discovery** from **outreach**. Automation helps research; outreach remains policy-bound.

## Discovery layer

Sources might include:

- Exported competitor backlink CSVs from research tools (Ahrefs, Moz, or similar — use accounts you own).
- Site crawls with Playwright for pages you are allowed to access.
- Public APIs where licensed.

Hypothetical workflow: nightly job pulls a competitor domain’s referring domains export, normalises URLs, and stores them in BigQuery or Sheets.

## Enrichment

For each candidate domain/URL:

- Capture title, language, and contact paths if publicly listed.
- Record referring page context.
- Attach domain-level metrics **as provided by your tools**, with date stamps. Metrics drift; never treat them as permanent truth.
- Flag low-quality patterns (doorway sites, exact-match spam) for exclusion.

## Google Sheets as an operations UI

Sheets (or Looker Studio) works well as a review surface:

- Columns: domain, URL, metric snapshot, category, status, owner, notes.
- Status enum: new → reviewing → approved → rejected → actioned.
- Protected ranges so automation cannot overwrite human notes.

## Workflow automation

Orchestrate with n8n, cron, or an MCP-assisted agent:

1. Ingest export / crawl results.
2. Deduplicate by registrable domain.
3. Enrich.
4. Write to Sheet.
5. Notify Slack for items above a review threshold.

Use Playwright carefully: respect robots rules, rate limits, and authorisation. Do not automate actions that violate site terms.

## Quality controls

- Cap daily discoveries to keep review sustainable.
- Require two-eye approval before any outreach template send (if outreach is in scope at all).
- Log source of each row for auditability.

## Closing

Automated SEO research is data engineering with an editorial finish. Build pipelines that make analysts faster — not systems that spray the web.

## Metrics hygiene

Domain Authority, Domain Rating, and similar scores are vendor-specific models. Store the vendor name and snapshot date beside every metric. Never blend scores from different tools into one “authority” column without labeling.

When a metric is missing, leave it blank. Do not invent placeholders that look like real numbers.

## Prioritisation rubric

A simple review score might combine:

- Topical relevance (manual or classifier-assisted)
- Referring page context quality
- Avoidance of known spam patterns
- Operational effort to pursue

Keep the rubric visible in the Sheet so reviewers apply it consistently.

## MCP and Cursor assistance

An MCP server can help classify opportunities or draft research notes inside an editor, but it should not auto-submit forms. Keep browser automation in a supervised mode for exploratory crawls you are authorised to run.

## Compliance note

Only collect and process publicly available information consistent with applicable law and site terms. When in doubt, stop and ask counsel — especially for personal contact scraping.

## Closing

Automation should make SEO research calmer and more repeatable. If the workflow creates pressure to spam, redesign the incentives.

## Reporting for stakeholders

Weekly digest: new high-relevance opportunities, rejected spam count, and backlog size. Avoid flooding Slack with every discovery. Managers need signal; analysts need the Sheet.

## Extending to content gap research

The same pipeline shape supports content gap lists: competitor URLs → topics → brief drafts for human writers. Keep generation clearly labelled as draft. Publishing AI text without edit is a brand risk, not a growth hack.

## Data model sketch

A minimal table might include: `domain`, `url`, `source_tool`, `metric_name`, `metric_value`, `metric_as_of`, `topic_tags`, `relevance_score`, `status`, `owner`, `notes`, `discovered_at`. Keep raw payload JSON in an archive bucket if you need replay.

## Deduplication strategies

Normalise to registrable domain (eTLD+1). Collapse www and bare domains. When the same domain appears from two tools, keep both metric columns rather than averaging incompatible scores.

## Analyst UX

Colour status chips, filter views, and a “needs review” saved filter reduce fatigue. Pair automation volume with staffing reality — a 2,000-row daily dump with one reviewer is not a workflow, it is a landfill.

## Failure modes

Exports change columns. Domains redirect. Metrics APIs throttle. Design the pipeline to quarantine bad batches instead of failing the entire night. Snapshot raw files before transform so you can replay after a parser fix.

## Collaboration with content and PR

Research queues should feed briefs, not auto-emails. Pair each approved opportunity with a human-written angle. Measurement of “links won” belongs in a separate CRM-like tracker — still without inventing vanity percentages in public posts.

## Appendix: sample status board

Columns: New, Relevant, Needs human pitch, Rejected spam, Pursuing, Won, Lost. Limit WIP in “Pursuing”. Automation fills New/Rejected; humans own the rest.

## Appendix: tooling boundaries

Research tools provide exports; your pipeline stores snapshots; Sheets is the UI; Slack is notification only. Crossing those boundaries creates brittle mega-scripts.


---

*Demonstration article for the Ekbotix blog. Not a previously published external paper, client case study, or peer-reviewed claim.*
