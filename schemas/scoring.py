from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class ATSScoringReport(BaseModel):
    total_score: float = Field(..., ge=0, le=100, description="Overall ATS Score (target >= 90)")
    s_parse: float = Field(..., ge=0, le=100, description="Parsability score (Weight: 35%)")
    s_kw: float = Field(..., ge=0, le=100, description="Keyword Match score (Weight: 35%)")
    s_xyz: float = Field(..., ge=0, le=100, description="XYZ Metrics & Action Verbs score (Weight: 15%)")
    s_density: float = Field(..., ge=0, le=100, description="Keyword Density score (Weight: 15%)")
    
    passed_audit: bool = Field(..., description="Whether total score meets or exceeds 90.0")
    
    # Detailed diagnosis
    matched_tier1: List[str] = Field(default_factory=list)
    matched_tier2: List[str] = Field(default_factory=list)
    missing_tier1: List[str] = Field(default_factory=list)
    missing_tier2: List[str] = Field(default_factory=list)
    skills_in_skills_only: List[str] = Field(
        default_factory=list,
        description="Keywords in Skills section that lack context in Experience bullets"
    )
    metric_bullet_percentage: float = Field(0.0, description="Percentage of bullets with measurable metrics")
    action_verb_percentage: float = Field(0.0, description="Percentage of bullets starting with strong action verbs")
    stuffed_keywords: List[str] = Field(default_factory=list, description="Keywords exceeding 2-3 occurrences")
    
    remediation_prompts: List[str] = Field(
        default_factory=list,
        description="Actionable remediation feedback for the synthesis node"
    )
    details: Dict[str, Any] = Field(default_factory=dict)
