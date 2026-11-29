# AI Jobs Map: A Searchable Map of Employers Annotated from Job Listings and Public Records

*Version 0.6 · November 29, 2026 · Rough draft for author review. This revision adds a unified Google / Alphabet profile with job-ad examples and filing-backed financial figures. It does not announce a joined dataset release or report completed human validation.*

## Abstract

The AI Jobs Map is designed to help people find employers by what they recruit for, what kinds of AI work their job listings describe, and what their public filing history shows. The map places organizations at independently verified sites. A company can appear at several sites, with each point opening the same profile; individual job listings are evidence for the profile, not map points. We document two existing inputs separately: a public directory with 158 company records, 5,629 research entries and 392 parent research hubs, and an archived board-derived build with 730 employer records, including 51 firm-level AI-signal profiles and 455 matched labor-condition filing profiles. We explain how these inputs and other public records could support a searchable employer dataset, and what must be verified before combining them. In a separate three-employer pilot, we examine how 802 observed postings (794 readable descriptions) can describe the shape of advertised work. Four weekly counts show changes in the size of the three job boards. Only one snapshot has duty and tool annotations, so changes in advertised work remain unmeasured. The coverage audit does not establish company-wide AI use or sponsorship policy. An accompanying profile demonstrates how SEC filings can describe business activities and spending alongside, but not as a measure of, advertised work.

## 1. Why an annotated dataset?

Someone looking for work needs to know which organization a record describes, where a lead came from, and whether a link leads to a specific role, a general careers page, or a parent institution. A labor-market researcher also needs to know which organizations and roles never entered the collection. Combining these facts without provenance can make a directory appear to certify openings or make a job ad appear to characterize an entire company.

The primary unit is the organization, not the job, the worksite or the map marker. The intended contribution is an employer dataset with separately identifiable layers, typed evidence and explicit unknowns. It supports questions such as which documented companies have recruiting links, which captured employers have enough observations for an occupational profile, and which evidence supports a rule-based AI signal. It cannot establish hiring, employment levels, future sponsorship, or the prevalence of AI work across all companies.

## 2. Data sources and units

| Layer | Unit and observed size | What the layer adds |
|---|---|---|
| [Public ecosystem directory](https://jobs.humanitarians.ai/ecosystem/directory.json) | 158 company records, 5,629 research entries and 392 parent research hubs | Website, industry, location evidence, aliases and recruiting navigation; research entries and hubs are not company observations. |
| [Company directory source](https://github.com/nikbearbrown/startup-jobs) and [research directory source](https://github.com/nikbearbrown/research-jobs) | Source records and evidence; the site imports pinned versions | Organization and lab identification and review; upstream additions are not automatically present on the site. |
| [Daily board collector](https://github.com/nikbearbrown/ai-jobs) | November 28 summary: 85,333 records marked open; 84,487 rows returned across 720 successful board reads | Dated postings and recorded board coverage. The open state is not the fresh read count or a count of vacancies. |
| Archived firm annotation build | 730 employer identities, of which 91 show at least one recorded job location in a configured Boston-area Massachusetts town | Derived occupational, industry and AI signals plus matched filing history. These counts do not define the public map or an employer census. |
| [Reallocation Engine historical join](https://github.com/nikbearbrown/the-reallocation-engine/blob/522711db1cd433461f40a360e6483bbb970ff612/data/80-days-to-stay/80-days-csv/mapped_student_employment_targets_v3.csv) | 30,369 company rows; 27,874 with a funding date and 1,557 with historical H-1B fields | Candidate company and filing evidence, not a verified employer join. The [original audit](https://github.com/nikbearbrown/the-reallocation-engine/blob/522711db1cd433461f40a360e6483bbb970ff612/data/80-days-to-stay/data/SEC_DOL_H1b_data_mapped-join-validation-audit.md) could not assess match accuracy. |
| [IRS exempt organization extract](https://www.irs.gov/charities-non-profits/exempt-organizations-business-master-file-extract-eo-bmf) | Federal tax-exempt organization records, keyed by EIN; candidate enrichment, not ingested | Tax-exempt status evidence distinct from legal incorporation, local worksite or current recruiting. |
| [Labor Condition Application disclosures](https://www.dol.gov/agencies/eta/foreign-labor/performance) and [O*NET](https://www.onetcenter.org/database.html) | Filing rows and occupation/title references | Historical filing evidence and a standardized occupation vocabulary. No conclusion about visas issued, hires, or current eligibility follows. |

The hosted directory is publicly downloadable; the 730 employer files are not in the public paper repository. The [data inventory](data-inventory.md) explains where the data are and what was observed. The daily collector and allied corpora are candidate inputs for a subsequent edition, not sources retroactively added to the archived build.

## 3. Methods

### Employer identity, sites and search

See the [proposed organization schema](../docs/organization-schema/README.md). For the default Jobs view, an organization needs verified evidence of a specific paid or volunteer role, current or historical. A registered organization without qualifying evidence remains a candidate for review.

Assign each employer a stable identifier. Record aliases and legal names with provenance and link subsidiaries, brands and research units explicitly, without automatically combining them. Link zero or more independently verified sites to an employer, with their location type, verification date and evidence. A shared address does not resolve identity. A company with no verified map point remains searchable. A job listing's advertised city or remote status belongs to the posting, not to the employer-site inventory. Count employers by distinct employer ID when several sites are visible.

Search and filters operate on employer profiles. Link listings to the recruiting entity and record skills as advertised requirements, preferences or duties, rather than assumed company capabilities. For AI, distinguish evidence of model or system development, product or workflow integration, and tool use. Preserve which observations were explicit or derived; a reference in boilerplate is not a role duty. Scope each aggregate by date window and eligible denominator, and surface evidence coverage. For example, a profile could show “8 of 42 postings with usable descriptions asked for AI integration in November” (illustrative only). Historical DOL labor-condition filings and USCIS petition decisions, where joined and verified, have separate provenance and dates. Their absence is not proof of no sponsorship. The map can link to postings without showing them as pins.

### Directory annotation

Keep the source record and check date with each organization claim. Treat the website, industry, and identity review as distinct from ownership, founding date, headcount and office presence. Record the destination and scope of recruiting navigation, especially whether it applies to the organization itself or only a parent. Distinguish a company-stated contact address, advertised job location and accelerator affiliation; none may be substituted for another. Preserve unresolved identities and conflicting evidence instead of choosing silently. The public release uses reviewed building and approximate address points; a missing point does not imply no regional connection.

### Employer annotation

The historical input combines a board capture dated October 24 through November 22, a separate November 11 ad-text snapshot, a directory snapshot, a title-to-occupation map and the matched LCA cache. The run log records 154,653 input posting records and 104,652 distinct role keys. The key uses employer, normalized title and location set. For text roles, retain description variation under a separate key; after exclusions and requirement-text filtering the log reports 48,495 text roles. Do not compare these denominators as if they were interchangeable. Boards with text sampled only after title filtering are left out of the AI text corpus; surviving text without recognizable headings remains a flagged limitation.

Occupation mapping uses title rules, including exact, suffix and an LCA-title dictionary; 38,008 of the 104,652 role keys were assigned by these rules. These are not task-based validations. Sector buckets generally use matched filing NAICS and documented reassignment rules, while application tags use requirements-text term matches. Keep sector and application tags distinct.

AI-relatedness uses co-occurrence with specified seed skills and a score cutoff; the build, integration and tool-use flags use term rules with precedence. An archived firm-level AI profile was emitted only for Tier A firms passing the separate scored-text coverage gate. Both archived gates used 200 roles in their respective units. Scores are not probabilities of adoption or worker use. Report the exact rule and missingness reason instead of interpreting unmeasured cases as zero.

### Validation and data split

We reconciled the archived ecosystem index with all 730 per-firm JSON files by firm identifier and independently recounted the coverage in the table below. The archived log reports no schema errors; the public repository’s default test run and decision registry checks passed in this review, with the full data rebuild not run. Schema validity does not validate an annotation. In particular, the recorded inputs point to a local company target CSV and occupation map that were absent at their configured paths on this Mac. A reproduction requires pinning and restoring the exact inputs, not silently substituting current upstream files.

For the next edition, independently verify company identities before joining the two products. Use domains, legal names, official identifiers, documented subsidiaries and source dates; retain ambiguous and rejected links. Then draw and freeze a stratified firm sample across geography, coverage and source, including sparse records and difficult matches. Independently double-code evidence packets before exposing model outputs. Record the evidence span, rule version, label and insufficient-evidence reason. Report pre-adjudication agreement and class-specific agreement, plus false positives from boilerplate and false negatives from incomplete text. The existing 50-item role review sheet is distinct from the proposed firm pilot; its label column is empty in the audited archive. No completed human firm ratings, model evaluation or preregistration are evidenced in the artifacts audited here.

## 4. Observed coverage

| Field or profile present | Public company directory (158) | Archived employers (730) | Boston-linked subset (91) |
|---|---:|---:|---:|
| Website and industry fields | 158 | Not comparable | Not comparable |
| Reviewed recruiting navigation | 105 | Not measured here | Not measured here |
| Reviewed map point | 63 | Not comparable | Not comparable |
| Reviewed headcount observation | 5 | Not measured here | Not measured here |
| Sector bucket | Not comparable | 413 | 69 |
| Application tags | Not comparable | 440 | 64 |
| Capture with at least one scored text role | Not measured here | 636 | 78 |
| Firm-level AI signal profile | Not measured here | 51 | 20 |
| Matched LCA profile | Not measured here | 455 | 75 |
| Organization lifecycle classification | 0 classified | 0 classified | 0 classified |

The denominator in each column is distinct and rows overlap. The archived firm dataset reports just one directory match in its saved index. That result is a property of a narrow historical join, not an estimate of the true overlap and not grounds to combine the row counts. Website and industry coverage in the directory refers to populated fields, not independent verification of every field. Historical LCA coverage excludes FY2026 Q1 and Q2 in the cache examined; absence of a match does not establish that a company never filed.

## 5. The shape of work an organization advertises

An organization profile should make three things visible: which parts of the organization are recruiting, what work the postings describe, and what tools they name. The [company-shape preview](../docs/company-work-shape/preview/README.md) implements these views using direct employer boards. We selected three organizations with independently documented operating sites and attributable boards. They illustrate the annotation, not the distribution of work across employers. Sites are not inferred from ad locations.

### 5.1 Snapshot and work phases

The November 11, 2026 snapshot contains 802 distinct board/posting IDs. We matched descriptions captured November 12 UTC by exact ID. Of the 794 usable descriptions, 690 had at least one duty that the phase rules could classify. Identical roles advertised under multiple IDs may remain. The header displays coverage and the reported department mix before the phase chart. For example, 107 of 124 HubSpot ads were reported under Sales; that snapshot cannot characterize the whole organization.

| Employer | Observed ads | Usable descriptions | Ads with ≥1 classifiable duty | Coverage of usable ads |
|---|---:|---:|---:|---:|
| Form Energy | 205 | 205 | 204 | 99.5% |
| HubSpot | 124 | 121 | 49 | 40.5% |
| Cloudflare | 473 | 468 | 437 | 93.4% |
| **Total** | **802** | **794** | **690** | **86.9%** |

We adapt six phases from [A New Shape for Work](https://github.com/nikbearbrown/a-new-shape-for-work/blob/main/paper/manuscript.md): Understand, Plan, Produce, Check, Sustain and Coordinate. The classifier reads recognized duty text and divides a duty unit’s weight among its matching phases. The headline measure, **ad presence**, counts a posting at most once per phase and uses ads with at least one classifiable duty as its denominator. An ad can count in several phases; these bars do not sum to 100%.

![Figure 1. Form Energy’s six work phases, counted as ads with a phase among 204 classifiable ads](../docs/company-work-shape/preview/form-energy-overview.svg)

**Figure 1. Advertised work at Form Energy, November 11 snapshot.** The rules detected Produce in 176 of 204 classifiable ads, Sustain in 150, and Check in 101. The chart reports what ads mention, not time spent on a task. The prototype withholds HubSpot’s headline bars because only 49 of 121 readable ads had a classifiable duty. Its methods table retains the counts, rather than treating the remaining ads as negatives. The display gate is provisional, not a validation result.

![Figure 2. Pooled phase weights for Form Energy, HubSpot and Cloudflare](../docs/company-work-shape/figures/phase-profile.svg)

**Figure 2. Diagnostic comparison using pooled duty weights.** Pooled shares give more influence to postings with more classified duty units. The [measurement comparison](../docs/company-work-shape/measurement-review.md) also reports ad-normalized shares, which give every classifiable ad equal weight. HubSpot’s Check and Sustain tie under ad presence (17 of 49 each), but differ under pooled weighting (9.2% and 8.1%). We use this figure to show sensitivity to measurement choices and coverage, not to rank employers.

### 5.2 Tools named in postings

![Figure 3. Selected named tools, counted by ad on the three employer boards](../docs/company-work-shape/figures/named-tools.svg)

**Figure 3. Selected tool names in the November 11 snapshot.** Form Energy had 11 ads naming SolidWorks and 10 naming MATLAB. Five HubSpot ads named Claude; two had a detection in duties and three in qualifications. Cloudflare had nine ads naming OpenCode. Section counts can overlap and do not establish that the employer requires, uses or has deployed a tool. A specific ad may name an alternative, a customer system, a partner product or the employer’s own product. The preview filters tool results by reported department where coverage allows; the phase view stays company-wide because the released phase data lack that breakdown. The categories for building, integrating, evaluating or governing, and using AI remain unreported pending human review.

## 6. Changes in volume versus changes in advertised work

A successful dated board read measures the size of the board inventory at the time of collection. We matched provider and board identifiers for all three organizations across four Saturday collector receipts. This series is independent of the single annotated November 11 snapshot.

![Figure 4. Observed open-board posting counts on November 7, 14, 21 and 28, 2026](../docs/company-work-shape/preview/observed-board-counts.svg)

**Figure 4. Change in observed board volume.** The common vertical scale starts at zero. Cloudflare went from 464 to 532 postings (+68); Form Energy went from 205 to 211 (+6); HubSpot went from 122 to 141 (+19), after reaching 147 on November 14. These counts include postings that persist across weeks; the differences are not new openings, hires or evidence of changing duties. The [pinned receipts and exact counts](../docs/company-work-shape/preview/README.md#what-has-already-changed-the-number-of-ads-on-each-board) support the figure.

To measure a change in work, collect comparable weekly posting cohorts with contemporaneous descriptions. Keep the board, capture window, posting unit and annotation version consistent. Publish open inventory and newly observed postings separately, report coverage each week, and leave gaps when a window is missing or fails review. The proposed display rule is two comparable weekly snapshots for a change and four consecutive comparable snapshots for a trend. These are display requirements, not tests for statistical significance.

![Figure 5. Fictional weekly trend in Check duties with and without holding the role mix fixed](../docs/company-work-shape/preview/fictional-trend.svg)

**Figure 5. Fictional example of why role mix matters.** In the example, the share of ads describing Check rises 22.5 percentage points using each week’s mix of roles, but 15 points when the first week’s mix is held fixed. The difference illustrates how a change in the roles advertised can shift the headline measure even if duties within roles change less. Only compare a fixed mix when the same role groups have sufficient coverage across windows. This is a design demonstration, not an observed result for any employer or a causal estimate. Changes in tools and phases cannot be recovered from board counts alone.

## 7. Financial disclosures and business activities

A company profile can place two kinds of evidence side by side. Postings describe advertised activities, AI-related duties, skills and tools. Filings describe what a reporting entity does and what it records as revenue, expenses and cash movements. They have different time windows and boundaries. We do not assign financial lines to job families, infer headcount from expenses, or treat product marketing as evidence of internal AI use. The six work phases and the [seven facets](https://github.com/nikbearbrown/irreducibly-human-facets) ask different questions. We do not report facet prevalence without separate line-level coding and review.

The financial figures use a shared palette: steel gray for revenue, terracotta for expenses and capital purchases, green for positive results, crimson for losses and negative cash results, and striped gray for cash-flow reconciliation adjustments. Signed values and direct labels carry the same information without color.

### 7.1 Cloudflare: one profile, two evidence layers

The November job-board data in Sections 5 and 6 describe recruiting. A [separately observed November 29 posting](https://job-boards.greenhouse.io/cloudflare/jobs/8301509) illustrates how the layers within a job ad also differ: explicit AI-assisted SQL and reconciliation duties, a separate qualification for prior fluency, and optional experience building automations. It is a qualitative example, not a change to the pilot counts. Its instruction to check AI output is an illustrative candidate for the Metacognitive & Supervisory facet, not an independently validated annotation.

The [September 30, 2026 Form 10-Q](https://www.sec.gov/Archives/edgar/data/1477333/000147733326000061/cloud-20260930.htm) reports one operating segment. The business spans application security and performance, Zero Trust and networking, and a developer platform. The disclosures used here do not assign revenue or costs to those individual product areas. From the [SEC-filed earnings exhibit](https://www.sec.gov/Archives/edgar/data/1477333/000147733326000060/q326exhibit991.htm), $782.513 million revenue less $850.439 million of cost of revenue and operating expenses reconciles to a $67.926 million GAAP operating loss.

![Figure 6. Cloudflare revenue to GAAP operating loss, Q3 2026](../docs/company-work-shape/preview/cloudflare-revenue.svg)

**Figure 6.** Cloudflare’s $782.513 million in revenue did not cover its reported costs and expenses, leaving a $67.926 million operating loss. Sales and marketing was the largest expense line.

![Figure 7. Cloudflare operating cash to issuer-defined free cash flow, Q3 2026](../docs/company-work-shape/preview/cloudflare-cash.svg)

**Figure 7.** $215.365 million operating cash less $121.809 million of property and equipment purchases and $11.476 million of capitalized internal-use software gives $82.080 million of issuer-defined free cash flow. This does not reconcile the ending cash balance or imply that the investments were exclusively AI-related.

![Figure 8. Cloudflare reported R&D expense and property and equipment cash purchases, Q3 2025 and Q3 2026](../docs/company-work-shape/preview/cloudflare-investment.svg)

**Figure 8.** Same-quarter year-over-year comparison, not a continuous quarterly trend. Cash purchases increased from $84.641 million to $121.809 million while reported R&D expense increased from $120.956 million to $168.204 million.

### 7.2 Google / Alphabet: one company profile

The [interactive profile](../docs/company-work-shape/preview/README.md#one-company-walkthrough-google--alphabet) starts with four examples selected to illustrate differences in advertised work: evaluating Gemini at DeepMind, demonstrating AI-related data architectures in Google Cloud sales, maintaining data-center equipment, and assessing policy enforcement quality at YouTube. It distinguishes a model being evaluated from a product being sold, and separates named technology in a duty from tools mentioned in qualifications. The [posting links and coding notes](../docs/company-work-shape/preview/google-careers-examples.json) preserve provenance. The phase and facet labels are illustrative. This purposefully selected set cannot estimate posting prevalence, internal tool use, or trends and is not included in the three-board quantitative pilot.

![Figure 9. Four Google Careers examples by AI relationship, work phase and candidate facet](../docs/company-work-shape/preview/google-advertised-work.svg)

**Figure 9.** The DeepMind posting describes evaluating Gemini; the Google Cloud sales posting asks for demonstrating AI capabilities. The data-center and YouTube duties illustrate maintenance and policy oversight without explicit AI use in the selected duties. These are examples, not estimates for Google or Alphabet.

The financial view then uses Alphabet Inc.’s consolidated statements. It shows what the parent reports about activities and spending, not what any listed job or team cost. The recruiting and fiscal time windows differ.

Alphabet illustrates a richer reporting structure. Google Services, Google Cloud and Other Bets have separately reported results. Alphabet-level activities include some shared AI research and infrastructure use, but the reported $7.655 billion operating loss for those activities is not a companywide AI spending figure. The [Form 10-Q](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000084/goog-20260930.htm) and [quarter-only earnings tables](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000080/googexhibit991q32026.htm) supply the figures.

![Figure 10. Alphabet consolidated revenue sources, expenses and operating income, Q3 2026](../docs/company-work-shape/preview/alphabet-revenue.svg)

**Figure 10.** Alphabet reported $127.577 billion in revenue, $51.419 billion in cost of revenues (the largest expense line), and $40.576 billion in operating profit. Both sides reconcile to the same revenue total. The middle pools revenue so the visual does not imply that any one revenue source paid for a particular expense. The Sankey uses accrual accounts, not cash outflows.

![Figure 11. Alphabet net income to operating cash and issuer-defined free cash flow, Q3 2026](../docs/company-work-shape/preview/alphabet-cash.svg)

**Figure 11.** $26.468 billion of consolidated net income reconciles to $42.290 billion of operating cash. Deducting $51.355 billion of cash property and equipment purchases gives negative $9.065 billion of issuer-defined free cash flow. This measure does not include financing flows such as dividends, borrowing, debt repayment or repurchases.

![Figure 12. Alphabet reported R&D expense and property and equipment cash purchases, Q4 2025 through Q3 2026](../docs/company-work-shape/preview/alphabet-investment.svg)

**Figure 12.** Between Q4 2025 and Q3 2026, cash purchases of property and equipment rose from $27.851 billion to $51.355 billion. Reported R&D expense rose from $18.572 billion to $20.640 billion. The two measures are shown in separate panels on a common scale. Neither series identifies total AI investment, and the two series are not added. The [preview](../docs/company-work-shape/preview/README.md) links each quarterly source and provides exact-value tables. A missing filing profile is unavailable, not an estimate of zero spending.

![Figure 13. Alphabet’s expenses and operating profit as shares of revenue, eight consecutive quarters from Q4 2024 to Q3 2026](../docs/company-work-shape/preview/alphabet-expense-mix.svg)

**Figure 13.** R&D rose from 13.6% to 16.2% of revenue between the first and last quarters, while operating margin ended near where it started (32.1% to 31.8%). Each quarter stacks the four reported expense categories and the remaining operating profit to 100% of revenue. It does not include cash capital purchases. The quarter-only comparative figures come from the [Q4 2025](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000012/googexhibit991q42025.htm), [Q1 2026](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000043/googexhibit991q12026.htm), [Q2 2026](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000066/googexhibit991q22026.htm), and [Q3 2026](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000080/googexhibit991q32026.htm) SEC-filed earnings exhibits.

### 7.3 Resource allocation by reported line item

Figure 13 translates the proposed categories into what Alphabet actually reports. Cost of revenues is a delivery-cost proxy, not pure production cost; sales and marketing includes more than advertising; general and administrative expense is not an exact overhead measure; and R&D is broader than product development. Property and equipment purchases are a cash investment measure and cannot be assigned entirely to AI capacity. The acquisitions line is net of cash acquired and includes intangible asset purchases. Dividends and repurchases are shown separately. The chart uses quarter-only figures from the [earnings exhibit](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000080/googexhibit991q32026.htm) and rounded stock-based compensation expense from Note 13 of the [Form 10-Q](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000084/goog-20260930.htm). Stock-based compensation is not total payroll or an extra expense to add to the expense panel; the headcount is a point-in-time measure and is not reported here by function.

![Figure 14. Alphabet’s reported expense categories, cash uses and separate workforce measures, September quarters 2025 and 2026](../docs/company-work-shape/preview/alphabet-allocation.svg)

**Figure 14.** Property and equipment purchases rose from $23.953 billion to $51.355 billion year over year, while quarterly cash buybacks fell from $11.504 billion to zero. This comparison does not show that one use funded the other. In the same periods, reported stock-based compensation expense rose from $6.4 billion to $8.7 billion and quarter-end headcount rose from 190,167 to 204,757. Those two measures do not establish total labor cost or where employees worked.

## 8. Release, limitations and next step

Package the directory's permitted factual annotations separately from posting-derived profiles, and publish versioned schemas, annotation codebook, evidence and an aggregate coverage report. Publish a merged edition only after resolving identity and source rights and marking match status on every link. Keep full ad text, review packets, rater records, personal contact fields and restricted source exports out of public release. Role counts are conditioned on board coverage and the collection design. Research hubs, company branches, aggregator rows, postings, and firms require different keys and sampling frames. Academic and wider job datasets may support future coverage checks, but they are not validations of this map's company labels.

The first concrete release task is to freeze a catalog of the exact inputs and export a field-level evidence manifest, then audit joins rather than expanding the denominator by assumption. For the company-shape series, the next data requirement is comparable weekly description captures for the same boards, stored separately from public aggregates. This makes the paper a description of documented annotations, not a benchmark whose measurements are still to come.

## Drafting disclosure

This draft followed the outline, section writing and reflection sequence described by [PaperOrchestra](https://arxiv.org/abs/2604.05018), applied locally to verified aggregate inputs. The upstream model-backed CLI was not run. The earlier [methods manuscript](manuscript.md) remains as a separate plan for evaluation and multiverse analysis.
