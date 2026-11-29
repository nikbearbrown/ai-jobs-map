# Shape of the company: research preview

[Open the interactive prototype file](index.html). On GitHub, choose **Download raw file**, then open the downloaded `index.html` in a browser. It runs offline and has no dependencies. This preview is not deployed to the Jobs Map.

## One-company walkthrough: Google / Alphabet

**Google / Alphabet is selected when the interactive preview opens.** Start with four selected Google Careers examples of advertised activities, AI relationships, named technologies, work phases and candidate facets. Scroll down for Alphabet’s actual operations, spending, cash flow and financing. The jobs evidence covers selected Google Careers listings; the SEC statements cover the consolidated parent. The figures do not attach costs to individual teams or jobs.

![Four Google Careers examples by AI relationship, phase and candidate facet](google-advertised-work.svg)

**What it shows:** DeepMind advertises evaluating Gemini and Google Cloud advertises selling and demonstrating AI capabilities. The data-center and YouTube examples highlight maintenance and policy oversight. These are examples, not a measurement of company-wide prevalence or changes in hiring. [Posting sources and annotated examples](google-careers-examples.json).

## What the comparison job boards show

![Form Energy's observed November 11 phase profile, based on 204 classifiable ads](form-energy-overview.svg)

**What it shows:** Produce appeared in 176 of 204 classifiable Form Energy ads, more than any other phase.

Choose **Form Energy**, **HubSpot**, or **Cloudflare**. Each profile shows observed postings by reported department, classifiable coverage, the six work phases, and tools named in postings. Switch departments in the tools panel; the phase data remain company-wide. HubSpot illustrates the low-coverage state: only 49 of 121 readable ads yielded classifiable duties, so the headline bars are withheld and the methods table remains available. Aggregate AI-activity counts are awaiting human review. A later Cloudflare ad illustrates explicit role-level usage separately from the pilot counts.

## What has already changed: the number of ads on each board

![Observed open posting counts from the three employer boards, November 7 to 28](observed-board-counts.svg)

**What it shows:** Cloudflare rose from 464 to 532 open ads; Form Energy barely changed (205 to 211); HubSpot rose from 122 to 141 after peaking at 147.

| Weekly snapshot | Form Energy | HubSpot | Cloudflare |
| --- | ---: | ---: | ---: |
| [November 7](https://github.com/nikbearbrown/ai-jobs/blob/bf8b496e8334906429126be83e0e8e5c98af690c/data/jobs/2026-11-07/boards.json) | 205 | 122 | 464 |
| [November 14](https://github.com/nikbearbrown/ai-jobs/blob/c5ae206952f0ca35de04a80d8ceac2b9a27376e3/data/jobs/2026-11-14/boards.json) | 210 | 147 | 479 |
| [November 21](https://github.com/nikbearbrown/ai-jobs/blob/948bf345839789517a85f1f92884e3bb5d8e2ed6/data/jobs/2026-11-21/boards.json) | 211 | 141 | 503 |
| [November 28](https://github.com/nikbearbrown/ai-jobs/blob/77ef69b7c2d43c1a0b80efde96d6425bd3a44143/data/jobs/2026-11-28/boards.json) | 211 | 141 | 532 |

These are successful reads of the same three boards, not measures of new postings, hires, or shifts in duties. The [receipt extracts](board-receipts.json) contain aggregate counts and pinned source references.

## How a company’s advertised work can change

![Entirely fictional four-week example comparing raw and fixed-role-mix Check shares](fictional-trend.svg)

**What it shows:** In the fictional example, Check rose by 22.5 percentage points before adjusting for role mix and by 15 points with the role mix held fixed.

The HTML includes a selectable six-phase trend, a prior-window change, a raw versus fixed-role-mix comparison, and a table for postings, coverage, and tool mentions. These are **fictional examples**, separate from real company data. There is only one annotated snapshot per company; no actual duty or tool trend is reported.

The proposed release rule is two comparable weekly windows for a change, four consecutive comparable windows for a trend. Use consistent board coverage, posting population, capture window and annotation methods, with reviewed labels and coverage in every window. Publish open inventory and new-ad series separately. Where stable role strata overlap, show raw and reference-mix shares; mark insufficient strata and gaps rather than filling them. Longitudinal changes concern recruiting signals, not the current workforce or AI deployment.

## What the company does and where money goes

Choose **Cloudflare** for a comparison: AI activity evidence, tools and work phases first, then business activities and SEC-reported financials. Its 10-Q identifies one reportable operating segment, so the preview does not carve reported revenue into invented product totals. The signed revenue bridge shows an operating loss. The cash bridge separately reconciles operating cash to issuer-defined free cash flow.

![Cloudflare’s Q3 2026 revenue and expense bridge](cloudflare-revenue.svg)

**What it shows:** Cloudflare’s costs and expenses exceeded revenue, leaving a $67.926 million operating loss.

Choose **Google / Alphabet** to see reported business segments, a revenue Sankey, a profit-to-cash waterfall, and an eight-quarter stacked area chart of the spending mix. A separate chart compares reported R&D expense with cash capital purchases. The Google examples are not included in the three-employer quantitative pilot. Form Energy and HubSpot retain their job-board profiles, with the filing layer explicitly unavailable in this prototype.

![Alphabet’s Q3 2026 revenue Sankey](alphabet-revenue.svg)

**What it shows:** Cost of revenues was Alphabet’s largest expense, at $51.419 billion; operating profit was $40.576 billion.

![Alphabet’s Q3 2026 profit-to-cash waterfall](alphabet-cash.svg)

**What it shows:** Operating cash exceeded reported net income, but property and equipment purchases exceeded operating cash, leaving negative $9.065 billion of free cash flow.

![Alphabet’s eight-quarter spending mix and operating margin](alphabet-expense-mix.svg)

**What it shows:** R&D rose from 13.6% to 16.2% of revenue between Q4 2024 and Q3 2026; operating margin ended near where it started (32.1% to 31.8%).

![Alphabet’s resource allocation: reported expenses, cash uses, and workforce measures](alphabet-allocation.svg)

**What it shows:** From Q3 2025 to Q3 2026, Alphabet’s property and equipment purchases rose from $24.0B to $51.4B, while cash buybacks went from $11.5B to zero. Stock-based compensation and headcount are shown separately. Neither establishes total payroll.

The financial figures use the same palette throughout: steel gray for revenue, terracotta for expenses and capital outflows, green for positive results, crimson for losses and negative cash results, and striped gray for cash-flow reconciliation adjustments. Each financial figure contains its own labeled swatches, limited to the colors or patterns it uses. Signed values and direct labels also carry the meaning without color.

The page includes exact-value tables and primary source links. The six job-ad work phases and seven facets are separate annotations. There is no company-level facet distribution yet. Filings do not trace expenses to postings, departments, or AI deployment. See [the source inputs](financials.json) and [the illustrated manuscript](../../../paper/dataset-manuscript.md#7-financial-disclosures-and-business-activities).

## Reproduce and test

From the repository root:

```sh
python3 docs/company-work-shape/preview/build_preview.py
python3 -m unittest discover -s docs/company-work-shape/preview -p 'test_*.py'
```

Inputs: [published aggregates](../figures/pilot-results.json) and [source manifest](../cohort.json). See the [measurement review](../measurement-review.md) for the three phase measures and [pilot methods](../README.md) for the snapshot, annotation and publication limits.
