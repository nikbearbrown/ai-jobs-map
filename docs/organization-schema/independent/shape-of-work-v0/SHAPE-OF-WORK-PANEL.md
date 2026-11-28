# Shape of Work for a Company: independent panel proposal (v0)

**Status:** written and frozen before opening the pilot. `FREEZE.sha256` records the file hashes.

**What is here:**

| File | What it is |
|---|---|
| `SHAPE-OF-WORK-PANEL.md` | This design |
| `schema/clause-annotation.schema.json` | The annotation record |
| `registry/tool-registry.sample.json` | Tool aliases and disambiguation rules |
| `examples/eight-examples.json` | Fictional clauses with expected labels |
| `tools/sow_check.py` | Validates the examples and runs the alias matcher and seeded violations |
| `CHECK_OUTPUT.txt` | The check run |

The check script reuses the JSON Schema subset in the organization schema's `ajm_check.py`, so both schemas share one validator.

**What I read:**

- *A New Shape for Work*, manuscript v0.2 (Methods 3.2–3.6 and Figures 1–3)
- *The Junior's Curve: employer demand*, manuscript
- The `ai-jobs` README: collector, board rules, dated snapshots. `job.schema.json` itself is not linked from any page I could open.
- My organization schema v0, which this design extends

**What I could not read:** GitHub refuses automated access to branch folder pages, so I have not seen the `paper/dataset-author-review` organization schema or data inventory. Where I need posting fields, I assume what the public ATS APIs and v0 provide:

- title
- ATS department/team
- locations
- description held in a private snapshot keyed by hash
- first and last seen
- board id

**Independence:** your message gave headline pilot numbers: Form Energy Sustain about 22% and Check about 17%; SolidWorks in 11 ads; Claude in 5 ads (2 in duties, 3 in qualifications); OpenCode in 9. I saw those numbers. I did not open `docs/company-work-shape/`, the figures or the Claude Code prompt before freezing this. None of the rules below were tuned to those numbers.

**Boundary with the study:** `ai-jobs-map/CLAUDE.md` forbids AI help in rating or classifying firms for the study and in labeling the map's review sample. The labels here are pipeline annotations for a public panel, not study ratings. The panel's review sample should be drawn separately from the study's rating sample, and the examples are fictional.

---

## 1. What the panel answers

A job seeker looking at one company should be able to answer three questions from that company's own boards:

1. **What work is it recruiting for?** Which of the six phases its advertised duties describe, in which teams.
2. **Which tools does it ask people to use, or to know?** Named technologies, split by whether the ad says the role uses the tool or asks for experience with it.
3. **What kinds of AI work does it advertise?** Building AI, integrating it, evaluating or governing it, or using it to do another job.

**What the panel cannot answer, and should say so on screen:**

- how employees spend their time
- what tools the company uses company-wide
- whom it hires
- anything about roles on boards it doesn't publish or we can't read

Every number on the panel is "n of N ads" or "n of N duty clauses," with N always shown.

## 2. The pipeline in one view

```
confirmed board snapshot (daily, UTC)
  → deduplicated posting (v0 posting + duplicate_cluster_id; text_version per edit)
  → sections   (about, summary, responsibilities, requirements, preferred, benefits, EEO, hiring process …)
  → clauses    (split only where duties are independently actionable)
  → clause type (duty | required | preferred | trait | benefit | marketing | hiring process | …)
  → duty clauses: phase coding             } one clause_annotation record
  → every clause: tool mentions + context  } per clause, per annotator
  → every clause: AI work type             }
  → posting roll-ups (once per phase, once per tool, once per AI type)
  → company aggregates with denominators, by role family, per snapshot and per weekly cohort
```

Rules do the tool extraction, because they are reproducible and reviewable alias by alias. Clause typing and phase coding can be model-assisted with pinned prompts and versions, as long as a human-reviewed holdout validates them. Agreement between two models doesn't count as validation.

## 3. Coding responsibility clauses into the six phases

The phases follow the manuscript (§3.2). Each names the function an activity serves, not a step in a sequence:

| Phase | Definition |
|---|---|
| **Understand** | Gather information or assess a situation |
| **Plan** | Decide what to do and how |
| **Produce** | Carry out the work or deliver the service |
| **Check** | Inspect, test or evaluate quality |
| **Sustain** | Keep something already in operation running |
| **Coordinate** | Align work across people |

### 3.1 The unit

The unit is the **duty clause**: one attributable action in a responsibilities section, or a duty-shaped sentence elsewhere ("In this role you will…").

Segmentation follows *The Junior's Curve*: split a line only where it holds independently actionable duties. "Build and maintain X" becomes two clauses that share the object. "Design, build and test X" becomes three. "Own the lifecycle of X from design through field support" cannot be split without inventing text, so it stays one clause with several phases (§3.4).

Qualifications are not duties. "Five years of experience with X" describes the person, not the job, and gets no phase. "Experience doing X" qualifications could become a separate, clearly labeled series later ("asked to have done"). They never enter the duty measure.

### 3.2 Decision procedure for one clause

1. **Is it a duty?** If the clause type is not `duty`, the phase is `not_applicable`.
2. **Find the governing action and its object.** Ignore manner phrases such as "work closely with," "in a fast-paced environment," or "using Python."
3. **Ask what the action is for, given its object.** The answer is the phase. When the same verb serves different purposes, the object decides (table in §3.3).
4. **Grade certainty.**
   - **High:** the cue is unambiguous.
   - **Medium:** the phase depends on reading the object, e.g. "design" as Plan rather than Produce.
   - **Low:** a defensible guess. Low-certainty labels stay out of public counts by default and enter a sensitivity series.
5. **Decide between several phases, no phase, and abstaining** using §3.4.

**The Coordinate rule** decides more counts than any other. Coordination named as manner ("partner with product to define requirements") does not add Coordinate: the purpose is Plan. Coordinate applies only when alignment is itself the object:

- "align roadmaps across teams"
- "communicate launch status to stakeholders"
- "manage a team of six technicians"
- "manage vendors"

This should be registered as a decision point (purpose-only versus add-Coordinate), because it moves Coordinate shares a lot.

### 3.3 Cue table

The object overrides the verb.

| Typical cue | Default phase | Object that changes it |
|---|---|---|
| research, investigate, interview users, gather requirements, assess, diagnose root cause | Understand | — |
| analyze data | Understand | → **Produce** when the analysis is the deliverable ("deliver weekly analyses to finance") |
| design, architect, specify, scope, prioritize, roadmap, estimate, define criteria | Plan | → **Produce** when "design" means making the artifact (a designer producing mockups) |
| build, implement, write, develop, fabricate, assemble, draft, deliver, sell, configure for a customer | Produce | — |
| test, validate, verify, inspect, audit, review code, QA, red-team, evaluate quality | Check | — |
| maintain, operate, on-call, patch, upgrade, keep running, field support, refactor existing code | Sustain | — |
| monitor | Sustain (production systems) | → **Check** (a launch metric); → **Understand** (a market) |
| troubleshoot, debug | Sustain (system in operation) | → **Check** (code under development) |
| align, communicate status, coordinate, manage people or vendors, mentor | Coordinate | Mentoring carries a `develop_people` cue, so it can be split out later |
| ensure | none by default | Takes the phase of what is ensured: compliance → Check, reliability → Sustain |

### 3.4 Clauses that fit several phases, or none

| Case | Rule | Measure |
|---|---|---|
| Compound line, splittable | Split; one phase per clause | — |
| Compound, not splittable ("design and test" sharing an inseparable object) | Several phases, `multi_phase_reason: compound_unsplittable` | Weight 1/k each in the clause measure; presence in each phase in the ad measure |
| Lifecycle span ("from design through field support") | Several phases, `lifecycle_span`, certainty at most medium | Same as above |
| Purpose depends on context nobody stated ("analyze field data") | Abstain (`context_dependent`) if neither reading is supported; never code both | Counted as an abstention |
| Vague outcome ("drive impact," "wear many hats," "own success") | `no_phase: vague_outcome` | Counted as a duty, excluded from the classifiable denominator |
| "Other duties as assigned" | `no_phase: other_duties_boilerplate` | Same |
| Tool list inside a duties section ("Python, SQL, Airflow") | `no_phase: tool_only`; the tools are still extracted, context `experience_unspecified` | Same |

### 3.5 A bare tool name never decides a phase

"Python" can serve Produce, Check, Sustain or Understand. A tool mention attaches to its clause and inherits that clause's phase for co-occurrence views ("which tools appear in Sustain duties"). A clause that is only a tool name gets no phase. This matches the manuscript's warning (§3.4) that a tool name alone does not reliably identify a phase.

## 4. Clause-based and ad-based denominators

There are three candidate measures, all computed over the same company, families and snapshot. They answer different questions.

| Measure | Definition | Sums to 100%? | Answers |
|---|---|---|---|
| **Ad presence** (primary) | Ads with ≥1 classified duty clause in phase *q* ÷ ads with ≥1 classified duty clause | No | "How many of this company's ads ask for checking work?" |
| **Ad-normalized clause share** (secondary, "emphasis") | Each ad's classified clause weights scaled to sum to 1, averaged over ads | Yes | "What does the average ad emphasize?" |
| **Pooled clause share** (sensitivity only) | Σ clause weights in *q* ÷ Σ all classified clause weights | Yes | "Of all classifiable duty units, how many are *q*?" This is the manuscript's D_q/ΣD_j. |

A worked example with three fictional ads and 21 classified duty clauses shows the measures disagreeing:

| Phase | Pooled clause share | Ad-normalized clause share | Ad presence |
|---|---|---|---|
| Understand | 4.8% | 6.7% | 1 of 3 |
| Plan | 0.0% | 0.0% | 0 of 3 |
| Produce | 38.1% | 33.3% | 2 of 3 |
| Check | 14.3% | 12.2% | 2 of 3 |
| Sustain | 23.8% | 25.6% | 2 of 3 |
| Coordinate | 19.0% | 22.2% | 2 of 3 |

Ad 1 is a 12-clause template (Produce 6, Check 2, Sustain 2, Coordinate 2). Ad 2 has 4 clauses (Produce 2, Coordinate 2). Ad 3 has 5 (Sustain 3, Check 1, Understand 1).

- **Pooled share:** the long template carries 12 of the 21 clauses, so it dominates.
- **Ad-normalized share:** each ad counts once, and Ad 3's operations profile pulls Sustain up.
- **Ad presence:** Produce, Check, Sustain and Coordinate all tie at 2 of 3, which shows where it saturates.

**My recommendation:**

- **Headline: ad presence.** It is the only measure a job seeker can read as a count of ads, and it doesn't change when the clause splitter changes (*The Junior's Curve* uses it for this reason). Its weakness is saturation: in long ads Produce and Coordinate approach 100%.
- **Second view: ad-normalized clause share,** labeled "share of each ad's classified duties, averaged across ads." It shows emphasis without letting one verbose template dominate.
- **Pooled clause share in sensitivity only.** It moves with template length and with how lines are split, and it is the measure least comparable across companies with different writing styles.
- **Always show beside any share:**
  - duty clauses observed
  - duty clauses classifiable
  - no-phase clauses
  - abstentions
  - ads without usable description

## 5. Occupation-mix benchmark (modeled, not observed)

**Purpose.** To ask whether a company's advertised duty mix differs from what its mix of advertised occupations would predict.

**Method:**

1. Map each deduplicated ad to an O*NET-SOC code with the existing title matcher (exact title, then the longest leading and trailing phrases). Record the match type; unresolved and ambiguous titles stay out and are counted.
2. Take each occupation's activity-index share A_q(o) from *A New Shape for Work*: the ordinal weighting w_t = I_t R_t Σ k p_tk, split across a task's linked detailed activities.
3. Compute the benchmark: B_q = Σ_o n_o A_q(o) ÷ Σ_o n_o, where n_o is the company's count of mapped ads in occupation o in the snapshot.

**Display:**

- Draw it as outline markers on the clause-share chart only. It sums to 100%, so it never goes beside ad presence, which doesn't.
- Label: *"Modeled benchmark: what O*NET task ratings predict for this company's mix of advertised occupations. Not observed company work, not time use."*
- Show the share of ads mapped, e.g. "164 of 214 ads (77%) matched an occupation."

**When to hide it:**

- fewer than 20 mapped ads
- less than 60% of ads mapped
- one occupation holding more than 80% of mapped ads, because then the benchmark is just that occupation's profile

**Sensitivity:** recompute with the occurrence and flat weightings. Show a range if any phase moves more than 3 points.

**Caveats:**

- O*NET rating dates differ by occupation (manuscript §5).
- The task-weight index and duty clauses have different units.
- A gap is a reason to read the ads, not a finding.

## 6. Named-technology taxonomy

### 6.1 Categories

Eight groups. I added *engineering & scientific* to the seven you listed, because CAD, EDA, LabVIEW and MATLAB fit nowhere else and hardware employers depend on them.

| Category | Subcategories (examples) |
|---|---|
| languages_frameworks | language (Python, Go, R, Java), query language (SQL), app framework (React, Django) |
| cloud | provider (AWS, GCP, Azure), managed platform (Cloudflare Workers, Vercel) |
| data | warehouse (Snowflake), pipeline/orchestration (Airflow, dbt), BI (Tableau, Looker), database (Postgres) |
| operations | orchestration (Kubernetes), IaC (Terraform), CI/CD (GitHub Actions), observability (Datadog), incident (PagerDuty) |
| design | product/UX (Figma), visual (Adobe CC) |
| engineering_scientific | mechanical CAD (SolidWorks), EDA (Altium), numerical (MATLAB), lab/test (LabVIEW) |
| business_tools | spreadsheet (Excel, Sheets), CRM (Salesforce), ERP (SAP, NetSuite), work tracking (Jira), docs (Confluence) |
| ai_tools | assistant (Claude, ChatGPT, M365 Copilot), coding assistant or agent (GitHub Copilot, Cursor, Claude Code), platform/API (OpenAI API, Bedrock), build framework (PyTorch, JAX), integration framework (LangChain), eval/governance tooling, media generation |

**A registry entry** (`registry/tool-registry.sample.json`) has:

- tool id, canonical name, vendor, category, subcategory
- for AI tools, the AI-tool kind
- aliases, each marked case-sensitive or not, with an optional disambiguation rule
- an `interchangeable_group` (major cloud, AI coding tools, mechanical CAD…)

**Generic AI wording is not a tool:** "AI," "LLM," "generative AI," "AI-powered," "AI agents." It is recorded as `generic_ai_terms` on the clause and never appears in the named-tool table.

### 6.2 AI work types

These are labels on clauses, independent of tool category.

| Type | What the clause asks for | Not this |
|---|---|---|
| `build_ai` | Train, fine-tune, design or research models; build training or inference infrastructure | Calling an API |
| `integrate_ai` | Put AI into a product or workflow: LLM features, RAG, agents for customers or internal automation | Using a chatbot to write your own email |
| `evaluate_govern_ai` | Evals, red-teaming, bias audits, AI policy, model risk, responsible-AI review, compliance | Unit-testing ordinary code |
| `use_ai_for_work` | Use AI tools to do a different job: coding with Copilot, drafting with Claude, analysis with ChatGPT | Experience with an AI product, with no stated use |

**Relation to the pipeline's existing types.** These extend the current builds / integrates / uses-tools types (DP-27 and DP-28) by adding evaluation and governance. They also allow several labels per clause instead of DP-28's precedence order, so a multiverse branch can reimpose the precedence.

**Clauses that are never AI work:**

- product marketing ("our AI-powered platform")
- company-about text
- hiring-process disclosures ("we may use AI to review applications")
- benefits ("everyone gets an AI assistant license")

These keep their generic terms with an `excluded_context`. The benefit case is recorded at company level as "provided tool," counted once per company, not once per ad.

### 6.3 Mention context

Every resolved mention gets exactly one context and one requirement level.

| Context | Example (fictional) | In "tools they ask for"? |
|---|---|---|
| `stated_use_in_role` | "Use Claude to draft test plans" (duty) | Yes, shown as **in duties** |
| `required_experience` | "Required: Terraform" | Yes, **required** |
| `preferred_experience` | "Nice to have: Figma" | Yes, **preferred** (lighter mark) |
| `experience_unspecified` | Bare skill list with no requirement wording | Yes, **unspecified** |
| `customer_technology` | "Migrate customers off Oracle"; "support customers' Copilot rollouts" | No. Shown in drill-down as "customer tech" |
| `own_product` | A CRM vendor's ad naming its own CRM; "our Copilot product" | No. Shown as "company's product" |
| `product_marketing` | "We partner with OpenAI to…" in about-us | No |
| `company_boilerplate` | Same clause hash in ≥30% of the company's ads (≥5 ads), outside duties | No |
| `provided_benefit` | "All staff get ChatGPT Enterprise" | No per ad; once per company as "provides" |
| `hiring_process_disclosure` | "We use AI tools in screening" | No |

**Interchangeable alternatives.** "Python, R or MATLAB" or "AWS/GCP/Azure" share an `alternative_group`, and each member keeps the group's requirement level. In counts, an alternative counts for its group ("any major cloud"). In the tool table it is drawn hatched as "listed as an alternative," so a reader never sees "asks for Azure" when the ad asked for any one of three clouds.

**Required versus preferred** comes from the section heading and in-clause wording: "must," "required," "minimum" versus "plus," "nice to have," "preferred," "bonus." When the two conflict, in-clause wording wins.

### 6.4 Ambiguous names

| Name | Accept when | Reject when | Abstain |
|---|---|---|---|
| **Go** | Capital G and either in a technology list or followed by code / services / backend / programming. "Golang" always | Lowercase; sentence-initial; "Go-to-market," "Go/No-Go," "go live" | — |
| **R** | Standalone capital R in a technology list, or "R programming," "RStudio" | "R&D," "R&R," list labels "(R)" | — |
| **Copilot** | "GitHub Copilot" and "Microsoft 365 Copilot" directly. A bare "Copilot" with code/IDE cues within 12 tokens resolves to GitHub; with Office/Teams/Outlook cues, to Microsoft 365 | "<Company> Copilot" naming the employer's product (that is `own_product`); lowercase "copilot"; aviation "co-pilot" | Bare "Copilot" with no cues: family `fam_copilot_unspecified`, counted as a named AI tool, never as either product |
| **Excel / excel** | "Excel" as written, unless it is a verb | Lowercase "excel"; "Excel at…" or "who excel in…" (verb + at/in/as/when after a subject or at sentence start) | — |
| **Also flagged** | Rust (rust prevention), Spark, Airflow (air flow in thermal and battery work), Snowflake, Cursor, Julia (person), Claude (person), Gemini, Swift, C, Shell, Notion, Slack: all need technology-list or vendor context (`R-TECHLIST`) | — | — |

`tools/sow_check.py` implements these rules and tests them on twelve hard sentences:

- **Accepted:** "Kubernetes, Go, and Terraform"; "Use Copilot in VS Code" (GitHub); "Roll out Copilot across Teams and Outlook" (Microsoft 365); "Snowflake, Tableau and Airflow"
- **Rejected:** "Go/No-Go"; "Claude Shannon"; "Monitor Airflow and pressure"; "Excel at turning data into decisions"

## 7. Eight fictional examples

The full records are in `examples/eight-examples.json`. All eight validate against the schema, and the alias matcher reproduces every expected tool decision.

| # | Fictional clause | Expected labels | Abstentions |
|---|---|---|---|
| E1 | "Build and maintain Go services that ingest telemetry from field batteries, and own the firmware lifecycle from design through field support." | Three duty clauses: **Produce** (build), **Sustain** (maintain), and **Plan + Produce + Sustain** at ⅓ each (lifecycle, medium certainty). Go: stated use. AI: none observed | — |
| E2 | "Python, R or MATLAB for data analysis. Nice to have: Excel modeling; R&D lab experience." | Qualifications, no phase. Python, R and MATLAB required as alternatives (group of 3). Excel preferred. "R" in "R&D" rejected as a lookalike | — |
| E3 | "Use Claude and GitHub Copilot to draft and refactor code, then test every change you ship." | **Produce** (draft), **Sustain** (refactor, medium), **Check** (test). Claude and GitHub Copilot: stated use. AI: **use_ai_for_work** (high on draft, medium on refactor) | — |
| E4 | "Fine-tune open-weight language models on our support transcripts using PyTorch." | **Produce**. PyTorch: stated use, AI build framework. AI: **build_ai** | — |
| E5 | "Design an LLM-based assistant that answers field technicians' questions from our maintenance manuals." | **Plan** (medium). AI: **integrate_ai**. Generic term "LLM" | No named AI tool counted |
| E6 | "Run red-team tests and bias audits on model features before each release, and drive impact across the business." | **Check**, AI **evaluate_govern_ai**. "Drive impact" is a duty with `no_phase: vague_outcome` | Phase of the second clause |
| E7 | "Our AI-powered platform is changing go-to-market for utilities. We may use AI tools to help review applications. People who excel at ambiguity thrive here." | Product marketing, hiring-process disclosure and a trait. No duty, no AI work. "go-to-market" and "excel" are never tool candidates | AI work type: not applicable for all three |
| E8 | "Experience supporting customers' Copilot rollouts is a plus." | Preferred qualification. Copilot resolves to family only, context `customer_technology` | Which Copilot product; AI work type |

## 8. The annotation record

There is one `clause_annotation` per clause, per annotator, per text version. It is defined in `schema/clause-annotation.schema.json` and extends organization schema v0.

```
clause_annotation
  annotation_id            ann_<ULID>
  posting_id               post_<ULID>      v0 posting: one ad on one source
  duplicate_cluster_id     pcl_<ULID>       the deduplicated unit everything counts in
  org_id                   org_<ULID>       must equal the posting's accepted attribution
  snapshot                 snapshot_date, source_id, board (provider:slug, confirmed),
                           external_id, retrieved_at, snapshot_sha256, text_version
  clause                   index, section, span {start,end} into the private snapshot,
                           clause_sha256, split_from_line, repeated_in_company_share
                           (synthetic_text only in fixtures; real records carry no ad text)
  clause_type              duty | qualification_required | qualification_preferred |
                           qualification_unspecified | trait | benefit | company_about |
                           product_marketing | compensation | eeo_legal | hiring_process | logistics | unclear
  role_family              family (11 values), source (title_rules | ats_department |
                           title_and_duties | human), ats_department_as_written, soc_code, soc_match, certainty
  phase_coding             status (coded | no_phase | abstain | not_applicable),
                           phases [{phase, weight, certainty, cue}],
                           multi_phase_reason | no_phase_reason | abstain_reason
  tool_mentions[]          surface_form, span, alias, resolution (resolved | family_only | rejected_lookalike),
                           tool_id | family_id, category, context, requirement_level,
                           alternative_group, alternatives_in_group, certainty, rule_id
  ai_work                  status (labeled | none_observed | abstain | not_applicable),
                           labels [{type, certainty}], generic_ai_terms[], excluded_context, abstain_reason
  annotator                kind (rule | model | human | rule_then_model), name, version, prompt_sha256
  annotated_at, review (v0 review shape), supersedes_annotation_id
```

**The schema enforces:**

- a duty must be coded, no-phase or abstained; a non-duty must be `not_applicable`
- a resolved mention needs a tool id and no family id; a family-only mention needs a family id and no tool id; a rejected lookalike carries neither, plus a rule id
- stated use has requirement level `not_applicable`
- marketing, company-about, hiring-process, benefit and EEO clauses cannot carry AI work labels
- `labeled` needs at least one label; anything else has none
- alternatives carry a group size

**The check script enforces:**

- phase weights sum to 1
- a multi-phase clause has a reason
- mentions lie inside their clause span
- alternative groups are complete and share one requirement level

Rejected lookalikes are kept on purpose. They are the false-positive audit trail.

## 9. Counting rules

**Unit.** The deduplicated posting (`duplicate_cluster_id`) is the unit.

- **Reposts and edits.** A posting reposted under a new ATS id with the same normalized title, location and text hash joins the existing cluster. An edit keeps the posting and creates a new `text_version`. Aggregates use the version current on the snapshot date, and annotations are re-run per version.
- **Once per phase per posting.** A posting counts in phase *q* if any current, accepted or auto-accepted, non-low-certainty clause codes *q*.
- **Once per tool per posting.** A posting counts for a tool once, under its strongest context: stated use > required > preferred > unspecified. Customer tech, own product, marketing, boilerplate, benefit and hiring-disclosure mentions never count toward demand. The panel splits counts by "in duties" and "in qualifications." A posting that names a tool in both places counts once in total and is flagged as both in the drill-down.
- **Once per AI type per posting,** split the same way into "in duties" and "experience asked."
- **Alternatives.** An alternative counts once for its interchangeable group. A tool's own count includes alternatives only in the hatched segment.
- **Missing descriptions.** A posting without usable text counts in "ads observed" and "ads without usable description," and in no share denominator. It can still get a title-based role family.
- **Missingness sensitivity** (from *The Junior's Curve*): recompute ad presence treating unscorable ads first as none and then as all mentioning the phase. Report the range.
- **Boilerplate.** A clause hash repeated in ≥30% of a company's postings, when it has ≥5, is boilerplate outside duty sections. This mirrors DP-15. Inside duty sections a repeated clause still counts but is flagged, because companies do reuse real duties.
- **Low certainty.** Low-certainty labels are excluded from public counts and kept in a sensitivity series.

## 10. Reviewing false positives and false negatives

**Tool false positives:**

- Review every mention of an ambiguous alias (Go, R, Copilot, Excel, Rust, Airflow, Spark, Snowflake, Cursor, Julia, Claude) until 50 reviewed mentions per alias show at least 95% precision. After that, sample 10% per release.
- For unambiguous aliases, sample 20 mentions per tool per release, stratified by context.
- Report precision per alias and per context. Context errors (preferred mislabeled as required, customer tech mislabeled as stated use) are tracked separately from wrong-tool errors.

**Tool false negatives:**

- **Per-family sample.** Sample ads with zero named tools in families where tools are expected (software, data, hardware engineering).
- **Random sample.** Sample random qualification clauses that had no hits.
- **Relaxed matching.** Re-run a case-insensitive, fuzzy matcher on both samples to surface candidates.
- **Alias mining.** Look for capitalized n-grams near known tools in qualification lists that are not in the registry. Each becomes a candidate alias for a person to accept or reject.
- **Reporting.** Report estimated recall with its interval and the size of the sample.

**Phase and AI type:**

- Two reviewers label a held-out sample independently. Stratify by role family and by company, and include known hard cases.
- Report exact agreement and per-phase confusion. Separate segmentation errors (wrong clause boundaries) from labeling errors.
- Keep both reviewers' labels; adjudication adds a record and replaces nothing.
- The prompt and instructions are frozen before the holdout is coded.

**Rejected lookalikes and no-phase clauses are a review queue,** not discarded output. A no-phase rate above 20% in a company or family points to a segmentation problem before it says anything about the ads.

## 11. Comparing companies after accounting for role mix

Raw comparisons mostly measure role mix. A company hiring mostly sales staff will show fewer coding tools and more Coordinate than one hiring mostly engineers, whatever either does.

**Primary view: within-family comparison.** Show the same chart for "software engineering ads at A" next to "software engineering ads at B." Hide a family cell with fewer than 15 scorable ads.

**Summary view: indirect standardization.** For company *c*, expected = Σ_f n_{c,f} · R_{f,q}, where R_{f,q} is the rate for family *f* across all compared companies. Show observed and expected counts, with intervals from resampling the company's own ads. Indirect standardization tolerates small cells better than direct standardization.

**Direct standardization,** with a fixed reference family mix, only when every company has at least 15 ads in each reference family. Report how much of the reference mix each company covers.

**Never** rank companies on a single score or compare shares across companies without showing their family mix next to them.

## 12. Defensible time series

Snapshots are daily, and a board that fails to load never closes its postings. These are the `ai-jobs` collector's rules. Two things follow:

| Defensible | Not defensible |
|---|---|
| **Flow:** ads newly observed per UTC week, after a two-week warm-up, by family. | **Stock-based shares over time:** evergreen and stale ads accumulate in the stock. |
| **Within-family share of new ads** naming a tool or phase. Requires four or more complete weekly cohorts, board coverage logged, one annotator version across the series, and fixed-family-weight and common-board sensitivities. | Changes smaller than about 20 new ads per window. |
| **First- and last-appearance dates** of a tool in a company's ads, shown as dated evidence ("first named in an ad on 2026-11-03"). | A series that crosses an annotator or rule change without re-annotating the earlier windows. |
| **Snapshot diffs:** tools or phases present in the current four-week flow and absent in the prior one, with both counts shown. | Reading a first mention as adoption, or a disappearance as abandonment. |

When rules change, re-annotate the whole history and publish the old and new series side by side once.

## 13. Three first-release charts

### Chart 1: "What the work involves" (six phases)

- **Source fields.** `clause_annotation.phase_coding` for current duty clauses with certainty above low and review accepted or auto-accepted, rolled up per `duplicate_cluster_id`. Role family comes from `role_family.family`.
- **Primary bars (ad presence).**
  - Numerator: deduplicated ads with ≥1 classified duty clause in phase *q*.
  - Denominator: deduplicated ads with ≥1 classified duty clause.
  - Label: "121 of 197 ads describe Understand duties (61%)."
- **Toggle ("emphasis").** The ad-normalized clause share (§4), with benchmark markers (§5) if they pass their gate.
- **Footer.** Duty clauses observed, classifiable, no-phase and abstained; ads without usable description.
- **Facets.** By role family, for families with ≥15 scorable ads.
- **Minimum evidence.**
  - At least 30 scorable ads company-wide.
  - Percentages shown only when N ≥ 20; below that, counts only.
- **Do not infer:**
  - time spent
  - what employees do day to day
  - that a phase with few mentions is absent from the work ("not stated" is not "not performed")
  - comparisons with other companies without role-mix adjustment

### Chart 2: "Tools they ask for, by team"

- **Source fields.** `tool_mentions` with context in {stated use, required, preferred, unspecified}, joined to `role_family`. Interchangeable groups come from the registry.
- **Cells.** Rows are named tools, AI tools in their own block. Columns are role families.
  - Numerator: deduplicated ads in the family naming the tool.
  - Denominator: deduplicated ads in the family with usable descriptions.
  - Each cell is split into "in duties" (solid) and "in qualifications" (outline), with the alternatives share hatched.
  - Cell label: "6 of 45."
- **Drill-down: tools × phases.** Phases of the duty clauses each tool appears in, e.g. "Datadog: 9 Sustain, 2 Check."
- **Minimum evidence.**
  - A tool row needs ≥3 distinct ads.
  - A family column needs ≥10 usable ads; smaller families merge into "other teams."
- **Do not infer:**
  - company-wide use
  - that every listed alternative is used
  - that the company makes or sells the tool
  - that absence means non-use

### Chart 3: "AI work advertised"

- **Source fields.** `ai_work.labels` per clause, rolled up per ad. Excluded contexts are counted separately.
- **Bars.** One bar per type (build, integrate, evaluate or govern, use for work).
  - Numerator: deduplicated ads with ≥1 clause of that type, split into "in duties" and "experience asked."
  - Denominator: deduplicated ads with usable descriptions.
- **Beside the bars:**
  - **Named AI tools** in these ads, linked to Chart 2.
  - **Generic AI wording only:** ads that mention AI with no assignable type.
  - **Excluded from the bars:** product-marketing mentions, hiring-process disclosures and provided-tool benefits, each with its own count.
- **Change strip.** "Newly observed ads naming any AI work type: n of N in the last 4 weeks vs m of M in the prior 4." Shown only when both windows pass the coverage gate.
- **Minimum evidence.** At least 30 usable ads; counts always; percentages when N ≥ 20.
- **Do not infer:**
  - that the company uses AI internally
  - that it builds AI products
  - that non-AI roles do not use AI
  - trends from one window

## 14. Mock-up employer profile

*Brightwater Grid Systems is fictional, and every count below is invented.*

```
BRIGHTWATER GRID SYSTEMS                        2 verified sites · 1 confirmed board (Greenhouse)
Shape of work · snapshot 2026-11-25 · 214 open ads (231 rows; 17 cross-posts merged)
206 with usable descriptions · 197 with classifiable duties · 8 without usable text

WHAT THE WORK INVOLVES      ads describing each phase (of 197)      [emphasis view ▸]
  Understand   ████████████░░░░░░░░  121  61%
  Plan         ██████████████░░░░░░  140  71%
  Produce      ███████████████████░  188  95%
  Check        █████████████░░░░░░░  133  68%
  Sustain      ███████████░░░░░░░░░  109  55%
  Coordinate   ███████████████░░░░░  151  77%
  2,604 duty clauses · 2,315 classified · 241 no phase · 48 abstained
  Phases overlap; bars do not sum to 100%. Ads describe recruiting, not time use.

  Emphasis view (share of each ad's classified duties, averaged):
              this company   modeled benchmark ◇ (O*NET, 164 of 214 ads matched)
  Understand      11%             17%
  Plan            15%             14%
  Produce         32%             30%
  Check           15%             12%
  Sustain         13%              9%
  Coordinate      14%             18%
  The benchmark is a model of the advertised occupation mix, not observed work.
```

**Tools they ask for, by team.** Cells read "ads naming the tool ÷ usable ads in that team," with the "in duties / in qualifications" split in brackets.

| Tool | Software (45) | Data & AI (18) | Hardware eng. (39) | Mfg & field ops (35) | Other teams (69) |
|---|---|---|---|---|---|
| Python | 31 (12/19) | 16 (9/7) | 6 (1/5) | — | 14 (3/11) |
| Kubernetes | 14 (5/9) | — | — | — | 9 (4/5) |
| SolidWorks | — | — | 22 (8/14) | 4 (1/3) | — |
| MATLAB | — | 3 (0/3) | 9 (2/7) | — | 7 (1/6) |
| Excel | — | — | 3 (0/3) | 12 (5/7) | 12 (2/10) |
| **AI tools** | | | | | |
| Claude | 6 (3/3) | 3 (1/2) | — | — | — |
| GitHub Copilot | 7 (2/5) | — | — | — | — |
| Copilot (product unclear) | 2 | — | — | — | 1 |
| PyTorch | — | 8 (6/2) | — | — | — |

The table also notes:

- Python appears as an alternative in 9 ads ("Python or MATLAB").
- Kubernetes is mostly in Sustain duties (11 of 14 clause-level mentions).
- Customer technology (12 ads) and the company's own product (31 ads) are not counted here.

**AI work advertised** (of 206 usable ads):

```
  Build AI              ███░░░░░░░░░░░   11   (9 in duties · 2 experience asked)
  Integrate AI          █████░░░░░░░░░   17   (12 · 5)
  Evaluate / govern AI  █░░░░░░░░░░░░░    4   (3 · 1)
  Use AI for work       ████░░░░░░░░░░   14   (6 · 8)
  Any of the above: 31 ads · generic AI wording only: 23 ads
  Not counted: "AI-powered platform" in about-us (188 ads) · AI-screening disclosure (206 ads)
  New ads naming any AI work: 9 of 58 (4 weeks to Nov 25) vs 5 of 49 (prior 4 weeks)
```

**Trace link.** Each count opens its evidence list (§15). For example, clicking "Claude · Software · 6" lists six postings. Each row shows:

- title, family, first and last seen
- section, context, alias, rule
- certainty, review status
- a link to the live ad while it is open

## 15. Tracing an aggregate to its evidence

1. **Filter.** Each aggregate cell stores the filter that produced it: company, snapshot or window, family, measure, phase, tool or AI type, contexts counted, certainty threshold and annotator versions.
2. **Evidence list.** Opening a cell runs that filter over `clause_annotation` and returns the deduplicated postings. Each row carries:
   - **Posting:** title, family, first and last seen, board link
   - **Match:** clause section, matched alias, context
   - **Coding:** phase and weight, certainty, rule id or prompt hash
   - **Review:** status
3. **Public view.** No ad text. Titles, companies, locations and links are facts the collector already publishes; the ad's own text belongs to the employer.
4. **Authorized reviewers.** They open the clause through `snapshot_sha256` plus `clause.span` in the private snapshot store. That access is logged.
5. **Reproduction.** A release ships its aggregates with the counts at every gate (rows → distinct ads → usable → scorable → classified), annotator versions, the registry version and synthetic fixtures. Rebuilding from the private snapshots must reproduce every published count. A mismatch blocks the release.

## 16. Smallest useful pilot

- **Companies.** Three employers with confirmed boards and verified sites, chosen for contrasting role mixes: one hardware or manufacturing, one go-to-market-heavy software company, one infrastructure or developer-heavy company.
- **Data.** One snapshot, all current deduplicated ads, capped at 300 per company by stratified sampling over families. Plus a second snapshot four weeks later, to test the diff and closure mechanics, not to report a trend.
- **Tools.** Run the rules on every clause. Review every ambiguous-alias mention, plus 20 per common tool. Run the false-negative sample on 50 ads.
- **Phases.**
  1. Segment and type every clause.
  2. Two people independently code a 300-clause stratified holdout before anything else is produced. Measure agreement.
  3. Only then run the model or rule coder at scale.
- **Output.** The three charts for each company, one profile page, and the evidence lists.
- **Success criteria:**
  - Tool precision is at least 0.95 overall and at least 0.90 for every ambiguous alias reviewed.
  - Context labels (duty / required / preferred / customer / own product) are right in at least 90% of reviewed mentions.
  - Phase agreement between people is reported per phase, with no phase below 0.6 exact agreement, before any phase chart is shown.
  - At least 75% of duty clauses are classifiable.
  - Every count reproduces from the evidence list.

## 17. Top failure modes

1. **Role mix read as company character.** Sales-heavy and engineering-heavy companies differ on every chart for that reason alone. Countermeasures: family facets and the standardized view.
2. **Templates and boilerplate.** One template repeated 80 times, AI tools in a benefits footer, and AI-screening disclosures in every ad can each produce large counts. Countermeasures: clause-hash repetition, excluded contexts, ad-level counting.
3. **The company's own products and customers' technology** counted as tools the company asks people to use. A CRM vendor's ads naming its own CRM is the classic case.
4. **Ambiguous aliases.** Go, R, Copilot, Excel, Airflow and Rust silently inflate counts. Countermeasures: full review until precision is shown, and the rejected-lookalike log.
5. **Alternatives read as use.** "AWS, GCP or Azure" becoming three adoption signals.
6. **Segmentation drift.** List-heavy and paragraph-heavy ads produce different clause counts. This is why ad presence leads.
7. **Silence read as absence.** Missing descriptions, unread boards (Workday and others), title-only families. The panel must say "not observed in the ads we can read."
8. **Stock-based trends and annotator drift.** Evergreen ads accumulate, and rule changes create breaks in the series. Countermeasures: flow series, re-annotation and version pinning.
9. **Board attribution.** A slug match is not a company match, and subsidiaries and acquired brands blur the line. Countermeasure: the organization schema's attribution and confirmation rules.

## 18. Decisions for you

1. **Headline measure.** Ad presence (my recommendation) or clause share. Register both as decision points either way.
2. **Coordinate rule.** Purpose only (mine), or add Coordinate whenever collaboration is named.
3. **Low-certainty labels.** Excluded from public counts (mine), or included with a marker.
4. **Engineering & scientific software.** As an eighth category, or folded into design.
5. **Provided-tool benefits** ("all staff get X"). Shown as a separate company-level fact (mine), or dropped.
