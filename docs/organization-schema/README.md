# Organization schema proposal

[Machine-readable JSON Schema](../../pipeline/ai_jobs_map/schemas/organization.schema.json) · [Examples](examples/README.md)

**Use one stable organization ID as the center of the Jobs Map.** Store a company, nonprofit, university, hospital, agency or other organization in the same structure. Legal form (e.g., LLC, corporation, association) is separate from organization type, sector, ownership and nonprofit tax status. Keep local-jurisdiction registry identifiers optional; a foreign organization can qualify without a U.S. identifier or U.S. office. Keep parent, subsidiary, brand and research-unit relationships explicit. Do not merge by name or shared address alone.

| Part | What it records |
| --- | --- |
| Identity and classification | Display name, dated legal names and aliases, official domain, organization type, legal form, ownership, founding or incorporation, industry and external IDs, where supported. |
| Sites | Zero, one or many linked sites. Site role, address precision, evidence and verification status stay with the site. Registered and mailing addresses are not operating locations. |
| Work evidence | Dated evidence of paid or volunteer roles, at posting, recruiting-call or documented-work level. Keep the posting in its own dataset, keyed to the recruiting organization; retain advertised places and remote status there. |
| Posting annotations | Time-windowed counts for skills, occupation, seniority, education, experience, pay, sponsorship language and AI work: building, integrating or using AI tools. Each count names its eligible denominator, evidence and method version. |
| Public-record links | Dated pointers to SEC fundraising filings, IRS tax status and returns, and separate DOL LCA and USCIS H-1B petition evidence. These do not establish current work, actual AI adoption or future sponsorship. |
| Provenance | Source, capture date, review state and source-record key for claims. Keep disagreements visible; absence of evidence is not a negative finding. |

## Company data model

These three diagrams describe the proposed storage model, not a workflow or a live database migration.

![Organization document with core fields and embedded lists for identity, organizations, sites, recruitment, work and evidence](diagrams/01-organization-record.svg)

**1. Inside the record.** One stable organization ID anchors a document. Optional lists describe identities, relationships, sites and other data; required work-signal and evidence lists can be empty.

![External job postings link to the recruiting organization; embedded records refer to evidence IDs and other organizations by ID](diagrams/02-record-links.svg)

**2. How records connect.** Postings stay separate. Related organizations keep their own IDs. Sites, work signals, annotations and other claims can cite the same evidence row. The posting link is proposed; it is not shown as an existing database constraint.

![Fictional Example Toolworks has two offices citing the same location evidence, a historical work signal, and a separate legal-form source](diagrams/03-example-toolworks.svg)

**3. One worked example.** [Example Toolworks](examples/paid-employer.json) stores Boston and Cambridge sites under one ID, cites a shared source for both, and qualifies on historical paid-work evidence without claiming an opening today.

## Inclusion and map display

- **Eligible:** at least one verified signal of a specific paid or volunteer role, current as observed or historical. Both types qualify and are independently searchable. A small nonprofit with a documented volunteer role qualifies; incorporation, revenue, headcount, a generic careers page and filings alone do not.
- **Not yet evidenced:** registry-only records, unchecked leads, unknown compensation with no qualifying evidence elsewhere, and organizations without a documented role. Retain them for discovery or review; exclude them from the default Jobs result set. No minimum revenue, headcount or recency cutoff is assumed. If desired later, add a separate dated size or recency filter, with unknowns visible.
- **Current openings:** a narrower filter. Use confirmed open-as-observed role evidence with a freshness policy at implementation. Historical eligibility does not imply hiring now.
- **Pins:** only for relevant independently verified operating sites, never for individual jobs, remote ads or generic postal addresses. All pins open the same employer profile and count once in totals. Eligible organizations without a mappable site remain searchable.

## Diagram views

[Editable FigJam board](https://www.figma.com/board/CIZCiVf7DNmbZZ3HfR3kPU?node-id=1-2) · [Four Mermaid examples and evidence ledger](https://github.com/nikbearbrown/figma-to-flowchart/tree/main/examples/organization-schema) · [Independent Claude Code review prompt](https://github.com/nikbearbrown/figma-to-flowchart/blob/main/prompts/claude-code.md)

Use the schema view for record structure, the evidence pipeline for inputs and validation, the agent handoff view for responsibility and permissions, and the decision flow for eligibility and site pins. The workflow views are proposed, not claims about the live system.

## Independent design and pilot

[Claude’s frozen design and validator](independent/README.md) are retained for comparison and regression testing. The [first company work-shape pilot](../company-work-shape/README.md) uses a small reviewed board-and-site cohort without changing the live map.

## Validation and migration

This is a proposed interchange schema, not a production migration. It validates structure, controlled values, evidence references being present on assertions and the eligibility rule. Import validation must additionally verify evidence IDs exist and refer to appropriate sources, uniqueness and relationships across records, real country/jurisdiction codes, start/end order, and matching postings not exceeding eligible postings. A coordinate is not proof of operating presence. Do not migrate the current historical firm profiles without an explicit crosswalk and match review.
