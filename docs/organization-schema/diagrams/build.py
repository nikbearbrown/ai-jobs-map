"""Render the documented organization schema views with no dependencies."""
from html import escape
import json
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
SCHEMA = HERE.parents[2] / "pipeline/ai_jobs_map/schemas/organization.schema.json"
EXAMPLE = HERE.parent / "examples/paid-employer.json"
INK, MUTED, STEEL = "#182225", "#425458", "#525D64"
PALE, WHITE, STROKE = "#F1F4F3", "#FFFFFF", "#BBC9C9"
WARM, GREEN = "#FFF0E8", "#EDF6EE"


class Figure:
    def __init__(self, number, title, description, height):
        self.items = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1056 {height}" width="1056" height="{height}" role="img" aria-labelledby="title description">',
                      f'<title id="title">{escape(title)}</title>',
                      f'<desc id="description">{escape(description)}</desc>',
                      '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="#525D64"/></marker></defs>',
                      f'<rect width="1056" height="{height}" fill="{WHITE}"/>']
        self.text(32, 39, f"JOBS MAP     /     ORGANIZATION DATA MODEL     /     {number}", 14, True, MUTED)
        self.text(32, 83, title, 35, True)

    def text(self, x, y, content, size=17, bold=False, color=INK, anchor="start"):
        self.items.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="system-ui, sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(content))}</text>')

    def rect(self, x, y, w, h, fill=PALE, stroke=STROKE, radius=13):
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>')

    def card(self, x, y, w, h, title, lines, fill=PALE):
        self.rect(x, y, w, h, fill)
        self.text(x+17, y+33, title, 19, True)
        for i, line in enumerate(lines):
            self.text(x+17, y+59+i*23, line, 15, False, MUTED)

    def path(self, points, *, arrow=False, dashed=False):
        coords = " ".join(f"{x},{y}" for x,y in points)
        extras = (' marker-end="url(#arrow)"' if arrow else "") + (' stroke-dasharray="6 5"' if dashed else "")
        self.items.append(f'<polyline points="{coords}" fill="none" stroke="{STEEL}" stroke-width="2"{extras}/>')

    def save(self, name):
        svg = "\n".join([*self.items, "</svg>", ""])
        ElementTree.fromstring(svg)
        (HERE / name).write_text(svg, encoding="utf-8")


def envelope():
    f = Figure("01", "Inside one organization record",
               "Organization ID anchors a JSON document. Three optional groups store identity and claims, sites and organization relationships, and work-related contexts. Work signals and evidence are required lists which may be empty.", 512)
    f.card(32, 130, 992, 106, "Organization document", [
        "Required fields: organization_id · display_name · schema_version · jobs_eligibility",
        "Optional field: jurisdiction. Legal form and organization type are evidenced claims, not alternative record types."
    ], GREEN)
    groups = [
        ("Identity & relationships", ["identities[]  Registry IDs", "claims[]  Names, legal form, sector", "relationships[]  Parent, brand, etc."], PALE),
        ("Locations & recruitment", ["locations[]  Verified or unverified sites", "recruiting_routes[]  Board or careers URL", "Job postings stay outside this record."], PALE),
        ("Work & evidence", ["work_signals[]  Paid / volunteer evidence", "posting_annotations[]  Windowed counts", "public_records[]  SEC, IRS, DOL, USCIS", "evidence[]  Source ledger"], WARM),
    ]
    f.path([(528,236),(528,252)])
    f.path([(188,252),(868,252)])
    for i,(title,lines,fill) in enumerate(groups):
        x = 32+340*i
        f.path([(x+156,252),(x+156,270)])
        f.card(x,270,312,161,title,lines,fill)
    f.text(32,465,"[] = a list of 0 or more items. Of these lists, only work_signals[] and evidence[] are required.",17,True)
    f.text(32,489,"Lines mean stored inside the document, not steps in a workflow.",15,False,MUTED)
    f.save("01-organization-record.svg")


def links():
    f = Figure("02", "How the records point to each other",
               "Each proposed organization record uses its organization_id. A related-organization entry points to a target organization ID. An independent job posting links to the recruiting organization. Child records cite evidence_ids inside the organization record.", 586)
    f.card(32,155,274,109,"Separate job posting",["Posting ID + recruiting organization","Advertised places and remote status"])
    f.card(386,155,274,109,"Organization record",["Stable organization_id","One organization, many postings"],GREEN)
    f.card(746,155,278,109,"Related organization",["Own organization_id","Not merged into the first company"])
    f.path([(306,212),(382,212)],arrow=True)
    f.path([(660,212),(742,212)],arrow=True,dashed=True)
    f.text(344,144,"Recruiter link",14,True,anchor="middle")
    f.text(704,123,"related_organization_id",14,True,anchor="middle")
    f.text(704,143,"via relationships[]",13,False,MUTED,anchor="middle")
    f.path([(522,264),(522,317)])
    f.path([(263,317),(785,317)])
    f.path([(263,317),(263,340)])
    f.path([(785,317),(785,340)])
    f.card(32,340,464,111,"Citing records",["Site · work signal · claim · annotation · public record","Each entry records one or more evidence_ids."])
    f.card(560,340,464,111,"Evidence ledger",["evidence_id · source URL · observation date · review state","Multiple entries can cite the same source."],WARM)
    f.path([(496,401),(556,401)],arrow=True,dashed=True)
    f.text(32,491,"A work signal can also cite a posting_id. Not every signal comes from a posting.",17,True)
    f.text(32,522,"Solid line: containment. Solid arrow: cross-dataset link. Dashed arrow: ID reference.",15,False,MUTED)
    f.text(32,550,"This is a logical model. The posting link is proposed, not a deployed foreign key.",15,False,MUTED)
    f.save("02-record-links.svg")


def example(row):
    f = Figure("03", "One company, two sites, three sources",
               "Fictional Example Toolworks has two verified sites which share source ev-2. Historical paid work cites ev-1, and the limited liability company claim cites ev-3.", 585)
    work = row["work_signals"][0]
    sites = row["locations"]
    claim = row["claims"][0]
    f.card(32,123,992,96,row["display_name"]+"  ·  fictional fixture",[
        f'organization_id: {row["organization_id"]}     |     jobs_eligibility: {row["jobs_eligibility"]}     |     No current opening asserted'
    ],GREEN)
    f.path([(528,219),(528,238)])
    f.path([(147,238),(909,238)])
    for x,title,lines,source in [
        (32,"Work signal",[work["kind"]+" · "+work["status"],work["review_status"]+" role posting"],work["evidence_ids"][0]),
        (286,"Boston site",[sites[0]["site_id"],sites[0]["verification"]+" "+sites[0]["kind"]],sites[0]["evidence_ids"][0]),
        (540,"Cambridge site",[sites[1]["site_id"],sites[1]["verification"]+" "+sites[1]["kind"]],sites[1]["evidence_ids"][0]),
        (794,"Legal-form claim",[claim["value"],claim["field"]],claim["evidence_ids"][0]),
    ]:
        f.path([(x+115,238),(x+115,257)])
        f.card(x,257,230,106,title,lines)
        dx = {"ev-1":147, "ev-2":528, "ev-3":909}[source]
        f.path([(x+115,363),(x+115,385),(dx,385),(dx,417)],arrow=True,dashed=True)
    for x,source,detail in [(32,"ev-1","Role-posting source"),(413,"ev-2","Official locations source"),(794,"ev-3","Registry source")]:
        assert source in {entry["evidence_id"] for entry in row["evidence"]}
        f.card(x,420,230,82,source,[detail],WARM)
    f.text(32,546,"Two verified sites, one organization ID. Both cite the same location evidence.",17,True)
    f.text(32,571,"Dashed arrows are ID references, not process steps. The example is not a live map record.",15,False,MUTED)
    f.save("03-example-toolworks.svg")


if __name__ == "__main__":
    schema = json.loads(SCHEMA.read_text())
    assert set(schema["required"]) == {"schema_version", "organization_id", "display_name",
                                       "work_signals", "jobs_eligibility", "evidence"}
    assert all(f in schema["properties"] for f in ("locations", "posting_annotations", "public_records", "relationships"))
    envelope()
    links()
    example(json.loads(EXAMPLE.read_text()))
