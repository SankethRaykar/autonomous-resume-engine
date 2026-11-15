from typing import List, Dict, Any, Optional
from .jd_analyzer import KNOWN_SKILLS_ONTOLOGY

# Detailed option matrix specifications for technology domains
SKILL_INTERROGATION_LIBRARY = {
    "Message Brokers / Streaming": {
        "title": "Message Brokers & Streaming Pipelines",
        "description": "The JD highlights asynchronous messaging and stream processing.",
        "options": [
            {"key": "A", "label": "Apache Kafka", "scope": "Cluster administration, topic partitions, producer/consumer group offsets", "category": "Tools"},
            {"key": "B", "label": "RabbitMQ / Celery", "scope": "AMQP exchanges, direct/topic routing keys, celery task queues", "category": "Tools"},
            {"key": "C", "label": "AWS SQS / SNS", "scope": "Serverless event fan-out, dead-letter queues, FIFO ordering", "category": "Cloud"},
            {"key": "D", "label": "None / Remove from requirements", "scope": None, "category": None}
        ]
    },
    "Container Orchestration": {
        "title": "Container Orchestration & Workloads",
        "description": "The JD requires experience managing containerized microservices at scale.",
        "options": [
            {"key": "A", "label": "Kubernetes", "scope": "Deployment manifests, horizontal pod autoscaling (HPA), ingress controllers, Helm charts", "category": "Cloud & DevOps"},
            {"key": "B", "label": "Docker Swarm / AWS ECS", "scope": "Task definitions, Fargate serverless containers, service discovery", "category": "Cloud & DevOps"},
            {"key": "C", "label": "Standard Docker only", "scope": "Multi-stage Dockerfiles, compose stacks, volume management", "category": "Tools"},
            {"key": "D", "label": "None / Remove from requirements", "scope": None, "category": None}
        ]
    },
    "Infrastructure as Code": {
        "title": "Infrastructure as Code & Cloud Automation",
        "description": "The role calls for declarative provisioning of cloud infrastructure.",
        "options": [
            {"key": "A", "label": "Terraform", "scope": "Reusable modules, remote state locking in S3/DynamoDB, terraform plan/apply pipelines", "category": "Cloud & DevOps"},
            {"key": "B", "label": "AWS CloudFormation / CDK", "scope": "TypeScript/Python CDK constructs, stack drift detection", "category": "Cloud & DevOps"},
            {"key": "C", "label": "Ansible", "scope": "Playbooks, inventory management, server configuration automation", "category": "Tools"},
            {"key": "D", "label": "None / Remove from requirements", "scope": None, "category": None}
        ]
    },
    "DevOps Automation": {
        "title": "CI/CD & Release Automation",
        "description": "The JD emphasizes automated testing and continuous deployment.",
        "options": [
            {"key": "A", "label": "GitHub Actions", "scope": "Custom matrix workflows, self-hosted runners, branch protection checks", "category": "Cloud & DevOps"},
            {"key": "B", "label": "GitLab CI / Jenkins", "scope": "Multi-stage declarative Jenkinsfiles, shared pipeline libraries", "category": "Cloud & DevOps"},
            {"key": "C", "label": "ArgoCD / GitOps", "scope": "Automated sync, canary deployments with Argo Rollouts", "category": "Cloud & DevOps"},
            {"key": "D", "label": "None / Remove from requirements", "scope": None, "category": None}
        ]
    },
    "Relational Databases": {
        "title": "Database Scaling & Query Performance",
        "description": "The role seeks database optimization and relational schema design.",
        "options": [
            {"key": "A", "label": "PostgreSQL", "scope": "Complex joins, indexing (B-Tree, GIN), connection pooling with PgBouncer, explain analyze", "category": "Databases"},
            {"key": "B", "label": "MySQL / MariaDB", "scope": "InnoDB query optimization, replication, master-replica routing", "category": "Databases"},
            {"key": "C", "label": "SQLAlchemy / ORM", "scope": "Eager/lazy loading, migrations with Alembic, connection pool tuning", "category": "Tools"},
            {"key": "D", "label": "None / Remove from requirements", "scope": None, "category": None}
        ]
    },
    "Agentic AI Frameworks": {
        "title": "Agentic AI & LLM Systems",
        "description": "The JD requires building autonomous agent workflows.",
        "options": [
            {"key": "A", "label": "LangGraph", "scope": "Cyclic state graphs, checkpointing, multi-agent human-in-the-loop coordination", "category": "Tools"},
            {"key": "B", "label": "CrewAI / AutoGen", "scope": "Role-playing agents, delegation, tool integration", "category": "Tools"},
            {"key": "C", "label": "Custom ReAct / Tool Use", "scope": "Function calling with OpenAI/Gemini API, structured JSON extraction", "category": "Tools"},
            {"key": "D", "label": "None / Remove from requirements", "scope": None, "category": None}
        ]
    }
}

class Interrogator:
    """
    Constructs Human-In-The-Loop (HITL) multiple choice questionnaires
    for bridging skill gaps without hallucination.
    """

    @classmethod
    def generate_interrogation_matrix(cls, missing_skills: List[str]) -> List[Dict[str, Any]]:
        """
        Groups missing skills into curated option groups.
        """
        categories_to_ask = []
        for skill in missing_skills:
            skill_low = skill.lower()
            for kw, meta in KNOWN_SKILLS_ONTOLOGY.items():
                if kw in skill_low or skill_low in kw or meta["name"].lower() in skill_low:
                    grp = meta.get("group")
                    if grp in SKILL_INTERROGATION_LIBRARY and grp not in categories_to_ask:
                        categories_to_ask.append(grp)
                        
        # If no specific category matched, generate dynamic default options based on missing skills
        question_groups = []
        for cat in categories_to_ask:
            question_groups.append({
                "category_key": cat,
                "group_title": SKILL_INTERROGATION_LIBRARY[cat]["title"],
                "description": SKILL_INTERROGATION_LIBRARY[cat]["description"],
                "options": SKILL_INTERROGATION_LIBRARY[cat]["options"]
            })
            
        # If we have missing skills that weren't in library, create dynamic questions
        if not question_groups and missing_skills:
            dynamic_options = []
            for idx, skill in enumerate(missing_skills[:3]):
                key = chr(ord('A') + idx)
                dynamic_options.append({
                    "key": key,
                    "label": skill,
                    "scope": f"Hands-on production usage, architecture, and optimization of {skill}",
                    "category": "Tools"
                })
            dynamic_options.append({
                "key": chr(ord('A') + len(dynamic_options)),
                "label": "None / Remove from requirements",
                "scope": None,
                "category": None
            })
            question_groups.append({
                "category_key": "General Technical Gaps",
                "group_title": "Target Technical Skills Verification",
                "description": f"The target JD specifies experience in: {', '.join(missing_skills[:3])}",
                "options": dynamic_options
            })
            
        return question_groups

    @classmethod
    def apply_user_selections(cls, interrogation_groups: List[Dict[str, Any]], selections: Dict[str, str]) -> Dict[str, Any]:
        """
        Translates user choice selections (e.g. {"group_0": "A"}) into concrete verified skills with technical scope.
        """
        verified_skills: List[Dict[str, str]] = []
        for idx, group in enumerate(interrogation_groups):
            key = f"group_{idx}"
            user_choice = selections.get(key, "").upper().strip()
            for opt in group["options"]:
                if opt["key"] == user_choice and opt["scope"] is not None:
                    verified_skills.append({
                        "name": opt["label"],
                        "scope": opt["scope"],
                        "category": opt.get("category", "Frameworks & Tools")
                    })
        return {
            "verified_skills": verified_skills
        }
