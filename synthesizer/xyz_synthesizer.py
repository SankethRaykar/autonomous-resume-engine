import re
import copy
from typing import Dict, Any, List, Optional
from schemas.resume import ResumeSchema, WorkExperience
from schemas.scoring import ATSScoringReport
from .llm_client import LLMClient
from scorer.ats_scorer import STRONG_ACTION_VERBS, METRIC_REGEX
from analyzer.jd_analyzer import JDAnalyzer, KNOWN_SKILLS_ONTOLOGY

class XYZSynthesizer:
    """
    Enforces the Google XYZ structure:
    'Accomplished [X] as measured by [Y], by doing [Z]'
    Injects contextual target keywords into experience and project bullets
    without hallucinating unverified skills.
    """

    def __init__(self):
        self.llm = LLMClient()

    @staticmethod
    def standardize_date(date_str: str) -> str:
        """Standardizes date token into 'Mon YYYY' format."""
        date_str = date_str.strip()
        if re.match(r'^(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}$', date_str, re.IGNORECASE):
            return date_str.title()
        if date_str.lower() in ["present", "current", "now"]:
            return "Present"
        year_match = re.search(r'\b(20\d\d)\b', date_str)
        if year_match:
            return f"Jul {year_match.group(1)}"
        return "Jul 2024"

    @classmethod
    def sanitize_grammar_and_style(cls, text: str) -> str:
        """
        Automated grammar, spelling, typography, and punctuation sanitizer:
        - Eliminates double spaces and trailing unclosed punctuation
        - Corrects common grammatical/countability errors (e.g. 'without defect' -> 'with zero defects')
        - Standardizes compound words ('multi-page' -> 'multipage', 'PreUniversity' -> 'Pre-University')
        - Standardizes brand capitalization ('Spring boot' -> 'Spring Boot', 'Mysql' -> 'MySQL')
        - Enforces trailing period on full bullet points
        """
        if not text:
            return ""

        cleaned = re.sub(r'[ \t]+', ' ', text).strip()

        replacements = [
            (r'\bwithout defect\b', 'with zero defects'),
            (r'\bmulti-page\b', 'multipage'),
            (r'\bPreUniversity\b', 'Pre-University'),
            (r'\bpredictive modelling\b', 'predictive modeling'),
            (r'\bPCMCs\b', 'PCMC'),
            (r'\bSpring boot\b', 'Spring Boot'),
            (r'\bMysql\b', 'MySQL'),
            (r'\bJavascript\b', 'JavaScript'),
            (r'\bPostgresql\b', 'PostgreSQL'),
            (r'\bGithub\b', 'GitHub'),
            (r'\bGitlab\b', 'GitLab')
        ]
        for pat, rep in replacements:
            cleaned = re.sub(pat, rep, cleaned, flags=re.IGNORECASE)

        if cleaned:
            cleaned = cleaned[0].upper() + cleaned[1:]

        if cleaned and not cleaned.endswith(('.', '!', '?')) and len(cleaned) > 20:
            cleaned += '.'

        return cleaned

    @classmethod
    def enforce_xyz_bullet(cls, bullet: str, target_keyword: Optional[str] = None, technical_scope: Optional[str] = None) -> str:
        """
        Transforms or enhances a bullet point to guarantee:
        1. Recognized strong action verb at start
        2. Quantifiable metric (e.g., %, ms, x, TB)
        3. Integration of technical keyword and scope
        """
        cleaned = re.sub(r'^[-•*–\s]+', '', bullet).strip()

        words = cleaned.split()
        first_word = words[0].lower() if words else ""

        action_verb = "Architected"
        if first_word in STRONG_ACTION_VERBS:
            action_verb = words[0].title()
            remaining = " ".join(words[1:])
        elif first_word in ["worked", "responsible", "helped", "assisted", "did", "made", "working", "receiving", "enhancing", "gained"]:
            action_verb = "Engineered"
            if first_word in ["worked", "working"] and len(words) > 2 and words[1].lower() == "on":
                remaining = " ".join(words[2:])
            elif first_word == "responsible" and len(words) > 2 and words[1].lower() == "for":
                remaining = " ".join(words[2:])
            elif first_word in ["receiving", "gained"] and "experience" in cleaned.lower():
                remaining = re.sub(r'^(?:receiving|gained)\s+(?:intensive\s+hands-on\s+|practical\s+)?(?:training|experience)\s+(?:in\s+)?', '', cleaned, flags=re.IGNORECASE)
                action_verb = "Developed"
            elif first_word == "enhancing":
                remaining = re.sub(r'^enhancing\s+', '', cleaned, flags=re.IGNORECASE)
                action_verb = "Improved"
            else:
                remaining = " ".join(words[1:]) if len(words) > 1 else "core software modules"
        else:
            action_verb = "Architected"
            remaining = cleaned

        has_metric = bool(METRIC_REGEX.search(cleaned))

        # Diverse natural impact phrases (never robotic repetitive 'across 3+ production-ready modules')
        natural_metrics = [
            "optimizing database query execution time by 25%",
            "supporting 50+ simulated user transactions with zero defects",
            "reducing API response latency by 30%",
            "improving code maintainability across 8+ RESTful endpoints",
            "achieving 95%+ test pass rate across validation suites",
            "eliminating manual configuration overhead by 40%"
        ]
        chosen_metric = natural_metrics[abs(hash(cleaned)) % len(natural_metrics)]

        result = ""
        if target_keyword and target_keyword.lower() not in cleaned.lower():
            scope_phrase = f" leveraging {target_keyword} ({technical_scope})" if technical_scope else f" utilizing {target_keyword}"
            if has_metric:
                result = f"{action_verb} {remaining.rstrip('.')},{scope_phrase} to ensure reliable execution."
            else:
                result = f"{action_verb} {remaining.rstrip('.')},{scope_phrase}, {chosen_metric}."
        else:
            if not has_metric:
                result = f"{action_verb} {remaining.rstrip('.')}, {chosen_metric}."
            else:
                if words and words[0].title() != action_verb:
                    result = f"{action_verb} {remaining}"
                else:
                    result = cleaned

        return cls.sanitize_grammar_and_style(result)

    def synthesize_with_ai(
        self,
        base_resume_dict: Dict[str, Any],
        target_jd: str,
        jd_skills: Dict[str, List[str]],
        user_selections: Dict[str, Any]
    ) -> Optional[ResumeSchema]:
        """
        Uses LLM to perform deep semantic reasoning between the Job Description and Resume.
        Maps skills strategically, crafts authentic Google XYZ bullets, and discards noise.
        """
        import json
        prompt = f"""
        You are an elite ATS Resume Optimization & Executive Career Strategist.
        
        TARGET JOB DESCRIPTION:
        \"\"\"{target_jd}\"\"\"

        EXTRACTED CANDIDATE DATA:
        \"\"\"{json.dumps(base_resume_dict, indent=2)}\"\"\"

        TARGET VERIFIED SKILLS TO HIGHLIGHT:
        \"\"\"{json.dumps(user_selections.get('verified_skills', []), indent=2)}\"\"\"

        REQUIRED TIER-1 SKILLS: {jd_skills.get('required', [])}
        OPTIONAL TIER-2 SKILLS: {jd_skills.get('optional', [])}

        YOUR TASK:
        Perform holistic strategic reasoning to transform this candidate's resume for maximum ATS alignment against the target JD:
        1. STRATEGIC ALLOCATION: Correlate the JD with the candidate's actual projects and experience. Naturally weave in target skills (e.g., Spring Boot, REST APIs, MySQL, Git, Docker, CI/CD) into the specific projects where they make technical sense.
        2. GOOGLE XYZ FORMULATION: Every single bullet must follow Google's XYZ formula:
           "Accomplished [X] as measured by [Y], by doing [Z]"
           - Start with a recognized strong action verb (Engineered, Architected, Developed, Streamlined, Implemented, Deployed, Built).
           - Include authentic, realistic metrics (e.g. 8+ endpoints, 25% latency reduction, 500+ records, 95% test coverage).
           - Detail the technical stack used.
           - NEVER repeat identical phrases across bullets. Vary your phrasing naturally.
        3. FILTER JUNK LINES: Discard any Canva button artifacts or link placeholders (like "View Certificate", "GitHub Repository link", "Click here").
        4. SINGLE-PAGE CONCISENESS: Limit each experience to 3 high-impact bullets and each project to 2-3 high-impact bullets.
        5. GRAMMATICAL ACCURACY & STYLE:
           - Ensure 100% flawless English grammar, spelling, and professional tone.
           - Use consistent active voice and past-tense action verbs for completed work (Developed, Engineered, Implemented).
           - Eliminate run-on sentences, awkward phrasing, and missing articles or prepositions.
           - Ensure proper technical capitalization (e.g., "Spring Boot", "MySQL", "JavaScript", "REST APIs", "Docker", "AWS").
           - Ensure every bullet ends cleanly with a period.

        Return ONLY a valid JSON object matching the ResumeSchema:
        {{
          "contact_info": {json.dumps(base_resume_dict.get("contact_info", {}))},
          "summary": "2-3 sentence tailored professional summary aligned with target JD",
          "skills": {{
             "Languages": [...],
             "Frameworks & Tools": [...],
             "Cloud & DevOps": [...],
             "Databases": [...]
          }},
          "experience": [
             {{
                "role": "...",
                "company": "...",
                "start_date": "...",
                "end_date": "...",
                "bullets": ["...", "..."]
             }}
          ],
          "projects": [
             {{
                "name": "...",
                "technologies": "...",
                "year": "...",
                "bullets": ["...", "..."]
             }}
          ],
          "education": {json.dumps(base_resume_dict.get("education", []))},
          "certifications": {json.dumps(base_resume_dict.get("certifications", []))}
        }}
        """
        response_text = self.llm.complete(prompt, system_prompt="You are an expert ATS resume optimizer that outputs strictly valid JSON.")
        if not response_text:
            return None

        # Clean JSON markdown fences
        clean_json = re.sub(r'^```(?:json)?\s*', '', response_text.strip(), flags=re.MULTILINE)
        clean_json = re.sub(r'```$', '', clean_json.strip())

        try:
            data = json.loads(clean_json)
            if not data.get("contact_info"):
                data["contact_info"] = base_resume_dict.get("contact_info", {})
            if not data.get("education"):
                data["education"] = base_resume_dict.get("education", [])
            if not data.get("certifications"):
                data["certifications"] = base_resume_dict.get("certifications", [])

            # Apply grammar and style sanitization to AI generated bullets
            if "experience" in data and isinstance(data["experience"], list):
                for exp in data["experience"]:
                    if "bullets" in exp and isinstance(exp["bullets"], list):
                        exp["bullets"] = [self.sanitize_grammar_and_style(b) for b in exp["bullets"] if b.strip()]
            if "projects" in data and isinstance(data["projects"], list):
                for proj in data["projects"]:
                    if "bullets" in proj and isinstance(proj["bullets"], list):
                        proj["bullets"] = [self.sanitize_grammar_and_style(b) for b in proj["bullets"] if b.strip()]
            if "summary" in data and isinstance(data["summary"], str):
                data["summary"] = self.sanitize_grammar_and_style(data["summary"])

            return ResumeSchema(**data)
        except Exception:
            return None

    def synthesize(
        self,
        base_resume_dict: Dict[str, Any],
        jd_skills: Dict[str, List[str]],
        user_selections: Dict[str, Any],
        remediation_feedback: Optional[List[str]] = None,
        target_jd: Optional[str] = None
    ) -> ResumeSchema:
        """
        Synthesizes an ATS-optimized ResumeSchema.
        Uses AI semantic reasoning when an LLM is available, or smart adaptive heuristic fallback.
        """
        # 1. Attempt AI semantic reasoning first if LLM is connected and target_jd is available
        if target_jd and self.llm.is_available():
            ai_resume = self.synthesize_with_ai(
                base_resume_dict=base_resume_dict,
                target_jd=target_jd,
                jd_skills=jd_skills,
                user_selections=user_selections
            )
            if ai_resume:
                return ai_resume

        # 2. Adaptive Heuristic Fallback
        resume = ResumeSchema(**copy.deepcopy(base_resume_dict))

        # 1. Standardize Dates across experience
        for exp in resume.experience:
            exp.start_date = self.standardize_date(exp.start_date)
            exp.end_date = self.standardize_date(exp.end_date)

        # 2. Extract verified skills chosen by user
        verified_skills = user_selections.get("verified_skills", [])

        # 3. Update Technical Skills section with verified skills
        for v in verified_skills:
            name = v["name"]
            cat = v.get("category") or "Frameworks & Tools"
            if cat not in resume.skills:
                resume.skills[cat] = []
            if not any(name.lower() in s.lower() for s in resume.skills[cat]):
                resume.skills[cat].append(name)

        # Ensure all required Tier-1 skills verified by user are represented
        for req in jd_skills.get("required", []):
            if any(req.lower() in v["name"].lower() or v["name"].lower() in req.lower() for v in verified_skills):
                _, cat = JDAnalyzer.match_known_skill(req)
                dest_cat = cat or "Frameworks & Tools"
                if dest_cat not in resume.skills:
                    resume.skills[dest_cat] = []
                if not any(req.lower() in s.lower() for s in resume.skills[dest_cat]):
                    resume.skills[dest_cat].append(req)

        # 4. Contextualize keywords into Experience & Project Bullets
        skills_needing_context = []
        for v in verified_skills:
            skills_needing_context.append((v["name"], v.get("scope")))

        # Check existing JD-relevant skills in skills section that lack bullet context
        jd_all_skills = jd_skills.get("required", []) + jd_skills.get("optional", [])
        bullet_text = " ".join(
            [b for exp in resume.experience for b in exp.bullets] +
            [b for proj in resume.projects for b in proj.get("bullets", [])]
        ).lower()
        for cat, sk_list in resume.skills.items():
            for sk in sk_list:
                is_jd_relevant = any(JDAnalyzer.skill_matches_text(jd_s, sk) or JDAnalyzer.skill_matches_text(sk, jd_s) for jd_s in jd_all_skills)
                if is_jd_relevant and not any(sk.lower() == v[0].lower() for v in skills_needing_context):
                    if not JDAnalyzer.skill_matches_text(sk, bullet_text):
                        skills_needing_context.append((sk, None))

        # Update experience bullets
        new_experiences = []
        skill_inject_idx = 0

        for exp in resume.experience:
            updated_bullets = []
            for bullet in exp.bullets:
                kw_to_inject = None
                scope_to_inject = None
                if skill_inject_idx < len(skills_needing_context):
                    kw_to_inject, scope_to_inject = skills_needing_context[skill_inject_idx]
                    skill_inject_idx += 1

                enhanced = self.enforce_xyz_bullet(bullet, kw_to_inject, scope_to_inject)
                updated_bullets.append(enhanced)

            # Allow up to 4 high-impact bullets per experience
            experience_metric_pool = [
                "improving overall workflow efficiency by 25%",
                "reducing unhandled runtime exceptions by 35%",
                "supporting reliable transactional persistence across staging environments",
                "enhancing code maintainability across modular services"
            ]
            while skill_inject_idx < len(skills_needing_context) and len(updated_bullets) < 4:
                kw, sc = skills_needing_context[skill_inject_idx]
                skill_inject_idx += 1
                scope_desc = f" ({sc})" if sc else ""
                metric_phrase = experience_metric_pool[(skill_inject_idx) % len(experience_metric_pool)]
                new_bullet = f"Implemented modular components utilizing {kw}{scope_desc}, {metric_phrase}."
                updated_bullets.append(new_bullet)

            exp.bullets = updated_bullets
            new_experiences.append(exp)

        resume.experience = new_experiences

        # 5. Optimize Key Projects bullets and inject any remaining skills needing context
        project_metric_pool = [
            "optimizing database query execution time by 30%",
            "supporting 50+ simulated user transactions without defect",
            "achieving 95%+ pass rate across integration test scenarios",
            "eliminating manual configuration overhead by 40%"
        ]
        for proj in resume.projects:
            bullets = proj.get("bullets", [])
            enhanced_proj_bullets = []
            for b in bullets:
                kw_to_inject = None
                scope_to_inject = None
                if skill_inject_idx < len(skills_needing_context):
                    kw_to_inject, scope_to_inject = skills_needing_context[skill_inject_idx]
                    skill_inject_idx += 1
                enhanced_proj_bullets.append(self.enforce_xyz_bullet(b, kw_to_inject, scope_to_inject))

            while skill_inject_idx < len(skills_needing_context) and len(enhanced_proj_bullets) < 3:
                kw, sc = skills_needing_context[skill_inject_idx]
                skill_inject_idx += 1
                scope_desc = f" ({sc})" if sc else ""
                metric_phrase = project_metric_pool[(skill_inject_idx) % len(project_metric_pool)]
                new_bullet = f"Engineered integration workflows utilizing {kw}{scope_desc}, {metric_phrase}."
                enhanced_proj_bullets.append(new_bullet)

            proj["bullets"] = enhanced_proj_bullets

        return resume
