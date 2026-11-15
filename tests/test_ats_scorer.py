import unittest
from schemas.resume import ResumeSchema, WorkExperience
from scorer.ats_scorer import ATSScoringEngine
from analyzer.jd_analyzer import JDAnalyzer

class TestATSScorer(unittest.TestCase):
    def setUp(self):
        self.sample_resume = ResumeSchema(
            full_name="Sanketh S Raykar",
            contact={"email": "sanketh@example.com", "location": "Bengaluru, India", "phone": "+91-9876543210"},
            skills={
                "Languages": ["Python", "SQL"],
                "Tools": ["Docker", "Kubernetes", "PostgreSQL", "FastAPI"],
                "Cloud": ["AWS", "CI/CD"]
            },
            experience=[
                WorkExperience(
                    company="Truefocus Automation",
                    role="AI Researcher",
                    start_date="Jul 2025",
                    end_date="Present",
                    bullets=[
                        "Architected agentic automation workflows using LangGraph and Docker, cutting testing overhead by 42%.",
                        "Engineered high-throughput microservices with FastAPI and PostgreSQL, serving 10M+ daily requests with 99.9% uptime."
                    ]
                )
            ],
            projects=[],
            education=[
                {"degree": "Bachelor of Engineering", "institution": "VTU", "year": "2021 – 2025", "grade": "8.7 CGPA"}
            ]
        )
        self.sample_jd_skills = {
            "required": ["Python", "Docker", "FastAPI", "PostgreSQL"],
            "optional": ["Kubernetes", "CI/CD"]
        }

    def test_parsability_evaluation(self):
        score, reasons = ATSScoringEngine.evaluate_parsability(self.sample_resume)
        self.assertGreaterEqual(score, 90.0)
        self.assertEqual(len(reasons), 0)

    def test_xyz_impact_evaluation(self):
        score, metric_pct, verb_pct, unquantified = ATSScoringEngine.evaluate_xyz_impact(self.sample_resume)
        # 100% of bullets in setUp have metrics ("42%", "10M+", "99.9%") and strong verbs ("Architected", "Engineered")
        self.assertEqual(metric_pct, 100.0)
        self.assertEqual(verb_pct, 100.0)
        self.assertEqual(score, 100.0)

    def test_mathematical_ats_score_formula(self):
        score, report = ATSScoringEngine.calculate_mathematical_ats_score(
            self.sample_resume, self.sample_jd_skills
        )
        # Expected formula: 0.35 * S_parse + 0.35 * S_kw + 0.15 * S_xyz + 0.15 * S_density
        self.assertGreaterEqual(score, 90.0)
        self.assertTrue(report.passed_audit)
        self.assertIn("Python", report.matched_tier1)
        self.assertIn("Docker", report.matched_tier1)

if __name__ == "__main__":
    unittest.main()
