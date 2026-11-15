from typing import TypedDict, List, Dict, Any, Optional

class AgentState(TypedDict, total=False):
    raw_input: str                      # Raw text or OCR output
    parsed_profile: Dict[str, Any]      # Canonical Resume JSON (ResumeSchema)
    target_domain: str                  # e.g., "DevOps & Cloud", "Fullstack", "Data Science"
    recommended_roles: List[Dict[str, str]] # Suggested sub-branch roles
    selected_role: str                  # User chosen role
    target_jd: str                      # Scraped or pasted JD
    jd_skills_matrix: Dict[str, List[str]] # {"required": [], "optional": []}
    missing_skills: List[str]           # Gap skills between JD and Resume
    interrogation_options: List[Dict[str, Any]] # Grouped MCQ options for HITL
    user_selections: Dict[str, Any]     # User answers to MCQ options
    optimized_resume_json: Dict[str, Any] # Synthesized ATS-optimized resume
    ats_score: float                    # Total ATS score (0-100)
    ats_report: Dict[str, Any]          # Full audit report with breakdown
    pdf_path: str                       # Output PDF path
    retry_count: int                    # Self-correction loop count
    error_message: Optional[str]
    api_key: Optional[str]              # Dynamic user-supplied API key
    llm_provider: Optional[str]         # "gemini", "groq", "openai", "mistral"
