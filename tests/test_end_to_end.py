import unittest
from pathlib import Path
from schemas.state import AgentState
from workflow.graph import resume_app

class TestEndToEndWorkflow(unittest.TestCase):
    def test_full_agent_workflow(self):
        raw_resume = """
SANKETH S RAYKAR
Bengaluru, India | +91-XXXXXXXXXX | email@domain.com | linkedin.com/in/sanketh | github.com/sanketh

Technical Skills
Core Languages: Python, Java, SQL, TypeScript
Frameworks & Tools: FastAPI, LangGraph, vLLM, Docker, Next.js
Cloud & DevOps: AWS (Fargate, S3), Redis, CI/CD, Git

Professional Experience
AI Researcher & Agentic AI Engineer | Truefocus Automation | Jul 2025 – Present
- Architected agentic automation workflows using LangGraph and browser automation, cutting manual testing overhead by 42%.
- Integrated local VLM and OCR pipelines to parse unstructured tabular documents with 98.4% field accuracy.
- Containerized LLM worker nodes with Docker and AWS Fargate, maintaining sub-300ms API response latencies.

Key Projects
Autonomous Resume & ATS Optimization Engine | Python, LangGraph, Typst | 2026
- Engineered a stateful multi-agent system executing OCR extraction, JD gap analysis, and automated ATS compliance scoring.
- Implemented deterministic mathematical scoring auditing that consistently yields >= 90% keyword match against target JDs.

Education
Bachelor of Engineering in Information Science | CGPA: 8.7/10 | 2021 – 2025
Vivekananda Institute of Technology, Bangalore
"""

        target_jd = """
Senior Infrastructure & Platform Engineer
Requirements:
- Minimum 3+ years experience in Distributed Systems and Cloud Infrastructure.
- Required proficiency in Kubernetes, Terraform, Docker, and CI/CD pipelines.
- Hands-on experience with Message Brokers (Apache Kafka or RabbitMQ) for streaming data pipelines.
- Deep expertise in relational database scaling with PostgreSQL and Redis caching.
- Proven track record of reducing latency and maintaining 99.99% high availability.
Nice to have:
- Experience with ArgoCD, GitOps, Prometheus, and Grafana monitoring.
"""

        initial_state: AgentState = {
            "raw_input": raw_resume,
            "target_domain": "DevOps & Cloud",
            "selected_role": "Platform / Infrastructure Engineer",
            "target_jd": target_jd,
            "user_selections": {
                "verified_skills": [
                    {"name": "Apache Kafka", "scope": "Cluster administration, topic partitions", "category": "Frameworks & Tools"},
                    {"name": "Kubernetes", "scope": "Deployment manifests, horizontal pod autoscaling", "category": "Cloud & DevOps"},
                    {"name": "Terraform", "scope": "Infrastructure as code, remote state locking", "category": "Cloud & DevOps"},
                    {"name": "PostgreSQL", "scope": "Complex query optimization, indexing", "category": "Databases"}
                ]
            },
            "retry_count": 0
        }

        # Run compiled LangGraph workflow
        final_state = resume_app.invoke(initial_state)

        # Assertions
        self.assertIn("ats_score", final_state)
        ats_score = final_state["ats_score"]
        self.assertGreaterEqual(ats_score, 90.0, f"ATS Score {ats_score} should be >= 90.0")

        self.assertIn("pdf_path", final_state)
        pdf_path = Path(final_state["pdf_path"])
        self.assertTrue(pdf_path.exists())
        self.assertGreater(pdf_path.stat().st_size, 1000)

if __name__ == "__main__":
    unittest.main()
