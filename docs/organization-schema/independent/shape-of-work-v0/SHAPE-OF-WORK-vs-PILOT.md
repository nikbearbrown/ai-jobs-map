# Shape of Work: frozen proposal vs. the November 11 pilot

**What this comparison rests on.** My proposal (`shape-of-work-v0/`, frozen 2026-11-28 22:13 UTC) against the pilot. For the pilot I could read only two things:

- your message: three companies; 802 ads, 794 with usable descriptions; the two charts; the headline numbers
- `docs/company-work-shape/claude-code-prompt.md`, which is the same brief you sent me

GitHub serves the two SVGs through a viewer my fetch tool cannot open, and it blocks the folder listing. So I have not seen the figures, the code, the tests or any per-company tables. Every pilot-side statement below comes from your message. Where I say "unknown," the answer is probably in files I couldn't open.

**One disclosure:** your message named Form Energy, HubSpot and Cloudflare before I wrote anything. My pilot design (hardware, go-to-market software, infrastructure) mirrors that mix, so it is not independent confirmation of your choice.

## Where the two agree

| Choice | Pilot (from your message) | Proposal |
|---|---|---|
| Unit for tools | Ads naming a tool ("SolidWorks in 11 ads") | Once per tool per deduplicated posting |
| Duties vs qualifications | "Claude in five ads, two in duties and three in qualifications" | Every tool count split into in-duties and in-qualifications |
| Alternatives | Called out as a caveat: recruiting signals, not company-wide use | Alternatives drawn hatched and counted for their interchangeable group |
| Usable-description gate | 794 of 802 usable, reported | Ads without usable text counted and shown, kept out of every share denominator |
| No raw ad text | None committed | Spans into a private snapshot by hash; public trace shows facts and links only |
| Reproducibility | Charts reproduce byte-for-byte | A release is blocked if any published count fails to rebuild from the evidence list |
| Scale | About 267 ads per company, one snapshot | Up to 300 per company, one snapshot plus a second for diff mechanics |

## Where they disagree

**1. Phase denominator.**

- **The pilot:** reports phases as shares of "the duty units the rules could classify," e.g. Form Energy Sustain about 22% and Check about 17%. That is the pooled clause share, the manuscript's D_q/ΣD_j.
- **My proposal:** leads with ad presence (ads with ≥1 duty in the phase ÷ ads with classifiable duties). Ad-normalized clause share is the "emphasis" view, and pooled clause share appears only as a sensitivity.
- **Why it matters:** pooled shares let a long, repeated template dominate, and they move with how lines are split. In my worked example the three measures give different pictures of the same three ads.
- **What I'd do:** keep the pilot's pooled share as the sensitivity, and add the other two from the same annotations. If Form Energy's ranking of Sustain and Check survives all three, say so. If it doesn't, the 22% says more about template length than about the work.

**2. What the phase chart shows around the share.** Unknown whether the pilot shows how many duty units were classifiable, how many were left unclassified, and why. In my design that line sits under every phase chart: observed, classified, no-phase, abstained. A 22% of 40% classifiable is not a 22% of 90%.

**3. Tool denominators and contexts.**

- **What's missing:** the headline counts (11, 5, 9) have no denominator in your message. I'd report "n of N usable ads in that team."
- **Own product, customer tech, partnerships:** before any of the three headlines is published, each mention needs one of the excluded contexts ruled out:
  - **Own product or customer tech:** HubSpot is a CRM vendor, so "HubSpot" inside HubSpot ads is its own product, not a tool it asks people to use. Mentions of customers' stacks are customer tech.
  - **Partnership or product marketing:** a tool named in nine Cloudflare ads could be something the company integrates with, supports for customers, or promotes, rather than a tool the role uses.
- **Cheapest fix:** hand-review the 25 ads behind the three headlines, which takes under an hour, and record the context of each.

**4. AI work types.** The message describes a named-tools chart but no chart of AI work by type. My third chart separates build, integrate, evaluate/govern and use-for-work, keeps generic "AI" wording apart, and excludes marketing, hiring-process disclosures and benefit lines. If the pilot has this, the brief's requirement is covered. If not, it is the main gap.

**5. Role mix.** Unknown whether the pilot facets by team. Three companies with very different hiring mixes, shown side by side, will differ mostly because of that mix. I'd add the family mix next to each company, plus within-family facets, before anyone compares the three.

**6. Validation.** The message doesn't mention reviewer agreement. Phase coding by rules or models needs a double-coded human holdout (I proposed 300 clauses) before a phase chart goes public. Agreement between models doesn't count.

## What I'd combine for the first release

1. **Keep the pilot's code path and byte-for-byte reproduction.** Store its output in the `clause_annotation` shape: one record per clause, with snapshot pointer, span, phase with weight and certainty, tool mentions with context and requirement level, AI work type, and review status. Mapping its current fields onto that shape is mechanical once I can see them.
2. **Compute all three phase measures from the same annotations.** Publish ad presence as the headline, emphasis as the toggle, and the pooled share in the methods.
3. **Run the alias rules and the hand review of the headline ads** before republishing the tool chart. Keep the rejected-lookalike log.
4. **Add the AI-work-type chart** (my Chart 3) and the role-family facets.
5. **Collect one more snapshot,** four weeks after November 11, to exercise reposts, closures and the diff strip. Report it as mechanics, not a trend.

## What I could not compare

- the pilot's phase rules and cue lists
- its clause segmenter
- its tool list and alias handling for Go, R, Copilot and Excel
- whether it counts a tool once per ad when the tool appears in both duties and qualifications
- its chart labels and minimum-evidence rules

To close the gap, paste the `/blob/` links to the pilot's README, rules file and output tables, or upload the folder. I'll then fill in this comparison without changing the frozen proposal.
