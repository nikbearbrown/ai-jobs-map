import json
import re
import unittest
from datetime import date, timedelta
from pathlib import Path
from xml.etree import ElementTree

from finance_charts import PALETTE, figures, mix_shares, result_color, validate

from build_preview import (HERE, PHASES, board_chart, board_series, example_weeks, phase_state, profile,
                           release_state, reported_departments, trend_points, trends)


class PreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orgs = json.loads((HERE.parent/'figures/pilot-results.json').read_text())['organizations']
        cls.sources = json.loads((HERE.parent/'cohort.json').read_text())

    def test_form_energy(self):
        o = self.orgs[0]
        page = profile(o, self.sources[0], '2026-11-11')
        self.assertIn('150 of 204 (73.5%)', page)
        self.assertIn('101 of 204 (49.5%)', page)
        self.assertIn('across 10 usable descriptions', page)
        self.assertIn('7 observed postings. Tool results aren’t available', page)

    def test_hubspot(self):
        page = profile(self.orgs[1], self.sources[1], '2026-11-11')
        self.assertIn('Headline bars withheld', page)
        self.assertIn('49 of 121', page)
        self.assertIn('107 of 124', page)
        self.assertIn('2 of 105', page)

    def test_cloudflare_remainder_and_scope(self):
        o = self.orgs[2]
        self.assertEqual(reported_departments(o)[-1], ('Other or unreported departments', 117))
        self.assertEqual(sum(n for _,n in reported_departments(o)), 473)
        self.assertIn('Department filter for tools only', profile(o, self.sources[2], '2026-11-11'))

    def test_provisional_gates(self):
        self.assertEqual(phase_state(29, 30), 'withheld')
        self.assertEqual(phase_state(39, 100), 'withheld')
        self.assertEqual(phase_state(40, 100), 'low coverage')
        self.assertEqual(phase_state(70, 100), 'shown')
        self.assertEqual(phase_state(0, 0), 'withheld')

    def test_trend_gate(self):
        records = [dict(date=(date(2026,11,1)+timedelta(days=7*i)).isoformat(),
                        board='a', method='m1', population='open',
                        complete=True, reviewed=True, classified=90, readable=100) for i in range(4)]
        self.assertEqual(release_state(records[:1]), 'one snapshot')
        self.assertEqual(release_state(records[:2]), 'two-window comparison')
        self.assertEqual(release_state(records), 'trend')
        for k,v in [('method','m2'),('population','new'),('board','b'),('complete',False),
                    ('classified',40),('reviewed',False),('date','2026-11-24')]:
            self.assertEqual(release_state([*records[:3], dict(records[3], **{k:v})]), 'not comparable')
        self.assertEqual(release_state([records[0], records[2], records[3]]), 'two-window comparison')

    def test_raw_and_fixed_mix(self):
        for i in range(len(PHASES)):
            points = list(trend_points(example_weeks(), i))
            self.assertAlmostEqual(points[0][3], points[0][4])
        p = list(trend_points(example_weeks(), PHASES.index('Check')))
        self.assertAlmostEqual(p[-1][3] - p[0][3], 22.5)
        self.assertAlmostEqual(p[-1][4] - p[0][4], 15)
        view = trends(self.orgs, '2026-11-11')
        self.assertIn('Fictional demonstration · no real employer', view)
        self.assertIn('No observed duty or tool trend yet', view)

    def test_board_receipts(self):
        cohort = {o['organization_id']: o for o in self.sources}
        receipts = json.loads((HERE/'board-receipts.json').read_text())
        series = board_series(receipts, cohort)
        self.assertEqual([p[2] for p in series],
                         [[205, 122, 464], [210, 147, 479], [211, 141, 503], [211, 141, 532]])
        self.assertEqual(board_series([receipts[0], receipts[2]], cohort)[1],
                         ('2026-11-14', None, [None, None, None]))
        boards = receipts[0]['boards']
        boards['form-energy']['postings'] = 0
        boards['hubspot']['read_ok'] = False
        boards['cloudflare']['board'] = 'other'
        self.assertEqual(board_series(receipts, cohort)[0][2], [0, None, None])

    def test_observed_graph_and_paper_embeddings(self):
        cohort = {o['organization_id']: o for o in self.sources}
        receipts = json.loads((HERE/'board-receipts.json').read_text())
        chart = board_chart(receipts, cohort)
        self.assertEqual(chart, (HERE/'observed-board-counts.svg').read_text())
        self.assertEqual(chart.count('<circle'), 12)
        self.assertIn('Cloudflare · 532', chart)
        missing = board_chart([receipts[0], receipts[2]], cohort)
        self.assertEqual(missing.count('<circle'), 6)
        self.assertNotIn('stroke-width="3"', missing)
        paper = HERE.parents[2] / 'paper/dataset-manuscript.md'
        refs = re.findall(r'!\[Figure (\d+)\. [^\]]+\]\(([^)]+)\)', paper.read_text())
        self.assertEqual([n for n,_ in refs], [str(i) for i in range(1,15)])
        for _, ref in refs:
            self.assertTrue(ElementTree.parse(paper.parent/ref).getroot().tag.endswith('svg'))
        for n,_ in refs:
            self.assertIn(f'**Figure {n}.', paper.read_text())

    def test_financials(self):
        financials = json.loads((HERE/'financials.json').read_text())
        body = (HERE/'index.html').read_text()
        for key, filing in financials.items():
            validate(filing)
            for filename, markup in figures(key, filing).items():
                self.assertEqual(markup, (HERE/filename).read_text())
                self.assertIn('<desc>', markup)
                chart = ElementTree.fromstring(markup)
                key = chart.find(".//*[@class='color-key']")
                self.assertIsNotNone(key, filename)
                self.assertGreaterEqual(sum(1 for el in key if el.tag.endswith('rect')), 2)
                self.assertIn("Color key", ''.join(key.itertext()))
            with self.assertRaises(ValueError):
                validate(dict(filing, free_cash_flow=filing['free_cash_flow']+1))
        cloud = body.split('data-profile="cloudflare"',1)[1].split('</article>',1)[0]
        self.assertIn("Metacognitive",cloud)
        self.assertLess(cloud.index("What kind of AI work"),cloud.index("What the business does"))
        self.assertEqual(cloud.count('class="finance-chart"'),3)
        self.assertIn('data-profile="alphabet"',body)
        self.assertIn('not a census, an open-as-of snapshot', body)

    def test_shared_financial_colors(self):
        def color(filename, name, attr="fill"):
            chart = ElementTree.parse(HERE/filename)
            return chart.find(f".//*[@data-series='{name}']").get(attr)

        self.assertEqual(color("alphabet-revenue.svg", "Operating income", "stroke"), PALETTE["positive"])
        self.assertEqual(color("cloudflare-revenue.svg", "Operating loss"), PALETTE["negative"])
        self.assertEqual(color("alphabet-cash.svg", "Free cash flow"), PALETTE["negative"])
        self.assertEqual(color("cloudflare-cash.svg", "Free cash flow"), PALETTE["positive"])
        self.assertEqual(color("cloudflare-revenue.svg", "Revenue"), PALETTE["revenue"])
        self.assertEqual(color("cloudflare-revenue.svg", "Research and development"), PALETTE["expense"])
        self.assertEqual(color("alphabet-revenue.svg", "Research and development", "stroke"), PALETTE["expense"])
        self.assertEqual(color("alphabet-cash.svg", "Depreciation"), PALETTE["adjustment"])
        self.assertEqual(color("alphabet-cash.svg", "Operating assets and liabilities"), PALETTE["adjustment"])
        self.assertEqual(result_color(0), PALETTE["adjustment"])
        self.assertEqual(PALETTE["revenue"], "#525D64")
        self.assertEqual(PALETTE["negative"], "#B1123A")
        cash = (HERE/'alphabet-cash.svg').read_text()
        self.assertEqual(cash.count('fill="url(#adjustment-stripes)"'), 7)
        self.assertIn("Cash-flow reconciliation adjustments", cash)
        self.assertNotIn("#1D4ED8", (HERE/'alphabet-revenue.svg').read_text())

    def test_spending_mix_and_takeaways(self):
        filing = json.loads((HERE/'financials.json').read_text())['alphabet']
        shares = mix_shares(filing)
        self.assertEqual(len(shares), 8)
        for _, row, _ in shares:
            self.assertAlmostEqual(sum(row), 100)
        self.assertAlmostEqual(shares[-1][1][1], 100*20640/127577)
        with self.assertRaises(ValueError):
            mix_shares(dict(filing, expense_mix=filing['expense_mix'][::2]))
        body = (HERE/'index.html').read_text()
        for figure in re.findall(r'<figure>.*?</figure>', body, re.DOTALL):
            self.assertIn('<figcaption class="takeaway">', figure)
        self.assertIn("13.6% to 16.2%", body)
        chart = ElementTree.parse(HERE/'alphabet-expense-mix.svg')
        self.assertEqual(chart.find(".//*[@data-series='Operating profit']").get("fill"),
                         PALETTE["positive"])

    def test_resource_allocation_labels_and_zero(self):
        filing = json.loads((HERE/'financials.json').read_text())['alphabet']
        c = filing['allocation_comparison']
        cash = {name:(earlier,later) for name,earlier,later in c['cash_outflows']}
        self.assertEqual(cash['Stock repurchases'], (11504,0))
        self.assertEqual(cash['Property and equipment purchases'][1], -filing['cash_purchases'][0][1])
        svg = (HERE/'alphabet-allocation.svg').read_text()
        for text in ("$0.000","$51.355","204,757 people","not total payroll"):
            self.assertIn(text,svg)

    def test_google_walkthrough(self):
        body = (HERE/'index.html').read_text()
        self.assertIn('<option value="alphabet" selected>Google / Alphabet</option>', body)
        profile = body.split('data-profile="alphabet"',1)[1].split('</article>',1)[0]
        self.assertLess(profile.index('Shape of advertised work'), profile.index('What the business does'))
        examples = json.loads((HERE/'google-careers-examples.json').read_text())['roles']
        self.assertEqual(len({r['source'] for r in examples}), 4)
        for role in examples:
            self.assertIn(role['phase'], profile)
        self.assertIn('No Google-wide duty', profile)

    def test_generated_assets(self):
        body = (HERE/'index.html').read_text()
        self.assertNotIn('<!-- PROFILES -->', body)
        for svg in HERE.glob('*.svg'):
            ElementTree.parse(svg)
        self.assertIn('data-profile="form-energy"', body)
        self.assertIn('data-profile="hubspot"', body)
        self.assertIn('data-profile="cloudflare"', body)


if __name__ == '__main__':
    unittest.main()
