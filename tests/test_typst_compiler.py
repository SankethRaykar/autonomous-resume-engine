import unittest
from pathlib import Path
from schemas.resume import ResumeSchema, WorkExperience
from compiler.typst_compiler import TypstCompiler
from compiler.page_budget import PageBudgetController

class TestTypstCompiler(unittest.TestCase):
    def setUp(self):
        self.sample_resume = ResumeSchema(
            full_name="Sanketh S Raykar",
            contact={"email": "sanketh@domain.com", "phone": "+91-XXXXXXXXXX", "location": "Bengaluru, India"},
            skills={
                "Core Languages": ["Python", "Java", "SQL", "TypeScript"],
                "Frameworks & Tools": ["FastAPI", "LangGraph", "vLLM", "Docker", "Next.js"],
                "Cloud & DevOps": ["AWS (Fargate, S3)", "Redis", "CI/CD", "Git"]
            },
            experience=[
                WorkExperience(
                    company="Truefocus Automation",
                    role="AI Researcher & Agentic AI Engineer",
                    start_date="Jul 2025",
                    end_date="Present",
                    bullets=[
                        "Architected agentic automation workflows using LangGraph and browser automation, cutting manual testing overhead by 42%.",
                        "Integrated local VLM and OCR pipelines to parse unstructured tabular documents with 98.4% field accuracy.",
                        "Containerized LLM worker nodes with Docker and AWS Fargate, maintaining sub-300ms API response latencies."
                    ]
                )
            ],
            projects=[
                {
                    "name": "Autonomous Resume & ATS Optimization Engine",
                    "technologies": ["Python", "LangGraph", "Typst"],
                    "year": "2026",
                    "bullets": [
                        "Engineered a stateful multi-agent system executing OCR extraction, JD gap analysis, and automated ATS compliance scoring.",
                        "Implemented deterministic mathematical scoring auditing that consistently yields >= 90% keyword match against target JDs."
                    ]
                }
            ],
            education=[
                {
                    "degree": "Bachelor of Engineering in Information Science",
                    "institution": "Vivekananda Institute of Technology, Bangalore",
                    "year": "2021 – 2025",
                    "grade": "CGPA: 8.7/10"
                }
            ]
        )

    def test_typst_render_and_compile(self):
        markup = TypstCompiler.render_markup(self.sample_resume)
        self.assertIn("SANKETH S RAYKAR", markup)
        self.assertIn("Truefocus Automation", markup)
        
        out_pdf = Path("output/test_resume.pdf")
        pages = TypstCompiler.compile_to_pdf(markup, out_pdf)
        self.assertEqual(pages, 1)
        self.assertTrue(out_pdf.exists())

    def test_page_budget_controller_strict_1page(self):
        out_pdf, pages, meta = PageBudgetController.compile_strict_1page(
            self.sample_resume, output_pdf_path="output/test_budget.pdf"
        )
        self.assertEqual(pages, 1)
        self.assertTrue(Path(out_pdf).exists())

if __name__ == "__main__":
    unittest.main()
