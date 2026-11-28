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

    def test_specific_copilot_and_stack_heading(self):
        x = classify(["Tools We Use (and You’ll Learn):", "GitHub Copilot, Microsoft 365 Copilot, Slack",
                      "Nice-to-Have Skills:", "Copilot", "Compensation", "Kubernetes"])
        self.assertEqual(x["tools"], {("GitHub Copilot", "explicit_stack"),
                                     ("Microsoft Copilot", "explicit_stack"), ("Slack", "explicit_stack")})
        self.assertEqual(x["duties"], 0)


if __name__ == "__main__":
    unittest.main()
