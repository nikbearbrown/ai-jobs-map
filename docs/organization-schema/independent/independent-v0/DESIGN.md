# AI Jobs Map: independent organization schema proposal (v0)

**Status:** frozen 2026-11-28, before reading `paper/dataset-author-review`. The file hashes are in `FREEZE.sha256`.

**Contents:** `schema/ai-jobs-map.schema.json` (the schema), `examples/` (three fictional bundles), `tools/ajm_check.py` (validator, derivation and self-tests), `SELFTEST_OUTPUT.txt`.

**What I read on `main`:**

- `README.md`
- `CLAUDE.md`
- `paper/CONTRIBUTING-paper.md`
- `paper/multiverse/decision_points.yaml`, DP-01 to DP-44 only. GitHub's page truncates the rest.

**What I could not read:** GitHub refuses automated access to `tree/` and `raw/` pages, so I never saw `pipeline/ai_jobs_map/schemas/`. This proposal has not been reconciled with the existing firm and ecosystem schemas. Diffing against them is the first follow-up.

---

## 1. The design in one paragraph

The design has three layers.

- **Entity layer:** who the organization is and where it physically operates.
- **Evidence layer:** everything a source said, kept as the source said it. Each evidence record carries its provenance, its link to an organization, and its review status.
- **Derived layer:** pins, Jobs eligibility, monthly posting counts and the search summary. These are recomputed from evidence under a named policy version and never hand-edited.

The organization record is deliberately thin. It holds no counts, no time series and no eligibility flags. A value belongs on it only if three things hold:

1. It describes the organization rather than an observation of it.
2. It rarely changes.
3. A reviewer can point to the claims behind it.

## 2. What goes where

| Record | Layer | Holds | Key |
|---|---|---|---|
| `organization` | entity | Display name, names, five classification fields, operating status, HQ country, primary domain. Each resolved value lists the claims behind it. Status is active, merged (tombstone with redirect) or withdrawn | `org_id` |
| `org_identifier` | entity | EIN, SEC CIK, LEI, ROR, IPEDS, NPI, CMS CCN, state entity number, UK/FR registry numbers, web domain, ATS board slug | `identifier_id`; unique (scheme, value, jurisdiction) while active |
| `org_relationship` | entity | `subsidiary_of`, `unit_of`, `acquired_by`, `merged_into`, `member_of_system`, `fiscally_sponsored_by`, `affiliated_with`, with dates and provenance | `relationship_id` |
| `site` | entity | A physical place, a street-level geocode, and tiered verification evidence | `site_id` |
| `attribute_claim` | evidence | One source's assertion about one attribute. Conflicting claims coexist | `claim_id` |
| `source` | evidence | Source registry with an `evidence_class` saying what the source can show | `source_id` |
| `posting` | evidence | One job or volunteer ad as observed: title, engagement, pay as stated, location kinds, description status, observation dates | `posting_id`; unique (source, external id) |
| `posting_annotation` | evidence | One reading of one posting (AI work, skills or sponsorship language) by a rule, model or person | `annotation_id` |
| `lca_case` | evidence | One DOL Labor Condition Application, as filed | `lca_` + DOL case number |
| `uscis_employer_year` | evidence | One row of the USCIS H-1B Employer Data Hub, as published | `uscis_row_id` |
| `funding_filing` | evidence | SEC Form D | `filing_id`; accession number |
| `tax_exempt_record` | evidence | IRS EO BMF, Pub 78 or Form 990 extract | `record_id` |
| `registry_record` | evidence | State or national business or charity registry entry | `record_id` |
| `careers_page_check` | evidence | What the organization's own careers or volunteer page showed when checked | `check_id` |
| `role_evidence` | evidence | The unit eligibility counts: one specific role, one basis record, paid/volunteer status, verification | `role_evidence_id` |
| `source_coverage` | evidence | Whether a source was searched for this organization, over what vintage, and the outcome | `coverage_id` |
| `dispute` | evidence | A recorded disagreement and its positions. Resolving it keeps the losing side | `dispute_id` |
| `map_pin` | derived | One per qualifying site: coordinates, `org_id`, `profile_path` | `pin_` + site ULID |
| `org_month_stats` | derived | Posting counts per organization per month, with denominators | (`org_id`, month) |
| `org_search_summary` | derived | Everything search filters and the profile header need | `org_id` |

## 3. Keys and relationships

**Identifiers.** Every id is a type prefix plus a ULID: `org_01J…`, `site_01J…`, `post_01J…`. Ids are opaque, minted once and never reused. Four reasons:

- Names change.
- Foreign organizations have no EIN.
- Tax ids often arrive after the record exists (FEIN is unused today; DP-41).
- Merges must not break links.

Natural keys are kept and enforced as unique alongside the minted ids:

- DOL case number, embedded in `lca_id`
- SEC accession number
- (source, external id) for postings
- (scheme, value, jurisdiction) for active identifiers

**Relationships:**

- An organization has many identifiers, claims, sites, role evidence records, coverage records and careers-page checks.
- Organizations relate to each other many-to-many through `org_relationship`.
- Evidence records point to at most one organization through `attribution.org_id`. Rejected alternatives stay in `attribution.candidates`. This covers postings, LCAs, USCIS rows, Form D filings, IRS records and registry records.
- A posting belongs to one duplicate cluster and has many annotations.
- A `role_evidence` record points to exactly one posting or LCA.
- A site's evidence points to a record or a URL.
- A `map_pin` belongs to exactly one verified site. Each active organization has exactly one `org_search_summary`.

Keys are declared in the schema as annotations (`x-primary-key`, `x-foreign-keys`, `x-unique`, `x-polymorphic-refs`). The tool reads them, so the schema is the single place that defines them.

## 4. Five classification fields, kept apart

| Example | organization_type | legal_form | ownership | tax_status | industry |
|---|---|---|---|---|---|
| Private research university | higher_education | US-MA nonprofit corporation | nonprofit_no_owners | US 501(c)(3) | NAICS 611310 |
| Nonprofit hospital | hospital_health_system | nonprofit corporation | nonprofit_no_owners | US 501(c)(3) | NAICS 622110 |
| Hospital owned by a listed chain | hospital_health_system | LLC | privately_held, plus `subsidiary_of` the listed parent | taxable | NAICS 622110 |
| State agency | government_agency | government body | government | governmental unit (not 501(c)(3)) | NAICS 92xxxx |
| French association | nonprofit_organization | association déclarée (loi 1901) | nonprofit_no_owners | unknown until looked up | unknown |
| Benefit-corporation startup | company | US-DE public benefit corporation | privately_held | taxable | from evidence |

Each field is a resolved value with status `resolved`, `disputed` or `unknown`, plus the claim ids behind it.

- **Legal form** is jurisdiction plus local name, with an optional ISO 20275 ELF code.
- **Tax status** is a list, because an organization can hold status in several jurisdictions.
- **Industry** is a list tagged by scheme: NAICS for the US, ISIC or NACE abroad, NTEE for US nonprofits.
- **Ownership** describes the entity's own form. Parentage lives in `org_relationship`, so "owned by a public company" is a relationship, not an ownership value.

## 5. Sites and pins

**Site evidence comes in three tiers:**

| Tier | Kinds | Effect |
|---|---|---|
| Establishing | `official_location_listing` (the organization's verified domain lists the address), `government_facility_registry` (IPEDS campus, CMS or NPI facility), `on_site_verification` | Can carry a site to a pin |
| Corroborating | `job_posting_street_address`, `regulatory_principal_office` (Form D principal place, LCA employer address, registered seat), `third_party_directory` | Supports a site, never sufficient alone |
| Not site evidence | Registered agent, mailing address, LCA worksite, city-only/region-only/remote posting locations, HQ country | No enum value exists for these, so they cannot be recorded as site evidence |

**A pin is derived** from a site that meets all four conditions:

1. The site is verified.
2. Its geocode is at street level or better.
3. It has at least one establishing evidence item.
4. It is active.

A pin carries only `site_id`, `org_id` and `profile_path = /org/{canonical org_id}`, so every pin of an organization opens the same profile. When organizations merge, pins follow the redirect to the survivor.

**A posting location cannot become a pin.** Locations of kind `locality`, `region`, `country`, `remote` or `unspecified` cannot carry an address or geocode; the schema forbids it. A street-address posting can be cited only as corroboration, and the tool checks that the cited posting really has a street-address location. An organization with no verified site gets no pins but still has a search summary and appears in search.

**Pushback on the current map.** DP-10 draws towns that have a reviewed map anchor, and a firm's geography comes from its posting locations. Under your rule, that town layer can stay as "where ads say the jobs are," but it must not be presented as office locations.

## 6. Jobs eligibility

`role_evidence` records one specific role at one organization from one posting or LCA. It holds:

- `engagement.category`: paid, volunteer, unpaid_other or unknown
- `engagement.determined_by`: how the category was established
- specificity flags
- an evidence date range
- verification checks: source authentic, attribution confirmed, role specific

**A role qualifies under `eligibility-v0` when all of these hold:**

- It is verified.
- It is not a pooled or evergreen requisition.
- Its category is paid or volunteer.
- Its basis record is linked to the organization by a strong identifier, or by a name match a person accepted.
- If the basis is an LCA, its status is certified or certified-withdrawn, matching DP-42.

**The summary reports the two categories separately.** It holds `jobs_eligibility.paid` and `.volunteer`, each with first and last dates and the qualifying role ids. `in_default_results` is true if either category has verified evidence.

**What does not qualify:**

- Registration, Form D or IRS records alone
- A generic careers page (`careers_page_check.page_kind` of `generic_hiring_statement` or `talent_pool_signup`)
- Roles with unknown compensation. These are still counted, in `unknown_compensation_roles`, so the gap stays visible.
- Unpaid internships and equity-only roles, recorded as `unpaid_other`

**History and hiring now are separate.** Eligibility uses any date. `hiring_now` has three states: `open_qualifying_role_observed`, `no_open_qualifying_role_observed` and `not_monitored`. A posting counts as open if it has not been seen closed and was last seen within 14 days (`hiring-now-v0`).

No headcount or revenue threshold exists anywhere in the schema or the rules.

**Choices I made that you should confirm.** Each is a policy constant, not a schema change.

1. **An LCA counts as paid-role evidence.** It names a position, an occupation code and a wage. It attests intent, not a hire, but a job ad doesn't prove a hire either.
2. **USCIS hub rows do not count as role evidence.** They are counts with no position attached. You could argue an approved new-employment petition is better evidence of a real paid job than an ad. I kept them out because they don't name a role.
3. **"Full-time employee with benefits, pay not stated" counts as paid** (`stated_employment_relationship`). I read "unknown compensation" in your rule as "can't tell paid from unpaid," not "amount missing." If you meant the amount, change one enum value.
4. **Pooled and evergreen requisitions do not qualify,** e.g. "General application – Engineering."
5. **Closed organizations stay historically eligible,** as you specified. I'd also filter default results on `operating_status ≠ closed`. The summary exposes that field, but I didn't build the filter into the rule.

## 7. Posting evidence versus organization summaries

**Facts and readings are separate.** Postings store facts as stated; annotations store readings of them. Several annotations of one posting can coexist and disagree. Selection order:

1. An accepted human annotation
2. Otherwise, the latest auto-accepted model or rule annotation

Rejected and superseded annotations stay in the data and are ignored. Example A shows a model's "uses AI" label on a technician posting, rejected by a reviewer and replaced by a human "no AI signal" label.

**AI work is multi-label:** `builds_ai`, `integrates_ai`, `uses_ai`. The other two outcomes are `no_ai_signal_observed` and `insufficient_description`. There is never a `false`. DP-28's single-label precedence (builds > integrates > uses-tools) can live in the annotator. Because the schema allows several labels, a multiverse branch can drop that precedence without a schema change.

**Counting rules:**

- **Unit:** the duplicate cluster, so one ad seen on several boards counts once.
- **Window:** the month the cluster was first observed.
- **Denominator:** clusters whose selected AI annotation is classifiable.

`org_month_stats` stores the numerator, the denominator, insufficient descriptions and unannotated postings. The tool checks that they add up to the postings observed.

**Display template:** "{integrates_ai} of {postings_usable_description} postings with usable descriptions asked for AI integration in {Month YYYY}." Example A produces "2 of 5 postings with usable descriptions asked for AI integration in November 2026 (6 observed)." Below about ten postings, show counts, not percentages.

**Skills:**

- Each skills annotation records a scheme (`pipeline_ngram` today, per DP-17; ESCO or O*NET later) and a requirement level.
- The summary keeps the top skills over the trailing 12 months, with their denominator.

**Ad text is never stored.** Evidence spans are character offsets into a snapshot identified by its hash, which matches the repo's rule.

**DP-01's role key is a different unit.** It is firm plus normalized title plus location set, which can merge several ads for one job; a cluster is one ad seen many times. Summaries count clusters, Tier logic can keep using role keys, and both can be computed from `posting`.

## 8. Sponsorship evidence: three separate layers

| Layer | Record | What it shows | What it does not show |
|---|---|---|---|
| Job-ad language | `posting_annotation` (sponsorship statement) | The ad offers, refuses, requires existing authorization, mentions visas without commitment, or says nothing | What the employer actually does |
| DOL labor-condition filing | `lca_case` | The employer attested a wage for a specific position, period and worksite | That a petition was filed or approved; that the worksite is the employer's own office |
| USCIS petition outcome | `uscis_employer_year` | Petitions approved and denied by fiscal year | Which roles, or how many people |

Example A shows the layers disagreeing. One ad says the company will not sponsor; the same company has a certified LCA and a USCIS initial approval. All three are shown, and none overrides another. Counting follows DP-42 (certified and certified-withdrawn count; other statuses are shown separately) and DP-44 (a blank position count counts as one).

**Absence of evidence is not "no."** `source_coverage` records whether a source was searched, over which vintage, and with what outcome. The summary carries `matched`, `no_match_found`, `ambiguous_candidates`, `not_checked` or `not_applicable`. A profile can say "no LCA matched in the FY2020–FY2026 Q4 disclosure files" or "not checked." It can never say "doesn't sponsor."

PERM filings and other visa classes can be added later as new evidence tables.

## 9. SEC and IRS records

`funding_filing` and `tax_exempt_record` show that an organization exists, raised private money, or holds a tax status. Neither can become role evidence.

- **Form 990 counts:** the employee and volunteer counts are stored, but they don't name a role, so they stay out of eligibility.
- **Form D address:** the principal place of business is corroborating site evidence only. Example C's Cambridge site stays a candidate for this reason.
- **IRS address:** a mailing address, not site evidence.

## 10. Resolving names, subsidiaries and duplicates

1. **Load each source as it comes.** Nothing is minted at load time.
2. **Join on strong identifiers and auto-accept the matches.** These are FEIN/EIN (LCA ↔ IRS ↔ identifiers), CIK, LEI, ROR, registry number plus jurisdiction, ATS board slug and verified domain. This makes FEIN the main LCA join; DP-41 should be implemented.
3. **Match the remainder on name and place.** This covers the USCIS hub, LCAs without a FEIN, and volunteer boards.
   - Normalize the name: NFKC, casefold, strip punctuation, strip legal suffixes by jurisdiction (DP-38's 21-word list is a start).
   - Block on normalized name plus state or country.
   - Score with the DP-40 low-confidence rules or a Fellegi–Sunter model.
4. **Keep every candidate with its score.** A name-based link can be stored as a candidate and shown as "probable." It cannot be accepted until a person reviews it, and the schema enforces this. Until then it cannot change eligibility, create a pin, or count toward sponsorship totals.
5. **Mint a new organization** only when no candidate passes.
6. **Merge duplicates without deleting them.**
   - The duplicate becomes `record_status: merged` with `merged_into_org_id` set.
   - Every lookup resolves to the surviving record, and pins and summaries regenerate under it.
   - Example A includes one such tombstone.
   - **To split a record:** mint the new organization, reassign attributions with review, and keep the old id on one of the parts.
7. **Model subsidiaries by legal identity.**
   - Separately registered employers get their own organization records.
   - Brands and divisions without their own legal identity are trade names on one record.
   - Evidence stays on the entity named. If an LCA's employer is the subsidiary, it attaches to the subsidiary.
   - "Include related organizations" is a search option computed through `org_relationship`. A parent never becomes eligible on its child's evidence.
8. **Attribute staffing and PEO filings to the filer.** Staffing firms list client worksites on their LCAs, and employer-of-record platforms file under their own FEIN. The filing belongs to the filer, which is one more reason LCA worksites are not site evidence.

## 11. Provenance, review, disagreement and unknowns

**Provenance.** Every evidence record carries:

- the source and the source's own key
- the URL
- `retrieved_at` and the source's own date
- the data vintage
- a content hash
- the extractor and its version

**Dates come in three kinds, kept separate:**

- what the source says (`source_date`, `source_posted_date`)
- when we saw it (`first_observed_at`, `last_observed_at`, `retrieved_at`)
- when the fact was true (`valid_from`, `valid_to`)

Partial dates are allowed at the precision the source gives.

**Review status.** Each record is one of:

- `unreviewed`
- `auto_accepted`, by a rule or model, with a policy version
- `accepted`, by a person
- `rejected`
- `disputed`, with a dispute id

Reviewers are pseudonymous ids that the roster maps to people.

**Disagreement.** Conflicting claims coexist. The organization field is marked `disputed` and lists both values, and a `dispute` record names the positions. Example A's industry shows both NAICS 541715 and sector 33.

**Unknowns.** Unknowns are explicit:

- `unknown` status on resolved values
- `not_determinable`, `insufficient_description` and `not_checked` enum values

No boolean can be read as "no." A negative statement needs a coverage record behind it.

## 12. Schema format, and what enforces what

**Recommendation:** JSON Schema 2020-12, restricted to a small keyword subset. One file holds one `$defs` entry per table. Storage is one JSONL file per table; the bundle form is for fixtures and interchange.

**Why:**

- The pipeline is stdlib-only and already checks outputs against schemas.
- JSON Schema handles nested provenance.
- Every language the site might use can read it.
- Keys can be declared as `x-` annotations.

**Alternatives:**

- **LinkML** generates JSON Schema, SQL DDL and docs. Worth it if the site's database must stay in sync with this definition, but it adds a dependency.
- **Frictionless Table Schema** has foreign keys built in, but flat tables fight nested evidence.
- **SQL DDL alone** enforces keys, but the dataset is built and released as files.

**The schema enforces:**

- shapes, enums, required fields and id formats
- per-scheme identifier patterns
- the paid/volunteer/unknown consistency of `engagement`
- `verified` role evidence requires all three checks to be true
- `verified` sites require a street-level geocode and an establishing evidence item
- corroborating posting evidence must be street-level
- non-street posting locations cannot carry an address or geocode
- pins must be street-level and have establishing evidence
- name-based links need a person's acceptance
- `in_default_results` agrees with the paid and volunteer tiers
- disputed values cite two or more claims; unknown values carry no value

**`tools/ajm_check.py` enforces:**

- primary-key uniqueness and foreign keys, including polymorphic references
- identifier uniqueness across organizations
- merge chains end at an active organization
- no self-relationships or ownership cycles
- resolved values cite claims of the same organization and attribute
- observation dates are in order
- a cited posting really has a street address
- an LCA id matches its case number
- role evidence agrees with its basis
- a "matched" coverage record has an accepted record behind it
- monthly-count identities hold
- every pin of an organization opens one profile
- pins, monthly counts and summaries equal their recomputation

The tool also rejects any schema keyword it does not implement, so nothing in the schema is silently ignored.

**Not validated by either:**

- ISO country, currency and language list membership
- NAICS, SOC and ELF code validity
- coordinates falling inside the stated country
- URL liveness
- whether a "verified" site is real
- annotation quality, measured as inter-rater agreement
- wage plausibility
- a PII review of reviewer notes

## 13. The examples

All names, addresses (`.example` domains, "Example" streets), FEINs (prefix `00`, which the IRS does not issue), case numbers and ids are invented. None of them touches the study's review sample.

**A. Quorvane Robotics (multi-site employer with paid roles).**

- **Sites and pins:** two verified sites, Boston HQ and a Pittsburgh lab, give two pins that open one profile.
- **Postings:** six in November 2026. One is city-only (Denver), one is remote and now closed, one has a missing description and undeterminable pay.
- **Filings:** a certified LCA whose worksite is a Detroit client site (no pin), a withdrawn LCA (shown, not counted), and a USCIS row linked by name and accepted by a reviewer.
- **Disagreements:** a disputed industry code and the model/human annotation disagreement.
- **Duplicates:** a merged duplicate record.
- **Result:** in default results through paid evidence, with "2 of 5 postings with usable descriptions asked for AI integration in November 2026."

**B. Association Plumevive (foreign nonprofit with volunteer roles).**

- **Identity:** a Lyon association with an RNA number and no US identifier. Tax status and industry are explicitly unknown.
- **Site:** one verified Lyon office.
- **Roles:** two volunteer roles, one current and one historical.
- **Coverage:** DOL shows `no_match_found` with a note that this says nothing about sponsorship; USCIS was not attempted.
- **Result:** in default results through volunteer evidence only.

**C. Tessivar Analytics (registry-only).**

- **Records:** a Delaware LLC with a registered-agent address (not a site), a Form D, and a generic careers page.
- **Site:** a candidate Cambridge site from Form D that stays unpinned.
- **Posting:** one remote "Founding Engineer" ad whose pay can't be determined. It has an AI-integration signal but does not qualify.
- **Result:** no pins, out of default results, still searchable.

**The remote and city-only pin check** is in `selftest` (output in `SELFTEST_OUTPUT.txt`). Ten seeded violations must each be rejected:

1. The Denver city-only posting used to build a verified site, rejected by the schema
2. The same, disguised as a street-level candidate, rejected by the posting-pointer check
3. A pin at locality precision for C's remote posting, rejected by the schema
4. The same at street precision on the candidate site, rejected because the site is not verified
5. A geocode attached to a remote location, rejected by the schema
6. An LCA worksite used as site evidence
7. The registry-only organization forced into default results
8. Unknown pay relabelled as paid
9. A pin opening the merged duplicate's profile
10. A name-only USCIS match accepted without a person

**To run:**

```
python3 -I tools/ajm_check.py validate examples/*.json
python3 -I tools/ajm_check.py selftest
python3 -I tools/ajm_check.py derive IN.json OUT.json
```

## 14. Open questions for you

1. What counts as one organization for a university or hospital system? Are a medical school or a member hospital units with their own profile and pins, or sites of the parent? The schema supports both through `unit_of` versus `site`; it's a curation rule.
2. Should a person's review be required before a site's first pin appears, or is an establishing source on a verified domain enough to auto-accept? Example A's Pittsburgh lab uses auto-accept.
3. The five eligibility choices in section 6, especially whether USCIS approvals should count.
4. How long until "hiring now" goes stale? I used 14 days since last seen; the right number depends on crawl frequency.
