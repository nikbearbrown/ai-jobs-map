# AI Jobs Map: A Searchable Map of Employers Annotated from Job Listings and Public Records

*Rough dataset paper for author review, November 28, 2026. This draft documents an audited directory and a separate archived pipeline output. It does not declare a joined dataset release or report human validation.*

## Abstract

The AI Jobs Map is designed to help people find employers by what they recruit for, what kinds of AI work their job listings describe, and what their public filing history shows. The map places organizations at independently verified sites. A company can appear at several sites, with each point opening the same profile; individual job listings are evidence for the profile, not map points. We document two existing inputs separately: a public directory with 158 company records, 5,629 research entries and 392 parent research hubs, and an archived board-derived build with 730 employer records, including 51 firm-level AI-signal profiles and 455 matched labor-condition filing profiles. We explain how these inputs and other public records could support a searchable employer dataset, and what must be verified before combining them. The coverage audit does not establish company-wide AI use or sponsorship policy.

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

## 5. Release, limitations and next step

Package the directory's permitted factual annotations separately from posting-derived profiles, and publish versioned schemas, annotation codebook, evidence and an aggregate coverage report. Publish a merged edition only after resolving identity and source rights and marking match status on every link. Keep full ad text, review packets, rater records, personal contact fields and restricted source exports out of public release. Role counts are conditioned on board coverage and the collection design. Research hubs, company branches, aggregator rows, postings, and firms require different keys and sampling frames. Academic and wider job datasets may support future coverage checks, but they are not validations of this map's company labels.

The first concrete release task is to freeze a catalog of the exact inputs and export a field-level evidence manifest, then audit joins rather than expanding the denominator by assumption. This makes the paper a description of documented annotations, not a benchmark whose measurements are still to come.

## Drafting disclosure

This draft followed the outline, section writing and reflection sequence described by [PaperOrchestra](https://arxiv.org/abs/2604.05018), applied locally to verified aggregate inputs. The upstream model-backed CLI was not run. The earlier [methods manuscript](manuscript.md) remains as a separate plan for evaluation and multiverse analysis.
