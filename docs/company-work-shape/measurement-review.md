# Phase measurement check

[Claude's frozen proposal, code and fixtures](../organization-schema/independent/shape-of-work-v0/README.md) add a clause annotation contract, a versioned alias registry, and three phase measures. We applied the three measures to the **same November 11 snapshot and unchanged pilot classifier**. This isolates the difference due to weighting, not the combined effect of changing the parser and the metric.

| Organization | Ads with a classifiable duty / usable ads | Phase | Ad presence | Ad-normalized share | Pooled duty-unit share |
| --- | ---: | --- | ---: | ---: | ---: |
| Form Energy | 204 / 205 | Check | 101 / 204 (49.5%) | 14.2% | 16.7% |
| | | Sustain | 150 / 204 (73.5%) | 23.4% | 21.8% |
| HubSpot | 49 / 121 | Check | 17 / 49 (34.7%) | 8.7% | 9.2% |
| | | Sustain | 17 / 49 (34.7%) | 7.1% | 8.1% |
| Cloudflare | 437 / 468 | Check | 138 / 437 (31.6%) | 4.4% | 4.8% |
| | | Sustain | 328 / 437 (75.1%) | 17.2% | 17.5% |

- **Ad presence:** share of ads with any classified duty that include the phase at least once. The same ad can include several phases, so the phase percentages do not sum to 100%. An unclassifiable ad is not a negative.
- **Ad-normalized share:** average each ad's share of phase weights, giving each classifiable ad equal weight.
- **Pooled share:** combine all classified duty-unit weights. An ad with more classified units has more influence. The original chart is unchanged; all three measures are in [the aggregate JSON](figures/pilot-results.json).

Form Energy's Sustain-over-Check ordering survives all three measures. HubSpot's Check-over-Sustain ordering becomes a tie in ad presence, and only 49 of 121 usable HubSpot descriptions yielded classifiable duties. This demonstrates metric sensitivity and a coverage limitation, not differences in employee time or a validated ranking across firms.

## What to carry over from the proposal

- Adopt a versioned, reviewed alias registry and annotate tool context before making strong claims. Treat stated use, required experience, preferred experience, alternatives, customer technology and own-product marketing separately. The current pilot counts section membership, which is weaker than clause-level context. Keep the frozen alias implementation separate until checked against both matched and missed examples.
- Use the proposed clause annotation shape as a starting point for a review packet. Keep review evidence grounded in stable offsets into a named, versioned private snapshot. Do not publish raw text. The eight fictional examples check schema and aliases, not performance on live ads.
- Before comparing employers, sample both scoped and unscoped ads across boards and role families, and measure human agreement on the same clauses. Add paired tests for inline vs. standalone responsibility headings and staff training vs. model training. Keep AI-activity counts exploratory until this review.
- For Greenhouse boards, test whether multiple public ads share an underlying job ID if the original source capture provides it. Compare ad- and job-level counts in the same linked, analyzable set; report linkage gaps. Do not use a later API pull to infer historical linkage. Keep the main comparison ad-based because the three boards do not supply equivalent linkage. [Greenhouse Job Board API](https://docs.greenhouse.io/job-board.html#list-jobs)
- Add role-family facets before interpreting differences between employers. An O*NET occupation-mix benchmark can be useful, but display it as modeled and keep it separate from the ad-based measures.
