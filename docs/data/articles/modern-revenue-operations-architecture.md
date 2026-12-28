## Executive summary

Revenue Operations (RevOps) is the operating system that aligns marketing, sales and customer success around shared definitions, shared data and shared accountability. This guide describes a practical RevOps architecture: CRM as system of record, automation for handoffs, analytics for visibility, and governance so the model survives org change. Examples are illustrative architecture patterns grounded in MarTech consulting practice; they are not claims about a named client's confidential stack.

## Business context

When marketing, sales and CS each keep private spreadsheets of "truth," pipeline reviews become negotiations instead of decisions. Lead stages mean different things. Attribution fights CRM. Forecasting ignores lifecycle reality. RevOps exists to collapse those contradictions into one vocabulary and one operating cadence.

## Problem statement

Typical failure modes:

1. Lifecycle fields diverge across HubSpot, Salesforce and MAP.
2. MQLs arrive without SLA or reason codes sales can act on.
3. Attribution lives only in ads platforms while CRM source fields stay empty.
4. Automation multiplies without ownership, naming or monitoring.
5. Leadership asks for "one revenue dashboard" that no data contract can support.

## Architecture overview

A workable RevOps architecture has six planes:

1. **Identity & CRM** — accounts, contacts, opportunities with clear ownership.
2. **Lifecycle & qualification** — visitor → lead → MQL → SQL → opportunity → customer with recycle and suppression.
3. **Automation** — routing, nurture, alerts, suppressions with human approval where risk is high.
4. **Intent & engagement intelligence** — signals that adjust priority without inventing certainty.
5. **Analytics & attribution** — GA4/GTM events joined to CRM outcomes with honest models.
6. **Governance** — field dictionaries, SLAs, change control, audit logs.

```mermaid
flowchart TB
  MKT[Marketing]
  SALES[Sales]
  CS[Customer Success]
  CRM[CRM System of Record]
  AUTO[Automation Plane]
  AN[Analytics & Attribution]
  MKT --> CRM
  SALES --> CRM
  CS --> CRM
  CRM --> AUTO
  AUTO --> CRM
  CRM --> AN
  MKT --> AN
  AN --> MKT
  AN --> SALES
```

## Technical implementation

### Shared vocabulary

Publish a lifecycle dictionary: stage names, entry criteria, exit criteria, owners and allowed transitions. Store it where operators actually look (CRM knowledge article + Confluence/Notion). Treat undocumented stages as defects.

### Data contracts

For every critical field (lifecycle stage, lead source, MQL reason, owner, ICP tier), define:

- System of record
- Sync direction
- Validation rules
- Who may overwrite
- Monitoring query for drift

### Handoff mechanics

MQL → SQL should be a machine-readable event: reason codes, score components, last meaningful activities, and an SLA clock. Rejected MQLs must recycle with a coded reason, not disappear.

### Automation boundaries

Automate routing, enrichment and notifications. Do not automate opportunity amount or close date without explicit human confirmation. Keep a dead-letter queue for failed syncs.

## Workflow or data flow

1. Marketing captures and qualifies using fit + engagement (+ intent where licensed).
2. CRM receives lifecycle updates with reason codes.
3. Routing assigns owners by territory / capacity rules.
4. Sales accepts or rejects within SLA; feedback updates scoring.
5. Opportunity stages feed forecasting and CS onboarding.
6. Analytics joins campaign exposure to CRM outcomes for reporting.

## Tools and technologies

Common stacks include HubSpot and/or Salesforce, Salesforce Account Engagement / Pardot or Marketo, GA4 + GTM, Looker Studio or warehouse BI, and orchestration via n8n, Zapier or native automation. Choose tools that match governance maturity—not the reverse.

## Implementation considerations

- Start with vocabulary and CRM hygiene before buying more intent vendors.
- Capacity-aware prioritisation beats infinite MQL volume.
- Separate operational dashboards (SLA, sync health) from executive dashboards (pipeline, win rate).
- Document which metrics are LinkedIn-stated, client-approved or hypothetical.

## Risks and limitations

RevOps theatre—new titles without data contracts—creates false confidence. Over-automation can hide bad data. Attribution models will always be incomplete; communicate uncertainty explicitly.

## Governance

Require change tickets for lifecycle field edits, scoring threshold changes and sync mapping updates. Review SLA breaches weekly. Quarterly: audit suppressions, duplicate rates and orphaned automations.

## Practical recommendations

1. Publish the lifecycle dictionary in week one.
2. Instrument sync error queues before adding new workflows.
3. Give sales reason codes they can filter and trust.
4. Pair every scoring change with a feedback loop.
5. Prefer fewer, owned automations over many silent ones.

## Conclusion

Modern RevOps is less about a tool logo and more about shared definitions, enforceable data contracts and visible handoffs. Build the operating system first; then automate inside it.

## References

- Ekbotix architecture diagrams: Enterprise Marketing Automation, Lead Lifecycle, Revenue Operations, Attribution.
- Public professional context: LinkedIn profile for Neelkant E. (employment history).
- Related Ekbotix articles on ICP prioritisation, lead scoring, HubSpot–Salesforce governance and attribution.
