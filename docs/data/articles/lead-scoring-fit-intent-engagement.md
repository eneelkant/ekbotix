## Executive Summary

Lead scoring works when it separates three questions that marketing automation often collapses into one number: Is this the right company and role (fit)? Is there evidence of active buying interest (intent)? Have they meaningfully interacted with us (engagement)? A framework that scores those dimensions independently—and combines them with transparent rules—produces routing that sales can trust.

This article documents an original Ekbotix lead scoring architecture for B2B teams using HubSpot, Salesforce, Marketo, Account Engagement, or hybrid stacks. Demonstration thresholds are hypothetical. Do not copy them as benchmarks. No fabricated conversion lifts are claimed. LinkedIn-stated outcomes from prior roles are labelled when mentioned.

## Business Context

Scoring exists to allocate attention. Without it, inbound volume either overwhelms sales or marketing over-nurtures everyone. With a bad score, the opposite happens: SDRs chase newsletter clickers while high-fit demo requests wait behind arbitrary point totals.

Enterprise teams also need scoring that survives audits and handoffs:

- Why was this lead routed?
- Which model version produced the score?
- Can marketing change weights without silently breaking sales SLAs?

Fit, intent, and engagement map cleanly onto data you can govern—and onto conversations sales already has (“right account?”, “are they looking now?”, “have they engaged?”).

## The Problem

### Single opaque scores

A composite from 0–100 that mixes job title points with email opens teaches no one. When sales disagrees, there is no dimension to debug.

### Engagement masquerading as intent

Opens and generic blog views are cheap. Treating them as buying intent inflates MQL counts and destroys accept rates.

### Fit ignored until too late

Routing on behaviour alone pulls low-fit volume into scarce queues. Paid channels then “succeed” at generating unqualified MQLs.

### No decay or recycle

Scores that only rise create permanent hot leads. Real interest decays; models must decay too.

### Points maintained like folklore

Undocumented point tables drift as new forms and campaigns appear. Within a year, nobody can explain the number.

## Architecture

### Three-lane model

```text
Fit lane        → fit_score / fit_tier
Intent lane     → intent_score / intent_band
Engagement lane → engagement_score / engagement_band
        \              |              /
         +------ Combine rules ------+
                     |
              routing_decision
              (MQL / nurture / reject / review)
```

### Fit lane

Fit evaluates person + account alignment:

- Account ICP tier (from ICP framework).
- Role seniority and function relevance.
- Geography and segment eligibility.
- Disqualifiers (competitor, student, existing customer in wrong motion).

Fit should change when enrichment or account data changes—not when someone clicks an email.

### Intent lane

Intent captures buying-timed evidence:

- High-intent site actions (pricing, demo, contact sales).
- Product evaluation behaviour (if applicable).
- Explicit requests (callback, RFP).
- Validated third-party intent at account level (optional, corroborated).
- Sales-indicated active evaluation.

Weight actions by cost of being wrong. A demo request outranks a topic surge.

### Engagement lane

Engagement measures relationship depth and responsiveness:

- Meaningful content consumption (gated high-value assets, webinar attendance).
- Multi-threading across contacts at the account (for ABM contexts).
- Email/SMS replies (not opens alone).
- Recency windows and frequency caps.

Engagement supports nurturing and prioritisation inside a fit band; it should rarely promote low-fit leads alone into sales queues.

### Combination policy

Prefer rules over mysterious weighted sums for the first production version:

- **Route to sales** when fit ≥ threshold AND (intent ≥ threshold OR (engagement ≥ threshold AND intent ≥ soft threshold)).
- **Marketing nurture** when fit passes but intent/engagement are low.
- **Review queue** when intent is high but fit is uncertain.
- **Suppress** when disqualified.

Store component scores and the fired rule ID on the record.

### Data contracts

Minimum fields:

- `fit_score`, `fit_tier`, `fit_scored_at`, `fit_model_version`
- `intent_score`, `intent_band`, `intent_last_signal_at`
- `engagement_score`, `engagement_band`, `engagement_decay_at`
- `score_combine_rule_id`
- `mql_reason_codes`

MAP and CRM must agree which system calculates which lane if both can score.

## Implementation

### 1. Inventory behaviours and assign lanes

List every form, event, and tracked action. Assign each to fit, intent, engagement, or ignore. Ignoring is a feature—vanity events create score noise.

### 2. Define decay

- Engagement decays on a half-life (hypothetical demonstration: meaningful engagement decays over 30–60 days).
- Intent decays faster than fit (hypothetical demonstration: high-intent band expires in 7–14 days without corroboration).
- Fit remains until firmographic/role data changes.

Implement decay with scheduled recalculation, not only on new events.

### 3. Build the calculator where it can be tested

Options:

- Native MAP scoring for simple rules.
- CRM calculated fields / flows.
- Orchestration job reading warehouse features for advanced models.

Wherever it lives, require unit-testable examples: given inputs, expect routing decision.

### 4. Wire lifecycle and SLA

MQL should mean “passed combine rules and is eligible for sales SLA,” not “hit 50 points.” Pair scoring with:

- Assignment rules.
- Accept/reject dispositions.
- Recycle paths with cool-down.

### 5. Sales UX

Surface the three bands and reason codes in the lead/contact layout. A single number can remain as a summary, but the lanes must be visible.

### 6. Calibration loop

Weekly during rollout; monthly thereafter:

- Accept rate by rule ID.
- Time-to-touch.
- Opportunity conversion by band combinations.
- False positive review (sales rejects).

Adjust thresholds with version bumps. Communicate changes.

In HubSpot and Salesforce programmes across prior roles, LinkedIn-stated narratives have associated CRM and scoring/automation work with contact growth and conversion changes. Treat those as **LinkedIn-stated outcomes pending verification**—your live scoring programme needs its own baseline measurement, not inherited vanity figures.

### Hypothetical scoring vignette (demonstration only)

A contact at a Fit A account requests a demo (intent high) but has low historical email engagement. Combine rules should still route to sales. Another contact at Fit C with high blog engagement should not. A Fit A contact with repeated pricing views and a webinar attendance may route even without a form “demo” event if your policy defines that corroboration pattern—and the rule ID should say so.

## Platform implementation notes

### HubSpot-oriented patterns

Use calculated properties or custom code actions carefully for lane scores; keep enrollment triggers on decision outputs (`routing_decision`) rather than raw point churn. Avoid multiple active scoring models writing the same property. Sync outputs to Salesforce with conflict policy: usually CRM receives the decision and reason codes; dual live calculators create drift.

### Salesforce / Account Engagement patterns

If scoring lives in Account Engagement or Marketo and CRM is Salesforce, document which engine is authoritative. Opportunity contact roles should not be overwritten by marketing scores. Lead conversion mapping must carry lane fields and rule IDs or sales loses explainability at the exact moment they need it.

### Orchestrated scoring

For advanced feature sets (warehouse intent joins, product usage), compute lanes in a scheduled job and write results via API. Benefits: testability and versioning. Costs: latency. Pair with near-real-time shortcuts for demo requests so high-intent paths do not wait for the batch.

### MQL economics

Scoring without capacity planning recreates the original problem. Define maximum daily MQL per queue and overflow to review or nurture. Hypothetical demonstration: if SDRs can work forty MQLs per day acceptably, a model producing two hundred “perfectly scored” MQLs is not successful—it is a backlog generator. Tune thresholds to capacity and quality, not to marketing OKRs alone.

## Risks and Governance

### Risks

- **Goodhart’s law** — teams optimise for MQL volume under the score.
- **Dark social blindness** — offline influence under-credited; do not overclaim precision.
- **PII over-collection** — scoring is not a reason to store sensitive attributes you do not need.
- **Cross-system double counting** — MAP and CRM both increment engagement.
- **Silent model edits** — point changes without release notes.

### Governance

- Scoring council (marketing ops + sales ops) owns versions.
- Change window and rollback plan.
- Documentation of every point-bearing event.
- Ban on open-based intent promotion unless explicitly justified and reviewed.
- Audit log for bulk rescores.

## Communication and change management

Announce score model versions the way engineering announces releases: what changed, who is affected, how to report false positives, and when the change lands. Provide a short sales enablement card showing example reason codes. Hypothetical demonstration: swapping intent weights without telling SDRs why “hot” leads suddenly look different will be interpreted as incompetence rather than calibration.

When accept rates fall after a release, roll back or hotfix with the same discipline—do not quietly nudge points in the UI until the chart looks flattering. Store before/after samples for the scoring council.

### Negative scoring and suppression

Enterprise frameworks need first-class suppression: competitors, students, freemail where inappropriate, litigation holds, and customers in sensitive success states. Negative rules should be visible and tested. A model that only adds points will eventually route someone you must not route.

## Recommendations

1. **Ship three lanes before fancy ML.** Explainability builds adoption.
2. **Let intent dominate urgency; let fit dominate eligibility.**
3. **Decay aggressively** on engagement and intent.
4. **Version everything** and store rule IDs on routed records.
5. **Calibrate to accept rate**, not to marketing volume targets alone.
6. **Quarantine uncertain fit + high intent** into review rather than automatic reject or automatic route.
7. **Label pilots clearly** when sharing internal results externally.

## Conclusion

Lead scoring is a decision system. Fit, intent, and engagement give you a vocabulary sales and marketing can share, debug, and govern. When those lanes are explicit—and combination rules are versioned—the score stops being theatre and starts being infrastructure for revenue operations.

---

*This article is original Ekbotix technical writing by Neelkant E. It is not a republication of third-party research.*
