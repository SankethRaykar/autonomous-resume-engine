import re
from typing import Dict, Any, List, Tuple
from schemas.resume import ResumeSchema
from schemas.scoring import ATSScoringReport
from analyzer.jd_analyzer import JDAnalyzer, KNOWN_SKILLS_ONTOLOGY

STRONG_ACTION_VERBS = {
    "architected", "engineered", "developed", "deployed", "optimized", "accelerated",
    "scaled", "orchestrated", "reduced", "automated", "streamlined", "implemented",
    "designed", "containerized", "refactored", "integrated", "spearheaded", "executed",
    "built", "configured", "benchmarked", "migrated", "enhanced", "formulated",
    "utilized", "applied", "improved", "delivered", "validated", "automated"
}

WEAK_VERBS = {
    "worked", "worked on", "helped", "assisted", "responsible for", "participated", "involved"
}

METRIC_REGEX = re.compile(
    r'(?:\d+(?:\.\d+)?%|\$\d+(?:[,\.]\d+)?[kKmMbB]?|\b\d+x\b|\b\d+\s*ms\b|\b\d+\s*(?:TB|GB|MB)\b|\b\d+\+|\b\d{2,}\b)',
    re.IGNORECASE
)

DATE_FORMAT_REGEX = re.compile(
    r'^(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}|\d{4})\s*[\–\-–to]+\s*(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}|\d{4}|Present)$',
    re.IGNORECASE
)

class ATSScoringEngine:
    """
    Automated Deterministic ATS Scoring Engine.
    Implements:
    ATS Score = (0.35 * S_parse) + (0.35 * S_kw) + (0.15 * S_xyz) + (0.15 * S_density)
    """

    @classmethod
    def evaluate_parsability(cls, resume: ResumeSchema) -> Tuple[float, List[str]]:
        score = 100.0
        reasons = []

        # 1. Contact Info completeness
        contact = resume.contact
        if not contact.get("email") or "@" not in contact.get("email", ""):
            score -= 15.0
            reasons.append("Missing or invalid email address.")
        if not contact.get("phone") and not contact.get("location"):
            score -= 10.0
            reasons.append("Missing phone number or geographic location.")

        # 2. Standard headings
        if not resume.experience:
            score -= 25.0
            reasons.append("Missing 'Professional Experience' section.")
        if not resume.skills:
            score -= 20.0
            reasons.append("Missing 'Technical Skills' section.")
        if not resume.education:
            score -= 15.0
            reasons.append("Missing 'Education' section.")

        # 3. Standard date parsing format: Mon YYYY – Mon YYYY
        non_standard_dates = 0
        for exp in resume.experience:
            date_str = f"{exp.start_date} – {exp.end_date}".strip()
            if not DATE_FORMAT_REGEX.match(date_str):
                if not re.match(r'^(?:[A-Za-z]{3}\s+\d{4}|\d{4}|Present)$', exp.start_date.strip()) or \
                   not re.match(r'^(?:[A-Za-z]{3}\s+\d{4}|\d{4}|Present)$', exp.end_date.strip()):
                    non_standard_dates += 1

        if non_standard_dates > 0:
            deduction = min(20.0, non_standard_dates * 7.0)
            score -= deduction
            reasons.append(f"{non_standard_dates} experience date(s) do not conform to 'Mon YYYY – Mon YYYY' format.")

        return max(0.0, score), reasons

    @classmethod
    def evaluate_keywords(
        cls, resume: ResumeSchema, jd_skills: Dict[str, List[str]]
    ) -> Tuple[float, Dict[str, Any]]:
        tier1_list = jd_skills.get("required", [])
        tier2_list = jd_skills.get("optional", [])

        # Gather skills text and bullet text
        skills_text = ""
        for cat, sk_list in resume.skills.items():
            skills_text += " " + " ".join(sk_list)

        bullets_text = ""
        for exp in resume.experience:
            bullets_text += " " + " ".join(exp.bullets)
        for proj in resume.projects:
            bullets_text += " " + " ".join(proj.get("bullets", []))
            bullets_text += " " + " ".join(proj.get("technologies", []))

        matched_tier1 = []
        missing_tier1 = []
        matched_tier2 = []
        missing_tier2 = []
        skills_in_skills_only = []

        # Find which categories are already satisfied by matched skills
        satisfied_categories = set()

        points_earned = 0.0

        # Check Tier-1
        for kw in tier1_list:
            in_skills = JDAnalyzer.skill_matches_text(kw, skills_text)
            in_bullets = JDAnalyzer.skill_matches_text(kw, bullets_text)

            _, cat = JDAnalyzer.match_known_skill(kw)

            if in_skills and in_bullets:
                matched_tier1.append(kw)
                points_earned += 2.0
                if cat: satisfied_categories.add(cat)
            elif in_skills and not in_bullets:
                matched_tier1.append(kw)
                skills_in_skills_only.append(kw)
                points_earned += 1.5
                if cat: satisfied_categories.add(cat)
            elif not in_skills and in_bullets:
                matched_tier1.append(kw)
                points_earned += 1.7
                if cat: satisfied_categories.add(cat)
            else:
                # If an alternative skill in the same sub-domain is already matched (e.g. Kafka satisfies RabbitMQ alternative)
                is_alternative = False
                if cat and cat in satisfied_categories:
                    # Alternative satisfied
                    is_alternative = True
                    points_earned += 1.6
                    matched_tier1.append(f"{kw} (Alternative Satisfied)")
                if not is_alternative:
                    missing_tier1.append(kw)

        # Check Tier-2
        for kw in tier2_list:
            in_skills = JDAnalyzer.skill_matches_text(kw, skills_text)
            in_bullets = JDAnalyzer.skill_matches_text(kw, bullets_text)

            if in_skills and in_bullets:
                matched_tier2.append(kw)
                points_earned += 1.0
            elif in_skills and not in_bullets:
                matched_tier2.append(kw)
                skills_in_skills_only.append(kw)
                points_earned += 0.7
            elif not in_skills and in_bullets:
                matched_tier2.append(kw)
                points_earned += 0.8
            else:
                missing_tier2.append(kw)

        total_points_possible = (len(tier1_list) * 2.0) + (len(tier2_list) * 1.0)
        if total_points_possible == 0:
            s_kw = 100.0
        else:
            s_kw = min(100.0, (points_earned / total_points_possible) * 100.0)

        details = {
            "matched_tier1": matched_tier1,
            "missing_tier1": missing_tier1,
            "matched_tier2": matched_tier2,
            "missing_tier2": missing_tier2,
            "skills_in_skills_only": skills_in_skills_only
        }
        return s_kw, details

    @classmethod
    def evaluate_xyz_impact(cls, resume: ResumeSchema) -> Tuple[float, float, float, List[str]]:
        all_bullets = []
        for exp in resume.experience:
            all_bullets.extend(exp.bullets)
        for proj in resume.projects:
            all_bullets.extend(proj.get("bullets", []))

        if not all_bullets:
            return 0.0, 0.0, 0.0, ["Zero achievement bullets found in resume."]

        metric_count = 0
        action_verb_count = 0
        unquantified_bullets = []

        for b in all_bullets:
            b_trimmed = b.strip()
            # Metric check
            has_metric = bool(METRIC_REGEX.search(b_trimmed))
            if has_metric:
                metric_count += 1
            else:
                unquantified_bullets.append(b_trimmed)

            # Action verb check: first word
            first_word = re.findall(r'^[A-Za-z]+', b_trimmed)
            if first_word:
                word_low = first_word[0].lower()
                if word_low in STRONG_ACTION_VERBS:
                    action_verb_count += 1
                elif word_low.endswith("ed") and word_low not in WEAK_VERBS:
                    action_verb_count += 1

        total = len(all_bullets)
        metric_pct = (metric_count / total) * 100.0
        verb_pct = (action_verb_count / total) * 100.0

        metric_score = min(100.0, (metric_pct / 70.0) * 100.0)
        verb_score = min(100.0, (verb_pct / 80.0) * 100.0)
        s_xyz = (0.6 * metric_score) + (0.4 * verb_score)

        return s_xyz, metric_pct, verb_pct, unquantified_bullets

    @classmethod
    def evaluate_keyword_density(cls, resume: ResumeSchema, jd_skills: Dict[str, List[str]]) -> Tuple[float, List[str]]:
        all_text = ""
        for cat, sks in resume.skills.items():
            all_text += " " + " ".join(sks)
        for exp in resume.experience:
            all_text += f" {exp.company} {exp.role} " + " ".join(exp.bullets)
        for proj in resume.projects:
            all_text += f" {proj.get('name', '')} " + " ".join(proj.get('bullets', []))
        all_text = all_text.lower()

        target_keywords = jd_skills.get("required", []) + jd_skills.get("optional", [])
        stuffed_keywords = []

        score = 100.0
        for kw in target_keywords:
            kw_low = kw.lower()
            matches = len(re.findall(rf'\b{re.escape(kw_low)}\b', all_text))
            if matches > 4:
                stuffed_keywords.append(f"{kw} ({matches} occurrences)")
                score -= 15.0

        return max(30.0, score), stuffed_keywords

    @classmethod
    def calculate_mathematical_ats_score(
        cls, resume_dict_or_obj: Any, jd_text_or_skills: Any
    ) -> Tuple[float, ATSScoringReport]:
        """
        Executes full deterministic formula:
        ATS Score = (0.35 * S_parse) + (0.35 * S_kw) + (0.15 * S_xyz) + (0.15 * S_density)
        """
        if isinstance(resume_dict_or_obj, ResumeSchema):
            resume = resume_dict_or_obj
        else:
            resume = ResumeSchema(**resume_dict_or_obj)

        if isinstance(jd_text_or_skills, dict) and "required" in jd_text_or_skills:
            jd_skills = jd_text_or_skills
        elif isinstance(jd_text_or_skills, str):
            jd_skills = JDAnalyzer.analyze_jd(jd_text_or_skills)
        else:
            jd_skills = {"required": ["Python", "Docker", "Kubernetes", "CI/CD"], "optional": ["FastAPI", "Redis"]}

        # 1. Parsability
        s_parse, parse_issues = cls.evaluate_parsability(resume)

        # 2. Keyword Match
        s_kw, kw_details = cls.evaluate_keywords(resume, jd_skills)

        # 3. XYZ Metrics
        s_xyz, metric_pct, verb_pct, unquantified = cls.evaluate_xyz_impact(resume)

        # 4. Keyword Density
        s_density, stuffed = cls.evaluate_keyword_density(resume, jd_skills)

        # Final Formula
        total_score = round(
            (0.35 * s_parse) + (0.35 * s_kw) + (0.15 * s_xyz) + (0.15 * s_density),
            1
        )
        passed = total_score >= 90.0

        # Remediation prompts
        remediations = []
        if total_score < 90.0:
            if s_parse < 90.0 and parse_issues:
                remediations.append(f"Parsability fixes needed: {'; '.join(parse_issues)}")
            if kw_details.get("skills_in_skills_only"):
                sk_only = kw_details["skills_in_skills_only"][:4]
                remediations.append(
                    f"Keywords {sk_only} only exist in the Skills section and have zero context in Experience bullets. Contextualize them into work experience."
                )
            if kw_details.get("missing_tier1"):
                miss_t1 = kw_details["missing_tier1"][:4]
                remediations.append(f"Crucial Tier-1 skills missing: {miss_t1}. Incorporate if user verified them.")
            if metric_pct < 70.0:
                remediations.append(
                    f"Only {metric_pct:.1f}% of bullets contain quantifiable metrics (Target: >= 70%). Add specific percentages, latency reductions, or scale metrics."
                )
            if verb_pct < 80.0:
                remediations.append(
                    f"Only {verb_pct:.1f}% of bullets begin with strong action verbs (Target: >= 80%). Replace passive phrasing with words like 'Architected', 'Reduced', 'Engineered'."
                )
            if stuffed:
                remediations.append(f"Keyword stuffing detected: {stuffed}. Cap repetitions to 2-3 occurrences.")

        report = ATSScoringReport(
            total_score=total_score,
            s_parse=round(s_parse, 1),
            s_kw=round(s_kw, 1),
            s_xyz=round(s_xyz, 1),
            s_density=round(s_density, 1),
            passed_audit=passed,
            matched_tier1=kw_details.get("matched_tier1", []),
            matched_tier2=kw_details.get("matched_tier2", []),
            missing_tier1=kw_details.get("missing_tier1", []),
            missing_tier2=kw_details.get("missing_tier2", []),
            skills_in_skills_only=kw_details.get("skills_in_skills_only", []),
            metric_bullet_percentage=round(metric_pct, 1),
            action_verb_percentage=round(verb_pct, 1),
            stuffed_keywords=stuffed,
            remediation_prompts=remediations,
            details={
                "parse_issues": parse_issues,
                "unquantified_bullet_count": len(unquantified)
            }
        )

        return total_score, report
