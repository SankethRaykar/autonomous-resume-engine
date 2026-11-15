from typing import Dict, Any, List
from langgraph.graph import StateGraph, END

from schemas.state import AgentState
from schemas.resume import ResumeSchema
from ingestion.ocr_extractor import DocumentExtractor
from ingestion.document_parser import DocumentParser
from taxonomy.engine import TaxonomyEngine
from analyzer.jd_analyzer import JDAnalyzer
from analyzer.interrogator import Interrogator
from synthesizer.xyz_synthesizer import XYZSynthesizer
from scorer.ats_scorer import ATSScoringEngine
from compiler.page_budget import PageBudgetController

# Initialize singletons
taxonomy_engine = TaxonomyEngine()
xyz_synthesizer = XYZSynthesizer()

# --- NODE DEFINITIONS ---

def ocr_and_extract(state: AgentState) -> Dict[str, Any]:
    """
    LAYER 1: Ingestion, Multi-Modal OCR & Document Structuring.
    Runs layout-aware extraction and validates against canonical Pydantic ResumeSchema.
    """
    raw_input = state.get("raw_input", "")
    extracted_text = DocumentExtractor.extract(raw_input)
    parsed_profile = DocumentParser.to_canonical_schema(extracted_text)
    
    return {
        "raw_input": extracted_text,
        "parsed_profile": parsed_profile.model_dump()
    }

def branch_roles(state: AgentState) -> Dict[str, Any]:
    """
    LAYER 2: Taxonomy Engine & Dynamic Role Branching.
    Matches domain to vector taxonomy and suggests 3-5 sub-branch roles.
    Supports Universal Auto-Detection from the Job Description text.
    """
    domain_query = state.get("target_domain")
    target_jd = state.get("target_jd", "")

    # If domain is unset, empty, or set to Universal Auto-Detect, infer directly from JD!
    if not domain_query or "auto-detect" in domain_query.lower() or domain_query == "Universal":
        query_text = target_jd if target_jd.strip() else state.get("raw_input", "DevOps & Cloud")
        branching_result = taxonomy_engine.branch_roles(query_text)
    else:
        branching_result = taxonomy_engine.branch_roles(domain_query)
    
    selected = state.get("selected_role")
    if not selected and branching_result["branches"]:
        selected = branching_result["branches"][0]["title"]

    return {
        "target_domain": branching_result["domain"],
        "recommended_roles": branching_result["branches"],
        "selected_role": selected
    }

def analyze_jd(state: AgentState) -> Dict[str, Any]:
    """
    LAYER 3 & 4: JD Semantic Skill Extractor & Gap Analyzer + Interrogator Matrix.
    Extracts Tier-1 / Tier-2 skills, computes delta against resume, and constructs MCQ options.
    """
    target_jd = state.get("target_jd", "")
    parsed_profile_dict = state.get("parsed_profile", {})
    resume_obj = ResumeSchema(**parsed_profile_dict)
    
    # Extract JD skills
    extracted_jd_skills = JDAnalyzer.analyze_jd(target_jd)
    gap_result = JDAnalyzer.compute_gap(resume_obj, extracted_jd_skills)
    
    # Generate MCQ questions for human-in-the-loop
    mcq_options = Interrogator.generate_interrogation_matrix(gap_result["missing_tier1"])

    return {
        "jd_skills_matrix": extracted_jd_skills,
        "missing_skills": gap_result["missing_tier1"],
        "interrogation_options": mcq_options
    }

def interactive_wait_node(state: AgentState) -> Dict[str, Any]:
    """
    LAYER 4: Human-in-the-loop interruption point.
    If user_selections already present, preserves them or translates MCQ keys.
    """
    user_selections = state.get("user_selections") or {}
    interrogation_options = state.get("interrogation_options", [])
    
    # If already provided in verified_skills format, preserve directly
    if isinstance(user_selections, dict) and user_selections.get("verified_skills"):
        return {"user_selections": user_selections}

    # If no answers provided yet, auto-select option A for demonstration/headless mode
    if not user_selections and interrogation_options:
        auto_selections = {}
        for idx in range(len(interrogation_options)):
            auto_selections[f"group_{idx}"] = "A"
        user_selections = auto_selections
        
    applied = Interrogator.apply_user_selections(interrogation_options, user_selections)
    return {
        "user_selections": applied
    }

def synthesize_resume(state: AgentState) -> Dict[str, Any]:
    """
    LAYER 5: ATS Optimization & Resume Synthesis Engine.
    Rewrites bullets using Google XYZ structure and injects contextual keywords.
    """
    parsed_profile = state.get("parsed_profile", {})
    jd_skills = state.get("jd_skills_matrix", {"required": [], "optional": []})
    user_selections = state.get("user_selections", {})
    ats_report = state.get("ats_report", {})
    remediation_prompts = ats_report.get("remediation_prompts", [])
    
    target_jd = state.get("target_jd", "")
    api_key = state.get("api_key")
    llm_provider = state.get("llm_provider")

    # If dynamic API key/provider provided in state, update synthesizer LLM client
    if api_key and llm_provider:
        xyz_synthesizer.llm = LLMClient(provider=llm_provider, api_key=api_key)

    optimized = xyz_synthesizer.synthesize(
        base_resume_dict=parsed_profile,
        jd_skills=jd_skills,
        user_selections=user_selections,
        remediation_feedback=remediation_prompts,
        target_jd=target_jd
    )
    
    return {
        "optimized_resume_json": optimized.model_dump()
    }

def audit_ats_score(state: AgentState) -> Dict[str, Any]:
    """
    LAYER 6: Automated ATS Scoring Audit & Compilation Loop.
    Deterministic mathematical scoring:
    ATS Score = (0.35 * S_parse) + (0.35 * S_kw) + (0.15 * S_xyz) + (0.15 * S_density)
    """
    optimized_json = state.get("optimized_resume_json", {})
    jd_skills = state.get("jd_skills_matrix", {})
    
    score, report = ATSScoringEngine.calculate_mathematical_ats_score(
        resume_dict_or_obj=optimized_json,
        jd_text_or_skills=jd_skills
    )
    
    current_retry = state.get("retry_count", 0) + 1
    
    return {
        "ats_score": score,
        "ats_report": report.model_dump(),
        "retry_count": current_retry
    }

def compile_typst_pdf(state: AgentState) -> Dict[str, Any]:
    """
    LAYER 7: Deterministic 1-Page Layout Compiler.
    Compiles optimized resume into Typst and enforces strict 1-page budget.
    """
    optimized_json = state.get("optimized_resume_json", {})
    pdf_path, pages, meta = PageBudgetController.compile_strict_1page(
        resume_dict_or_obj=optimized_json,
        output_pdf_path="output/optimized_resume.pdf"
    )
    
    return {
        "pdf_path": pdf_path
    }

# --- CONDITIONAL ROUTING ---

def check_ats_threshold(state: AgentState) -> str:
    """
    Self-correction loop:
    If ATS score >= 90.0 or retries >= 3, proceed to compile.
    Else loop back to synthesize_resume with remediation feedback.
    """
    score = state.get("ats_score", 0.0)
    retry_count = state.get("retry_count", 0)
    
    if score >= 90.0:
        return "approved"
    elif retry_count >= 3:
        return "approved"
    else:
        return "needs_revision"

# --- WORKFLOW GRAPH COMPILATION ---

def build_workflow() -> StateGraph:
    workflow = StateGraph(AgentState)

    workflow.add_node("ocr_and_extract", ocr_and_extract)
    workflow.add_node("branch_roles", branch_roles)
    workflow.add_node("analyze_jd", analyze_jd)
    workflow.add_node("interactive_wait", interactive_wait_node)
    workflow.add_node("synthesize_resume", synthesize_resume)
    workflow.add_node("audit_ats_score", audit_ats_score)
    workflow.add_node("compile_typst_pdf", compile_typst_pdf)

    workflow.set_entry_point("ocr_and_extract")
    workflow.add_edge("ocr_and_extract", "branch_roles")
    workflow.add_edge("branch_roles", "analyze_jd")
    workflow.add_edge("analyze_jd", "interactive_wait")
    workflow.add_edge("interactive_wait", "synthesize_resume")
    workflow.add_edge("synthesize_resume", "audit_ats_score")

    workflow.add_conditional_edges(
        "audit_ats_score",
        check_ats_threshold,
        {
            "approved": "compile_typst_pdf",
            "needs_revision": "synthesize_resume"
        }
    )
    workflow.add_edge("compile_typst_pdf", END)

    return workflow

resume_app = build_workflow().compile()
