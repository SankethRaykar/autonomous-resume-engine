import streamlit as st
import json
import os
from pathlib import Path

from schemas.state import AgentState
from workflow.graph import resume_app
from taxonomy.engine import TaxonomyEngine
from analyzer.jd_analyzer import JDAnalyzer
from analyzer.interrogator import Interrogator
from ingestion.document_parser import DocumentParser
from ingestion.ocr_extractor import DocumentExtractor

st.set_page_config(
    page_title="Autonomous Resume & ATS Optimization Engine",
    page_icon="📄",
    layout="wide"
)

# Custom Styling
st.markdown("""
<style>
    .main-title { font-size: 2.2rem; font-weight: 800; color: #1E293B; margin-bottom: 0.2rem; }
    .subtitle { font-size: 1.05rem; color: #64748B; margin-bottom: 1.5rem; }
    .score-badge-pass { background-color: #DCFCE7; color: #166534; padding: 4px 12px; border-radius: 9999px; font-weight: bold; }
    .score-badge-fail { background-color: #FEE2E2; color: #991B1B; padding: 4px 12px; border-radius: 9999px; font-weight: bold; }
    .metric-card { background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px; margin-bottom: 12px; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">Autonomous Resume & ATS Optimization Engine</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Deterministic 7-Layer Architecture: Ingestion → Taxonomy → Gap Analysis → HITL Interrogation → Google XYZ Synthesis → 90+ ATS Audit → Strict 1-Page Typst</div>', unsafe_allow_html=True)

# Sidebar: System Controls & API Status
with st.sidebar:
    st.header("⚙️ Configuration")
    tax_engine = TaxonomyEngine()
    domain_options = ["🌐 Auto-Detect from JD (Universal / All Domains)"] + tax_engine.list_all_domains()
    selected_domain = st.selectbox("Layer 2: Target Domain Scope", domain_options, index=0)
    
    st.divider()
    st.subheader("🧠 AI Intelligence & Reasoning")
    enable_ai = st.toggle("Enable AI Semantic Reasoning", value=True)
    if enable_ai:
        provider_choice = st.selectbox(
            "AI Model Provider",
            ["Google Gemini (Recommended)", "Groq (Llama 3.3 - Fast & Free)", "OpenAI (GPT-4o-mini)"],
            index=0
        )
        provider_key_map = {
            "Google Gemini (Recommended)": "gemini",
            "Groq (Llama 3.3 - Fast & Free)": "groq",
            "OpenAI (GPT-4o-mini)": "openai"
        }
        chosen_provider = provider_key_map[provider_choice]
        
        env_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") if chosen_provider == "gemini" else (os.getenv("GROQ_API_KEY") if chosen_provider == "groq" else os.getenv("OPENAI_API_KEY", ""))
        user_api_key = st.text_input(
            f"{chosen_provider.title()} API Key:",
            value=env_key or "",
            type="password",
            placeholder=f"Enter {chosen_provider.title()} API key..."
        )
        
        if user_api_key:
            st.success(f"✅ {chosen_provider.title()} AI connected for semantic reasoning!")
        else:
            st.info("💡 Paste your API key to let the AI correlate the JD and rewrite bullets intelligently.")
    else:
        chosen_provider = "heuristic"
        user_api_key = ""

    st.divider()
    st.subheader("7-Layer Pipeline Status")
    st.markdown(r"""
    - **L1 Ingestion:** Layout-aware OCR / PDF
    - **L2 Taxonomy:** Universal O*NET / ESCO Branching
    - **L3 Gap Analyzer:** Tier-1 vs Tier-2 Delta
    - **L4 Interrogator:** HITL Option Matrices
    - **L5 Synthesizer:** Google XYZ Enforcer
    - **L6 ATS Audit:** Formula Target $\ge 90/100$
    - **L7 Compiler:** Typst Deterministic 1-Page
    """)

# Default sample resume & JD constants
DEFAULT_RESUME = """SANKETH S RAYKAR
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

DEFAULT_JD = """Senior Infrastructure & Platform Engineer
Requirements:
- Minimum 3+ years experience in Distributed Systems and Cloud Infrastructure.
- Required proficiency in Kubernetes, Terraform, Docker, and CI/CD pipelines.
- Hands-on experience with Message Brokers (Apache Kafka or RabbitMQ) for streaming data pipelines.
- Deep expertise in relational database scaling with PostgreSQL and Redis caching.
- Proven track record of reducing latency and maintaining 99.99% high availability.
Nice to have:
- Experience with ArgoCD, GitOps, Prometheus, and Grafana monitoring.
"""

# Ensure session state has target_jd initialized
if "target_jd" not in st.session_state:
    st.session_state["target_jd"] = DEFAULT_JD

# Main Tabs
tab1, tab2, tab3, tab4 = st.tabs(["1. Input & Taxonomy", "2. JD Analysis & Skill Gaps", "3. Interactive Interrogator (HITL)", "4. ATS Audit & 1-Page PDF"])

# Tab 1: Input & Taxonomy
with tab1:
    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("Layer 1: Resume Document Ingestion")
        uploaded_file = st.file_uploader("Upload Resume (PDF, Image, or TXT)", type=["pdf", "png", "jpg", "jpeg", "txt"])
        
        if uploaded_file is not None:
            raw_resume_bytes = uploaded_file.read()
            raw_resume_text = DocumentExtractor.extract(raw_resume_bytes, file_name=uploaded_file.name)
            st.success(f"Extracted {len(raw_resume_text)} characters from {uploaded_file.name}")
        else:
            raw_resume_text = st.text_area("Or edit Candidate Profile text directly:", value=DEFAULT_RESUME, height=300)
            
        parsed_profile = DocumentParser.to_canonical_schema(raw_resume_text)
        with st.expander("View Canonical Pydantic Resume Schema (JSON)"):
            st.json(parsed_profile.model_dump())

    with col2:
        st.subheader("Layer 2: Role Branching & Specialization")
        current_jd = st.session_state.get("target_jd", DEFAULT_JD)
        if "Auto-Detect" in selected_domain:
            effective_query = current_jd if current_jd.strip() else raw_resume_text
            branch_result = tax_engine.branch_roles(effective_query)
            st.success(f"🌐 **Auto-Detected Domain:** {branch_result['domain']}")
        else:
            branch_result = tax_engine.branch_roles(selected_domain)
            st.write(f"Target Domain: **{branch_result['domain']}**")
        
        branch_options = [b["title"] for b in branch_result["branches"]] + ["Custom / As Specified in JD"]
        selected_role = st.radio("Select Target Specialization Role:", branch_options, index=0)
        
        for b in branch_result["branches"]:
            if b["title"] == selected_role:
                st.info(f"**Primary Focus:** {b['primary_focus']}")
                st.caption(f"**Core Target Skills:** {', '.join(b.get('tier1_skills', []))}")

# Tab 2: JD Analysis & Skill Gaps
with tab2:
    st.subheader("Layer 3: Target Job Description & Semantic Gap Extraction")
    target_jd = st.text_area("Paste Target Job Description (JD):", value=st.session_state.get("target_jd", DEFAULT_JD), height=180)
    st.session_state["target_jd"] = target_jd
    
    jd_skills = JDAnalyzer.analyze_jd(target_jd)
    gap = JDAnalyzer.compute_gap(parsed_profile, jd_skills)
    
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### 🎯 JD Required (Tier-1) Skills")
        for s in jd_skills["required"]:
            if s in gap["matched_tier1"]:
                st.markdown(f"- ✅ **{s}** *(Present in resume)*")
            else:
                st.markdown(f"- ⚠️ **{s}** *(Missing from resume)*")
                
    with c2:
        st.markdown("#### 🌟 JD Preferred (Tier-2) Skills")
        for s in jd_skills["optional"]:
            if s in gap["matched_tier2"]:
                st.markdown(f"- ✅ **{s}** *(Present)*")
            else:
                st.markdown(f"- ℹ️ **{s}** *(Optional gap)*")

# Tab 3: Interactive Interrogator (HITL)
with tab3:
    st.subheader("Layer 4: Human-in-the-Loop Multiple Choice Interrogator")
    st.markdown("Bridge technical gaps **without hallucination**. Select your depth of hands-on experience:")
    
    interrogation_groups = Interrogator.generate_interrogation_matrix(gap["missing_tier1"])
    user_answers = {}
    
    if not interrogation_groups:
        st.success("No missing Tier-1 technical gaps detected! Your resume matches all core qualifications.")
    else:
        for idx, group in enumerate(interrogation_groups):
            st.markdown(f"#### Option Group {idx + 1}: {group['group_title']}")
            st.caption(group['description'])
            
            option_labels = []
            for opt in group["options"]:
                if opt["scope"]:
                    option_labels.append(f"[{opt['key']}] {opt['label']} — {opt['scope']}")
                else:
                    option_labels.append(f"[{opt['key']}] {opt['label']}")
                    
            choice = st.radio(
                f"Select proficiency for {group['group_title']}:",
                option_labels,
                key=f"mcq_{idx}"
            )
            selected_key = choice[1] # Extracts 'A', 'B', etc.
            user_answers[f"group_{idx}"] = selected_key
            st.divider()

    applied_user_selections = Interrogator.apply_user_selections(interrogation_groups, user_answers)

# Tab 4: ATS Audit & 1-Page PDF
with tab4:
    st.subheader("Layer 5 & 6: ATS Synthesis, 90+ Audit & Typst Compilation")
    
    if st.button("🚀 Run End-to-End Optimization Loop", type="primary", use_container_width=True):
        with st.spinner("Executing LangGraph State Machine..."):
            initial_state: AgentState = {
                "raw_input": raw_resume_text,
                "target_domain": branch_result["domain"] if "Auto-Detect" in selected_domain else selected_domain,
                "selected_role": selected_role,
                "target_jd": target_jd,
                "user_selections": applied_user_selections,
                "retry_count": 0,
                "api_key": user_api_key if enable_ai and user_api_key else None,
                "llm_provider": chosen_provider if enable_ai and user_api_key else "heuristic"
            }
            
            final_state = resume_app.invoke(initial_state)
            st.session_state["final_state"] = final_state
            
    if "final_state" in st.session_state:
        fs = st.session_state["final_state"]
        score = fs.get("ats_score", 0.0)
        report = fs.get("ats_report", {})
        pdf_path = fs.get("pdf_path", "")
        
        # Score header
        col_s1, col_s2, col_s3, col_s4, col_s5 = st.columns(5)
        with col_s1:
            st.metric("Total ATS Score", f"{score:.1f} / 100", delta=f"{score - 90:.1f} vs Target")
        with col_s2:
            st.metric("Parsability (35%)", f"{report.get('s_parse', 0):.1f}")
        with col_s3:
            st.metric("Keyword Match (35%)", f"{report.get('s_kw', 0):.1f}")
        with col_s4:
            st.metric("XYZ Metrics (15%)", f"{report.get('s_xyz', 0):.1f}")
        with col_s5:
            st.metric("Density (15%)", f"{report.get('s_density', 0):.1f}")
            
        st.progress(min(1.0, score / 100.0))
        
        if score >= 90.0:
            st.success(f"🎉 ATS Score PASSED: {score:.1f} / 100 (Threshold >= 90.0 met)")
        else:
            st.warning(f"⚠️ ATS Score: {score:.1f} / 100 (Auditor auto-remediation applied)")

        # Detailed breakdown
        with st.expander("📊 Detailed ATS Audit Breakdown", expanded=True):
            b1, b2 = st.columns(2)
            with b1:
                st.write(rf"- **Metric Bullet %:** {report.get('metric_bullet_percentage', 0):.1f}% (Target: $\ge 70\%$)")
                st.write(rf"- **Action Verb %:** {report.get('action_verb_percentage', 0):.1f}% (Target: $\ge 80\%$)")
                st.write(f"- **Matched Tier-1:** {', '.join(report.get('matched_tier1', []))}")
            with b2:
                if report.get("skills_in_skills_only"):
                    st.write(f"- **Skills Needing Bullet Context:** {', '.join(report['skills_in_skills_only'])}")
                else:
                    st.write("- **Skills Context:** All skills contextualized in experience bullets ✅")
                st.write(f"- **Stuffed Keywords:** {report.get('stuffed_keywords') or 'None (Balanced density) ✅'}")

        # PDF Compilation Preview & Download
        if pdf_path and Path(pdf_path).exists():
            pdf_bytes = Path(pdf_path).read_bytes()
            st.success(f"✅ Typst PDF Compiled Successfully: Strict 1-Page Layout ({len(pdf_bytes)} bytes)")
            
            st.download_button(
                label="📥 Download ATS-Optimized 1-Page PDF",
                data=pdf_bytes,
                file_name="Optimized_ATS_Resume.pdf",
                mime="application/pdf",
                use_container_width=True
            )
