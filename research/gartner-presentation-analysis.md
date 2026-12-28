# Research analysis — uploaded Gartner materials

**Status:** Internal research only. Do **not** publish this file’s source PDFs, slide images, or substantial proprietary text on the public site.

**Source location:** Cursor workspace uploads (outside `docs/`). Never commit the original PDFs/PPTX to GitHub.

**Copyright:** Gartner content remains Gartner’s. Ekbotix may use *independently rewritten* explanations of industry problems and original architecture diagrams. No Gartner logos, Magic Quadrant reproduction, slide screenshots, or endorsement claims.

## What the upload actually contains

The pack is a **multi-document research set** (not a single “ICP buying-signals” deck). Observed themes from document titles and opening pages:

| Document (filename stem) | Observed theme (high level) | Usable for original Ekbotix content? |
|---|---|---|
| How_to_Build_Toward__826943 | Seamless enterprise B2B website / portal experience; siloed journeys | Yes — digital experience + RevOps handoff articles |
| AI_Vendor_Race_10_A_839806 | Zero-click / answer-engine era; website as buyer enablement | Yes — content/SEO + buyer enablement architecture |
| Maximize_Website_Eng / Optimize_Your_Conten / 10_Ways… / Infographic_10_Ways / 7_Interactive_Demo | Website engagement, content, interactive demos | Yes — engagement & demo strategy (original) |
| Emerging_Tech_* / Market_Guide_for_Vid / Competitive_Landscap / Voice_of_the_Custome | GenAI media, video platforms | Partial — only where tied to marketing ops, not republished market guides |
| Innovation_Insight low-code; When_Should_Applicat; How_to_Choose; Magic_Quadrant_*; Tech_CEOs | Platform selection / vendor landscape | Partial — consulting framing only; **never** reproduce MQ graphics |
| Download_B2B_Website_Showcase.pptx | B2B website showcase (PPTX) | Inspiration for IA/storytelling only |

## Concepts extracted → original Ekbotix topics

For each concept below: implication only — **no slide text copied**.

### 1. Fragmented B2B digital journeys
- **Business implication:** Marketing, sales, commerce and service sites create login/friction barriers.
- **Technical implication:** Need unified identity, CRM context and journey orchestration.
- **Blog candidate:** Modern revenue operations architecture; lead lifecycle across systems.
- **Diagram:** RevOps + lead lifecycle.

### 2. Website as buyer-enablement (not brochure)
- **Business implication:** Traffic may fall in AI-search eras while remaining visitors show higher intent.
- **Technical implication:** Structure content for questions, self-serve proof, CRM capture.
- **Blog candidate:** Attribution + content architecture for high-intent visitors.
- **Diagram:** Attribution architecture; marketing context centre.

### 3. Interactive demos / engagement
- **Business implication:** Static pages under-convert complex B2B offers.
- **Technical implication:** Demo flows need tracking, CRM stages and governance.
- **Blog candidate:** Workflow design for demo → MQL → SQL.
- **Diagram:** Signal processing / lifecycle.

### 4. Platform & automation tooling choices
- **Business implication:** Lock-in, TCO and governance matter as much as features.
- **Technical implication:** Integration contracts, monitoring, human approval for AI actions.
- **Blog candidate:** MCP servers for marketing automation; HubSpot–Salesforce integration.
- **Diagram:** HubSpot ↔ Salesforce; AI context centre.

## Mapping to LinkedIn-grounded expertise

Neelkant’s verified career (LinkedIn) already covers HubSpot, Salesforce/Account Engagement, Marketo, n8n/Zapier, ads MCPs and data hygiene. Articles on ICP, lead scoring and ABM are written as **original consulting frameworks** informed by that practice — not as reproductions of any Gartner framework graphics.

## Publishing rules checklist

- [x] No PDFs in `docs/`
- [x] No slide screenshots
- [x] No Magic Quadrant charts
- [x] Attribute “industry research informed” only at concept level
- [x] Prefer original Mermaid/SVG diagrams
