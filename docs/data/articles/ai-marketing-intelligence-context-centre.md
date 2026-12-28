## Executive Summary

AI creates leverage in marketing operations only when it reasons over governed context—not when it improvises from incomplete CRM screenshots and chat history. A Marketing Intelligence Context Centre is an architecture pattern: unify CRM, campaign, intent, engagement, and selected external signals into a controlled context store; apply AI for summarisation and recommendation; require human approval for consequential actions.

This original Ekbotix article describes how to design that centre for enterprise marketing teams. Demonstration workflows are labelled. No fabricated productivity percentages are presented as audited results. Where LinkedIn narrative describes AI agents and MCP-connected workflows reducing repetitive work, that is cited as a **LinkedIn-stated qualitative outcome**, not an independent metric study.

## Business Context

Marketing stacks produce abundant data and scarce usable context. An AE asks, “Why is this account hot?” and receives three dashboards, a stale spreadsheet, and a Slack thread. An AI assistant asked the same question without architecture will guess confidently.

Teams adopting AI agents for lead ops, ads operations, reporting, and content face a common failure mode: tools are connected, but context is fragmented, untrusted, or illegally over-permissioned. The Context Centre pattern addresses that by making context a product with owners, schemas, freshness SLAs, and access control—then placing AI above it as a reasoning layer, not as a direct peer of every SaaS API.

At 66degrees, work spanned AI-powered agents, MCP integrations, and workflows across Salesforce/Account Engagement, ads platforms, and service tools. The architectural lesson is portable: natural-language operations require validation, governance, and auditability—or they recreate shadow IT with better grammar.

## The Problem

### Context sprawl

Relevant account context lives in:

- CRM fields and activity history.
- MAP engagement.
- Ad platforms.
- Web analytics.
- Support tickets.
- Shared drives and slide decks.
- Intent providers.

Humans stitch these mentally. Naive AI stitching hallucinates joins.

### Prompt-time retrieval without contracts

Stuffing PDFs into a prompt is not a context centre. Without schemas, citations, and freshness metadata, recommendations are unverifiable.

### Action without approval

Allowing models to update campaigns or CRM records directly skips the control plane. Errors scale faster than human mistakes.

### Missing audit trail

If nobody can answer “what context did the model see?” and “what tool did it call?”, the system will not survive security review.

## Architecture

### Logical components

```text
CRM Data ----------+
Campaign Data -----+
Intent Data -------+--> Unified Context Store --> AI Reasoning Layer
Engagement Data ---+              |                      |
External Signals --+              |                      v
                                  |               Recommendations
                                  |                      |
                                  |               Human Approval
                                  |                      |
                                  +---------> Automated Action
                                              (CRM · MAP · Ads)
```

### Unified context store

The store is not necessarily a new vendor. It can be:

- A warehouse mart with well-defined account/person feature tables.
- An operational store fed by ETL/ELT and selective reverse ETL.
- A retrieval layer over approved document corpuses with ACLs.

Requirements:

- Stable entity IDs (account, person, campaign, opportunity).
- Typed attributes with source and `as_of` timestamps.
- Explicit unknown/null handling (do not invent values).
- Access policies mirroring CRM sensitivity.

### AI reasoning layer

Responsibilities:

- Retrieve allowed context for a task.
- Produce structured recommendations (JSON schemas beat prose).
- Cite sources (record IDs, report names, timestamps).
- Refuse when confidence or data freshness is insufficient.

### Tooling via MCP or equivalent

Expose narrow tools:

- `context.get_account_brief(account_id)`
- `crm.get_opportunity(opp_id)`
- `ads.list_campaign_performance(account_id, window)`
- `crm.propose_task(...)` (proposal only)
- `crm.apply_approved_change(change_id)` (after human approval)

MCP servers fit this pattern when hosts mediate permissions and users can see tool calls. Broad “do anything in Salesforce” tools are an anti-pattern.

### Human approval plane

Define action classes:

- **Read** — auto-allow under role ACLs.
- **Draft** — auto-allow; stored as proposals.
- **Low-risk write** — optional auto with rate limits (e.g., add to static list).
- **High-risk write** — mandatory approval (owner change, ads budget, mass email).

Log approver, timestamp, and diff.

## Implementation

### Step 1 — Choose critical questions

Build context for a short list of jobs-to-be-done:

- Account briefing for SDR/AE before outreach.
- Campaign anomaly explanation.
- MQL reason explanation for sales accept/reject.
- Weekly pipeline commentary draft for RevOps review.

If the question set is unbounded, the store never converges.

### Step 2 — Define feature marts

Example account brief features (illustrative):

- ICP fit tier and reasons.
- Open opportunities summary.
- Last 30 days high-intent events.
- Top engaged contacts and roles.
- Active plays and last sales disposition.
- Known data gaps.

Hypothetical demonstration: an account brief that cites `intent_last_signal_at` older than 21 days should label intent as stale rather than “strong interest.”

### Step 3 — Ingestion and quality

- Batch first for reliability; add streaming only where latency matters.
- Validate schemas on ingest.
- Quarantine failed payloads.
- Publish freshness dashboards (`percent of Tier A accounts with CRM context < 24h`).

### Step 4 — Retrieval and prompts

- Retrieve structured features before free-text docs.
- Bound token windows; prefer summaries with links to source systems.
- Include “known unknowns” in the prompt context.
- Prohibit the model from fabricating metrics; instruct it to say “not in context.”

### Step 5 — Actions and agents

- Separate recommenders from executors.
- Use change tickets or approval UIs for writes.
- Prefer idempotent tools.
- Rate-limit per agent identity.

### Step 6 — Evaluation

Measure:

- Citation coverage (recommendations with sources).
- Approval acceptance rate.
- Time saved on briefing tasks (directional internal metric—methodology required).
- Incident count (incorrect updates caught in approval).

Do not publish unverified ROI. LinkedIn-stated reduction of repetitive work through AI agents and MCP workflows is a qualitative career narrative signal—useful for positioning, not as a quantified customer case study without audit.

## Reference jobs in more detail

### Account briefing

Input: account ID. Retrieve fit tier, open opportunities, recent intent, engaged contacts, last dispositions, active plays, and data freshness flags. Output: structured brief with citations and a recommended next action class (research, call, nurture, escalate). Human decides whether to create the task.

### Campaign anomaly explanation

Input: campaign ID and window. Retrieve delivery metrics, CRM conversion counts, tracking change log snippets, and known incidents. Output: ranked hypotheses with evidence (“GTM publish on Tuesday coincides with drop in `generate_lead`”). Do not allow the model to assert root cause without evidence in context.

### MQL explanation for sales

Input: person ID. Retrieve fit/intent/engagement lanes, rule ID, recent activities, and account tier. Output: plain-language reason codes sales can accept or reject against. Store the explanation ID with the MQL for later calibration.

Hypothetical demonstration: if engagement lane is high solely due to a newsletter click and intent is low, the brief must say so—fluent overselling of weak MQLs destroys trust in the Context Centre faster than missing features.

### Knowledge boundaries

The centre should refuse:

- Legal advice, pricing commitments, or contractual interpretations.
- Inventing win rates not present in the feature mart.
- Cross-account retrieval outside the requester’s ACL.

Refusal quality is a product feature.

## Risks and Governance

### Risks

- **Confidentiality** — model context leaking across ACLs.
- **Prompt injection** via CRM notes or web content retrieved into context.
- **Compliance** — training/retention policies for prompts and outputs.
- **Over-trust** — fluent briefs that omit adverse signals.
- **Cost blow-ups** — unbounded retrieval and tool loops.

### Governance controls

- Per-role context scopes.
- Redaction of secrets and sensitive PII categories.
- Treat tool outputs as untrusted when re-entering the model.
- Retention limits on prompt logs.
- Kill switch for write tools.
- Security review before production MCP servers receive write scopes.

### Operating model

- Context product owner (RevOps/MarTech).
- AI ops owner for models/tools.
- Weekly error review of rejected approvals.
- Quarterly access recertification.

## Build sequence for a ninety-day pilot

A pragmatic pilot (labelled demonstration timeline—adjust to your constraints):

- **Days 1–15:** pick two jobs-to-be-done; define schemas; inventory source systems and ACL constraints.
- **Days 16–35:** stand up account/person feature marts; freshness dashboards; sample briefs without AI.
- **Days 36–55:** add AI reasoning with citations; read-only tools only; operator feedback form.
- **Days 56–75:** introduce proposal writes for tasks; approval UI; evaluate acceptance and incidents.
- **Days 76–90:** decide expand, revise, or stop; publish internal findings with methodology—no vanity ROI slides.

Success criteria should include trust metrics (approval quality, refusal correctness) alongside speed. A faster wrong brief is not a win.

### Relationship to MCP and n8n

Use MCP for interactive tool access; use n8n for deterministic pipelines that fill the context store and execute approved changes; use the Context Centre as the shared brain. Competing “AI projects” that each scrape CRM differently recreate the fragmentation problem the centre exists to solve.

## Recommendations

1. **Build the context store before the chatbot.**
2. **Structure recommendations**; demand citations.
3. **Default writes to approval.**
4. **Expose narrow tools**, especially for CRM and ads.
5. **Instrument freshness and unknowns.**
6. **Evaluate with real tasks**, not demo prompts alone.
7. **Label internal pilots** clearly when sharing externally.

## Conclusion

An AI-powered Marketing Intelligence Context Centre turns fragmented MarTech data into governed context, then applies AI as a supervised reasoning and action layer. The competitive advantage is not a model brand—it is trustworthy context, constrained tools, and auditable human control. That is how AI becomes part of marketing operations architecture instead of a side experiment.

---

*This article is original Ekbotix technical writing by Neelkant E. It is not a republication of third-party research.*
