import unittest

from pipeline.ai_jobs_map.company_work_shape import aggregate, classify


class TestCompanyWorkShape(unittest.TestCase):
    def test_duties_multilabel_and_qualifications(self):
        x = classify(["About us", "We use ChatGPT and deploy AI products.",
                      "What you’ll do:", "Design and build Python tools.",
                      "What you'll bring:", "Experience with Claude or Gemini.",
                      "Preferred:", "Experience with AWS.",
                      "Benefits:", "You will excel and go far."])
        self.assertEqual(x["diagnostic"], 1)
        self.assertAlmostEqual(x["phases"]["Plan"], .5)
        self.assertEqual(x["tools"], {("Python", "duties"), ("Claude", "requirements"),
                                     ("Gemini", "requirements"), ("AWS", "preferred")})
        self.assertEqual(x["ai"], set())

    def test_missing_not_a_negative_tool_reading(self):
        rows = {"a": {}, "b": {}, "c": {}}
        descriptions = {
            "a": {"state": "live", "blocks": ["Responsibilities:", "Build with Python and SQL. " * 8]},
            "b": {"state": "gone", "blocks": ["Responsibilities:", "Build with Python and SQL. " * 8]},
        }
        x = aggregate(rows, descriptions)
        self.assertEqual(x["postings_observed"], 3)
        self.assertEqual(x["usable_descriptions"], 1)
        self.assertEqual(x["tool_mentions"]["Python"]["postings"], 1)
        self.assertEqual(sum(x["phase_equivalents"].values()), x["diagnostic_units"])

    def test_phase_measures_weight_ads_differently(self):
        a = "Build the software tools for the reporting team. "
        b = "Test the equipment for the operations team. "
        x = aggregate({k: {} for k in "abc"}, {
            "a": {"state": "live", "blocks": ["Duties:", a * 5 + b]},
            "b": {"state": "live", "blocks": ["Duties:", b * 5]},
        })
        m = x["phase_by_ad"]
        self.assertEqual(m["ads_with_classifiable_duties"], 2)
        self.assertEqual(m["ads_with_phase"]["Produce"], 1)
        self.assertEqual(m["ads_with_phase"]["Check"], 2)
        self.assertEqual(x["phase_equivalents"]["Produce"], 5)
        self.assertAlmostEqual(m["ad_normalized_share"]["Produce"], 5 / 12, places=6)
        self.assertIsNone(aggregate({}, {})["phase_by_ad"]["ad_normalized_share"]["Produce"])

    def test_specific_copilot_and_stack_heading(self):
        x = classify(["Tools We Use (and You’ll Learn):", "GitHub Copilot, Microsoft 365 Copilot, Slack",
                      "Nice-to-Have Skills:", "Copilot", "Compensation", "Kubernetes"])
        self.assertEqual(x["tools"], {("GitHub Copilot", "explicit_stack"),
                                     ("Microsoft Copilot", "explicit_stack"), ("Slack", "explicit_stack")})
        self.assertEqual(x["duties"], 0)


if __name__ == "__main__":
    unittest.main()
