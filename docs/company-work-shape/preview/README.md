# Shape of the company: research preview

[Open the interactive prototype file](index.html). On GitHub, choose **Download raw file**, then open the downloaded `index.html` in a browser. It runs offline and has no dependencies. This preview is not deployed to the Jobs Map.

## What job boards show

![Form Energy's observed November 11 phase profile, based on 204 classifiable ads](form-energy-overview.svg)

Choose **Form Energy**, **HubSpot**, or **Cloudflare**. Each profile shows observed postings by reported department, classifiable coverage, the six work phases, and tools named in postings. Switch departments in the tools panel; the phase data remain company-wide. HubSpot illustrates the low-coverage state: only 49 of 121 readable ads yielded classifiable duties, so the headline bars are withheld and the methods table remains available. The kinds-of-AI-work panel is explicitly awaiting human review.

## What has already changed: the number of ads on each board

![Observed open posting counts from the three employer boards, November 7 to 28](observed-board-counts.svg)

| Weekly snapshot | Form Energy | HubSpot | Cloudflare |
| --- | ---: | ---: | ---: |
| [November 7](https://github.com/nikbearbrown/ai-jobs/blob/bf8b496e8334906429126be83e0e8e5c98af690c/data/jobs/2026-11-07/boards.json) | 205 | 122 | 464 |
| [November 14](https://github.com/nikbearbrown/ai-jobs/blob/c5ae206952f0ca35de04a80d8ceac2b9a27376e3/data/jobs/2026-11-14/boards.json) | 210 | 147 | 479 |
| [November 21](https://github.com/nikbearbrown/ai-jobs/blob/948bf345839789517a85f1f92884e3bb5d8e2ed6/data/jobs/2026-11-21/boards.json) | 211 | 141 | 503 |
| [November 28](https://github.com/nikbearbrown/ai-jobs/blob/77ef69b7c2d43c1a0b80efde96d6425bd3a44143/data/jobs/2026-11-28/boards.json) | 211 | 141 | 532 |

These are successful reads of the same three boards, not measures of new postings, hires, or shifts in duties. The [receipt extracts](board-receipts.json) contain aggregate counts and pinned source references.

## How a company’s advertised work can change

![Entirely fictional four-week example comparing raw and fixed-role-mix Check shares](fictional-trend.svg)

The HTML includes a selectable six-phase trend, a prior-window change, a raw versus fixed-role-mix comparison, and a table for postings, coverage, and tool mentions. These are **fictional examples**, separate from real company data. There is only one annotated snapshot per company; no actual duty or tool trend is reported.

The proposed release rule is two comparable weekly windows for a change, four consecutive comparable windows for a trend. Use consistent board coverage, posting population, capture window and annotation methods, with reviewed labels and coverage in every window. Publish open inventory and new-ad series separately. Where stable role strata overlap, show raw and reference-mix shares; mark insufficient strata and gaps rather than filling them. Longitudinal changes concern recruiting signals, not the current workforce or AI deployment.

## Reproduce and test

From the repository root:

```sh
python3 docs/company-work-shape/preview/build_preview.py
python3 -m unittest discover -s docs/company-work-shape/preview -p 'test_*.py'
```

Inputs: [published aggregates](../figures/pilot-results.json) and [source manifest](../cohort.json). See the [measurement review](../measurement-review.md) for the three phase measures and [pilot methods](../README.md) for the snapshot, annotation and publication limits.
