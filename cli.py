import sys
from pathlib import Path
from schemas.state import AgentState
from workflow.graph import resume_app
from taxonomy.engine import TaxonomyEngine
from analyzer.jd_analyzer import JDAnalyzer
from analyzer.interrogator import Interrogator

def main():
    print("=" * 70)
    print("  AUTONOMOUS RESUME & ATS OPTIMIZATION ENGINE")
    print("  7-Layer End-to-End System (LangGraph + Typst + Deterministic ATS)")
    print("=" * 70)

    # 1. Input Resume
    sample_resume_text = """
SANKETH S RAYKAR
Bengaluru, India | +91-9876543210 | sanketh@example.com | linkedin.com/in/sanketh | github.com/sanketh

Technical Skills
Languages: Python, Java, SQL, TypeScript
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

    print("\n[Layer 1: Ingestion & Document Structuring]")
    resume_file = input("Enter path to Resume PDF/Text (or press Enter to use default sample): ").strip()
    if resume_file and Path(resume_file).exists():
        raw_input = Path(resume_file).read_text(encoding="utf-8", errors="ignore")
    else:
        print("Using standard candidate profile.")
        raw_input = sample_resume_text

    # 2. Target Domain & Role Branching
    print("\n[Layer 2: Taxonomy Engine & Dynamic Role Branching]")
    engine = TaxonomyEngine()
    print("Available domains:")
    for idx, d in enumerate(engine.list_all_domains(), start=1):
        print(f"  {idx}. {d}")
        
    domain_choice = input("\nEnter domain name or number (default: DevOps & Cloud): ").strip()
    if domain_choice.isdigit() and 1 <= int(domain_choice) <= len(engine.list_all_domains()):
        target_domain = engine.list_all_domains()[int(domain_choice) - 1]
    elif domain_choice:
        target_domain = domain_choice
    else:
        target_domain = "DevOps & Cloud"

    branch_result = engine.branch_roles(target_domain)
    print(f"\nDiscovered {len(branch_result['branches'])} probabilistic role branches for '{branch_result['domain']}':")
    for idx, b in enumerate(branch_result["branches"], start=1):
        print(f"  [{idx}] {b['title']}")
        print(f"      Primary Focus: {b['primary_focus']}")

    role_idx_input = input("\nSelect target role number (default: 1): ").strip()
    sel_idx = int(role_idx_input) - 1 if role_idx_input.isdigit() and 1 <= int(role_idx_input) <= len(branch_result["branches"]) else 0
    selected_role = branch_result["branches"][sel_idx]["title"]
    print(f"Selected Role: {selected_role}")

    # 3. Target Job Description
    print("\n[Layer 3: Target Job Description]")
    default_jd = """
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
    jd_input = input("Enter path to JD file (or press Enter to use default target JD): ").strip()
    if jd_input and Path(jd_input).exists():
        target_jd = Path(jd_input).read_text(encoding="utf-8", errors="ignore")
    else:
        target_jd = default_jd

    # 4. Interactive Multiple Choice Questioning (Layer 4 HITL)
    print("\n[Layer 4: Interactive Multiple-Choice Interrogator]")
    print("Analyzing JD required vs resume skills to detect gaps without hallucination...")
    
    extracted_skills = JDAnalyzer.analyze_jd(target_jd)
    from schemas.resume import ResumeSchema
    from ingestion.document_parser import DocumentParser
    temp_parsed = DocumentParser.to_canonical_schema(raw_input)
    gap = JDAnalyzer.compute_gap(temp_parsed, extracted_skills)
    
    mcq_groups = Interrogator.generate_interrogation_matrix(gap["missing_tier1"])
    user_selections = {}

    if mcq_groups:
        print("\nThe target Job Description requires proficiency in areas not yet detailed in your resume:")
        for idx, g in enumerate(mcq_groups):
            print(f"\n--- [Option Group {idx + 1}: {g['group_title']}] ---")
            print(f"Context: {g['description']}")
            for opt in g["options"]:
                scope_str = f" ({opt['scope']})" if opt["scope"] else ""
                print(f"  [{opt['key']}] {opt['label']}{scope_str}")
                
            ans = input(f"Select option [A/B/C/D] (default: A): ").strip().upper()
            if ans not in ["A", "B", "C", "D"]:
                ans = "A"
            user_selections[f"group_{idx}"] = ans
    else:
        print("No missing core technical gaps detected!")

    applied_selections = Interrogator.apply_user_selections(mcq_groups, user_selections)

    # 5. Execute LangGraph State Machine
    print("\n[Executing LangGraph State Machine Workflow...]")
    initial_state: AgentState = {
        "raw_input": raw_input,
        "target_domain": target_domain,
        "selected_role": selected_role,
        "target_jd": target_jd,
        "user_selections": applied_selections,
        "retry_count": 0
    }

    final_state = resume_app.invoke(initial_state)

    # 6. Report Results
    report = final_state.get("ats_report", {})
    total_score = final_state.get("ats_score", 0.0)
    pdf_path = final_state.get("pdf_path", "")

    print("\n" + "=" * 70)
    print("  AUTOMATED ATS AUDIT & SCORING REPORT")
    print("=" * 70)
    print(f"Total ATS Score: {total_score:.1f} / 100.0  ({'PASSED >= 90' if total_score >= 90 else 'NEEDS ATTENTION'})")
    print(f"  • Parsability (S_parse, Weight 35%):       {report.get('s_parse', 0):.1f} / 100.0")
    print(f"  • Keyword Match (S_kw, Weight 35%):        {report.get('s_kw', 0):.1f} / 100.0")
    print(f"  • XYZ Impact Metrics (S_xyz, Weight 15%):   {report.get('s_xyz', 0):.1f} / 100.0")
    print(f"  • Keyword Density (S_density, Weight 15%):  {report.get('s_density', 0):.1f} / 100.0")
    print("-" * 70)
    print(f"Metric Bullet %: {report.get('metric_bullet_percentage', 0):.1f}% (Target: >= 70%)")
    print(f"Action Verb %:   {report.get('action_verb_percentage', 0):.1f}% (Target: >= 80%)")
    print(f"Matched Tier-1:  {', '.join(report.get('matched_tier1', []))}")
    if report.get('skills_in_skills_only'):
        print(f"Skills in Skills Only (Context Needed): {', '.join(report.get('skills_in_skills_only', []))}")
    print("-" * 70)
    print(f"Compiled 1-Page Typst PDF: {pdf_path}")
    print("=" * 70)

if __name__ == "__main__":
    main()
