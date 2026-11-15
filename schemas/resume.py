from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class WorkExperience(BaseModel):
    company: str = Field(..., description="Company or organization name")
    role: str = Field(..., description="Job title / role")
    start_date: str = Field(..., description="Start date (e.g., Jul 2024 or 2024)")
    end_date: str = Field(..., description="End date (e.g., Present or Dec 2025)")
    bullets: List[str] = Field(default_factory=list, description="Quantified achievement bullet points")

class Project(BaseModel):
    name: str = Field(..., description="Project name")
    technologies: List[str] = Field(default_factory=list, description="Technologies used")
    year: Optional[str] = Field(None, description="Year or date of project")
    bullets: List[str] = Field(default_factory=list, description="Project achievement bullets")

class Education(BaseModel):
    degree: str = Field(..., description="Degree and major (e.g., Bachelor of Engineering in CS)")
    institution: str = Field(..., description="College or university name")
    year: Optional[str] = Field(None, description="Graduation year or date range")
    grade: Optional[str] = Field(None, description="CGPA / GPA / percentage")

class ContactInfo(BaseModel):
    location: Optional[str] = ""
    phone: Optional[str] = ""
    email: Optional[str] = ""
    linkedin: Optional[str] = ""
    github: Optional[str] = ""

class ResumeSchema(BaseModel):
    full_name: str = Field(..., description="Candidate's full name")
    contact: Dict[str, str] = Field(default_factory=dict, description="Contact details")
    summary: Optional[str] = Field(None, description="Professional summary")
    skills: Dict[str, List[str]] = Field(
        default_factory=dict,
        description="Categorized technical skills, e.g. {'Languages': [], 'Tools': [], 'Cloud': []}"
    )
    experience: List[WorkExperience] = Field(default_factory=list, description="Work experience items")
    projects: List[Dict[str, Any]] = Field(default_factory=list, description="Key projects")
    education: List[Dict[str, Any]] = Field(default_factory=list, description="Education records")
    certifications: List[str] = Field(default_factory=list, description="Certifications & recognition")
