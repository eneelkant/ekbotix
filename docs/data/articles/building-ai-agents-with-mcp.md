## Agents need tools, not vibes

An AI agent that “helps marketing” without constrained tools will invent actions. Model Context Protocol (MCP) gives hosts a structured way to expose tools and resources. This demonstration article explains practical MCP patterns for API-backed workflows. It is technical guidance, not a claim of production certification.

## MCP architecture in brief

At a high level:

- **Host** — the agent runtime (for example Cursor or another MCP-capable client).
- **Server** — a process that advertises tools/resources.
- **Tools** — typed operations (create lead, fetch campaign, verify email).
- **Resources** — readable context (schemas, docs, datasets).

The agent proposes tool calls; the host mediates permissions and display.

## Designing tools for MarTech

Good tools are narrow:

- `crm.get_contact(email)` instead of `crm.do_anything`.
- `ads.list_campaigns(account_id)` with explicit account scoping.
- `verify.email(address)` returning structured reachability, not prose.

Include JSON schemas for inputs and outputs. Ambiguous tools produce ambiguous behaviour.

## Authentication

Never embed long-lived secrets in prompts.

- Prefer OAuth or short-lived tokens stored in the host secret store.
- Scope tokens to least privilege (read-only where possible).
- Rotate credentials; log which tool used which client ID — not the secret value.

Hypothetical: a Salesforce MCP server should use an external client / connected app pattern with constrained scopes, not a shared admin password.

## Security boundaries

Assume the model can be prompt-injected:

- Deny destructive tools by default (delete, mass update).
- Require confirmation for writes above a risk threshold.
- Allowlist domains and objects.
- Redact PII in logs.

Treat tool results as untrusted input when feeding them back into the model.

## Error handling

APIs fail. Agents should surface failures clearly:

- Distinguish auth errors, validation errors, and upstream 5xx.
- Retry only idempotent reads by default.
- Return structured error objects tools can parse.

A silent retry loop that creates duplicate CRM records is worse than a visible failure.

## Practical example flow

1. User asks to qualify a list of emails before HubSpot import.
2. Agent calls `verify.email` per address (rate-limited).
3. Agent writes a summary table of safe / risky / invalid / unknown.
4. Human approves which rows enter CRM.
5. Agent calls `crm.upsert_contact` only for approved rows.

This pattern appears across Ekbotix-related repositories exploring MCP for Salesforce, ads, and email validation.

## Closing

MCP is infrastructure for accountable agents. The hard part is product thinking: which tools exist, who may call them, and what happens when the world returns an error.

## Resources vs tools

Resources are for reading context (OpenAPI snippets, field dictionaries, playbooks). Tools are for actions. Mixing them confuses hosts and operators. Keep resource URIs stable so prompts can cite them.

## Testing MCP servers

Add contract tests:

- Invalid auth returns a clear error.
- Missing required fields fail validation before the upstream API call.
- Rate-limit responses are surfaced.
- Golden fixtures for successful tool outputs.

Run servers locally with stubbed APIs in CI. Do not require live Salesforce or ads accounts for every pull request.

## Observability for agents

Log: tool name, latency, success/failure, and a redacted argument fingerprint. Do not log full email bodies or access tokens. When debugging a bad CRM write, you need the correlation ID more than the model’s chain-of-thought.

## Human-in-the-loop patterns

- Draft → approve → execute for outbound messages.
- Batch preview tables before bulk upserts.
- Dual control for production credential rotation.

Agents accelerate operators; they should not silently become the operator of record.

## Where Ekbotix experiments fit

Public repositories under the eneelkant account explore Salesforce MCP setup, email verification MCP servers, and ads-related plugins. Inspect each README for maturity. Experimental does not mean production-ready.

## Closing reminder

Intelligent workflows earn trust through boring engineering: schemas, auth, tests, and limits.

## Versioning tools

Treat tool schemas like APIs: additive changes preferred, breaking changes versioned (`crm.upsert_contact.v2`). Hosts and prompts that hardcode argument names will break otherwise. Publish a changelog beside the server.

## Multi-server compositions

Real work spans CRM + verification + docs search. Compose multiple MCP servers in the host rather than building a monolith server that does everything. Isolation improves blast-radius control when one integration misbehaves.

## Evaluation

Maintain a small eval set of prompts and expected tool traces. When you change prompts or models, re-run the eval. Agent quality regresses silently without it. Keep eval data free of production PII.

## Prompting for tool use

Prompts should name available tools and when not to call them. “Always call CRM write” is harmful. Prefer: “Call verification first; only upsert after human approval when confidence is low or reachability is unknown.”

Include examples of refusal: requests to export entire contact databases, disable MFA, or spam sequences should be declined by policy text in the system prompt and by missing tools.

## Local development loop

1. Run MCP server with mock backend.
2. Connect host.
3. Exercise each tool manually.
4. Run contract tests.
5. Point to staging credentials.
6. Only then consider production scopes.

Skipping mocks is how teams discover rate limits the hard way.

## Threat model sketch

Consider an attacker who controls a CRM note field that later enters the agent context. That is classic indirect prompt injection. Mitigations include: sanitising tool outputs, refusing free-form “run this SQL” tools, and requiring allowlisted object names. Security for agents is application security with a stochastic component.

## Operator experience

Surfaces should show pending tool calls with arguments before execution for high-risk actions. Transcript export helps audits. If operators cannot explain what the agent did last Tuesday, the system is not operable.

## Appendix: checklist before production scopes

Mocks green, contract tests green, staging credentials only, write tools behind approval, logging redaction verified, rate limits documented, owner on-call identified.


---

*Demonstration article for the Ekbotix blog. Not a previously published external paper, client case study, or peer-reviewed claim.*
