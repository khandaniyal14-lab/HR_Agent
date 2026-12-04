import unittest

from app.resumes.screening import validate_screening


class ScreeningValidationTests(unittest.TestCase):
    def test_score_above_50_requires_both_lists(self):
        with self.assertRaises(ValueError):
            validate_screening({"score": 60, "reason": "fit", "strengths": ["Python"], "weaknesses": []})
        with self.assertRaises(ValueError):
            validate_screening({"score": 60, "reason": "fit", "strengths": [], "weaknesses": ["No ML work"]})

    def test_score_of_50_can_omit_lists(self):
        result = validate_screening({"score": 50, "reason": "borderline", "strengths": [], "weaknesses": []})
        self.assertEqual(result["score"], 50.0)

    def test_score_above_50_with_both_lists_is_kept(self):
        result = validate_screening({
            "score": 61,
            "reason": "partial fit",
            "strengths": ["Relevant projects"],
            "weaknesses": ["Missing the required degree"],
        })
        self.assertEqual(result["strengths"], ["Relevant projects"])
        self.assertEqual(result["weaknesses"], ["Missing the required degree"])


if __name__ == "__main__":
    unittest.main()
