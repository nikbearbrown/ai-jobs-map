#!/usr/bin/env python3
"""Shape of Work proposal v0: checks for the clause schema, the tool registry and the eight examples.

    python3 -I tools/sow_check.py            # run everything
    python3 -I tools/sow_check.py --ajm PATH # path to the organization schema's tools/ajm_check.py

Standard library only. Record shapes are validated with the JSON Schema subset in ajm_check.py
(organization schema v0), so both schemas use one validator.
"""
import copy
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))


def load_ajm(argv):
    candidates = []
    if "--ajm" in argv:
        candidates.append(argv[argv.index("--ajm") + 1])
    candidates += [os.path.join(ROOT, "..", "independent-v0", "tools", "ajm_check.py"),
                   os.path.join(ROOT, "..", "organization-schema", "independent", "tools", "ajm_check.py")]
    for c in candidates:
        if os.path.exists(c):
            spec = importlib.util.spec_from_file_location("ajm_check", c)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
    raise SystemExit("ajm_check.py not found; pass --ajm PATH")


# ============================================================ alias matcher
SENT_END = re.compile(r"[.;:!?]")
CODE_CUES = {"code", "ide", "github", "vs", "developer", "developers", "pull", "commit", "repository", "engineering"}
OFFICE_CUES = {"teams", "outlook", "word", "excel", "powerpoint", "office", "microsoft", "sharepoint"}
GO_NEXT = {"code", "services", "service", "backend", "microservices", "programming"}
R_NEXT = {"programming", "language"}
EXCEL_VERB_NEXT = {"at", "in", "as", "when", "under"}
EXCEL_VERB_PREV = {"you", "who", "to", "will", "can", "should", "must"}


def words_around(text, start, end, n=12):
    before = re.findall(r"[A-Za-z0-9]+", text[:start])[-n:]
    after = re.findall(r"[A-Za-z0-9]+", text[end:])[:n]
    return before, after


def segment_bounds(text, start, end):
    left = max([m.end() for m in SENT_END.finditer(text, 0, start)] or [0])
    m = SENT_END.search(text, end)
    return left, (m.start() if m else len(text))


def sentence_initial(text, start):
    return text[:start].strip() == "" or re.search(r"[.!?]\s*$", text[:start]) is not None


class Matcher:
    def __init__(self, registry):
        self.reg = registry
        self.aliases = []  # (alias, case_sensitive, tool_id, rule)
        for t in registry["tools"]:
            for a in t["aliases"]:
                self.aliases.append((a["alias"], a["case_sensitive"], t["tool_id"], a.get("rule")))
        self.aliases.sort(key=lambda x: -len(x[0]))
        self.generic = sorted(registry["generic_ai_terms"], key=len, reverse=True)

    @staticmethod
    def _find(text, alias, case_sensitive):
        pat = r"(?<![A-Za-z0-9])" + re.escape(alias) + r"(?![A-Za-z0-9])"
        return [(m.start(), m.end()) for m in re.finditer(pat, text, 0 if case_sensitive else re.I)]

    def candidates(self, text):
        taken, out = [], []
        for alias, cs, tool, rule in self.aliases:
            for s, e in self._find(text, alias, cs):
                if any(s < te and ts < e for ts, te in taken):
                    continue
                out.append({"start": s, "end": e, "surface": text[s:e], "alias": alias, "tool_id": tool, "rule": rule})
            # every alias of the same surface claims its span once accepted below
        # collapse duplicates where two tools share one alias (Copilot): keep one candidate per span
        seen, uniq = set(), []
        for c in sorted(out, key=lambda c: (c["start"], -(c["end"] - c["start"]))):
            if any(c["start"] < e and s < c["end"] for s, e in seen):
                continue
            seen.add((c["start"], c["end"]))
            uniq.append(c)
        return uniq

    def in_tech_list(self, text, c, cands):
        left, right = segment_bounds(text, c["start"], c["end"])
        others = [o for o in cands if o["tool_id"] != c["tool_id"] and left <= o["start"] < right]  # 'Go/No-Go' is not a list
        if not others:
            return False
        before = text[left:c["start"]].rstrip()
        after = text[c["end"]:right].lstrip()
        adjacent = before.endswith((",", "/")) or re.search(r"\b(or|and)$", before) or after.startswith((",", "/")) \
            or re.match(r"(or|and)\b", after)
        return bool(adjacent)

    def resolve(self, text, c, cands):
        rule, s, e = c["rule"], c["start"], c["end"]
        before, after = words_around(text, s, e)
        nxt = after[0].lower() if after else ""
        prev = before[-1].lower() if before else ""
        if rule is None:
            return ("resolved", c["tool_id"], None)
        if rule == "R-GO":
            if sentence_initial(text, s) or text[e:e + 1] == "-":
                return ("rejected_lookalike", None, rule)
            ok = nxt in GO_NEXT or self.in_tech_list(text, c, cands)
            return ("resolved", c["tool_id"], rule) if ok else ("rejected_lookalike", None, rule)
        if rule == "R-R":
            if text[e:e + 1] == "&":
                return ("rejected_lookalike", None, rule)
            ok = nxt in R_NEXT or self.in_tech_list(text, c, cands)
            return ("resolved", c["tool_id"], rule) if ok else ("rejected_lookalike", None, rule)
        if rule == "R-EXCEL":
            if nxt in EXCEL_VERB_NEXT and (prev in EXCEL_VERB_PREV or sentence_initial(text, s)):
                return ("rejected_lookalike", None, rule)
            return ("resolved", c["tool_id"], rule)
        if rule == "R-COPILOT":
            window = {w.lower() for w in before + after}
            if window & CODE_CUES:
                return ("resolved", "tool_github_copilot", rule)
            if window & OFFICE_CUES:
                return ("resolved", "tool_m365_copilot", rule)
            return ("family_only", "fam_copilot_unspecified", rule)
        if rule == "R-TECHLIST":
            return ("resolved", c["tool_id"], rule) if self.in_tech_list(text, c, cands) else ("rejected_lookalike", None, rule)
        if rule == "R-NOT-PERSON":
            if after and after[0][:1].isupper() and not any(after[0] == a[0] for a in self.aliases):
                return ("rejected_lookalike", None, rule)
            return ("resolved", c["tool_id"], rule)
        raise ValueError(rule)

    def run(self, text):
        cands = self.candidates(text)
        tools, families, rejected = set(), set(), []
        for c in cands:
            res, ident, _ = self.resolve(text, c, cands)
            if res == "resolved":
                tools.add(ident)
            elif res == "family_only":
                families.add(ident)
            else:
                rejected.append(c["surface"])
        generic, taken = [], []
        for g in self.generic:
            cs = g in ("AI", "ML", "LLM", "LLMs", "GenAI", "A.I.")
            for s, e in self._find(text, g, cs):
                if any(s < te and ts < e for ts, te in taken):
                    continue
                taken.append((s, e))
                generic.append((s, text[s:e]))
        return {"tools": sorted(tools), "families": sorted(families), "rejected": sorted(rejected),
                "generic_ai_terms": [g for _, g in sorted(generic)]}


MATCHER_CASES = [
    ("Experience with Kubernetes, Go, and Terraform.", {"tools": ["tool_go", "tool_kubernetes", "tool_terraform"]}),
    ("Our Go/No-Go review happens weekly.", {"tools": [], "rejected": ["Go", "Go"]}),
    ("Help the team go live with the new ERP.", {"tools": []}),
    ("Strong R programming skills.", {"tools": ["tool_r"]}),
    ("Claude Shannon's work on information theory is required reading.", {"tools": [], "rejected": ["Claude"]}),
    ("Use Copilot in VS Code to speed up reviews.", {"tools": ["tool_github_copilot"]}),
    ("Roll out Copilot across Teams and Outlook.", {"tools": ["tool_m365_copilot"]}),
    ("Monitor Airflow and pressure across the cell stack.", {"tools": [], "rejected": ["Airflow"]}),
    ("Build pipelines with Snowflake, Tableau and Airflow.", {"tools": ["tool_airflow", "tool_snowflake", "tool_tableau"]}),
    ("Excel at turning data into decisions.", {"tools": [], "rejected": ["Excel"]}),
    ("Advanced Excel and SQL.", {"tools": ["tool_excel", "tool_sql"]}),
    ("Use Claude Code to triage failing builds.", {"tools": ["tool_claude_code"]}),
]


# ============================================================ cross-record checks
def clause_errors(rec):
    errs = []
    cid = f"{rec['annotation_id']}"
    pc = rec["phase_coding"]
    if pc["status"] == "coded":
        total = sum(p["weight"] for p in pc["phases"])
        if abs(total - 1.0) > 1e-9:
            errs.append(f"{cid}: phase weights sum to {total}, not 1")
        if len(pc["phases"]) > 1 and "multi_phase_reason" not in pc:
            errs.append(f"{cid}: several phases without multi_phase_reason")
    cs, ce = rec["clause"]["span"]["start"], rec["clause"]["span"]["end"]
    if ce <= cs:
        errs.append(f"{cid}: empty clause span")
    groups = {}
    for m in rec["tool_mentions"]:
        if not (cs <= m["span"]["start"] < m["span"]["end"] <= ce):
            errs.append(f"{cid}: tool mention '{m['surface_form']}' lies outside its clause span")
        if m.get("alternative_group"):
            groups.setdefault(m["alternative_group"], []).append(m)
    for g, ms in groups.items():
        if len(ms) != ms[0]["alternatives_in_group"]:
            errs.append(f"{cid}: alternative group {g} has {len(ms)} mentions, says {ms[0]['alternatives_in_group']}")
        if len({m["requirement_level"] for m in ms}) > 1:
            errs.append(f"{cid}: alternative group {g} mixes requirement levels")
    return errs


def check_records(ajm, schema, recs):
    v = ajm.SchemaValidator(schema)
    errs = v.errors({"schema_version": "shape-of-work-v0", "clause_annotations": recs}, schema)
    if errs:
        return ["schema: " + e for e in errs]
    out = []
    for r in recs:
        out += ["cross-record: " + e for e in clause_errors(r)]
    return out


def first(recs, ex_id, idx=0):
    return [r for r in recs if r["snapshot"]["external_id"] == ex_id][idx]


def neg_tests(recs):
    def m(fn):
        r = copy.deepcopy(recs)
        fn(r)
        return r
    return [
        ("duty clause marked not_applicable", m(lambda r: first(r, "fx-1001").update(phase_coding={"status": "not_applicable", "phases": []})), "schema:"),
        ("marketing clause labeled as AI work", m(lambda r: first(r, "fx-1007").update(ai_work={"status": "labeled", "labels": [{"type": "integrate_ai", "certainty": "high"}], "generic_ai_terms": ["AI-powered"]})), "schema:"),
        ("resolved tool mention without a tool id", m(lambda r: first(r, "fx-1004")["tool_mentions"][0].pop("tool_id")), "schema:"),
        ("lookalike that still carries a tool id", m(lambda r: first(r, "fx-1002", 1)["tool_mentions"][1].update(tool_id="tool_r")), "schema:"),
        ("stated use given a requirement level", m(lambda r: first(r, "fx-1003")["tool_mentions"][0].update(requirement_level="required")), "schema:"),
        ("bare Copilot forced to a product with family id kept", m(lambda r: first(r, "fx-1008")["tool_mentions"][0].update(tool_id="tool_github_copilot")), "schema:"),
        ("phase weights that do not sum to 1", m(lambda r: first(r, "fx-1004")["phase_coding"]["phases"].append({"phase": "check", "weight": 0.5, "certainty": "low", "cue": "x"})), "weights sum"),
        ("alternative group with a member missing", m(lambda r: first(r, "fx-1002")["tool_mentions"].pop()), "alternative group"),
    ]


def main(argv):
    ajm = load_ajm(argv)
    schema = json.load(open(os.path.join(ROOT, "schema", "clause-annotation.schema.json"), encoding="utf-8"))
    bad = ajm.check_supported(schema)
    if bad:
        raise SystemExit("unsupported keywords: " + "; ".join(bad))
    registry = json.load(open(os.path.join(ROOT, "registry", "tool-registry.sample.json"), encoding="utf-8"))
    examples = json.load(open(os.path.join(ROOT, "examples", "eight-examples.json"), encoding="utf-8"))["examples"]
    recs = [c for x in examples for c in x["expected"]]
    fails = 0

    print("1. expected labels for the eight examples")
    errs = check_records(ajm, schema, recs)
    print(f"  {'PASS' if not errs else 'FAIL'}  {len(recs)} clause records from {len(examples)} examples")
    for e in errs:
        print("        " + e)
    fails += bool(errs)

    print("\n2. alias matcher on the eight examples (tools, families, rejected lookalikes, generic AI wording)")
    mt = Matcher(registry)
    for x in examples:
        got = mt.run(x["synthetic_text"])
        want = x["matcher_expect"]
        ok = all(sorted(got[k]) == sorted(want[k]) for k in want)
        fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {x['example_id']}: tools={got['tools']} families={got['families']} "
              f"rejected={got['rejected']} generic={got['generic_ai_terms']}")
        if not ok:
            print(f"        expected {want}")

    print("\n3. alias matcher on ambiguous names")
    for text, want in MATCHER_CASES:
        got = mt.run(text)
        ok = all(sorted(got[k]) == sorted(v) for k, v in want.items())
        fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {text!r} -> tools={got['tools']} rejected={got['rejected']}")

    print("\n4. seeded violations (each must be rejected)")
    for name, mutated, expect in neg_tests(recs):
        errs = check_records(ajm, schema, mutated)
        hit = [e for e in errs if expect in e]
        fails += not hit
        print(f"  {'PASS' if hit else 'FAIL'}  {name}")
        print(f"        rejected with: {(hit or errs or ['(accepted)'])[0][:200]}")

    print(f"\n{'all checks passed' if not fails else f'{fails} check(s) failed'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
