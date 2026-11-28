#!/usr/bin/env python3
"""AI Jobs Map, independent schema proposal v0: validation and derivation.

Python standard library only, to match the pipeline's rule.

    python3 -I tools/ajm_check.py validate examples/*.json   # schema + cross-record + derived-record checks
    python3 -I tools/ajm_check.py derive IN.json OUT.json    # recompute map_pins, org_month_stats, org_search_summaries
    python3 -I tools/ajm_check.py selftest                   # valid examples pass; seeded violations fail

Three kinds of checks:
  1. Record shape: a subset of JSON Schema 2020-12, implemented below. Unsupported keywords are an error,
     so nothing in the schema is silently ignored.
  2. Cross-record rules the schema cannot express: keys, references, uniqueness, merge chains, cycles,
     site-evidence pointers, count identities.
  3. Derived records: recomputed from the linked records and compared with what is stored.
"""
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
SCHEMA_PATH = os.path.join(ROOT, "schema", "ai-jobs-map.schema.json")

# ============================================================== 1. JSON Schema subset
VALIDATION_KEYWORDS = {
    "$ref", "type", "enum", "const", "pattern", "minLength", "maxLength", "minimum", "maximum",
    "required", "properties", "additionalProperties", "items", "minItems", "maxItems", "uniqueItems",
    "contains", "allOf", "anyOf", "oneOf", "not", "if", "then", "else",
}
ANNOTATIONS = {"$schema", "$id", "$defs", "title", "description", "$comment", "examples", "default"}


def check_supported(schema, path="#"):
    """Fail loudly on any keyword this validator does not implement."""
    bad = []
    if isinstance(schema, dict):
        for k, v in schema.items():
            if k.startswith("x-") or k in ANNOTATIONS:
                if k == "$defs":
                    for name, sub in v.items():
                        bad += check_supported(sub, f"{path}/$defs/{name}")
                continue
            if k not in VALIDATION_KEYWORDS:
                bad.append(f"{path}: unsupported keyword {k!r}")
            if k == "properties":
                for name, sub in v.items():
                    bad += check_supported(sub, f"{path}/properties/{name}")
            elif k in ("items", "contains", "not", "if", "then", "else", "additionalProperties") and isinstance(v, dict):
                bad += check_supported(v, f"{path}/{k}")
            elif k in ("allOf", "anyOf", "oneOf"):
                for i, sub in enumerate(v):
                    bad += check_supported(sub, f"{path}/{k}/{i}")
    return bad


def _is_type(x, t):
    if t == "null":
        return x is None
    if t == "boolean":
        return isinstance(x, bool)
    if t == "integer":
        return isinstance(x, int) and not isinstance(x, bool)
    if t == "number":
        return isinstance(x, (int, float)) and not isinstance(x, bool)
    if t == "string":
        return isinstance(x, str)
    if t == "array":
        return isinstance(x, list)
    if t == "object":
        return isinstance(x, dict)
    raise ValueError(t)


def _same(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    return a == b


class SchemaValidator:
    def __init__(self, root):
        self.root = root

    def errors(self, x, schema, path="$"):
        out = []
        self._v(x, schema, path, out)
        return out

    def ok(self, x, schema):
        return not self.errors(x, schema)

    def _resolve(self, ref):
        if not ref.startswith("#/"):
            raise ValueError(f"only local refs are supported: {ref}")
        node = self.root
        for part in ref[2:].split("/"):
            node = node[part]
        return node

    def _v(self, x, s, path, out):
        if s is True:
            return
        if s is False:
            out.append(f"{path}: no value allowed here")
            return
        if "$ref" in s:
            self._v(x, self._resolve(s["$ref"]), path, out)
        if "type" in s:
            types = s["type"] if isinstance(s["type"], list) else [s["type"]]
            if not any(_is_type(x, t) for t in types):
                out.append(f"{path}: expected {'/'.join(types)}, got {type(x).__name__}")
                return
        if "enum" in s and not any(_same(x, v) for v in s["enum"]):
            out.append(f"{path}: {x!r} is not one of {s['enum']}")
        if "const" in s and not _same(x, s["const"]):
            out.append(f"{path}: must be {s['const']!r}, got {x!r}")
        if isinstance(x, str):
            if "pattern" in s and not re.search(s["pattern"], x):
                out.append(f"{path}: {x!r} does not match {s['pattern']}")
            if "minLength" in s and len(x) < s["minLength"]:
                out.append(f"{path}: shorter than {s['minLength']}")
            if "maxLength" in s and len(x) > s["maxLength"]:
                out.append(f"{path}: longer than {s['maxLength']}")
        if _is_type(x, "number"):
            if "minimum" in s and x < s["minimum"]:
                out.append(f"{path}: {x} < minimum {s['minimum']}")
            if "maximum" in s and x > s["maximum"]:
                out.append(f"{path}: {x} > maximum {s['maximum']}")
        if isinstance(x, dict):
            for k in s.get("required", []):
                if k not in x:
                    out.append(f"{path}: missing required '{k}'")
            props = s.get("properties", {})
            for k, v in x.items():
                if k in props:
                    self._v(v, props[k], f"{path}.{k}", out)
                elif "additionalProperties" in s:
                    ap = s["additionalProperties"]
                    if ap is False:
                        out.append(f"{path}: unexpected property '{k}'")
                    elif isinstance(ap, dict):
                        self._v(v, ap, f"{path}.{k}", out)
        if isinstance(x, list):
            if "items" in s:
                for i, item in enumerate(x):
                    self._v(item, s["items"], f"{path}[{i}]", out)
            if "minItems" in s and len(x) < s["minItems"]:
                out.append(f"{path}: fewer than {s['minItems']} items")
            if "maxItems" in s and len(x) > s["maxItems"]:
                out.append(f"{path}: more than {s['maxItems']} items")
            if s.get("uniqueItems"):
                seen = [json.dumps(i, sort_keys=True) for i in x]
                if len(seen) != len(set(seen)):
                    out.append(f"{path}: items are not unique")
            if "contains" in s and not any(self.ok(i, s["contains"]) for i in x):
                out.append(f"{path}: no item matches the required 'contains' schema")
        for sub in s.get("allOf", []):
            self._v(x, sub, path, out)
        if "anyOf" in s and not any(self.ok(x, sub) for sub in s["anyOf"]):
            out.append(f"{path}: matches none of the anyOf alternatives")
        if "oneOf" in s and sum(self.ok(x, sub) for sub in s["oneOf"]) != 1:
            out.append(f"{path}: must match exactly one oneOf alternative")
        if "not" in s and self.ok(x, s["not"]):
            out.append(f"{path}: matches a forbidden shape (not)")
        if "if" in s:
            branch = s.get("then") if self.ok(x, s["if"]) else s.get("else")
            if branch is not None:
                self._v(x, branch, path, out)


# ============================================================== helpers
def load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        schema = json.load(f)
    bad = check_supported(schema)
    if bad:
        raise SystemExit("schema uses unsupported keywords:\n  " + "\n  ".join(bad))
    return schema


def parse_ts(s):
    return dt.datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)


def get_path(rec, path):
    """Values at a dotted path. 'a[]' fans out over a list, '*' over an object's values."""
    vals = [rec]
    for part in path.split("."):
        nxt = []
        many = part.endswith("[]")
        key = part[:-2] if many else part
        for v in vals:
            if not isinstance(v, dict):
                continue
            children = list(v.values()) if key == "*" else ([v[key]] if key in v else [])
            for c in children:
                if many and isinstance(c, list):
                    nxt.extend(c)
                elif not many:
                    nxt.append(c)
        vals = nxt
    return [v for v in vals if v is not None]


def pk_of(rec, pk):
    return tuple(rec[k] for k in pk) if isinstance(pk, list) else rec.get(pk)


class Bundle:
    def __init__(self, data, schema):
        self.data = data
        self.schema = schema
        self.defs = schema["$defs"]
        self.tables = schema["x-tables"]                       # table -> def
        self.def_table = {d: t for t, d in self.tables.items()}  # def -> table
        self.idx = {}
        for t, d in self.tables.items():
            pk = self.defs[d]["x-primary-key"]
            self.idx[d] = {pk_of(r, pk): r for r in data.get(t, [])}
        self.as_of = parse_ts(data["bundle_meta"]["as_of"])

    def rows(self, defname):
        return self.data.get(self.def_table[defname], [])

    def get(self, defname, key):
        return self.idx.get(defname, {}).get(key)

    def canonical(self, org_id, _seen=None):
        seen = _seen or set()
        org = self.get("organization", org_id)
        if org is None or org_id in seen:
            return None
        if org["record_status"] == "merged":
            seen.add(org_id)
            return self.canonical(org["merged_into_org_id"], seen)
        return org_id if org["record_status"] == "active" else None

    def attributed_org(self, rec):
        a = rec.get("attribution", {})
        return self.canonical(a["org_id"]) if a.get("status") == "accepted" else None


# ============================================================== 3. derivation (policy v0)
POLICY = {"eligibility": "eligibility-v0", "pins": "pins-v0", "hiring_now": "hiring-now-v0", "posting_stats": "posting-stats-v0"}
HIRING_NOW_MAX_DAYS = 14
LEGAL_SUFFIXES = {"inc", "incorporated", "llc", "l l c", "ltd", "limited", "corp", "corporation", "co", "company",
                  "plc", "gmbh", "sa", "sas", "sarl", "ag", "bv", "nv", "pllc", "lp", "llp", "pc"}
COVERAGE_CLASS = {"dol_lca": "sponsorship_filing", "uscis": "sponsorship_outcome", "sec_form_d": "funding_filing",
                  "irs_exempt_record": "tax_registry", "business_registry": "corporate_registry"}


def norm_name(name):
    n = unicodedata.normalize("NFKC", name).casefold()
    n = re.sub(r"[^\w\s]", " ", n)
    toks = n.split()
    while toks and toks[-1] in LEGAL_SUFFIXES:
        toks.pop()
    out = {" ".join(toks)}
    folded = "".join(c for c in unicodedata.normalize("NFKD", " ".join(toks)) if not unicodedata.combining(c))
    out.add(folded)
    return out


def consts(schema):
    return schema["x-policy-constants"]


def derive_pins(b):
    c = consts(b.schema)
    pins = []
    for site in b.rows("site"):
        org = b.canonical(site["org_id"])
        v = site["verification"]
        if org is None or v["status"] != "verified" or v["review"]["status"] not in ("accepted", "auto_accepted"):
            continue
        if site["geocode"]["precision"] not in c["pin_precisions"]:
            continue
        kinds = sorted({ev["evidence_kind"] for ev in v["evidence"]
                        if ev["evidence_kind"] in c["establishing_site_evidence"]
                        and ev["address_precision"] in ("street_address", "building", "campus")})
        if not kinds:
            continue
        end = site.get("active_period", {}).get("to")
        if end and end < b.as_of.date().isoformat():
            continue
        name = b.get("organization", org)["display_name"]
        pins.append({
            "pin_id": "pin_" + site["site_id"][5:], "site_id": site["site_id"], "org_id": org,
            "lat": site["geocode"]["lat"], "lon": site["geocode"]["lon"], "precision": site["geocode"]["precision"],
            "profile_path": "/org/" + org, "establishing_evidence_kinds": kinds,
            "label": name + (f" · {site['site_name']}" if site.get("site_name") else ""),
            "derived_at": b.data["bundle_meta"]["as_of"], "policy_version": POLICY["pins"],
        })
    return sorted(pins, key=lambda p: p["pin_id"])


def role_assessment(b, r):
    """(category, reason). category is paid/volunteer when the role qualifies; otherwise None, or the
    engagement category when everything except paid/volunteer status checks out."""
    c = consts(b.schema)
    btype, bid = r["basis"]["record_type"], r["basis"]["record_id"]
    basis = b.get(btype, bid)
    if basis is None:
        return None, "basis record missing"
    a = basis["attribution"]
    if a["status"] != "accepted" or b.canonical(a["org_id"]) != b.canonical(r["org_id"]):
        return None, "basis not attributed to this organization"
    if a["method"] not in c["strong_link_methods"] and a["review"]["status"] != "accepted":
        return None, "name-based link not accepted by a person"
    if basis["review"]["status"] == "rejected":
        return None, "basis rejected"
    if btype == "lca_case" and basis["case_status"] not in c["lca_statuses_counted"]:
        return None, "LCA status not counted"
    if r["verification"]["status"] != "verified":
        return None, "role evidence not verified"
    if not r["specificity"]["is_specific_role"] or r["specificity"]["pooled_or_evergreen"]:
        return None, "pooled, evergreen or non-specific"
    cat = r["engagement"]["category"]
    if cat in c["qualifying_engagement"]:
        return cat, "qualifies"
    return cat, "engagement not paid or volunteer"


def selected_annotation(b, posting_ids, task):
    anns = [a for a in b.rows("posting_annotation") if a["posting_id"] in posting_ids and a["task"] == task]
    superseded = {a.get("supersedes_annotation_id") for a in anns}
    ok = [a for a in anns if a["annotation_id"] not in superseded and a["review"]["status"] in ("accepted", "auto_accepted")]
    if not ok:
        return None
    ok.sort(key=lambda a: (a["annotator"]["kind"] == "human", a["annotated_at"]), reverse=True)
    return ok[0]


def clusters_for(b, org):
    groups = {}
    for p in b.rows("posting"):
        if b.attributed_org(p) == org and p["review"]["status"] != "rejected":
            groups.setdefault(p["duplicate_cluster_id"], []).append(p)
    out = []
    for cid, ps in groups.items():
        ps.sort(key=lambda p: (p["dates"]["first_observed_at"], p["posting_id"]))
        out.append({"cluster_id": cid, "postings": ps, "first": ps[0]["dates"]["first_observed_at"],
                    "ids": {p["posting_id"] for p in ps}})
    return sorted(out, key=lambda c: (c["first"], c["cluster_id"]))


def derive_month_stats(b, org):
    sponsor_keys = list(b.defs["org_month_stats"]["properties"]["sponsorship_statements"]["required"])
    months = {}
    for cl in clusters_for(b, org):
        m = cl["first"][:7]
        st = months.setdefault(m, {
            "org_id": org, "month": m, "window_basis": "first_observed_in_month", "counting_unit": "duplicate_cluster",
            "postings_observed": 0, "postings_usable_description": 0,
            "ai_work": {k: 0 for k in ["builds_ai", "integrates_ai", "uses_ai", "no_ai_signal_observed", "insufficient_description", "unannotated"]},
            "sponsorship_statements": {k: 0 for k in sponsor_keys},
            "derived_at": b.data["bundle_meta"]["as_of"], "policy_version": POLICY["posting_stats"]})
        st["postings_observed"] += 1
        ai = selected_annotation(b, cl["ids"], "ai_work")
        if ai is None:
            st["ai_work"]["unannotated"] += 1
        elif ai["result"]["status"] == "insufficient_description":
            st["ai_work"]["insufficient_description"] += 1
        else:
            st["postings_usable_description"] += 1
            if ai["result"]["status"] == "no_ai_signal_observed":
                st["ai_work"]["no_ai_signal_observed"] += 1
            for lab in ai["result"]["labels"]:
                st["ai_work"][lab] += 1
        sp = selected_annotation(b, cl["ids"], "sponsorship_statement")
        st["sponsorship_statements"]["unannotated" if sp is None else sp["result"]["status"]] += 1
    return [months[m] for m in sorted(months)]


def coverage_status(b, org, cls, n_accepted):
    if n_accepted:
        return "matched"
    covs = [c for c in b.rows("source_coverage") if b.canonical(c["org_id"]) == org
            and (b.get("source", c["source_id"]) or {}).get("evidence_class") == cls]
    if not covs:
        return "not_checked"
    latest = max(covs, key=lambda c: c["checked_at"])["outcome"]
    return {"no_match_found": "no_match_found", "ambiguous_candidates": "ambiguous_candidates",
            "not_attempted": "not_checked", "not_applicable": "not_applicable",
            "matched": "ambiguous_candidates"}[latest]


def observed_status(cov):
    return {"matched": "observed", "no_match_found": "not_observed", "ambiguous_candidates": "ambiguous",
            "not_checked": "not_checked", "not_applicable": "not_applicable"}[cov]


def month_minus(m, k):
    y, mo = int(m[:4]), int(m[5:7])
    t = y * 12 + (mo - 1) - k
    return f"{t // 12:04d}-{t % 12 + 1:02d}"


def resolved_value(cls_field):
    if cls_field["status"] == "unknown":
        return None
    return cls_field.get("value")


def derive_summary(b, org):
    o = b.get("organization", org)
    cl = o["classification"]
    pins = [p for p in derive_pins(b) if p["org_id"] == org]
    sites = {s["site_id"]: s for s in b.rows("site")}

    names = set()
    for n in [o["display_name"]] + [x["name"] for x in o.get("names", [])]:
        names |= norm_name(n)

    tiers = {"paid": [], "volunteer": []}
    unknown_roles = unpaid_roles = 0
    open_counts = {"paid": 0, "volunteer": 0, "unknown": 0}
    for r in b.rows("role_evidence"):
        if b.canonical(r["org_id"]) != org:
            continue
        cat, _ = role_assessment(b, r)
        if cat in tiers and _ == "qualifies":
            tiers[cat].append(r)
        elif cat == "unknown":
            unknown_roles += 1
        elif cat == "unpaid_other":
            unpaid_roles += 1
        if cat in ("paid", "volunteer", "unknown") and r["basis"]["record_type"] == "posting":
            p = b.get("posting", r["basis"]["record_id"])
            seen = parse_ts(p["dates"]["last_observed_at"])
            if "closed_observed_at" not in p["dates"] and (b.as_of - seen).days <= HIRING_NOW_MAX_DAYS:
                open_counts[cat] += 1

    def tier(rs):
        if not rs:
            return {"status": "no_verified_evidence", "role_evidence_ids": []}
        return {"status": "verified_evidence",
                "first_date": min(r["evidence_period"]["first_date"] for r in rs),
                "last_date": max(r["evidence_period"]["last_date"] for r in rs),
                "role_evidence_ids": sorted(r["role_evidence_id"] for r in rs)}

    monitored = any(
        b.canonical(c["org_id"]) == org and c["outcome"] in ("matched", "no_match_found")
        and (b.get("source", c["source_id"]) or {}).get("evidence_class") in ("role_listing", "organization_self_published")
        and (b.as_of - parse_ts(c["checked_at"])).days <= HIRING_NOW_MAX_DAYS
        for c in b.rows("source_coverage")) or any(
        b.canonical(c["org_id"]) == org and c["page_kind"] != "unreachable"
        and (b.as_of - parse_ts(c["checked_at"])).days <= HIRING_NOW_MAX_DAYS
        for c in b.rows("careers_page_check"))
    if open_counts["paid"] + open_counts["volunteer"] > 0:
        hn_status = "open_qualifying_role_observed"
    elif monitored or open_counts["unknown"]:
        hn_status = "no_open_qualifying_role_observed"
    else:
        hn_status = "not_monitored"

    clusters = clusters_for(b, org)
    to_m = b.as_of.strftime("%Y-%m")
    from_m = month_minus(to_m, 11)
    skill_counts, with_skills = {}, 0
    ever = {k: False for k in ["builds_ai", "integrates_ai", "uses_ai"]}
    any_ai_annotated = False
    ad_keys = b.defs["org_search_summary"]["properties"]["sponsorship"]["properties"]["job_ad_statements"]["required"]
    ad = {k: 0 for k in ad_keys}
    for c in clusters:
        sk = selected_annotation(b, c["ids"], "skills")
        if sk and from_m <= c["first"][:7] <= to_m:
            with_skills += 1
            for m in {(x["scheme"], x.get("code", ""), x["label"]) for x in sk["result"]["mentions"]}:
                skill_counts[m] = skill_counts.get(m, 0) + 1
        ai = selected_annotation(b, c["ids"], "ai_work")
        if ai and ai["result"]["status"] != "insufficient_description":
            any_ai_annotated = True
            for lab in ai["result"]["labels"]:
                ever[lab] = True
        sp = selected_annotation(b, c["ids"], "sponsorship_statement")
        if sp:
            ad[sp["result"]["status"]] += 1
    top = sorted(skill_counts.items(), key=lambda kv: (-kv[1], kv[0][2]))[:20]

    lcas = [x for x in b.rows("lca_case") if b.attributed_org(x) == org]
    counted = [x for x in lcas if x["case_status"] in consts(b.schema)["lca_statuses_counted"]]
    dol = {"coverage": coverage_status(b, org, COVERAGE_CLASS["dol_lca"], len(lcas)),
           "counted_cases": len(counted),
           "counted_positions": sum(x.get("total_worker_positions") or 1 for x in counted),
           "other_status_cases": len(lcas) - len(counted),
           "fiscal_years": sorted({x["disclosure_fiscal_year"] for x in counted})}
    dated = [x["decision_date"] for x in counted if x.get("decision_date")]
    if dated:
        dol["latest_decision_date"] = max(dated)
    rows = [x for x in b.rows("uscis_employer_year") if b.attributed_org(x) == org]
    uscis = {"coverage": coverage_status(b, org, COVERAGE_CLASS["uscis"], len(rows)),
             "fiscal_years": sorted({x["fiscal_year"] for x in rows}),
             **{k: sum(x["counts"][k] for x in rows) for k in ["initial_approvals", "initial_denials", "continuing_approvals", "continuing_denials"]}}

    def other(table, key):
        n = sum(1 for x in b.rows(table) if b.attributed_org(x) == org)
        return observed_status(coverage_status(b, org, COVERAGE_CLASS[key], n))

    org_record_ids = {org}
    for d in b.tables.values():
        for rec in b.rows(d):
            if rec.get("org_id") and b.canonical(rec["org_id"]) == org:
                org_record_ids.add(pk_of(rec, b.defs[d]["x-primary-key"]))
            elif "attribution" in rec and b.attributed_org(rec) == org:
                org_record_ids.add(pk_of(rec, b.defs[d]["x-primary-key"]))
    open_disputes = sum(1 for d in b.rows("dispute") if d["status"] == "open" and d["subject"]["record_id"] in org_record_ids)

    def code_list(field, fmt):
        f = cl[field]
        return [] if f["status"] == "unknown" else sorted(fmt(v) for v in f.get("values", []))

    paid_t, vol_t = tier(tiers["paid"]), tier(tiers["volunteer"])
    return {
        "org_id": org, "derived_at": b.data["bundle_meta"]["as_of"], "policy_versions": dict(POLICY),
        "search_names": sorted(n for n in names if n),
        "filters": {
            "organization_type": resolved_value(cl["organization_type"]),
            "ownership": resolved_value(cl["ownership"]),
            "operating_status": resolved_value(cl["operating_status"]),
            "headquarters_country": resolved_value(cl["headquarters_country"]),
            "tax_status_codes": code_list("tax_status", lambda v: f"{v['jurisdiction']}:{v['scheme']}:{v['code']}"),
            "industry_codes": code_list("industry", lambda v: f"{v['scheme']}:{v['code']}"),
            "countries_with_sites": sorted({sites[p["site_id"]]["address"]["country"] for p in pins}),
            "disputed_fields": sorted(k for k, v in cl.items() if v["status"] == "disputed"),
        },
        "map": {"pin_ids": [p["pin_id"] for p in pins]},
        "jobs_eligibility": {
            "in_default_results": paid_t["status"] == "verified_evidence" or vol_t["status"] == "verified_evidence",
            "paid": paid_t, "volunteer": vol_t,
            "unknown_compensation_roles": unknown_roles, "unpaid_other_roles": unpaid_roles},
        "hiring_now": {"status": hn_status, "as_of": b.data["bundle_meta"]["as_of"],
                       "open_paid_roles": open_counts["paid"], "open_volunteer_roles": open_counts["volunteer"],
                       "open_unknown_compensation_roles": open_counts["unknown"], "max_days_since_seen": HIRING_NOW_MAX_DAYS},
        "skills": {"window_from": from_m, "window_to": to_m, "postings_with_skill_annotation": with_skills,
                   "top": [{"scheme": k[0], **({"code": k[1]} if k[1] else {}), "label": k[2], "postings": n} for k, n in top]},
        "ai_work": {"ever": {k: ("observed" if ever[k] else "not_observed_in_annotated_postings" if any_ai_annotated
                                 else "no_annotated_postings") for k in ever},
                    "months": [m["month"] for m in derive_month_stats(b, org)]},
        "sponsorship": {"job_ad_statements": ad, "dol_lca": dol, "uscis": uscis},
        "other_evidence": {"sec_form_d": other("funding_filing", "sec_form_d"),
                           "irs_exempt_record": other("tax_exempt_record", "irs_exempt_record"),
                           "business_registry": other("registry_record", "business_registry")},
        "open_disputes": open_disputes,
    }


def dumps(obj, width=110, indent=0):
    """Pretty JSON that keeps short objects and arrays on one line."""
    one = json.dumps(obj, ensure_ascii=False)
    if len(one) + indent <= width or not isinstance(obj, (dict, list)) or not obj:
        return one
    pad, inner = " " * indent, " " * (indent + 2)
    if isinstance(obj, dict):
        items = [f"{inner}{json.dumps(k, ensure_ascii=False)}: {dumps(v, width, indent + 2).lstrip()}" for k, v in obj.items()]
        return "{\n" + ",\n".join(items) + "\n" + pad + "}"
    items = [inner + dumps(v, width, indent + 2).lstrip() for v in obj]
    return "[\n" + ",\n".join(items) + "\n" + pad + "]"


def derive(data, schema):
    b = Bundle(data, schema)
    orgs = [o["org_id"] for o in b.rows("organization") if o["record_status"] == "active"]
    out = copy.deepcopy(data)
    out["map_pins"] = derive_pins(b)
    out["org_month_stats"] = [m for org in orgs for m in derive_month_stats(b, org)]
    out["org_search_summaries"] = [derive_summary(b, org) for org in orgs]
    return out


# ============================================================== 2. cross-record rules
def cross_record_errors(data, schema):
    errs = []
    b = Bundle(data, schema)
    defs = schema["$defs"]

    # keys and references
    for t, d in b.tables.items():
        pk = defs[d]["x-primary-key"]
        keys = [pk_of(r, pk) for r in data.get(t, [])]
        dupes = {k for k in keys if keys.count(k) > 1}
        for k in dupes:
            errs.append(f"{t}: duplicate primary key {k}")
        for fk in defs[d].get("x-foreign-keys", []):
            for r in data.get(t, []):
                for v in get_path(r, fk["field"]):
                    if b.get(fk["references"], v) is None:
                        errs.append(f"{t} {pk_of(r, pk)}: {fk['field']} -> missing {fk['references']} {v}")
        for poly in defs[d].get("x-polymorphic-refs", []):
            for r in data.get(t, []):
                for ref in get_path(r, poly):
                    if b.get(ref["record_type"], ref["record_id"]) is None:
                        errs.append(f"{t} {pk_of(r, pk)}: {poly} -> missing {ref['record_type']} {ref['record_id']}")
        for combo in defs[d].get("x-unique", []):
            vals = [tuple(get_path(r, f)[0] if get_path(r, f) else None for f in combo) for r in data.get(t, [])]
            for v in {v for v in vals if vals.count(v) > 1}:
                errs.append(f"{t}: duplicate {combo} {v}")

    # identifiers unique across organizations while active
    seen = {}
    for i in b.rows("org_identifier"):
        if i["status"] != "active":
            continue
        key = (i["scheme"], i["value"], i.get("jurisdiction"))
        org = b.canonical(i["org_id"])
        if key in seen and seen[key] != org:
            errs.append(f"identifier {key} is active on two organizations: {seen[key]} and {org}")
        seen[key] = org

    # merges resolve to an active organization
    for o in b.rows("organization"):
        if o["record_status"] == "merged" and b.canonical(o["org_id"]) is None:
            errs.append(f"organization {o['org_id']}: merge chain does not end at an active organization")

    # relationships: no self-links, no ownership cycles
    parent = {}
    for r in b.rows("org_relationship"):
        if r["subject_org_id"] == r["object_org_id"]:
            errs.append(f"relationship {r['relationship_id']}: organization related to itself")
        if r["predicate"] in ("subsidiary_of", "unit_of") and not r.get("valid_to"):
            parent.setdefault(r["subject_org_id"], set()).add(r["object_org_id"])
    for start in parent:
        stack, visited = list(parent[start]), set()
        while stack:
            n = stack.pop()
            if n == start:
                errs.append(f"ownership cycle through {start}")
                break
            if n not in visited:
                visited.add(n)
                stack.extend(parent.get(n, ()))

    # resolved attributes point at claims of the same organization and attribute
    field_attr = {"organization_type": "organization_type", "legal_form": "legal_form", "ownership": "ownership",
                  "tax_status": "tax_status", "industry": "industry", "operating_status": "operating_status",
                  "headquarters_country": "headquarters_country"}
    for o in b.rows("organization"):
        if o["record_status"] != "active":
            continue
        items = [(f, o["classification"][f]) for f in field_attr] + ([("primary_domain", o["primary_domain"])] if "primary_domain" in o else [])
        for f, rv in items:
            for cid in rv["basis_claim_ids"]:
                c = b.get("attribute_claim", cid)
                if c and (c["org_id"] != o["org_id"] or c["attribute"] != field_attr.get(f, f)):
                    errs.append(f"organization {o['org_id']}: {f} cites claim {cid} about {c['attribute']} of {c['org_id']}")
                if c and c["review"]["status"] == "rejected":
                    errs.append(f"organization {o['org_id']}: {f} cites rejected claim {cid}")

    # posting dates in order
    for p in b.rows("posting"):
        d = p["dates"]
        if d["first_observed_at"] > d["last_observed_at"]:
            errs.append(f"posting {p['posting_id']}: first_observed_at after last_observed_at")

    # SITE RULE: a posting can only corroborate a site through a street-address location
    for s in b.rows("site"):
        for ev in s["verification"]["evidence"]:
            if ev["evidence_kind"] == "job_posting_street_address":
                p = b.get("posting", ev["record_ref"]["record_id"])
                if p and not any(loc["kind"] in ("street_address", "hybrid") and "address" in loc for loc in p["locations"]):
                    kinds = sorted({loc["kind"] for loc in p["locations"]})
                    errs.append(f"site {s['site_id']}: cites posting {p['posting_id']} as street-address evidence, "
                                f"but that posting's locations are {kinds}; a remote or city-only posting cannot support a site")
        if b.canonical(s["org_id"]) is None:
            errs.append(f"site {s['site_id']}: organization is not active")

    # natural keys embedded in ids
    for x in b.rows("lca_case"):
        if x["lca_id"] != "lca_" + x["case_number"]:
            errs.append(f"lca_case {x['lca_id']}: id does not match case number")

    # role evidence agrees with its basis
    for r in b.rows("role_evidence"):
        basis = b.get(r["basis"]["record_type"], r["basis"]["record_id"])
        if basis is None:
            continue
        if r["basis"]["record_type"] == "lca_case" and r["engagement"]["determined_by"] != "regulatory_wage_attestation":
            errs.append(f"role_evidence {r['role_evidence_id']}: LCA basis must be determined_by regulatory_wage_attestation")
        if r["basis"]["record_type"] == "posting" and r["engagement"] != basis["engagement_as_stated"] \
                and r["verification"]["review"]["method"] != "human":
            errs.append(f"role_evidence {r['role_evidence_id']}: engagement differs from the posting without human review")

    # coverage says matched only when an accepted record exists
    for c in b.rows("source_coverage"):
        if c["outcome"] != "matched":
            continue
        cls = (b.get("source", c["source_id"]) or {}).get("evidence_class")
        table = {"sponsorship_filing": "lca_case", "sponsorship_outcome": "uscis_employer_year", "funding_filing": "funding_filing",
                 "tax_registry": "tax_exempt_record", "corporate_registry": "registry_record"}.get(cls)
        if table and not any(b.attributed_org(x) == b.canonical(c["org_id"]) for x in b.rows(table)):
            errs.append(f"source_coverage {c['coverage_id']}: outcome matched but no accepted {table} for this organization")

    # month-stat identities (hold for stored rows even before recomputation)
    for m in b.rows("org_month_stats"):
        ai = m["ai_work"]
        if m["postings_usable_description"] + ai["insufficient_description"] + ai["unannotated"] != m["postings_observed"]:
            errs.append(f"org_month_stats {m['org_id']} {m['month']}: usable + insufficient + unannotated != observed")
        for k in ("builds_ai", "integrates_ai", "uses_ai", "no_ai_signal_observed"):
            if ai[k] > m["postings_usable_description"]:
                errs.append(f"org_month_stats {m['org_id']} {m['month']}: {k} exceeds the usable-description denominator")

    # pins: every pin stands on a verified, street-level site with establishing evidence,
    # and every pin of an organization opens that organization's one profile
    est = set(consts(schema)["establishing_site_evidence"])
    for p in b.rows("map_pin"):
        site = b.get("site", p["site_id"])
        if site is None:
            continue
        canon = b.canonical(site["org_id"])
        if p["profile_path"] != f"/org/{canon}":
            errs.append(f"map_pin {p['pin_id']}: opens {p['profile_path']}, but its site belongs to /org/{canon}")
        if site["verification"]["status"] != "verified":
            errs.append(f"map_pin {p['pin_id']}: site {site['site_id']} is {site['verification']['status']}, not verified")
        if not any(ev["evidence_kind"] in est for ev in site["verification"]["evidence"]):
            errs.append(f"map_pin {p['pin_id']}: site {site['site_id']} has no establishing evidence "
                        f"(only {sorted({ev['evidence_kind'] for ev in site['verification']['evidence']})})")
    paths = {}
    for p in b.rows("map_pin"):
        paths.setdefault(p["org_id"], set()).add(p["profile_path"])
    for org, ps in paths.items():
        if len(ps) > 1:
            errs.append(f"organization {org}: its pins open {len(ps)} different profiles {sorted(ps)}")

    # derived records equal their recomputation
    fresh = derive(data, schema)
    for t in ("map_pins", "org_month_stats", "org_search_summaries"):
        pk = defs[b.tables[t]]["x-primary-key"]
        have = {pk_of(r, pk): r for r in data.get(t, [])}
        want = {pk_of(r, pk): r for r in fresh[t]}
        for k in sorted(set(have) | set(want), key=str):
            if k not in want:
                errs.append(f"{t} {k}: stored but the rules do not produce it")
            elif k not in have:
                errs.append(f"{t} {k}: the rules produce it but it is missing")
            elif have[k] != want[k]:
                diff = sorted(f for f in set(have[k]) | set(want[k]) if have[k].get(f) != want[k].get(f))
                errs.append(f"{t} {k}: stored value differs from recomputation in {diff}")
    return errs


def validate_bundle(data, schema):
    sv = SchemaValidator(schema)
    errs = sv.errors(data, schema)
    if errs:
        return ["schema: " + e for e in errs]
    return ["cross-record: " + e for e in cross_record_errors(data, schema)]


# ============================================================== self-test
def _load(name):
    with open(os.path.join(ROOT, "examples", name), encoding="utf-8") as f:
        return json.load(f)


def _org(data, contains):
    return next(o for o in data["organizations"] if contains in o["display_name"] and o["record_status"] == "active")


def _posting(data, title_part):
    return next(p for p in data["postings"] if title_part in p["title_as_written"])


def mut_city_only_site_schema(d):
    """Verified Denver site built from the city-only posting: fails on shape."""
    p = _posting(d, "Field Applications")
    site = copy.deepcopy(d["sites"][0])
    site.update(site_id="site_01J0000000000000000000DEN0", site_name="Denver (from a city-only ad)",
                site_types=["office"])
    site["address"] = {"locality": "Denver", "region": "CO", "country": "US", "address_role": "physical_site"}
    site["geocode"] = {"lat": 39.7392, "lon": -104.9903, "precision": "locality", "method": "geocoder"}
    site["verification"]["evidence"] = [{"evidence_kind": "job_posting_street_address", "observed_at": p["dates"]["first_observed_at"],
                                         "address_precision": "locality", "record_ref": {"record_type": "posting", "record_id": p["posting_id"]}}]
    d["sites"].append(site)


def mut_city_only_site_disguised(d):
    """Same Denver site, now claiming street precision and left as a candidate: shape passes, the pointer check fails."""
    mut_city_only_site_schema(d)
    s = d["sites"][-1]
    s["geocode"]["precision"] = "street_address"
    s["verification"]["status"] = "candidate"
    s["verification"]["review"] = {"status": "unreviewed", "method": "none"}
    s["verification"]["evidence"][0]["address_precision"] = "street_address"


def mut_pin_from_remote_posting(d):
    """A pin for the registry-only organization, placed where its remote posting's 'US' resolves."""
    org = _org(d, "Tessivar")["org_id"]
    d["map_pins"].append({"pin_id": "pin_01J0000000000000000000REM0", "site_id": "site_01J0000000000000000000REM0",
                          "org_id": org, "lat": 39.8283, "lon": -98.5795, "precision": "locality",
                          "profile_path": "/org/" + org, "establishing_evidence_kinds": ["official_location_listing"],
                          "derived_at": d["bundle_meta"]["as_of"], "policy_version": "pins-v0"})


def mut_pin_from_remote_posting_disguised(d):
    """Same pin, street precision and pointing at the real candidate site: shape passes, recomputation refuses it."""
    mut_pin_from_remote_posting(d)
    cand = next(s for s in d["sites"] if s["verification"]["status"] == "candidate")
    pin = d["map_pins"][-1]
    pin.update(precision="street_address", site_id=cand["site_id"], pin_id="pin_" + cand["site_id"][5:])


def mut_remote_location_with_geocode(d):
    p = _posting(d, "Founding Engineer")
    p["locations"][0]["geocode"] = {"lat": 39.8283, "lon": -98.5795, "precision": "country", "method": "geocoder"}


def mut_registry_only_in_default(d):
    s = next(x for x in d["org_search_summaries"] if x["org_id"] == _org(d, "Tessivar")["org_id"])
    rid = d["role_evidence"][0]["role_evidence_id"]
    s["jobs_eligibility"].update(in_default_results=True)
    s["jobs_eligibility"]["paid"] = {"status": "verified_evidence", "first_date": "2026-11", "last_date": "2026-11", "role_evidence_ids": [rid]}


def mut_unknown_pay_as_paid(d):
    d["role_evidence"][0]["engagement"] = {"category": "paid", "determined_by": "not_determinable"}


def mut_pin_opens_other_profile(d):
    tomb = next(o for o in d["organizations"] if o["record_status"] == "merged")
    d["map_pins"][0]["profile_path"] = "/org/" + tomb["org_id"]


def mut_lca_worksite_as_site(d):
    """Use the LCA's Detroit worksite as a 'verified' site. The schema has no evidence kind for it."""
    lca = d["lca_cases"][0]
    site = copy.deepcopy(d["sites"][0])
    site.update(site_id="site_01J0000000000000000000DET0", site_name="Detroit (LCA worksite)")
    site["verification"]["evidence"] = [{"evidence_kind": "lca_worksite", "observed_at": lca["provenance"]["retrieved_at"],
                                         "address_precision": "street_address", "record_ref": {"record_type": "lca_case", "record_id": lca["lca_id"]}}]
    d["sites"].append(site)


def mut_name_match_auto_accepted(d):
    d["uscis_employer_years"][0]["attribution"]["review"] = {"status": "auto_accepted", "method": "rule", "policy_version": "links-v0"}


SELFTESTS = [
    ("city-only posting -> verified site (shape)", "A-multisite-paid-employer.json", mut_city_only_site_schema, "schema:"),
    ("city-only posting -> candidate site claiming street precision", "A-multisite-paid-employer.json", mut_city_only_site_disguised, "cannot support a site"),
    ("remote posting -> pin at locality precision", "C-registry-only.json", mut_pin_from_remote_posting, "schema:"),
    ("remote posting -> pin claiming street precision", "C-registry-only.json", mut_pin_from_remote_posting_disguised, "not verified"),
    ("remote posting location carrying a geocode", "C-registry-only.json", mut_remote_location_with_geocode, "forbidden shape"),
    ("LCA worksite used as site evidence", "A-multisite-paid-employer.json", mut_lca_worksite_as_site, "is not one of"),
    ("registry-only org forced into default Jobs results", "C-registry-only.json", mut_registry_only_in_default, "differs from recomputation"),
    ("unknown compensation relabelled as paid", "C-registry-only.json", mut_unknown_pay_as_paid, "schema:"),
    ("pin opens a different profile", "A-multisite-paid-employer.json", mut_pin_opens_other_profile, "opens /org/"),
    ("name-only USCIS match accepted without a person", "A-multisite-paid-employer.json", mut_name_match_auto_accepted, "must be 'accepted'"),
]


def describe(data, schema):
    b = Bundle(data, schema)
    lines = []
    for s in data.get("org_search_summaries", []):
        name = b.get("organization", s["org_id"])["display_name"]
        je, hn = s["jobs_eligibility"], s["hiring_now"]
        lines.append(f"  {name}: pins={len(s['map']['pin_ids'])} default_jobs={je['in_default_results']} "
                     f"paid={je['paid']['status']} volunteer={je['volunteer']['status']} "
                     f"unknown_pay_roles={je['unknown_compensation_roles']} hiring_now={hn['status']}")
        for m in data.get("org_month_stats", []):
            if m["org_id"] == s["org_id"] and m["postings_usable_description"]:
                month = dt.date(int(m["month"][:4]), int(m["month"][5:]), 1).strftime("%B %Y")
                lines.append(f"    {m['ai_work']['integrates_ai']} of {m['postings_usable_description']} postings with usable "
                             f"descriptions asked for AI integration in {month} ({m['postings_observed']} observed)")
        sp = s["sponsorship"]
        lines.append(f"    ads: offers={sp['job_ad_statements']['offers_sponsorship']} will_not={sp['job_ad_statements']['will_not_sponsor']}"
                     f" | DOL LCA: {sp['dol_lca']['coverage']} ({sp['dol_lca']['counted_cases']} counted cases)"
                     f" | USCIS: {sp['uscis']['coverage']} ({sp['uscis']['initial_approvals']} initial approvals)")
    return lines


def selftest():
    schema = load_schema()
    failures = 0
    print("valid examples")
    for path in sorted(glob.glob(os.path.join(ROOT, "examples", "*.json"))):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        errs = validate_bundle(data, schema)
        print(f"  {'PASS' if not errs else 'FAIL'}  {os.path.basename(path)}")
        for e in errs:
            print("        " + e)
        failures += bool(errs)
        print("\n".join(describe(data, schema)))
    print("\nseeded violations (each must be rejected)")
    for name, fname, fn, expect in SELFTESTS:
        data = _load(fname)
        fn(data)
        errs = validate_bundle(data, schema)
        hit = [e for e in errs if expect in e]
        ok = bool(hit)
        failures += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
        print(f"        rejected with: {(hit or errs or ['(accepted: nothing caught it)'])[0][:300]}")
    print(f"\n{'all checks passed' if not failures else f'{failures} check(s) failed'}")
    return failures


def main(argv):
    if len(argv) < 2 or argv[1] not in ("validate", "derive", "selftest"):
        print(__doc__)
        return 2
    if argv[1] == "selftest":
        return 1 if selftest() else 0
    schema = load_schema()
    if argv[1] == "derive":
        with open(argv[2], encoding="utf-8") as f:
            data = json.load(f)
        with open(argv[3], "w", encoding="utf-8") as f:
            f.write(dumps(derive(data, schema)) + "\n")
        return 0
    bad = 0
    for path in argv[2:]:
        with open(path, encoding="utf-8") as f:
            errs = validate_bundle(json.load(f), schema)
        print(f"{'PASS' if not errs else 'FAIL'}  {path}")
        for e in errs:
            print("  " + e)
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
