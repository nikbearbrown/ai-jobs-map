"""Pinned local ATS snapshot + description cache -> aggregate employer pilot (stdlib)."""

import argparse
from collections import Counter
import gzip
import hashlib
from html import escape
import json
from pathlib import Path
import re

PHASES = {
    "Understand": r"analy[sz]e|investigate|diagnose|research|identify|assess|gather|understand",
    "Plan": r"plan|design|architect|define|prioriti[sz]e|specify|scope",
    "Produce": r"build|implement|develop|deliver|create|write|manufacture|assemble|generate|execute",
    "Check": r"test|validate|verify|inspect|audit|review|evaluate|benchmark|measure",
    "Sustain": r"maintain|monitor|operate|troubleshoot|repair|resolve|support|debug",
    "Coordinate": r"coordinate|collaborate|partner|communicate|align|mentor|facilitate|liaise",
}
PHASE_RX = {k: re.compile(r"\b(?:" + v + r")\b", re.I) for k, v in PHASES.items()}
TOOLS = {
    "Python": ("language", r"Python"),
    "SQL": ("language", r"SQL"),
    "TypeScript": ("language", r"TypeScript"),
    "Rust": ("language", r"Rust"),
    "JavaScript": ("language", r"JavaScript"),
    "AWS": ("cloud", r"AWS|Amazon Web Services"),
    "Azure": ("cloud", r"(?:Microsoft )?Azure"),
    "Google Cloud": ("cloud", r"Google Cloud(?: Platform)?|GCP"),
    "Kubernetes": ("operations", r"Kubernetes|K8s"),
    "Terraform": ("operations", r"Terraform"),
    "Salesforce": ("business", r"Salesforce"),
    "Microsoft Excel": ("business", r"(?-i:Excel)|Microsoft Excel"),
    "SolidWorks": ("engineering", r"SolidWorks"),
    "AutoCAD": ("engineering", r"AutoCAD"),
    "Siemens TIA Portal": ("engineering", r"Siemens TIA Portal"),
    "Rockwell Studio 5000": ("engineering", r"Rockwell Studio 5000|Studio 5000"),
    "Oracle ERP": ("business", r"Oracle ERP"),
    "Slack": ("business", r"Slack"),
    "LinkedIn Sales Navigator": ("business", r"LinkedIn Sales Navigator"),
    "Jira": ("operations", r"Jira"),
    "MATLAB": ("engineering", r"MATLAB"),
    "Figma": ("design", r"Figma"),
    "Tableau": ("data", r"Tableau"),
    "Snowflake": ("data", r"(?-i:Snowflake)"),
    "ChatGPT": ("ai", r"ChatGPT"),
    "Claude": ("ai", r"(?-i:Claude)(?: Code)?"),
    "GitHub Copilot": ("ai", r"GitHub Copilot"),
    "Microsoft Copilot": ("ai", r"Microsoft(?: 365)? Copilot|Copilot for Microsoft 365"),
    "Gemini": ("ai", r"Google Gemini|Gemini (?:API|CLI|models?)"),
    "OpenCode": ("ai", r"(?-i:OpenCode)"),
    "Cursor": ("ai", r"Cursor (?:IDE|editor|AI)|(?-i:Cursor)(?=\s*(?:[,/]|$))"),
    "OpenAI API": ("ai", r"OpenAI (?:API|SDK)|Azure OpenAI"),
}
TOOL_RX = {name: re.compile(r"(?<![\w-])(?:" + x[1] + r")(?![\w-])", re.I) for name, x in TOOLS.items()}
HEAD = {
    "duties": r"(?:key |core |primary |essential |job |role )?(?:duties|responsibilities)(?: include)?|what you(?:'ll| will) (?:do(?: as .*)?|be doing)|in this role,? you will(?: get to)?|your impact",
    "requirements": r"(?:minimum |required |basic |key |role )?(?:qualifications|requirements)|what (?:you(?:'ll| will) bring(?: to the role)?|we(?:'re| are) looking for)|skills and experience|what are the role requirements|in this role,? you will need to|we(?:'re| are) looking for people who|top performers .* usually have|who excels in this role",
    "preferred": r"(?:strongly )?preferred(?: (?:skills|qualifications|experience).*)?|(?:examples of )?desirable skills.*|nice[ -]to[ -]have(?: skills)?|bonus points|things we love",
    "explicit_stack": r"tools we use(?: \(and you'll learn\))?|our (?:technology|tech) stack",
    "outside": r"about .*|(?:compensation|benefits|pay (?:and|&) benefits|perks|equity|location|available locations|what makes .* special|where you(?:'ll| will) work|what success looks like.*|how to apply|equal opportunity.*)",
}
BOILER = re.compile(r"equal (?:employment )?opportunit|reasonable accommodation|privacy notice|applicant privacy|recruitment scam|our culture is built|we value candidates who have the instinct", re.I)
AI_TERM = r"(?:\bAI\b|artificial intelligence|machine learning|\bLLMs?\b|generative AI|foundation models?|AI[- ](?:enabled|assisted))"
AI_TASK = {
    "build": r"(?:build|develop|train|fine[- ]tun)\w*\b[^.;]{0,55}(?:models?|AI systems?|LLMs?)",
    "integrate": r"(?:integrat|embed|deploy)\w*\b[^.;]{0,55}" + AI_TERM,
    "evaluate-govern": r"(?:evaluat|benchmark|monitor|audit|govern|test)\w*\b[^.;]{0,55}" + AI_TERM,
    "use": r"(?:us(?:e|ing)|leverag\w*|apply)\b[^.;]{0,40}" + AI_TERM,
}


def records(path):
    op = gzip.open if path.suffix == ".gz" else open
    with op(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            yield json.loads(line)


def sections(blocks):
    context = "outside"
    for block in blocks:
        for line in block.splitlines():
            line = line.strip(" \t•")
            line = line.replace("’", "'")
            for label, rx in HEAD.items():
                if len(line) < 65 and re.fullmatch(r"(?:" + rx + r")[:? ]*", line, re.I):
                    context = label
                    break
            else:
                if line and context != "outside" and not BOILER.search(line):
                    inline = re.match(r"^(?:nice to have|preferred|bonus)\s*:\s*", line, re.I)
                    yield ("preferred" if inline else context), line


def classify(blocks):
    result = {"duties": 0, "scoped": False, "diagnostic": 0, "unresolved": 0,
              "multi": 0, "phases": Counter(), "tools": set(), "ai": set()}
    for context, block in sections(blocks):
        result["scoped"] = True
        for name, rx in TOOL_RX.items():
            matched = rx.search(block)
            if name == "Gemini" and not matched and re.search(r"\bGemini\b", block):
                matched = re.search(r"\b(?:ChatGPT|Claude|OpenCode|AI tools)\b", block, re.I)
            if matched:
                result["tools"].add((name, context))
        if context != "duties":
            continue
        for unit in re.split(r";\s+|(?<=[.!?])\s+(?=[A-Z])", block):
            unit = unit.strip()
            if len(unit.split()) < 4:
                continue
            result["duties"] += 1
            matches = [phase for phase, rx in PHASE_RX.items() if rx.search(unit)]
            if not matches:
                result["unresolved"] += 1
            else:
                result["diagnostic"] += 1
                result["multi"] += len(matches) > 1
                result["phases"].update({phase: 1 / len(matches) for phase in matches})
            if re.search(AI_TERM, unit, re.I):
                result["ai"].update(k for k, rx in AI_TASK.items() if re.search(rx, unit, re.I))
    return result


def aggregate(rows, descriptions):
    phases, tools, contexts, ai, departments, workplace = [Counter() for _ in range(6)]
    tool_departments, usable_departments = Counter(), Counter()
    phase_ads, ad_normalized = Counter(), Counter()
    classifiable_ads = 0
    visible = set()
    usable = scoped = duties = diagnostic = multi = unresolved = 0
    for key, row in sorted(rows.items()):
        departments[row.get("department") or "Unstated"] += 1
        workplace[row.get("workplace") or "Unstated"] += 1
        capture = descriptions.get(key)
        if not capture or capture["state"] != "live":
            continue
        blocks = capture.get("blocks") or []
        if sum(len(b.split()) for b in blocks) < 30:
            continue
        usable += 1
        department = row.get("department") or "Unstated"
        usable_departments[department] += 1
        a = classify(blocks)
        scoped += a["scoped"]
        duties += a["duties"]
        diagnostic += a["diagnostic"]
        multi += a["multi"]
        unresolved += a["unresolved"]
        phases.update(a["phases"])
        if a["diagnostic"]:
            classifiable_ads += 1
            phase_ads.update(a["phases"].keys())
            ad_normalized.update({p: w / a["diagnostic"] for p, w in a["phases"].items()})
        for name in {name for name, _ in a["tools"]}:
            tools[name] += 1
            tool_departments[name, department] += 1
        contexts.update(a["tools"])
        ai.update(a["ai"])
        if any(TOOLS[name][0] == "ai" for name, _ in a["tools"]):
            visible.add(key)
    return {
        "postings_observed": len(rows), "usable_descriptions": usable,
        "postings_with_detected_sections": scoped, "duty_units": duties,
        "diagnostic_units": diagnostic, "unresolved_units": unresolved,
        "multi_phase_units": multi, "phase_equivalents": {k: round(phases[k], 3) for k in PHASES},
        "phase_by_ad": {
            "ads_with_classifiable_duties": classifiable_ads,
            "ads_with_phase": {p: phase_ads[p] for p in PHASES},
            "ad_normalized_share": {
                p: round(ad_normalized[p] / classifiable_ads, 6) if classifiable_ads else None
                for p in PHASES
            },
        },
        "named_ai_postings": len(visible),
        "tool_mentions": {k: {"category": TOOLS[k][0], "postings": n,
            "by_section": {ctx: contexts[k, ctx] for ctx in ("duties", "requirements", "preferred", "explicit_stack")}}
            for k, n in sorted(tools.items(), key=lambda p: (-p[1], p[0]))},
        "tools_by_department": {
            dept: {"usable_descriptions": dn, "tool_postings": {
                tool: tool_departments[tool, dept] for tool in sorted(tools)
                if tool_departments[tool, dept]}}
            for dept, dn in sorted(usable_departments.items()) if dn >= 10 and dept != "Unstated"
        },
        "ai_activity_candidates": dict(sorted(ai.items())),
        "workplace_as_reported": dict(sorted(workplace.items())),
        "departments_as_reported_top": dict(departments.most_common(10)),
    }


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def run(roster, postings, cache):
    companies = json.loads(roster.read_text())
    prefixes = {f"{r['provider']}:{r['board']}": r for r in companies}
    if len(prefixes) != len(companies):
        raise ValueError("Board assigned to more than one organization")
    boards = {k: {} for k in prefixes}
    for row in records(postings):
        key = row["id"]
        prefix = key.rsplit(":", 1)[0]
        if prefix in boards:
            if key in boards[prefix] and row != boards[prefix][key]:
                raise ValueError("Conflicting snapshot records for a posting ID")
            boards[prefix][key] = row
    results = []
    for prefix, company in prefixes.items():
        basename = prefix.replace(":", "__")
        archive = cache / f"{basename}.jsonl.gz"
        meta = json.loads((cache / f"{basename}.meta.json").read_text())
        if meta.get("http") != 200 or f"{meta['provider']}:{meta['board']}" != prefix:
            raise ValueError("Description capture metadata does not match the board")
        indexed = {}
        for row in records(archive):
            key = row["id"]
            if key.rsplit(":", 1)[0] != prefix or key in indexed:
                raise ValueError("Wrong board or duplicate capture record")
            indexed[key] = row
        results.append({"name": company["name"], "id": company["organization_id"],
                        "description_capture_at": meta["fetched_at"],
                        "description_capture_sha256": digest(archive),
                        **aggregate(boards[prefix], indexed)})
    return {"version": "0.2", "postings_snapshot": postings.name,
            "postings_snapshot_sha256": digest(postings), "organizations": results}


def chart(report, out, kind):
    rows = report["organizations"]
    palette = ("#215691", "#ad4c31", "#2e7256")
    phases = kind == "phase-profile"
    labels = list(PHASES) if phases else ["Python", "SQL", "AWS", "Salesforce", "SolidWorks", "ChatGPT", "Claude", "Gemini", "OpenCode", "GitHub Copilot", "Microsoft Copilot"]
    title = "Advertised duties across six work phases" if phases else "Selected named tools in recognized job-ad sections"
    subtitle = ("Share of diagnostic duty units; multiple phases split one unit." if phases else
                "Share of usable descriptions; tool mentions are not verified adoption.")
    height = 145 + len(labels) * 68
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" role="img" aria-labelledby="title desc">',
           f'<title id="title">{title}</title><desc id="desc">{subtitle} See the adjacent pilot JSON for exact values.</desc>',
           '<rect width="100%" height="100%" fill="#fff"/>',
           f'<text x="24" y="36" font-size="24" font-weight="bold">{title}</text>',
           f'<text x="24" y="64" font-size="14">{subtitle}</text>']
    ma = 1
    vals = []
    for label in labels:
        v = []
        for row in rows:
            if phases:
                n, den = row["phase_equivalents"][label], row["diagnostic_units"]
            else:
                n, den = row["tool_mentions"].get(label, {}).get("postings", 0), row["usable_descriptions"]
            share = 100 * n / den if den else 0
            ma = max(share, ma)
            v.append((n, den, share))
        vals.append(v)
    for idx, row in enumerate(rows):
        svg.append(f'<text x="{24+260*idx}" y="94" fill="{palette[idx]}">{escape(row["name"])}</text>')
    for y0, label, v in zip(range(120, height, 68), labels, vals):
        svg.append(f'<text x="24" y="{y0+20}" font-size="14">{label}</text>')
        for idx, (n, den, share) in enumerate(v):
            y = y0 + 16 * idx
            width = 510 * share / ma
            if width:
                svg.append(f'<rect x="185" y="{y}" width="{width:.2f}" height="11" fill="{palette[idx]}"/>')
            value = f"{share:.1f}% ({n:g}/{den})" if den else "not measured"
            svg.append(f'<text x="{190+width:.2f}" y="{y+10}" font-size="11">{value}</text>')
    svg.append('</svg>')
    svg[0] = svg[0].replace('role="img"', 'font-family="system-ui, sans-serif" role="img"')
    out.write_text("\n".join(svg) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cohort", type=Path, required=True)
    p.add_argument("--postings", type=Path, required=True)
    p.add_argument("--descriptions", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    r = run(a.cohort, a.postings, a.descriptions)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "pilot-results.json").write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n")
    for kind in ("phase-profile", "named-tools"):
        chart(r, a.out / f"{kind}.svg", kind)


if __name__ == "__main__":
    main()
