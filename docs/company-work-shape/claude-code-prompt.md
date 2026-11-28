We're building the Humanitarians AI Jobs Map as a map of organizations that have work. One employer profile can have multiple independently verified operating sites. For this assignment, design the “Shape of Work for a Company” panel: what the company's own job board tells a job seeker about the work it is recruiting for, which tools it asks people to use, and what kinds of AI work it advertises.

Read:
- https://github.com/nikbearbrown/a-new-shape-for-work/blob/main/paper/manuscript.md (especially Methods and the figures)
- https://github.com/nikbearbrown/the-juniors-curve-employer-demand
- https://github.com/nikbearbrown/ai-jobs-map/tree/paper/dataset-author-review (organization schema and data inventory)
- https://github.com/nikbearbrown/ai-jobs (collector, board IDs, dated snapshots)

Propose your own approach before looking at any pilot results. Use the six phases from the paper: Understand, Plan, Produce, Check, Sustain, Coordinate. Show how to classify a responsibility clause and how to handle clauses that fit no phase or several. A bare tool name does not identify a phase. Compare clause-based and ad-based denominators. Suggest an occupation-mix baseline for later comparison, clearly labeled as a modeled benchmark, not observed company work.

Design a taxonomy for named technology (languages, cloud, data, operations, design, business tools and AI tools). For AI separate building AI, integrating it into products or workflows, evaluating or governing it, and using it to do another job. Distinguish named tools such as Claude, ChatGPT or GitHub Copilot from generic “AI” wording; required versus preferred experience; stated use in the role versus experience with a tool, customer tech, product marketing, interchangeable alternatives, and boilerplate. Handle ambiguous names such as Go, R, Copilot, and Excel/excel. Give 8 short fictional examples with expected labels and abstentions.

Propose an annotation record tied to a deduplicated posting, source/date, evidence span or private snapshot pointer, tool aliases, role family, phase, certainty and review status. Explain how to count a posting once per tool or phase, handle reposts and missing descriptions, and review false positives and false negatives. Suggest how to compare companies after accounting for role mix and which time series are defensible.

Recommend three first-release charts and mock up one employer profile using clearly fictional counts. For each chart specify source fields, exact numerator and denominator, labels, minimum evidence, and what not to infer. Cover which tools show up with which teams and tasks, what changes across snapshots, and how someone can trace an aggregate to its evidence. End with the smallest useful pilot and the top failure modes. Use public repo artifacts or synthetic examples only; don't push, publish raw ad text, or change the live map.
