"""Render a local, standalone company profile from public aggregates only."""

import json
from base64 import b64encode
from datetime import date, timedelta
from html import escape as h
from pathlib import Path
from xml.sax.saxutils import escape as xml

from finance_charts import MIX_LABELS, figures, mix_shares, mix_takeaway, money, svg, label

HERE = Path(__file__).resolve().parent
PHASES = ("Understand", "Plan", "Produce", "Check", "Sustain", "Coordinate")


def encode_svg(value):
    return b64encode(value.encode()).decode()


def table(headers, rows):
    head = "".join(f'<th scope="col">{h(str(x))}</th>' for x in headers)
    body = "".join("<tr>" + "".join(
        f'<th scope="row">{h(str(x))}</th>' if i == 0 else f"<td>{h(str(x))}</td>"
        for i, x in enumerate(row)) + "</tr>" for row in rows)
    return f'<div class="scroll" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def bars(rows, scale):
    return '<ul class="bars">' + "".join(
        f'<li><div><strong>{h(label)}</strong><span>{h(value)}</span></div>'
        f'<div class="track" aria-hidden="true"><span style="width:{100*n/scale:.4f}%"></span></div></li>'
        for label, value, n in rows
    ) + '</ul>'


def phase_state(classified, usable):
    if not usable or classified < 30 or classified / usable < .4:
        return "withheld"
    if classified / usable < .7:
        return "low coverage"
    return "shown"


def reported_departments(o):
    pairs = list(o["departments_as_reported_top"].items())
    total = o["postings_observed"]
    remainder = total - sum(n for _, n in pairs)
    if remainder < 0:
        raise ValueError("Department counts exceed observed postings")
    if remainder:
        pairs.append(("Other or unreported departments", remainder))
    return pairs


def takeaway(message, element="p"):
    return f'<{element} class="takeaway"><strong>What it shows:</strong> {h(message)}</{element}>'


def tool_table(o):
    def rows(items, denominator):
        return [(name, f"{n:,} of {denominator:,}") for name, n in items]

    tools = o["tool_mentions"]
    categories = [('All detected tools', tools),
                  ('AI tools named in ads', {k: v for k, v in tools.items() if v['category'] == 'ai'})]
    all_company = ""
    for title, entries in categories:
        ranked = sorted(entries.items(), key=lambda a: (-a[1]['postings'], a[0].casefold()))
        if not ranked:
            all_company += f'<h3>{title}</h3><p>No tracked names detected.</p>'
            continue
        top = rows([(n, v['postings']) for n, v in ranked[:8]], o['usable_descriptions'])
        all_company += f'<h3>{title}</h3>' + bars(
            [(label, count, ranked[i][1]['postings']) for i, (label, count) in enumerate(top)],
            ranked[0][1]['postings'])
        best, value = top[0]
        tie = sum(v["postings"] == ranked[0][1]["postings"] for _,v in ranked) > 1
        all_company += takeaway(f"{best} {'tied for the most mentions' if tie else 'had the most mentions'} ({value} readable ads).")
        all_company += '<details><summary>All results and section counts</summary>' + table(
            ['Tool', 'Ads naming it', 'Duty section', 'Qualifications', 'Preferred', 'Stack'],
            [(name, count, *[v['by_section'][s] for s in ('duties', 'requirements', 'preferred', 'explicit_stack')])
             for (name, count), (_, v) in zip(rows([(n, v['postings']) for n, v in ranked], o['usable_descriptions']), ranked)]
        ) + '</details>'
    panels = [f'<div data-tools="all">{all_company}</div>']
    options = ['<option value="all">Whole company</option>']
    departments = dict(reported_departments(o))
    for i, name in enumerate(sorted(set(o['departments_as_reported_top']) | set(o['tools_by_department']))):
        key = f"dept-{i}"
        options.append(f'<option value="{key}">{h(name)}</option>')
        d = o["tools_by_department"].get(name)
        if d is None:
            observed = departments.get(name)
            total = f'{observed} observed postings. ' if observed is not None else ''
            contents = f'<p>{total}Tool results aren’t available for this department in the pilot. This does not mean zero mentions.</p>'
        elif not d['tool_postings']:
            contents = f'<p>No tracked tool names were detected in recognized sections across {d["usable_descriptions"]} usable descriptions.</p>'
        else:
            contents = table(['Tool', 'Ads naming it'], rows(sorted(
                d['tool_postings'].items(), key=lambda a: (-a[1], a[0].casefold())), d['usable_descriptions']))
        panels.append(f'<div data-tools="{key}" hidden><h3>{h(name)}</h3>{contents}</div>')
    return f'''<label>Department filter for tools only <select class="tool-filter">{"".join(options)}</select></label>
    <div class="tool-panels">{"".join(panels)}</div>
    <p class="muted">One count per ad per tool. Sections can overlap. A duty-section mention may refer to a customer or product, not a tool the employee will use. The pilot has not verified requirements, alternatives or adoption. Bar lengths are relative to the largest count in each list.</p>'''


def profile(o, c, snapshot, filings=""):
    p = o['phase_by_ad']
    observed, usable, classified = o['postings_observed'], o['usable_descriptions'], p['ads_with_classifiable_duties']
    state = phase_state(classified, usable)
    if not 0 <= classified <= usable <= observed or not observed:
        raise ValueError("Inconsistent coverage")
    coverage = f"{classified/usable:.1%}" if usable else "unavailable"
    phase_rows = []
    for phase in PHASES:
        n = p['ads_with_phase'].get(phase, 0)
        if not 0 <= n <= classified:
            raise ValueError("Inconsistent phase numerator")
        sample = f'{n} of {classified} ({n/classified:.1%})' if classified else 'Unavailable'
        ns = p['ad_normalized_share'].get(phase, 0)
        pooled = o['phase_equivalents'].get(phase, 0) / o['diagnostic_units'] if o['diagnostic_units'] else None
        bounds = f'{n/usable:.1%} to {(n+usable-classified)/usable:.1%}' if usable else 'Unavailable'
        phase_rows.append((phase, sample, n, bounds, f'{ns:.1%}' if classified else 'Unavailable',
                           f'{pooled:.1%}' if pooled is not None else 'Unavailable'))
    if state == "shown":
        high = max(r[2] for r in phase_rows)
        leaders = ", ".join(r[0] for r in phase_rows if r[2] == high)
        phase_display = bars([r[:3] for r in phase_rows], classified) + takeaway(
            f"{leaders} led the six phases, appearing in {high} of {classified} classifiable ads.")
    else:
        phase_display = '<p class="callout"><strong>Headline bars withheld.</strong> Too few readable ads had duties the rules could classify. The methods table shows the exploratory counts and how much entirely unclassified ads could change them.</p>'
    public_rows = [(a,b,d,e,f) for a,b,_,d,e,f in phase_rows]
    departments = reported_departments(o)
    mix = [(name, f"{n} of {observed} ({n/observed:.1%})", n) for name,n in departments]
    known = [row for row in mix if row[0] != "Other or unreported departments"]
    if known:
        name, count, _ = max(known, key=lambda row:row[2])
        dept_summary = takeaway(f"{name} was the largest separately shown department ({count} postings).")
    else:
        dept_summary = takeaway("No departments are shown individually in this export.")
    cities = " · ".join(h(s["city"]) for s in c["sites"])
    ai_example = ('<p><strong>Separate example, checked November 29:</strong> A Cloudflare revenue-operations posting explicitly describes using AI to write and review SQL and speed up reconciliations. The posting separately asks for prior fluency and lists building automations as a bonus. It does not name an AI product in those duties. <a href="https://job-boards.greenhouse.io/cloudflare/jobs/8301509">Read the posting</a>. This later observation is separate from the November 11 counts.</p>' if o["id"] == "cloudflare" else "")
    facet_example = ("""<p><strong>One illustrative reading, not a validated tag:</strong> The same later Cloudflare ad asks the hire to check AI results for accuracy. That is a candidate for the Metacognitive &amp; Supervisory facet. The ad’s SQL work and the verification of results should be coded as distinct acts where the annotation protocol supports separating them.</p>""" if o["id"] == "cloudflare" else "")
    gaps = '<section class="card"><h2>Business activities and financials</h2><p>No filing-backed profile has been added for this organization. The job-board evidence above does not establish business segments, spending, or revenue.</p></section>'
    return f'''<article data-profile="{h(o["id"])}">
    <header class="profile-head"><p class="eyebrow">Observed job-board snapshot · {snapshot}</p><h2>{h(o["name"])}</h2>
    <p><a href="{h(c["board_evidence"])}">Employer job board</a> · <a href="{h(c["site_evidence"])}">Operating-site evidence</a>: {cities}</p>
    <div class="stats"><div><strong>{observed}</strong> observed ads</div><div><strong>{usable}</strong> readable descriptions</div>
    <div><strong>{classified} of {usable}</strong> classified on at least one duty ({coverage})</div></div></header>
    <section class="card"><h2>What kind of AI work is advertised?</h2>
    <p class="callout"><strong>Aggregate activity counts awaiting review.</strong> The planned view separates building, integrating, evaluating or governing, and using AI for another task. A named tool alone cannot establish an activity.</p>{ai_example}</section>
    <section class="card"><h2>Tools named in the ads</h2>{tool_table(o)}</section>
    <section class="card primary"><p class="eyebrow">Company-wide · exploratory</p><h2>What the ads ask people to do</h2>
    <p>Share of ads with at least one classified duty that mention each phase. One ad can count in several phases. These bars don’t measure employee time.</p>
    {phase_display}<details><summary>Methods and phase table</summary>
    {table(["Phase","Among classifiable ads","Sensitivity: all readable ads","Ad-normalized duty share","Pooled duty share"],public_rows)}
    <p>Ad-normalized share gives each classifiable ad equal weight. Pooled share gives longer ads more weight.
    Sensitivity treats entirely unclassified ads first as having none of the phase, then all of it. It is not a confidence interval and does not correct missed duties in partly classified ads.
    {o["diagnostic_units"]:,} of {o["duty_units"]:,} duty units matched at least one phase rule. Headline display uses a provisional gate of 70% coverage and at least 30 classifiable ads, not a validation result.</p></details></section>
    <section class="card"><h2>Work facets</h2><p>Facet estimates are not available yet. The six phases above classify what the ad asks people to do; they are not measures of <a href="https://github.com/nikbearbrown/irreducibly-human-facets">the seven facets</a>.</p>{facet_example}</section>
    <section class="card"><h2>Open postings by reported department</h2>
    <p>Counts describe this board, not the workforce. Each ad has one reported label in this export.</p>{bars(mix,observed)}{dept_summary}</section>
    {filings or gaps}</article>'''


def example_weeks():
    """Entirely fictional. Keep synthetic labels out of the observed profiles."""
    out = []
    for i, (a,b) in enumerate(((80,120),(100,100),(120,80),(140,60))):
        # Synthetic classified counts; the order matches PHASES.
        left = [a*30//100,a*50//100,a*80//100,a*(50+5*i)//100,a*40//100,a*60//100]
        right = [b*45//100,b*45//100,b*65//100,b*(25+5*i)//100,b*70//100,b*55//100]
        out.append({'week': f"Week {i+1}", 'groups': [(a,left), (b,right)],
                    'open_ads': 214 + 5*i, 'readable': 209 + 3*i,
                    'named_tool': [14,18,15,22][i]})
    return out


def trend_points(weeks, phase_index):
    base = [n for n,_ in weeks[0]["groups"]]
    for record in weeks:
        groups = record["groups"]
        if len(base) != len(groups) or any(n <= 0 or not 0 <= k[phase_index] <= n for n,k in groups):
            raise ValueError("Example requires the same non-empty groups in every period")
        counts = [k[phase_index] for _,k in groups]
        total = sum(n for n,_ in groups)
        raw = sum(counts) / total
        fixed = sum(w * k[phase_index] / n for w,(n,k) in zip(base,groups)) / sum(base)
        yield record["week"], sum(counts), total, 100*raw, 100*fixed


def release_state(records):
    """Guard against comparing mismatched weeks or calling two snapshots a trend."""
    records = sorted(records, key=lambda v: v['date'])
    if len(records) < 2:
        return 'one snapshot'
    run = 0
    latest = None
    for r in records:
        key = (r['board'], r['method'], r['population'])
        day = date.fromisoformat(r['date'])
        eligible = r['complete'] and r['reviewed'] and phase_state(r['classified'], r['readable']) == 'shown'
        if not eligible:
            run = 0
        elif latest is not None and latest == (day - timedelta(days=7), key):
            run += 1
        else:
            run = 1
        latest = (day,key) if eligible else None
    return 'trend' if run >= 4 else 'two-window comparison' if run >= 2 else 'not comparable'


def line_chart(points, phase):
    xs = [80, 240, 400, 560]
    y = lambda n: 208 - 1.7*n
    grid = ''.join(f'<line x1="60" y1="{y(n)}" x2="580" y2="{y(n)}" stroke="#cfdbd4"/><text x="49" y="{y(n)+4}" text-anchor="end">{n}%</text>' for n in range(0,101,25))
    names = ''.join(f'<text x="{x}" y="230" text-anchor="middle">{w}</text>' for x,(w,*_) in zip(xs,points))
    marks = ''
    for col,color,dash in [(3,'#176044',''),(4,'#803bbb',' stroke-dasharray="7 5"')]:
        marks += '<polyline points="' + ' '.join(f'{x},{y(p[col]):.2f}' for x,p in zip(xs,points)) + f'" fill="none" stroke="{color}" stroke-width="4"{dash}/>'
        marks += ''.join(f'<circle cx="{x}" cy="{y(p[col]):.2f}" r="4" fill="{color}"/>' for x,p in zip(xs,points))
    return f'<svg class="trend-chart" viewBox="0 0 620 245" role="img" aria-label="Fictional {phase} series. Exact values in the table below." xmlns="http://www.w3.org/2000/svg">{grid}{names}{marks}</svg>'


def board_series(receipts, cohort):
    """Return comparable weekly board counts; failed or absent reads are gaps."""
    ordered = sorted(receipts, key=lambda item: item['date'])
    days = [date.fromisoformat(r['date']) for r in ordered]
    if len(set(days)) != len(days):
        raise ValueError("Duplicate receipt date")
    by_day = dict(zip(days, ordered))
    if days:
        if any((d - days[0]).days % 7 for d in days):
            raise ValueError("Expected one consistent weekly anchor")
        days = [days[0] + timedelta(weeks=i) for i in range((days[-1]-days[0]).days//7+1)]
    out = []
    for day in days:
        receipt = by_day.get(day, {})
        counts = []
        for org in cohort.values():
            row = receipt.get('boards', {}).get(org['organization_id'], {})
            if (row.get('provider'), row.get('board')) != (org['provider'], org['board']) or row.get('read_ok') is not True:
                counts.append(None)
                continue
            n = row.get('postings')
            if type(n) is not int or n < 0:
                raise ValueError("Invalid successful board count")
            counts.append(n)
        out.append((day.isoformat(), receipt.get('source'), counts))
    return out


def board_chart(receipts, cohort):
    """Publication figure: shared zero baseline, with no lines across gaps."""
    series = board_series(receipts, cohort)
    if not series:
        raise ValueError("The figure requires dated board receipts")
    peak = max((n for _, _, row in series for n in row if n is not None), default=0)
    top = max(100, ((peak + 99) // 100) * 100)
    y = lambda n: 327 - 220*n/top
    x = lambda i: 87 + 470*i/max(1, len(series)-1)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 805 398" role="img" aria-labelledby="title desc">',
             '<title id="title">Open postings returned by three employer job boards</title>',
             '<desc id="desc">Weekly board counts on a shared zero-based scale. Each employer is labeled at its final observed point. Exact counts appear in the accompanying table.</desc>',
             '<rect width="805" height="398" rx="16" fill="#f4f8f3"/>',
             '<g font-family="system-ui,sans-serif" fill="#162b22">',
             '<text x="27" y="42" font-size="24" font-weight="700">Open postings returned by each job board</text>',
             '<text x="27" y="70" font-size="15">Observed collector counts · four Saturday snapshots · November 2026</text>',
             '<text x="44" y="217" font-size="13" text-anchor="middle" transform="rotate(-90 44 217)">Postings</text>']
    step = 100 * max(1, (top + 599) // 600)
    for n in sorted(set(range(0, top + 1, step)) | {top}):
        yy = y(n)
        parts.append(f'<line x1="87" y1="{yy:.1f}" x2="557" y2="{yy:.1f}" stroke="#cadbd1"/>')
        parts.append(f'<text x="76" y="{yy+5:.1f}" text-anchor="end" font-size="13">{n}</text>')
    for i, (day, _, _) in enumerate(series):
        label = date.fromisoformat(day).strftime('%b %d').replace(' 0',' ')
        parts.append(f'<text x="{x(i):.1f}" y="352" text-anchor="middle" font-size="14">{label}</text>')
    colors = ('#176044', '#803bbb', '#134785')
    for j, org in enumerate(cohort.values()):
        prev = None
        final = None
        for i, (_, _, values) in enumerate(series):
            n = values[j]
            if n is None:
                prev = None
                continue
            xx, yy = x(i), y(n)
            color = colors[j % len(colors)]
            if prev is not None:
                px, py = prev
                parts.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{xx:.1f}" y2="{yy:.1f}" stroke="{color}" stroke-width="3"/>')
            parts.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="4.5" fill="{color}"/>')
            prev, final = (xx, yy), (xx, yy, n)
        if final is not None:
            xx, yy, n = final
            parts.append(f'<text x="{xx+14:.1f}" y="{yy+5:.1f}" fill="{colors[j % len(colors)]}" font-size="15" font-weight="700">{xml(org["name"])} · {n}</text>')
    parts.append('<text x="27" y="378" font-size="13">Counts describe each board’s open inventory, not new vacancies or hires.</text></g></svg>')
    return "\n".join(parts)+"\n"


def board_panel(receipts, cohort):
    series = board_series(receipts, cohort)
    rows = [(day, *[n if n is not None else 'No comparable read' for n in counts])
            for day, _, counts in series]
    sources = ' · '.join(f'<a href="{h(url)}">{h(day)}</a>' for day,url,_ in series if url)
    changes = [(org["name"], series[0][2][i], series[-1][2][i])
               for i,org in enumerate(cohort.values())
               if series[0][2][i] is not None and series[-1][2][i] is not None]
    board_summary = "; ".join(f"{name}: {a} to {b}" for name,a,b in changes)
    board_summary = f"First to last snapshot: {board_summary}." if changes else "No board has comparable first and last reads."
    return f'''<div class="board-history"><p class="eyebrow">Observed · weekly collector receipts</p>
    <h3>Postings returned by each board</h3>
    <figure><img class="board-chart" src="data:image/svg+xml;base64,{encode_svg(board_chart(receipts, cohort))}" alt="Four observed weeks of open posting counts. Exact values follow.">{takeaway(board_summary,"figcaption")}</figure>
    {table(['Snapshot', *[org['name'] for org in cohort.values()]], rows)}
    <p>These count open postings returned on the snapshot dates. They don’t show new openings, hires or changes in duties or tools.</p>
    <p class="muted">Dated board receipts: {sources}</p></div>'''


def trends(organizations, snapshot, board_history=""):
    weeks = example_weeks()
    panels = []
    for j, phase in enumerate(PHASES):
        points = list(trend_points(weeks,j))
        delta = points[-1][3]-points[0][3]
        adjusted = points[-1][4]-points[0][4]
        flag = points[-1][3]-points[-2][3]
        panels.append(f'<div data-trend="{j}"'+(' hidden' if phase!='Check' else '')+
            f'><h3>{phase}: {flag:+.1f} points since the prior fictional week</h3>'
            + line_chart(points,phase) +
            '<p class="legend"><strong>Solid:</strong> observed mix in the fictional data. <strong>Dashed:</strong> fixed Week 1 role mix.</p>'
            + takeaway(f"In this fictional example, {phase} changed {delta:+.1f} percentage points from Week 1 to Week 4, or {adjusted:+.1f} points with the role mix held fixed.")
            + table(['Window','Ads describing phase','Raw share','Fixed-mix share'],
                     [(a, f'{b} of {c}',f'{d:.1f}%',f'{e:.1f}%') for a,b,c,d,e in points])+'</div>')
    return f'''<section class="card primary" id="changes"><p class="eyebrow">Changes over time</p><h2>How the advertised shape changes</h2>
    {board_history}
    <p class="callout"><strong>No observed duty or tool trend yet.</strong> The three company profiles use one annotated snapshot each. A later successful board fetch alone does not provide comparable classified descriptions.</p>
    {table(['Company','Annotated snapshots in this pilot','Change availability'],
      [(o['name'], 1, release_state([{'date': snapshot}]).capitalize() + '; needs another comparable snapshot')
       for o in organizations])}
    <h3>When the view unlocks</h3><p>Two comparable weekly snapshots can show a change in percentage points. Four consecutive comparable weekly snapshots can show a trend. Keep board and posting population, capture window and rules consistent; verify coverage and annotation quality in each week. Leave gaps when a week fails. Separate new postings from the open inventory and flag reposts rather than treating every ad as a new vacancy.</p>
    <aside class="synthetic"><p class="eyebrow">Fictional demonstration · no real employer</p><h3>Example: four weeks at a fictional employer</h3>
    <p>The solid line uses each week’s role mix. The dashed line holds the Week 1 mix of two role groups fixed. This helps separate shifting recruiting mix from shifts in the duties advertised within those groups. It is not a causal estimate.</p>
    <label>Phase <select id="trend-filter">{"".join(f'<option value="{i}"'+(' selected' if p=='Check' else '')+f'>{p}</option>' for i,p in enumerate(PHASES))}</select></label>
    {"".join(panels)}
    <h3>Volume, coverage and an example named tool</h3>
    {table(['Window','Open ads','Readable','At least one classified duty','FictionalTool mentions'],
      [(r['week'],r['open_ads'],r['readable'],sum(g[0] for g in r['groups']),f"{r['named_tool']} of {r['readable']}") for r in weeks])}
    <p>The production view would separate changes in ad volume, tool mentions and advertised duties. It would annotate source or parser changes, and only include AI-activity trends after review.</p></aside></section>'''


def cover(o):
    width, height = 760, 438
    p = o['phase_by_ad']
    base = p['ads_with_classifiable_duties']
    x0 = 188
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
             '<title id="title">Form Energy: advertised work shape</title><desc id="desc">Six horizontal bars from the November 11 pilot. Values count ads mentioning each phase, not employee time.</desc>',
             '<rect width="760" height="438" rx="18" fill="#f4f8f3"/>',
             '<g font-family="system-ui,sans-serif" fill="#162b22"><text x="30" y="43" font-size="25" font-weight="700">Form Energy · advertised work shape</text>',
             f'<text x="30" y="76" font-size="15">November 11 snapshot · {base} of {o["usable_descriptions"]} usable ads had classifiable duties</text>']
    for i, phase in enumerate(PHASES):
        y = 114+44*i
        n = p['ads_with_phase'].get(phase,0)
        parts += [f'<text x="30" y="{y+15}" font-size="15">{xml(phase)}</text>',
                  f'<rect x="{x0}" y="{y}" width="390" height="20" rx="5" fill="#dce7df"/>',
                  f'<rect x="{x0}" y="{y}" width="{390*n/base:.2f}" height="20" rx="5" fill="#176044"/>',
                  f'<text x="594" y="{y+15}" font-size="15">{n} of {base} · {n/base:.0%}</text>']
    parts += ['<text x="30" y="394" font-size="14">An ad can mention multiple phases. Exploratory tags, not employee time.</text>',
              '<text x="30" y="416" font-size="14">One observed snapshot. The trend in the HTML preview is fictional.</text></g></svg>']
    return "\n".join(parts)+"\n"


def finance_panel(key, d, charts):
    cash_values = [d['cash_start'], *d['cash_adjustments']]
    if d['cash_adjustments']:
        cash_values.append(("Operating cash flow",d["operating_cash"]))
    cash_values += [*d["cash_purchases"], ("Issuer-defined free cash flow (non-GAAP)",d["free_cash_flow"])]
    previous = [*d.get("revenue_sources", []), ("Total revenues",d["revenue"]),
                *d["expenses"], ("Operating income (loss)",d["operating_result"]),
                ("Net income (loss)",d["net_income"])]
    f = lambda value: money(d,value) if value is not None else "Not reported"
    activity_rows = [(k,scope,f(rev),f(profit)) for k,scope,rev,profit in d['activities']]
    source_links = " · ".join(f'<a href="{h(url)}">{h(q)}</a>' for q,_,_,url in d['trend'])
    notes = ('The $7.655B Alphabet-level loss includes shared functions such as certain AI-focused R&D. It is not a companywide AI budget or an additional expense to add to R&D. Hedging gains of $0.194B reconcile segment revenue to the consolidated total.'
             if key == "alphabet" else
             'Cloudflare reports one operating segment. These product areas describe its business, but the filing does not allocate revenue or operating expense to each area.')
    sections = [
        ("Where revenue goes", "Accrual accounting. Expense lines are not cash payments or headcount.",
         "revenue", table(["Reported line",d["unit"]],[(k,f(v)) for k,v in previous])),
        ("Where operating cash goes", "The chart shows the issuer’s free-cash-flow calculation. It excludes financing uses such as dividends and debt repayment and is not the change in cash balance.",
         "cash", table(["Cash flow and adjustments",d["unit"]],[(k,f(v)) for k,v in cash_values])),
        ("How investment changes", "Two separate measures: reported R&D expense and cash purchases of property and equipment. They do not add up to total investment or AI spending.",
         "investment", table(["Quarter","R&D expense","Property and equipment cash purchases"],
                             [(q,f(rd),f(ppe)) for q,rd,ppe,_ in d["trend"]]) + f"<p>Quarter sources: {source_links}</p>")
    ]
    u = "B" if d["unit"] == "USD billions" else "M"
    display = lambda v: money(d,v,2)+u
    first_q, first_rd, first_ppe, _ = d["trend"][0]
    last_q, last_rd, last_ppe, _ = d["trend"][-1]
    result = d["operating_result"]
    cash_result = d["free_cash_flow"]
    summaries = {
        "revenue": (f"Of {display(d['revenue'])} in revenue, {display(d['expenses'][0][1])} went to cost of revenues, "
                    f"the largest expense line. Operating profit was {display(result)}." if result >= 0 else
                    f"Costs and expenses exceeded {display(d['revenue'])} in revenue, leaving a {display(abs(result))} operating loss."),
        "cash": (f"Reported net income was {display(d['net_income'])} and operating cash was {display(d['operating_cash'])}. "
                  f"The striped gray bars reconcile profit to operating cash, including depreciation and changes in operating assets and liabilities. Capital purchases exceeded operating cash, leaving free cash flow of {display(cash_result)}." if key == "alphabet" else
                  f"After property and equipment purchases and capitalized internal-use software, "
                  f"{display(d['operating_cash'])} of operating cash left {display(cash_result)} of free cash flow."),
        "investment": (f"From {first_q} to {last_q}, property and equipment cash purchases went from "
                       f"{display(first_ppe)} to {display(last_ppe)}. Reported R&D expense went from {display(first_rd)} to {display(last_rd)}."),
    }
    if "expense_mix" in d:
        mix = mix_shares(d)
        links = " · ".join(f'<a href="{h(url)}">{h(q)}</a>' for q,_,url in mix)
        sections.insert(2, ("How the spending mix changed",
                            "Every quarter sums to 100% of reported revenue. Terracotta bands are expenses; green is operating profit. Capital purchases are shown separately below.",
                            "expense-mix", table(["Quarter",*MIX_LABELS],
                             [(q,*[f"{share:.1f}%" for share in shares]) for q,shares,_ in mix]) + f"<p>Quarter sources: {links}</p>"))
        summaries["expense-mix"] = mix_takeaway(d)
    if "allocation_comparison" in d:
        c = d["allocation_comparison"]
        rows = [(row[0], f(row[1]), f(row[2])) for row in c["cash_outflows"]]
        people = [
            ("Stock-based compensation expense, rounded", *[f"${v:.1f}B" for v in c["sbc_note_rounded_usd_billions"]]),
            ("Quarter-end employee count", *[f"{v:,}" for v in c["quarter_end_employees"]]),
        ]
        sections.append(("Where Alphabet allocates money",
            "Cost of revenues, sales and marketing, general and administrative, and R&D are reported expense categories, not precise measures of production, advertising, overhead, or product development. Cash uses are a separate view. The acquisition line also includes intangible purchases. This filing does not provide total payroll or headcount by function.",
            "allocation", table(["Operating expense (accrual)","Q3 2026"],[(name,f(v)) for name,v in d["expenses"]]) +
            table(["Selected cash outflow", *c["periods"]], rows) +
            table(["Workforce measure", *c["periods"]], people)))
        summaries["allocation"] = (
            f"Capital purchases rose from {display(c['cash_outflows'][0][1])} to {display(c['cash_outflows'][0][2])} "
            f"year over year, while cash buybacks fell from {display(c['cash_outflows'][3][1])} to zero. "
            "These are reported cash flows, not evidence that one funded the other.")
    panels = []
    for title, note, stem, data in sections:
        chart = charts[f"{key}-{stem}.svg"]
        extra = ""
        if stem == "cash" and "cash_uses" in d:
            extra = "<h3>Selected investing and financing lines</h3>" + table(
                ["Cash line","Statement section",d["unit"]],[(k,t,f(v)) for k,t,v in d["cash_uses"]]) + "<p>Selected lines and subtotals can overlap; do not add them together.</p>"
        panels.append(f'''<section class="card"><h2>{h(title)}</h2><p>{h(note)}</p>
        <figure><img class="finance-chart" src="data:image/svg+xml;base64,{encode_svg(chart)}" alt="{h(title)} for {h(d["name"])}. Exact values in the table below.">{takeaway(summaries[stem],"figcaption")}</figure>
        <details><summary>Exact values and notes</summary>{data}</details>{extra}</section>''')
    balance = table(["September 30, 2026",d["unit"]],
                    [(k,f(v)) for k,v in zip(("Total assets","Total liabilities","Stockholders’ equity",
                      "Cash and equivalents","Property and equipment, net"),d["balance"])])
    return f'''<section class="card primary"><p class="eyebrow">Public financial disclosures · {h(d["period"])}</p>
    <h2>What the business does</h2><p>{h(d["name"])} consolidated reporting, {h(d["unit"])}. The filing period and company boundary differ from the sampled job board; the two sources are shown side by side, without allocating spending to roles.</p>
    <p class="muted"><strong>Chart key:</strong> steel gray = revenue; terracotta = expenses and capital purchases; green = positive result; crimson = loss or negative cash result; striped gray = cash-flow reconciliation adjustment.</p>
    {table(["Reporting unit","Business activities","Revenue","Operating income (loss)"],activity_rows)}
    <p>{h(notes)}</p><p><a href="{h(d["report"])}">SEC Form 10-Q</a> · <a href="{h(d["exhibit"])}">SEC-filed earnings exhibit</a></p><details><summary>Balance-sheet highlights</summary>{balance}</details></section>{''.join(panels)}'''


def google_chart(examples):
    title = "Four kinds of work advertised on Google Careers"
    a = [label(24,38,title,24,'font-weight="720"'),
         label(24,66,"Selected examples reviewed November 29, 2026 · not a board census",15)]
    for x,name in ((44,"Team or function"),(257,"AI relationship in the selected duty"),(570,"Work phase · candidate facet")):
        a.append(label(x,109,name,16,'font-weight="700"'))
    for i,r in enumerate(examples["roles"]):
        y = 128 + i*63
        a += [f'<rect x="24" y="{y}" width="912" height="55" rx="7" fill="{"#e5ebe7" if i%2==0 else "#ffffff"}"/>',
              label(44,y+33,r["unit"],16,'font-weight="650"'),
              label(257,y+33,r["ai"],15),
              label(570,y+23,r["phase"],15,'font-weight="700"'),
              label(570,y+43,r["facet"],14)]
    a.append(label(24,417,"The examples distinguish evaluating or selling AI from duties that do not explicitly name it.",14))
    return svg(title,"Four purposively chosen postings. No prevalence or trend is estimated.",960,440,a)


def alphabet_profile(d, charts, examples, graph):
    roles = "".join(
        f'<li><h3>{h(r["unit"])}</h3><p><a href="{h(r["source"])}">{h(r["title"])}</a></p>'
        f'<p>{h(r["duty"])}</p><p><strong>Named technology and context:</strong> {h(r["tools"])}</p></li>'
        for r in examples["roles"])
    summary = takeaway("DeepMind’s role evaluates Gemini, while Google Cloud’s role sells and demonstrates AI capabilities. "
                        "Hardware maintenance and YouTube policy enforcement illustrate other kinds of work.", "figcaption")
    return f'''<article data-profile="alphabet">
    <header class="profile-head"><p class="eyebrow">One company profile · two evidence sources</p><h2>Google / Alphabet</h2>
    <p>Jobs: selected Google Careers postings. Financials: Alphabet Inc. consolidated SEC disclosures.</p></header>
    <section class="card primary"><h2>Shape of advertised work</h2><p>{h(examples["selection"])}</p>
    <figure><img class="finance-chart" src="data:image/svg+xml;base64,{encode_svg(graph)}"
    alt="Four Google Careers examples by AI relationship, work phase and facet. Text follows.">{summary}</figure>
    <details><summary>Posting evidence, named technologies, and coding</summary>
    {table(["Team or function", "AI relationship", "Example phase", "Candidate facet"],
            [(r["unit"],r["ai"],r["phase"],r["facet"]) for r in examples["roles"]])}
    <ul>{roles}</ul><p>Examples paraphrase selected duties. Phase and facet labels are illustrative readings of those duties, not independently validated annotations or a full coding of each posting.</p></details>
    <p>Google Careers observations are not exhaustive and do not establish whether a posting is still accepting applications. The parent company’s financial numbers cannot be allocated to these roles. No Google-wide duty, facet, tool or hiring trend is estimated.</p></section>
    {finance_panel("alphabet", d, charts)}</article>'''


def main():
    source = json.loads((HERE.parent/'figures/pilot-results.json').read_text())
    cohort = {o['organization_id']: o for o in json.loads((HERE.parent/'cohort.json').read_text())}
    orgs = source['organizations']
    snapshot = source['postings_snapshot'].removeprefix('open-postings-').removesuffix('.jsonl')
    template = (HERE/'template.html').read_text()
    options = '<option value="alphabet" selected>Google / Alphabet</option>' + ''.join(
        f'<option value="{h(o["id"])}">{h(o["name"])}</option>' for o in orgs)
    receipts = json.loads((HERE/'board-receipts.json').read_text())
    financials = json.loads((HERE/'financials.json').read_text())
    charts = {key: figures(key, filing) for key, filing in financials.items()}
    for assets in charts.values():
        for name, markup in assets.items():
            (HERE/name).write_text(markup)
    google = json.loads((HERE/'google-careers-examples.json').read_text())
    google_svg = google_chart(google)
    (HERE/'google-advertised-work.svg').write_text(google_svg)
    fields = dict(OPTIONS=options, PROFILES=alphabet_profile(financials['alphabet'], charts['alphabet'], google, google_svg) + ''.join(
        profile(o, cohort[o['id']], snapshot,
                finance_panel(o['id'], financials[o['id']], charts[o['id']]) if o['id'] in financials else '')
        for o in orgs),
                  CHANGES=trends(orgs,snapshot,board_panel(receipts, cohort)))
    for key, value in fields.items():
        template = template.replace('<!-- '+key+' -->', value)
    (HERE/'index.html').write_text(template)
    (HERE/'form-energy-overview.svg').write_text(cover(next(o for o in orgs if o['id'] == 'form-energy')))
    demo = line_chart(list(trend_points(example_weeks(), PHASES.index('Check'))), 'Check')
    demo = demo.replace('viewBox="0 0 620 245"', 'viewBox="0 0 620 300"')
    demo = demo.replace('</svg>', '<g font-family="system-ui,sans-serif" fill="#162b22">'
                        '<text x="60" y="253" font-size="14" font-weight="700">Fictional example: share of ads describing Check duties</text>'
                        '<text x="60" y="276" font-size="13">Solid: weekly role mix. Dashed: Week 1 role mix held fixed.</text></g></svg>')
    demo = demo.replace('xmlns="http://www.w3.org/2000/svg">', 'xmlns="http://www.w3.org/2000/svg">'
                        '<rect width="620" height="300" rx="10" fill="#f7f2fc"/>'
                        '<g fill="#162b22" font-family="system-ui,sans-serif" font-size="14">', 1)
    demo = demo.replace('<g font-family="system-ui,sans-serif" fill="#162b22">', '</g><g font-family="system-ui,sans-serif" fill="#162b22">', 1)
    (HERE/'fictional-trend.svg').write_text(demo + '\n')
    (HERE/'observed-board-counts.svg').write_text(board_chart(receipts, cohort))


if __name__ == '__main__':
    main()
