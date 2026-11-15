import re
from typing import Dict, List, Set, Any, Tuple, Optional
from schemas.resume import ResumeSchema

# Comprehensive ontology of common tech skills, synonyms, and categories
KNOWN_SKILLS_ONTOLOGY = {
    # Message brokers & streaming
    "kafka": {"name": "Apache Kafka", "category": "Frameworks & Tools", "group": "Message Brokers / Streaming", "synonyms": ["kafka", "apache kafka"]},
    "rabbitmq": {"name": "RabbitMQ", "category": "Frameworks & Tools", "group": "Message Brokers / Streaming", "synonyms": ["rabbitmq", "amqp"]},
    "sqs": {"name": "AWS SQS / SNS", "category": "Cloud & DevOps", "group": "Message Brokers / Streaming", "synonyms": ["sqs", "sns", "aws sqs", "aws sns"]},
    "celery": {"name": "Celery", "category": "Frameworks & Tools", "group": "Message Brokers / Streaming", "synonyms": ["celery"]},
    
    # Orchestration & Containers
    "kubernetes": {"name": "Kubernetes", "category": "Cloud & DevOps", "group": "Container Orchestration", "synonyms": ["kubernetes", "k8s"]},
    "docker": {"name": "Docker", "category": "Cloud & DevOps", "group": "Container Orchestration", "synonyms": ["docker", "containerization", "containers"]},
    "ecs": {"name": "AWS ECS", "category": "Cloud & DevOps", "group": "Container Orchestration", "synonyms": ["ecs", "aws ecs", "fargate"]},
    
    # Cloud & IaC
    "terraform": {"name": "Terraform", "category": "Cloud & DevOps", "group": "Infrastructure as Code", "synonyms": ["terraform", "tf", "iac"]},
    "aws": {"name": "AWS", "category": "Cloud & DevOps", "group": "Infrastructure as Code", "synonyms": ["aws", "amazon web services", "fargate", "s3", "ec2"]},
    "gcp": {"name": "GCP", "category": "Cloud & DevOps", "group": "Infrastructure as Code", "synonyms": ["gcp", "google cloud"]},
    "azure": {"name": "Azure", "category": "Cloud & DevOps", "group": "Infrastructure as Code", "synonyms": ["azure", "microsoft azure"]},
    "ci/cd": {"name": "CI/CD", "category": "Cloud & DevOps", "group": "DevOps Automation", "synonyms": ["ci/cd", "cicd", "ci / cd", "continuous integration"]},
    "github actions": {"name": "GitHub Actions", "category": "Cloud & DevOps", "group": "DevOps Automation", "synonyms": ["github actions", "gh actions"]},
    "argocd": {"name": "ArgoCD", "category": "Cloud & DevOps", "group": "DevOps Automation", "synonyms": ["argocd", "argo-cd", "argo rollouts", "gitops"]},
    "git": {"name": "Git", "category": "Cloud & DevOps", "group": "DevOps Automation", "synonyms": ["git", "github", "gitlab"]},
    "linux": {"name": "Linux", "category": "Cloud & DevOps", "group": "Infrastructure as Code", "synonyms": ["linux", "unix", "bash"]},
    
    # Databases & Caching
    "postgresql": {"name": "PostgreSQL", "category": "Databases", "group": "Relational Databases", "synonyms": ["postgresql", "postgres", "psql"]},
    "redis": {"name": "Redis", "category": "Databases", "group": "Relational Databases", "synonyms": ["redis", "in-memory"]},
    "sql": {"name": "SQL", "category": "Languages", "group": "Relational Databases", "synonyms": ["sql", "mysql", "postgresql"]},
    "mongodb": {"name": "MongoDB", "category": "Databases", "group": "Relational Databases", "synonyms": ["mongodb", "mongo"]},
    "elasticsearch": {"name": "Elasticsearch", "category": "Databases", "group": "Relational Databases", "synonyms": ["elasticsearch", "elastic"]},
    
    # Monitoring & Observability
    "prometheus": {"name": "Prometheus", "category": "Cloud & DevOps", "synonyms": ["prometheus"]},
    "grafana": {"name": "Grafana", "category": "Cloud & DevOps", "synonyms": ["grafana"]},
    "datadog": {"name": "Datadog", "category": "Cloud & DevOps", "synonyms": ["datadog"]},
    
    # AI / LLMs / ML / Automation
    "langgraph": {"name": "LangGraph", "category": "Frameworks & Tools", "group": "Agentic AI Frameworks", "synonyms": ["langgraph"]},
    "vllm": {"name": "vLLM", "category": "Frameworks & Tools", "group": "Agentic AI Frameworks", "synonyms": ["vllm"]},
    "rag": {"name": "RAG", "category": "Frameworks & Tools", "group": "Agentic AI Frameworks", "synonyms": ["rag", "retrieval augmented generation", "retrieval-augmented generation"]},
    "generative ai": {"name": "Generative AI", "category": "Frameworks & Tools", "group": "Agentic AI Frameworks", "synonyms": ["generative ai", "genai", "large language models", "llms"]},
    "prompt engineering": {"name": "Prompt Engineering", "category": "Frameworks & Tools", "group": "Agentic AI Frameworks", "synonyms": ["prompt engineering", "prompting"]},
    "agentic workflows": {"name": "Agentic Workflows", "category": "Frameworks & Tools", "group": "Agentic AI Frameworks", "synonyms": ["agentic workflows", "agentic workflow", "intelligent agents"]},
    "machine learning": {"name": "Machine Learning", "category": "Frameworks & Tools", "synonyms": ["machine learning", "scikit-learn", "ml"]},
    "pytorch": {"name": "PyTorch", "category": "Frameworks & Tools", "synonyms": ["pytorch"]},
    "rpa": {"name": "RPA & Workflow Automation", "category": "Frameworks & Tools", "synonyms": ["rpa", "workflow automation", "automation workflows", "selenium"]},
    "document processing": {"name": "Document Processing", "category": "Frameworks & Tools", "synonyms": ["document understanding", "document processing", "information extraction", "ocr"]},
    "data validation": {"name": "Data Validation & Exception Handling", "category": "Frameworks & Tools", "synonyms": ["data validation", "exception handling", "debugging"]},
    "testing": {"name": "Testing & Debugging", "category": "Frameworks & Tools", "synonyms": ["unit and integration testing", "testing", "debugging", "mock test"]},

    # Web & Languages
    "apis": {"name": "REST APIs", "category": "Frameworks & Tools", "synonyms": ["rest apis", "apis", "api"]},
    "fastapi": {"name": "FastAPI", "category": "Frameworks & Tools", "synonyms": ["fastapi"]},
    "django": {"name": "Django", "category": "Frameworks & Tools", "synonyms": ["django"]},
    "spring": {"name": "Spring", "category": "Frameworks & Tools", "synonyms": ["spring", "spring boot", "hibernate", "jdbc"]},
    "python": {"name": "Python", "category": "Languages", "synonyms": ["python", "python3"]},
    "java": {"name": "Java", "category": "Languages", "synonyms": ["java"]},
    "typescript": {"name": "TypeScript", "category": "Languages", "synonyms": ["typescript", "ts"]},
    "next.js": {"name": "Next.js", "category": "Frameworks & Tools", "synonyms": ["next.js", "nextjs", "react"]}
}

class JDAnalyzer:
    """
    Extracts Tier-1 (must-have) and Tier-2 (nice-to-have) skills from a Job Description.
    Performs graph/set skill delta analysis against candidate resume.
    """

    TIER1_INDICATORS = [
        "required", "requirements", "must have", "minimum qualifications",
        "core qualifications", "essential", "proven experience", "proficient in"
    ]
    
    TIER2_INDICATORS = [
        "preferred", "nice to have", "plus", "bonus", "good to have", "desired", "beneficial"
    ]

    @classmethod
    def match_known_skill(cls, token: str) -> Tuple[Optional[str], Optional[str]]:
        """Returns (canonical_name, category) if token matches known skill ontology."""
        tok_low = token.lower().strip()
        for key, meta in KNOWN_SKILLS_ONTOLOGY.items():
            if tok_low == key or tok_low in meta.get("synonyms", []):
                return meta["name"], meta["category"]
            for syn in meta.get("synonyms", []):
                if syn == tok_low or syn in tok_low:
                    return meta["name"], meta["category"]
        return None, None

    @classmethod
    def extract_keywords_from_text(cls, text: str) -> List[str]:
        """Finds technical skill tokens in text matching the ontology."""
        text_lower = text.lower()
        found: List[str] = []

        for key, meta in KNOWN_SKILLS_ONTOLOGY.items():
            for syn in meta["synonyms"]:
                pattern = rf"(?<![A-Za-z0-9]){re.escape(syn)}(?![A-Za-z0-9])"
                if re.search(pattern, text_lower):
                    if meta["name"] not in found:
                        found.append(meta["name"])
                    break

        return found

    @classmethod
    def analyze_jd(cls, jd_text: str) -> Dict[str, List[str]]:
        """
        Parses JD into Tier-1 (Must-Have) and Tier-2 (Nice-To-Have) skills.
        """
        tier1_skills: List[str] = []
        tier2_skills: List[str] = []

        lines = jd_text.split("\n")
        current_tier = 1

        for line in lines:
            line_lower = line.lower().strip()
            if any(ind in line_lower for ind in cls.TIER2_INDICATORS):
                current_tier = 2
            elif any(ind in line_lower for ind in cls.TIER1_INDICATORS):
                current_tier = 1

            line_kws = cls.extract_keywords_from_text(line)
            for kw in line_kws:
                if current_tier == 1:
                    if kw not in tier1_skills:
                        tier1_skills.append(kw)
                else:
                    if kw not in tier2_skills and kw not in tier1_skills:
                        tier2_skills.append(kw)

        if not tier1_skills:
            all_kws = cls.extract_keywords_from_text(jd_text)
            tier1_skills = all_kws[:4]
            tier2_skills = all_kws[4:8]

        return {
            "required": tier1_skills,
            "optional": tier2_skills
        }

    @classmethod
    def skill_matches_text(cls, skill: str, text: str) -> bool:
        """Robust semantic & synonym match between skill name and text."""
        skill_low = skill.lower().strip()
        text_low = text.lower()

        # Direct inclusion
        if skill_low in text_low:
            return True

        # Check synonyms
        canonical, _ = cls.match_known_skill(skill)
        if canonical:
            for key, meta in KNOWN_SKILLS_ONTOLOGY.items():
                if meta["name"] == canonical:
                    for syn in meta["synonyms"]:
                        pattern = rf"(?<![A-Za-z0-9]){re.escape(syn)}(?![A-Za-z0-9])"
                        if re.search(pattern, text_low):
                            return True

        # Check subwords (e.g. 'Apache Kafka' -> 'kafka')
        subwords = [w for w in re.split(r'[\s\/\-\(\)]', skill_low) if len(w) > 3]
        for sub in subwords:
            if re.search(rf"(?<![A-Za-z0-9]){re.escape(sub)}(?![A-Za-z0-9])", text_low):
                return True

        return False

    @classmethod
    def compute_gap(cls, resume_profile: ResumeSchema, jd_skills: Dict[str, List[str]]) -> Dict[str, Any]:
        """
        Compares Resume Skills + Experience against JD required/optional skills.
        """
        resume_text = ""
        for cat, skills in resume_profile.skills.items():
            resume_text += " " + " ".join(skills)
        for exp in resume_profile.experience:
            resume_text += f" {exp.role} {exp.company} " + " ".join(exp.bullets)
        for proj in resume_profile.projects:
            resume_text += f" {proj.get('name', '')} " + " ".join(proj.get('bullets', []))

        tier1_req = jd_skills.get("required", [])
        tier2_opt = jd_skills.get("optional", [])

        matched_tier1 = []
        missing_tier1 = []
        for s in tier1_req:
            if cls.skill_matches_text(s, resume_text):
                matched_tier1.append(s)
            else:
                missing_tier1.append(s)

        matched_tier2 = []
        missing_tier2 = []
        for s in tier2_opt:
            if cls.skill_matches_text(s, resume_text):
                matched_tier2.append(s)
            else:
                missing_tier2.append(s)

        return {
            "matched_tier1": matched_tier1,
            "missing_tier1": missing_tier1,
            "matched_tier2": matched_tier2,
            "missing_tier2": missing_tier2,
            "all_missing": missing_tier1 + missing_tier2
        }
