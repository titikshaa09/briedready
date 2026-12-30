import unittest

from src.analyzer import analyze_requirement


class TestRequirementAnalyzer(unittest.TestCase):

    def test_incomplete_requirement(self):
        result = analyze_requirement(
            "The application should support..."
        )

        self.assertEqual(result.status, "needs_clarification")
        self.assertEqual(len(result.findings), 1)
        self.assertEqual(result.findings[0].category, "completeness")

    def test_ambiguous_requirement(self):
        result = analyze_requirement(
            "The website should load quickly and support many users. "
            "The checkout should be easy to use."
        )

        self.assertEqual(result.status, "needs_clarification")
        self.assertEqual(len(result.findings), 3)

        categories = {
            finding.category for finding in result.findings
        }

        self.assertEqual(
            categories,
            {"performance", "scalability", "usability"}
        )

    def test_no_detected_ambiguity(self):
        result = analyze_requirement(
            "The application must display the company name."
        )

        self.assertEqual(result.status, "needs_clarification")
        self.assertEqual(len(result.findings), 0)
        self.assertTrue(result.confirmed_requirements)
        self.assertTrue(result.missing_information)

    def test_domain_specific_brief_and_classifications(self):
        result = analyze_requirement(
            "Build a modern website quickly. Add login and payment functionality."
        )

        self.assertEqual(len(result.unclear_requirements), 2)
        self.assertIn(
            "Add login and payment functionality.",
            result.confirmed_requirements,
        )
        self.assertTrue(
            any(
                item.topic == "Payment methods and provider"
                for item in result.missing_information
            )
        )
        self.assertIn(
            "high",
            {question.priority for question in result.prioritized_questions},
        )

    def test_mobile_app_request_is_analyzed_outside_website_domain(self):
        result = analyze_requirement(
            "Create an easy-to-use fitness app for iOS and Android."
        )

        self.assertTrue(result.unclear_requirements)
        self.assertTrue(
            any(
                item.topic == "Mobile platforms and devices"
                for item in result.missing_information
            )
        )

    def test_graphic_design_request_surfaces_delivery_details(self):
        result = analyze_requirement("Make an attractive logo for the cafe.")

        self.assertIn("attractive", {
            item.evidence for item in result.unclear_requirements
        })
        self.assertTrue(
            any(
                item.topic == "Source files and export formats"
                for item in result.missing_information
            )
        )

    def test_marketing_request_flags_unmeasured_outcome(self):
        result = analyze_requirement("Increase brand awareness quickly.")

        self.assertEqual(len(result.unclear_requirements), 2)
        self.assertTrue(
            any(
                item.topic == "Campaign measurement"
                for item in result.missing_information
            )
        )


if __name__ == "__main__":
    unittest.main()
