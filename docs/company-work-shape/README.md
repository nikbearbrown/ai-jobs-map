# The shape of work for a company

**What work is this organization recruiting for, which tools does it name, and what kind of AI work does it advertise?** The unit on the map is the organization. Its profile links independently sourced operating sites and summarizes the company's own job board. An advertisement is evidence of recruiting demand, not proof of technology adoption, the current workforce, filled jobs, or time spent on a task.

## Company profile and changes over time

[Open the company-shape preview](preview/README.md). It combines the three observed company profiles, a low-coverage example, and a clearly fictional four-week trend demonstration. The live map is unchanged.

## First cohort

Three purposively selected organizations have both publicly documented operating sites and an attributable ATS job board in the existing collector. The [cohort manifest](cohort.json) links office and board evidence independently. Form Energy is the direct starting point from the existing directory; HubSpot and Cloudflare extend the pilot from the board collector. This is not a representative sample. The source addresses are ready for a separate geocoding and pin review; no points are derived from ad locations or deployed on the live map.

| Organization | Source board | Example operating sites | Ads in Nov 11 snapshot | Usable descriptions | Recognized sections | Diagnostic duty units |
|---|---|---|---:|---:|---:|---:|
| Form Energy | Ashby: formenergy | Somerville, Weirton, Berkeley | 205 | 205 | 204 | 1,074 |
| HubSpot | Greenhouse: hubspotjobs | Cambridge | 124 | 121 | 91 | 193 |
| Cloudflare | Greenhouse: cloudflare | San Francisco, Austin | 473 | 468 | 465 | 3,147 |
| **Total** | | | **802** | **794** | **760** | **4,414** |

The description cache was fetched on November 12 UTC, matched to the November 11, 2026 open-posting snapshot by exact ATS posting ID. It yielded 794 descriptions with at least 30 words and live capture status. Eight source ads returned a gone status in that capture, not a negative result for tools or phases. The later [November 28 collector receipts](https://github.com/nikbearbrown/ai-jobs/blob/77ef69b7c2d43c1a0b80efde96d6425bd3a44143/data/jobs/2026-11-28/boards.json) also register successful reads for these three boards; those receipts were not used as later annotations.

## First two charts

![Six phases by employer, with matched duty units and their denominator](figures/phase-profile.svg)

**Advertised work shape.** Reuse the six phases from [A New Shape for Work](https://github.com/nikbearbrown/a-new-shape-for-work/blob/main/paper/manuscript.md): Understand, Plan, Produce, Check, Sustain, Coordinate. Tag duty text only, using transparent rules as a first pass. Split a unit's weight equally when several phase rules fire. Units with no match stay unresolved. The denominator is diagnostic duty units, not all units, ads or people. Of the 1,634 Form Energy duty units, 1,074 were diagnostic. Among them, Sustain was about 22% and Check about 17%. These are prompts for review, not validated rankings of how people work. HubSpot's template coverage is lower; avoid reading the cross-employer gaps as substantive before comparing parser performance and occupation mix.

![Selected tools by employer, with ad counts and denominators](figures/named-tools.svg)

**Advertised technologies.** Count each posting at most once per named tool. Keep context counts for duties, qualifications, preferred experience and explicit stack sections; the same ad can contribute to several contexts, and two listed alternatives do not imply two requirements. A mention in a duty section can still refer to a customer or product and needs review. Rates use usable descriptions, including ads where the parser found no section. Treat these as lower-bound detections under this codebook, not exhaustive rates.

- **Form Energy:** 11 ads named SolidWorks, 10 MATLAB, and five Rockwell Studio 5000. One named Microsoft Copilot as preferred experience. It does not establish deployment.
- **HubSpot:** five ads named Claude (two in duties and three in qualifications), and three named ChatGPT (all qualifications in this scan). Some asked for fluency with any of several tools, rather than one named product.
- **Cloudflare:** 116 ads named Python, 91 Salesforce and 66 Terraform. OpenCode appeared in nine ads and Claude in three; some mentions refer to alternatives. Ten ads had any named AI detection. Repeated culture text describing AI is not a company-wide adoption measure.

The [aggregates](figures/pilot-results.json) also show reported departments, workplace modes, department-by-tool counts for departments with at least ten usable descriptions, and exploratory AI activity candidates (build, integrate, evaluate/govern, use). The latter are intentionally not charted: generic AI wording and adjacent verbs can mislabel the work. The 802 postings are deduplicated only on board/posting ID; identical roles with different IDs can remain. Department names are as reported, not harmonized across employers. Tool aliases are bounded; ambiguous unqualified names such as Copilot, Go and R are not treated as products or languages by default. Some tools will be missed.

## Reproduce

Run from the repository root (Python 3.11+; no third-party packages):

```sh
python3 -m pipeline.ai_jobs_map.company_work_shape \
  --cohort docs/company-work-shape/cohort.json \
  --postings /path/to/open-postings-2026-11-11.jsonl \
  --descriptions /path/to/descriptions-2026-11-11 \
  --out /path/to/results
python3 -m unittest pipeline.ai_jobs_map.tests.test_company_work_shape
```

The raw inputs and ad descriptions are not in Git. The JSON records snapshot and compressed-cache SHA-256 digests and capture dates. The code produces only aggregates and charts. This is a standalone pilot; it does not alter the existing research build or the running site.

## What to build next

1. **Validate the signals.** Sample across companies, departments, detected and undetected ads, and hiring templates. Have reviewers independently label duties, phase, named tool, employer/role scope, required versus preferred versus alternative, and AI activity; report agreement and misses. Keep private source spans keyed to ad IDs and show only release-safe aggregate evidence publicly.
2. **Extend the employer profile.** Add reviewed team-by-phase results and richer tool contexts. Help a job seeker distinguish “this role says it uses the tool,” “the employer asks for prior experience,” and “this line lists one option.” Keep advertised location and verified operating sites separate.
3. **Compare like with like over time.** Collect comparable dated descriptions and review coverage before charting trends; report new ads versus the live inventory, reposts, and uncertainty. Show role-family strata or an occupation-mix benchmark adapted from the paper as a separate, modeled comparison. Changes in ad language or role mix are not changes in workforce activity.

[Independent Claude Code methods prompt](claude-code-prompt.md) · [Organization schema and independent design archive](../organization-schema/README.md)

[Phase measurement check](measurement-review.md) compares ad presence, ad-normalized share and the original pooled share on the same snapshot.
