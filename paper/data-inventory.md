# Where the AI Jobs Map data live

Audit date: November 28, 2026. Counts below are for the stated artifact, not global totals. Do not add these datasets together.

| Artifact | Where to read it | Unit and role |
|---|---|---|
| Live map data | [Download directory JSON](https://jobs.humanitarians.ai/ecosystem/directory.json), [coverage metadata](https://jobs.humanitarians.ai/ecosystem/coverage.json), [home-map points](https://jobs.humanitarians.ai/ecosystem/home-map.json) | Public, static data. Directory has 6,179 records across company, research entry and hub types. The home map has 987 points across types. |
| Company evidence | [Startup Jobs](https://github.com/nikbearbrown/startup-jobs), [company CSV](https://github.com/nikbearbrown/startup-jobs/blob/main/data/companies.csv) | Company identity, site, sector, industry, location and hiring route evidence; check source dates and think of these as leads. |
| Research evidence | [Research Jobs](https://github.com/nikbearbrown/research-jobs); [the commit identified by the live directory](https://github.com/nikbearbrown/research-jobs/tree/09aef1aab96c47ea166e83df8df8be9f2d8aec71) | Source observations, labs, parent units and join routes. Newer upstream sets may exceed what is visible on the map. |
| Posting collector | [AI Jobs](https://github.com/nikbearbrown/ai-jobs), [November 28 summary](https://github.com/nikbearbrown/ai-jobs/blob/77ef69b7c2d43c1a0b80efde96d6425bd3a44143/data/jobs/2026-11-28/summary.json), [board reads](https://github.com/nikbearbrown/ai-jobs/blob/77ef69b7c2d43c1a0b80efde96d6425bd3a44143/data/jobs/2026-11-28/boards.json) | Daily summaries and board receipts. The [company target roster](https://github.com/nikbearbrown/ai-jobs/blob/77ef69b7c2d43c1a0b80efde96d6425bd3a44143/data/companies/companies.csv) contains 2,574 distinct candidate company IDs. Its industry labels are not independently verified. On November 28, the 720 successful boards returned 84,487 rows, while persisted state reported 85,333 open records. These are different measures. |
| Firm annotation build | Author's local archive, under `job-snapshots/ai-job-map-v1-pre-refactor/`: `ecosystem.json`, `firms/*.json`, `crosswalk.jsonl`, `review/run-log.json` | Archived version `2026-11-11.1`, computed November 23 at 02:19:32 UTC. 730 firm files, 460 crosswalk rows (455 automatic acceptances, 5 need review), and an audit log. Not served by the public map or checked into this repo. |
| Future rerun | [Pipeline config](../pipeline/ai_jobs_map/config/config.json) and [firm schema](../pipeline/ai_jobs_map/schemas/firm.schema.json) | Defaults produce `data/ai-jobs-map/v1/` locally. Generated files, review material and labels are not public deliverables. Do not substitute inputs with newer files without recording a new version. |

## Additional employer evidence, not yet joined to the map

- [Reallocation Engine historical SEC/H-1B CSV](https://github.com/nikbearbrown/the-reallocation-engine/blob/522711db1cd433461f40a360e6483bbb970ff612/data/80-days-to-stay/80-days-csv/mapped_student_employment_targets_v3.csv): 30,369 company rows, 27,874 with a funding date and 1,557 with historical H-1B fields. The original join lacks the source employer identity and match provenance needed to validate it. Use it as a candidate source, not a sponsor label or a count to add to the map. Do not copy personal fields into the research release.
- [IRS exempt organization extract](https://www.irs.gov/charities-non-profits/exempt-organizations-business-master-file-extract-eo-bmf): a candidate nonprofit evidence layer, not ingested. An IRS filing address is not evidence of an operating site or a job.

## What is annotated?

- **Directory companies:** name, normalized identity and alias evidence, website, industry and source notes; some have location and a reviewed recruiting route. All 158 company records have industry and website fields, 105 have reviewed hiring navigation, and 63 have a map location, and five have a reviewed headcount observation with scope and source. All 158 have unknown ownership/lifecycle classification in the live artifact. A link does not establish an open role.
- **Archived employer pipeline:** posting-derived geography and role counts, occupational profile where eligible, industry bucket, application tags, AI signal and missingness, historical filing match, and the rule/data version. Most fields are automatic or source-derived. The filing cache is not a full filing universe. No claimed per-company human adjudication.
- **Research directory:** lab and hub units have their own website, affiliation, location and joining-route evidence. Treat institution-level navigation as such; 5,586 of the 5,629 individual-level research entries in the live directory have parent-only routes. They do not establish 5,586 separate openings or employers.
- **What is missing:** completed independent firm judgments, registry/lifecycle coverage, and a verified joined directory-plus-employer data release. The archived role-review table has 50 empty label cells. That is a review queue, not annotated training data.

## The website is not the live collector

The public `/ecosystem` client fetches the static directory JSON. The bytes served at the public URL on the audit date matched the website source snapshot's checked-in JSON (SHA-256 `3ddd232271e61dfd4b39541e7b106deb4f55a977345b63f13f0c35c5e9b34159`). In the website source, the jobs preview is configured with 48 sample postings and the application-planning demonstration uses separate fixtures. Neither wiring establishes a connection to the full collector. No production database was queried or changed.

## Related corpora

[Course Track Jobs](https://github.com/nikbearbrown/course-track-jobs) and [HR Jobs](https://github.com/nikbearbrown/hr-jobs) are specialized views and should not be counted as independent employer sources until overlap is measured. A separate [Bear Brown national startup draft](https://github.com/nikbearbrown/bearbrown_co/pull/2) was previously checked at 3,365 candidate company IDs, not as confirmed employers. Large historical job-ad and academic collections held separately can help audit coverage, with source-specific licenses and separate units. They are not loaded by the ecosystem page or counted in the archived firm dataset. Do not redistribute raw copies based on this audit.

## Reproducibility and release boundary

Compare the directory byte hash, saved archive output identifiers and the archived run log's config hash (`57c7fe821dc02d9346c05b0ecd4c9b0cfca93e0514ef84dd8f2c0647680ccf79`); these are not interchangeable. The source manifest for a future release should list artifact and acquisition date, unit, producing revision, source permission, and the measured, unknown or withheld reason for every split. Full historical inputs were not rebuilt in this pass.
