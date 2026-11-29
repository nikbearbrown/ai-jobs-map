"""Render filing-backed company financial views. No jobs or team allocations."""
from html import escape as h

# Color encodes financial meaning, never chart position or bar direction.
PALETTE = {
    "revenue": "#525D64",
    "expense": "#B55A35",
    "capital_purchase": "#8F4729",
    "positive": "#15803D",
    "negative": "#B1123A",
    "adjustment": "#85898C",
}
REVENUE_SHADES = ("#4A5359", "#687279", "#818A90", "#59656C", "#525D64", "#737C82", "#91999E")


def result_color(value):
    return PALETTE["positive" if value > 0 else "negative" if value < 0 else "adjustment"]


def money(d, v, decimals=3):
    return ("−" if v < 0 else "") + f"${abs(v)/d['divisor']:,.{decimals}f}"


def validate(d):
    assets, liabilities, equity, _, _ = d["balance"]
    if assets != liabilities + equity:
        raise ValueError("Balance sheet does not reconcile")
    if d.get("revenue_sources") and sum(v for _, v in d["revenue_sources"]) != d["revenue"]:
        raise ValueError("Revenue sources do not reconcile")
    if d["revenue"] - sum(v for _, v in d["expenses"]) != d["operating_result"]:
        raise ValueError("Expenses do not reconcile to operating result")
    if d["cash_start"][1] + sum(v for _, v in d["cash_adjustments"]) != d["operating_cash"]:
        raise ValueError("Operating cash flow does not reconcile")
    if d["operating_cash"] + sum(v for _, v in d["cash_purchases"]) != d["free_cash_flow"]:
        raise ValueError("Free cash flow does not reconcile")


def svg(title, desc, width, height, parts):
    markup = "".join(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">'
            f'<title>{h(title)}</title><desc>{h(desc)}</desc>'
            f'<rect width="{width}" height="{height}" rx="16" fill="#f4f8f3"/>'
            f'<g font-family="system-ui,sans-serif" fill="#162b22">{markup}</g></svg>\n')


def label(x, y, value, size=15, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" {extra}>{h(str(value))}</text>'


def header(d, title):
    return [label(24, 34, title, 23, 'font-weight="720"'),
            label(24, 61, f'{d["name"]}  /  {d["period"]}  /  {d["unit"]}', 13)]


ADJUSTMENT_PATTERN = ('<defs><pattern id="adjustment-stripes" width="6" height="6" '
                      'patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                      '<path d="M0,0 V6" stroke="#ffffff" stroke-opacity=".55" stroke-width="2"/>'
                      '</pattern></defs>')


def color_key(parts, top, entries):
    """Add in-figure swatches; return the baseline of the final key row."""
    parts += ['<g class="color-key" aria-label="Color key">',
              f'<path d="M24,{top} H936" stroke="#cadbd1"/>',
              label(24, top+22, "Color key", 14, 'font-weight="700"')]
    for i,(name,color,style) in enumerate(entries):
        x, y = 24+310*(i%3), top+48+24*(i//3)
        rect = f'<rect x="{x}" y="{y-12}" width="17" height="14" rx="2"'
        parts.append(f'{rect} fill="{color if style != "outline" else "none"}" stroke="{color}"/>')
        if style == "striped":
            parts.append(f'{rect} fill="url(#adjustment-stripes)"/>')
        parts.append(label(x+25,y,name,14))
    parts.append('</g>')
    return top+48+24*((len(entries)-1)//3)


def solid(name, role):
    return name, PALETTE[role], "solid"


def sankey(d):
    title = "Where reported revenue goes"
    a = header(d, title)
    a += [label(24, 100, "Reported revenue sources", 15, 'font-weight="700"'),
          label(680, 100, "Expenses and operating income", 15, 'font-weight="700"')]
    total = d["revenue"]
    mid = 128
    for side, items in (("left", d["revenue_sources"]), ("right", [*d["expenses"], ("Operating income", d["operating_result"])])):
        stack = mid
        x0, x1 = (284, 458) if side == "left" else (478, 656)
        start = 115
        for i, (name, v) in enumerate(items):
            width = v / total * 255
            far = start + 15
            near = stack + width/2
            y0, y1 = (far, near) if side == "left" else (near, far)
            xmid = (x0+x1)/2
            color = (REVENUE_SHADES[i % len(REVENUE_SHADES)] if side == "left" else
                     PALETTE["expense"] if i < len(d["expenses"]) else result_color(v))
            a.append(f'<path data-series="{h(name)}" d="M{x0},{y0:.3f} C{xmid},{y0:.3f} {xmid},{y1:.3f} {x1},{y1:.3f}" fill="none" stroke="{color}" stroke-width="{width:.3f}"/>')
            tx = 24 if side == "left" else 680
            a += [label(tx, far-2, name, 14, 'font-weight="650"'), label(tx, far+16, money(d, v), 13)]
            start += max(width+6, 46)
            stack += width
    a += [f'<rect x="458" y="128" width="20" height="255" rx="4" fill="{PALETTE["revenue"]}"/>',
          label(468, 416, f'{money(d,total)} pooled revenue', 15, 'text-anchor="middle" font-weight="700"'),
          label(24, 551, "Ribbon widths represent amounts. The filing does not trace a revenue source to an expense.", 14)]
    bottom = color_key(a, 574, [
        solid("Revenue sources and pooled revenue", "revenue"),
        solid("Reported expenses", "expense"),
        ("Operating income", result_color(d["operating_result"]), "solid")])
    return svg(title, "Alphabet consolidated accrual revenue sources and cost categories, with operating income. See the source table for amounts.", 960, bottom+20, a)


def bridge(d, title, start, deltas, ending, *, start_is_revenue=False, checkpoint_at=None):
    # Totals draw from zero, including a negative GAAP result or negative FCF.
    steps = [(start[0], 0, start[1], "revenue" if start_is_revenue else "result")]
    level = start[1]
    for i, (name, delta, meaning) in enumerate(deltas):
        steps.append((name, level, level+delta, meaning))
        level += delta
        if checkpoint_at == i+1:
            steps.append(("Operating cash flow", 0, level, "result"))
    if level != ending[1]:
        raise ValueError(f"Bridge {title} fails reconciliation")
    steps.append((ending[0], 0, ending[1], "result"))
    low = min(min(x,y) for _,x,y,_ in steps)
    high = max(max(x,y) for _,x,y,_ in steps)
    span = high-low
    y = lambda v: 118+(high-v)*240/span
    width = 960
    space = 880/len(steps)
    a = header(d,title)
    if any(meaning == "adjustment" for _,_,_,meaning in steps):
        a.append(ADJUSTMENT_PATTERN)
    a.append(f'<path d="M24,{y(0):.2f} H936" stroke="#80998b" stroke-dasharray="4 3"/>')
    for i,(name,b,e,meaning) in enumerate(steps):
        x=40+(i+.5)*space
        top,bottom=sorted((y(b),y(e)))
        total = meaning in ("revenue", "result")
        fill = result_color(e) if meaning == "result" else PALETTE[meaning]
        a.append(f'<rect data-series="{h(name)}" x="{x-space*.28:.2f}" y="{top:.2f}" width="{space*.56:.2f}" height="{max(1,bottom-top):.2f}" fill="{fill}" rx="3"/>')
        if meaning == "adjustment":
            a.append(f'<rect x="{x-space*.28:.2f}" y="{top:.2f}" width="{space*.56:.2f}" height="{max(1,bottom-top):.2f}" rx="3" fill="url(#adjustment-stripes)"/>')
        shown=e if total else e-b
        a.append(label(x, top-8, ("+" if shown>0 and not total else "")+money(d,shown,2), 13, 'text-anchor="middle" font-weight="700"'))
        words=name.split()
        lines=[""]
        for word in words:
            if lines[-1] and len(lines[-1])+len(word)+1>max(13, int(space/7.1)):
                lines.append(word)
            else:
                lines[-1]=" ".join(filter(None,(lines[-1],word)))
        for j,line in enumerate(lines):
            a.append(label(x,398+j*15,line,12,'text-anchor="middle"'))
        if i+1 <len(steps):
            a.append(f'<path d="M{x+space*.28:.2f},{y(e):.2f} H{x+space*.72:.2f}" stroke="#80998b"/>')
    roles = {meaning for _,_,_,meaning in steps}
    key = []
    if "revenue" in roles:
        key.append(solid("Revenue", "revenue"))
    if "expense" in roles:
        key.append(solid("Reported expenses", "expense"))
    if "adjustment" in roles:
        key.append(("Cash-flow reconciliation adjustments", PALETTE["adjustment"], "striped"))
    if "capital_purchase" in roles:
        key.append(solid("Capital purchases / software", "capital_purchase"))
    totals = [value for _,_,value,meaning in steps if meaning == "result"]
    for kind, used, name in (
        ("positive", any(v>0 for v in totals), "Positive result"),
        ("negative", any(v<0 for v in totals), "Loss" if start_is_revenue else "Negative cash result"),
        ("adjustment", any(v==0 for v in totals), "Zero result"),
    ):
        if used:
            key.append(solid(name,kind))
    bottom = color_key(a, max(440, 416+15*(max(len(step[0].split()) for step in steps)-3)), key)
    return svg(title, "Signed bridge with a zero baseline. Labels and signs identify totals and changes; the figure table gives all values.", width, bottom+22, a)


def trend(d):
    title = "Reported R&D and cash purchases of property and equipment"
    a=header(d,title)
    limit=max(max(rd,ppe) for _,rd,ppe,_ in d["trend"])*1.14
    for i,(heading,col,color) in enumerate((("R&D expense",1,PALETTE["expense"]),("Property and equipment cash purchases",2,PALETTE["capital_purchase"]))):
        x0=24+464*i
        a += [label(x0,111,heading,16,'font-weight="700"'),
              f'<path d="M{x0},306 h424" stroke="#80998b"/>']
        for j,row in enumerate(d["trend"]):
            step=424/len(d["trend"])
            x=x0+(j+.5)*step
            height=162*row[col]/limit
            a += [f'<rect x="{x-26}" y="{306-height}" width="52" height="{height}" fill="{color}" rx="4"/>',
                  label(x,296-height,money(d,row[col],2),14,'text-anchor="middle"'),
                  label(x,330,row[0],13,'text-anchor="middle"')]
    a.append(label(24,370,"Shared zero-based scale. The two measures are not added or treated as AI spending.",14))
    bottom = color_key(a,390,[
        solid("R&D expense","expense"),
        solid("Property and equipment cash purchases","capital_purchase")])
    return svg(title, "Two aligned panels of reported expense and cash outflows; exact values are in the accompanying table.",960,bottom+20,a)


MIX_LABELS = ("Cost of revenues", "Research & development", "Sales & marketing",
              "General & administrative", "Operating profit")
MIX_COLORS = (PALETTE["expense"], "#CE845D", "#E6AC88", "#F4CFB9", PALETTE["positive"])


def mix_shares(d):
    rows = []
    prev = None
    for quarter, revenue, *tail in d["expense_mix"]:
        costs, source = tail[:-1], tail[-1]
        if revenue <= 0 or len(costs) != len(MIX_LABELS) or sum(costs) != revenue or min(costs) < 0:
            raise ValueError("A 100% area requires nonnegative, reconciled income statement categories")
        q, year = quarter.split()
        idx = int(year)*4 + int(q[1])
        if q not in ("Q1", "Q2", "Q3", "Q4") or (prev is not None and idx != prev+1):
            raise ValueError("Spending mix requires consecutive quarters")
        prev = idx
        rows.append((quarter, [100*c/revenue for c in costs], source))
    return rows


def mix_takeaway(d):
    rows = mix_shares(d)
    start, first, _ = rows[0]
    end, last, _ = rows[-1]
    return (f"From {start} to {end}, R&D rose from {first[1]:.1f}% to {last[1]:.1f}% of revenue, "
            f"while operating margin stayed near a third ({first[-1]:.1f}% to {last[-1]:.1f}%).")


def mix_chart(d):
    title = "How Alphabet’s spending mix changed"
    rows = mix_shares(d)
    a = [label(24,34,title,23,'font-weight="720"'),
         label(24,61,f'{d["name"]}  /  {rows[0][0]} to {rows[-1][0]}  /  % of revenue',13)]
    xs = [80+i*810/(len(rows)-1) for i in range(len(rows))]
    y = lambda value: 315-2.03*value
    prev = [0]*len(rows)
    for k,(name,color) in enumerate(zip(MIX_LABELS,MIX_COLORS)):
        top = [v+row[1][k] for v,row in zip(prev,rows)]
        points = list(zip(xs,map(y,top))) + list(reversed(list(zip(xs,map(y,prev)))))
        coords = " ".join(f"{x:.2f},{p:.2f}" for x,p in points)
        a.append(f'<polygon data-series="{h(name)}" points="{coords}" fill="{color}" stroke="#ffffff" stroke-width="1"><title>{h(name)}</title></polygon>')
        prev = top
    for tick in (0,25,50,75,100):
        a.append(label(68,y(tick)+4,f"{tick}%",13,'text-anchor="end"'))
    for x,(quarter,_,_) in zip(xs,rows):
        a.append(label(x,340,quarter,13,'text-anchor="middle"'))
    bottom = color_key(a,360,[(name,color,"solid") for name,color in zip(MIX_LABELS,MIX_COLORS)])
    a.append(label(24,bottom+29,mix_takeaway(d),14))
    return svg(title, "Eight consecutive quarters of accrual expenses and operating margin as shares of revenue. Exact values follow the figure.",960,bottom+51,a)


def allocation_chart(d):
    """One visual, separate accounting bases; cash outflows shown as magnitudes."""
    c=d["allocation_comparison"]
    title="Where Alphabet allocates money"
    a=header(d,title)
    left, length, scale = 315, 575, 60000
    terracotta = PALETTE["expense"]
    a += [label(24,108,"A  /  Reported expenses · Q3 2026 (accrual)",17,'font-weight="700"')]
    for i,(name,v) in enumerate(d["expenses"]):
        yy=130+39*i
        ww=v/scale*length
        a += [label(24,yy+14,name,14),
              f'<rect x="{left}" y="{yy}" width="{ww:.2f}" height="18" rx="3" fill="{terracotta}"/>',
              label(left+ww+9,yy+14,money(d,v),14)]
    a += [label(24,305,"B  /  Selected cash outflows · quarterly comparison",17,'font-weight="700"'),
          label(24,331,"Outlined: Q3 2025  /  Solid: Q3 2026  /  Same dollar scale as A",13)]
    for i,(name,earlier,later) in enumerate(c["cash_outflows"]):
        yy=349+52*i
        a.append(label(24,yy+22,name,14))
        for j,v in enumerate((earlier,later)):
            y=yy+20*j
            ww=v/scale*length
            color=PALETTE["capital_purchase"]
            if v:
                a.append(f'<rect x="{left}" y="{y}" width="{ww:.2f}" height="13" rx="2" '
                         f'fill="{color if j else "none"}" stroke="{color}"/>')
            else:
                a.append(f'<circle cx="{left}" cy="{y+6}" r="3" fill="{color}"/>')
            a.append(label(left+ww+9,y+11,money(d,v),13))
    a += [label(24,584,"C  /  People measures · not additive to A or B",17,'font-weight="700"'),
          label(24,614,"Stock-based compensation expense (rounded)",14),
          label(24,642,"Quarter-end employee count",14),
          label(470,590,"Q3 2025",13,'font-weight="700"'),
          label(700,590,"Q3 2026",13,'font-weight="700"')]
    for i,(sbc,employees) in enumerate(zip(c["sbc_note_rounded_usd_billions"],c["quarter_end_employees"])):
        x=470+230*i
        a += [label(x,614,f"${sbc:.1f}B",14),label(x,642,f"{employees:,} people",14)]
    a.append(label(24,677,"Stock compensation is part of expense reporting, not total payroll. Headcount is not a dollar measure.",13))
    bottom = color_key(a,699,[
        solid("Q3 2026 reported expenses","expense"),
        ("Q3 2025 cash outflows",PALETTE["capital_purchase"],"outline"),
        solid("Q3 2026 cash outflows","capital_purchase")])
    return svg(title,"Accrual expenses; selected cash uses; and separate workforce measures from Alphabet's SEC disclosures.",960,bottom+20,a)


def figures(key, d):
    validate(d)
    first = sankey(d) if "revenue_sources" in d else bridge(
        d, "Revenue to GAAP operating result", ("Revenue",d["revenue"]),
        [(k,-v,"expense") for k,v in d["expenses"]], ("Operating loss",d["operating_result"]),
        start_is_revenue=True)
    adjustments = [(k,v,"adjustment") for k,v in d["cash_adjustments"]]
    purchases = [(k,v,"capital_purchase") for k,v in d["cash_purchases"]]
    cash = bridge(d, "From profit to cash after capital purchases" if adjustments else
                  "Cash after property and software investment", tuple(d["cash_start"]),
                  adjustments+purchases, ("Free cash flow",d["free_cash_flow"]),
                  checkpoint_at=len(adjustments) or None)
    assets = dict(zip((f"{key}-{k}.svg" for k in ("revenue","cash","investment")), (first,cash,trend(d))))
    if "expense_mix" in d:
        assets[f"{key}-expense-mix.svg"] = mix_chart(d)
    if "allocation_comparison" in d:
        assets[f"{key}-allocation.svg"] = allocation_chart(d)
    return assets
