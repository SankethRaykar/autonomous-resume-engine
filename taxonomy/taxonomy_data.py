"""
Standard job classification taxonomy definitions inspired by O*NET, ESCO, and modern industry tech trees.
"""

TAXONOMY_DATABASE = {
    "DevOps & Cloud": [
        {
            "id": "role_1",
            "title": "Platform / Infrastructure Engineer",
            "primary_focus": "Kubernetes, Terraform, AWS/GCP, Linux internals, Helm, Infrastructure-as-Code",
            "tier1_skills": ["Kubernetes", "Terraform", "AWS", "Docker", "Linux", "CI/CD"],
            "tier2_skills": ["Helm", "GCP", "Ansible", "Bash", "Prometheus", "Networking"]
        },
        {
            "id": "role_2",
            "title": "CI/CD & Release Automation Engineer",
            "primary_focus": "GitOps, ArgoCD, Jenkins, GitHub Actions, Docker, Canary Deployments, Automated Testing",
            "tier1_skills": ["GitHub Actions", "Docker", "CI/CD", "GitOps", "ArgoCD", "Python"],
            "tier2_skills": ["Jenkins", "SonarQube", "Canary Deployments", "Bash", "Nexus"]
        },
        {
            "id": "role_3",
            "title": "Site Reliability Engineer (SRE)",
            "primary_focus": "Prometheus, Grafana, Datadog, SLO/SLI definition, incident post-mortems, Distributed Tracing",
            "tier1_skills": ["Kubernetes", "Prometheus", "Grafana", "SLO/SLI", "Python", "Linux"],
            "tier2_skills": ["Datadog", "OpenTelemetry", "Incident Response", "Chaos Engineering", "Go"]
        },
        {
            "id": "role_4",
            "title": "Cloud Security & DevSecOps Engineer",
            "primary_focus": "IAM, CloudTrail, Trivy, Vault, Compliance (SOC2, HIPAA), Zero-Trust Architecture",
            "tier1_skills": ["AWS IAM", "Cloud Security", "HashiCorp Vault", "Trivy", "Terraform"],
            "tier2_skills": ["SAST/DAST", "Container Security", "SOC2", "Kubernetes RBAC"]
        }
    ],
    "AI / Machine Learning & Data Science": [
        {
            "id": "role_1",
            "title": "Agentic AI & LLM Systems Engineer",
            "primary_focus": "LangGraph, vLLM, RAG architectures, Function Calling, Prompt Engineering, Multi-Agent Systems",
            "tier1_skills": ["LangGraph", "Python", "RAG", "vLLM", "Prompt Engineering", "Vector DBs"],
            "tier2_skills": ["Docker", "FastAPI", "Ollama", "Evaluation Frameworks", "ChromaDB"]
        },
        {
            "id": "role_2",
            "title": "Applied Machine Learning Engineer",
            "primary_focus": "PyTorch, Scikit-Learn, Feature Engineering, Model Serving, MLflow, ONNX",
            "tier1_skills": ["PyTorch", "Python", "Scikit-Learn", "Model Training", "MLflow", "Docker"],
            "tier2_skills": ["TensorFlow", "ONNX", "Ray", "Triton Inference Server", "SQL"]
        },
        {
            "id": "role_3",
            "title": "Data Scientist / Predictive Modeler",
            "primary_focus": "Statistical Hypothesis Testing, A/B Testing, Time Series, Pandas, XGBoost, Causal Inference",
            "tier1_skills": ["Python", "SQL", "Pandas", "Statistical Modeling", "XGBoost", "A/B Testing"],
            "tier2_skills": ["R", "Tableau", "Time Series", "Data Visualization", "Hypothesis Testing"]
        },
        {
            "id": "role_4",
            "title": "Computer Vision & Multimodal AI Engineer",
            "primary_focus": "Vision-Language Models (VLM), OpenCV, OCR, Object Detection, YOLO, Diffusion Models",
            "tier1_skills": ["PyTorch", "OpenCV", "Vision-Language Models", "OCR", "Deep Learning"],
            "tier2_skills": ["YOLO", "HuggingFace", "PaddleOCR", "CUDA", "TensorRT"]
        }
    ],
    "Fullstack & Backend Engineering": [
        {
            "id": "role_1",
            "title": "Distributed Backend Engineer",
            "primary_focus": "High-throughput APIs, FastAPI / Go / Spring Boot, Kafka, PostgreSQL, Redis, Microservices",
            "tier1_skills": ["FastAPI", "Python", "PostgreSQL", "Redis", "Kafka", "Docker", "REST APIs"],
            "tier2_skills": ["gRPC", "Elasticsearch", "Microservices", "RabbitMQ", "SQLAlchemy"]
        },
        {
            "id": "role_2",
            "title": "Modern Fullstack Engineer",
            "primary_focus": "Next.js / React, TypeScript, Node.js / FastAPI, Tailwind CSS, GraphQL, State Management",
            "tier1_skills": ["React", "TypeScript", "Next.js", "Python", "Tailwind CSS", "REST APIs"],
            "tier2_skills": ["GraphQL", "PostgreSQL", "Prisma", "Zustand", "Jest", "Docker"]
        },
        {
            "id": "role_3",
            "title": "API & Systems Integration Architect",
            "primary_focus": "API Gateway design, OpenAPI/Swagger, Event-driven Architecture, OAuth2 / OIDC, Scalability",
            "tier1_skills": ["API Design", "OAuth2", "System Architecture", "Event-Driven Architecture", "PostgreSQL"],
            "tier2_skills": ["Kong", "Kafka", "Swagger", "WebSockets", "Docker"]
        }
    ],
    "Data Engineering & Analytics": [
        {
            "id": "role_1",
            "title": "Modern Data Warehouse & Pipeline Engineer",
            "primary_focus": "Apache Spark, Snowflake / BigQuery, dbt, Apache Airflow, Data Modeling, Star Schema",
            "tier1_skills": ["SQL", "Python", "Apache Spark", "Airflow", "dbt", "Snowflake"],
            "tier2_skills": ["BigQuery", "Data Modeling", "Kafka", "Parquet", "AWS S3"]
        },
        {
            "id": "role_2",
            "title": "Real-time Streaming Data Engineer",
            "primary_focus": "Kafka Streams, Apache Flink, ClickHouse, Real-time Aggregations, Schema Registry",
            "tier1_skills": ["Apache Kafka", "Flink", "Python", "ClickHouse", "SQL"],
            "tier2_skills": ["Schema Registry", "Protobuf", "Docker", "TimescaleDB"]
        }
    ],
    "Product & Engineering Management": [
        {
            "id": "role_1",
            "title": "Technical Product Manager (TPM)",
            "primary_focus": "Product PRDs, Agile Scrum, User Journey Mapping, API specifications, Data-Driven Prioritization",
            "tier1_skills": ["Product Strategy", "Agile / Scrum", "PRD Writing", "Data Analysis", "Roadmapping"],
            "tier2_skills": ["SQL", "A/B Testing", "Jira", "User Research", "API Understanding"]
        },
        {
            "id": "role_2",
            "title": "AI / Data Product Manager",
            "primary_focus": "AI Model Evaluation, Ethics/Governance, ROI Tracking, LLM Product Features, UX for AI",
            "tier1_skills": ["AI Product Strategy", "LLM Evaluation", "Product Discovery", "Metrics Tracking"],
            "tier2_skills": ["Python Basics", "UX Design", "Stakeholder Management", "Competitive Analysis"]
        }
    ],
    "Mobile Application Development": [
        {
            "id": "role_1",
            "title": "Android Software Engineer",
            "primary_focus": "Kotlin, Java, Android SDK, Jetpack Compose, Coroutines, MVVM/MVI, Retrofit, Room DB",
            "tier1_skills": ["Kotlin", "Java", "Android SDK", "Jetpack Compose", "Coroutines", "MVVM"],
            "tier2_skills": ["Dagger Hilt", "Room DB", "Retrofit", "Unit Testing", "CI/CD"]
        },
        {
            "id": "role_2",
            "title": "iOS Software Engineer",
            "primary_focus": "Swift, SwiftUI, UIKit, Combine, CoreData, Xcode, CocoaPods, REST APIs",
            "tier1_skills": ["Swift", "SwiftUI", "UIKit", "Xcode", "REST APIs"],
            "tier2_skills": ["Combine", "CoreData", "CocoaPods", "XCTest", "Fastlane"]
        },
        {
            "id": "role_3",
            "title": "Cross-Platform Mobile Engineer",
            "primary_focus": "React Native or Flutter, TypeScript/Dart, Redux/Bloc, Mobile UI/UX, Native Bridges",
            "tier1_skills": ["React Native", "Flutter", "TypeScript", "Dart", "Mobile Development"],
            "tier2_skills": ["Redux", "Firebase", "App Store Deployment", "Native Modules", "GraphQL"]
        }
    ],
    "Cybersecurity & Information Security": [
        {
            "id": "role_1",
            "title": "Application Security Engineer / Pentester",
            "primary_focus": "OWASP Top 10, SAST/DAST, Penetration Testing, Burp Suite, Secure Code Review, Vulnerability Assessment",
            "tier1_skills": ["Application Security", "Penetration Testing", "OWASP", "Burp Suite", "Vulnerability Assessment"],
            "tier2_skills": ["Python", "SAST/DAST", "Network Security", "Cryptography", "Linux"]
        },
        {
            "id": "role_2",
            "title": "Security Operations (SOC) & Incident Responder",
            "primary_focus": "SIEM (Splunk, Elastic), Threat Hunting, Incident Response, EDR, Malware Analysis, MITRE ATT&CK",
            "tier1_skills": ["SIEM", "Incident Response", "Threat Hunting", "Network Security", "Splunk"],
            "tier2_skills": ["EDR", "MITRE ATT&CK", "Wireshark", "Python Scripting", "Forensics"]
        }
    ],
    "QA, SDET & Test Automation": [
        {
            "id": "role_1",
            "title": "Software Development Engineer in Test (SDET)",
            "primary_focus": "Selenium, Playwright, Cypress, Test Automation Frameworks, API Testing (Postman/RestAssured), CI/CD Integration",
            "tier1_skills": ["Selenium", "Playwright", "Test Automation", "Java", "Python", "CI/CD"],
            "tier2_skills": ["Cypress", "Postman", "JUnit / TestNG", "RestAssured", "Docker"]
        },
        {
            "id": "role_2",
            "title": "Performance & Load Test Engineer",
            "primary_focus": "JMeter, k6, Locust, Bottleneck Analysis, APM Monitoring, Load Testing, Stress Testing",
            "tier1_skills": ["JMeter", "k6", "Performance Testing", "Load Testing", "Monitoring"],
            "tier2_skills": ["Locust", "Grafana", "SQL", "Distributed Systems", "Python"]
        }
    ],
    "Frontend & UI/UX Engineering": [
        {
            "id": "role_1",
            "title": "Senior Frontend Web Engineer",
            "primary_focus": "React / Next.js, TypeScript, State Management, Responsive Design, Web Performance, Core Web Vitals",
            "tier1_skills": ["React", "TypeScript", "JavaScript", "HTML5/CSS3", "Next.js"],
            "tier2_skills": ["Redux / Zustand", "Tailwind CSS", "Jest", "Webpack / Vite", "REST APIs"]
        },
        {
            "id": "role_2",
            "title": "Design Systems & UI Engineer",
            "primary_focus": "Component Libraries, Storybook, Accessibility (a11y), Tailwind CSS, Figma token translation",
            "tier1_skills": ["Design Systems", "Storybook", "Accessibility (WCAG)", "CSS3 / Sass", "React"],
            "tier2_skills": ["Figma", "TypeScript", "Tailwind CSS", "Micro-frontends", "UI Testing"]
        }
    ],
    "Embedded Systems & IoT Engineering": [
        {
            "id": "role_1",
            "title": "Firmware & Embedded Systems Engineer",
            "primary_focus": "Embedded C, C++, FreeRTOS, Microcontrollers (ARM Cortex, ESP32, STM32), UART/SPI/I2C, Hardware Debugging",
            "tier1_skills": ["Embedded C", "C++", "RTOS", "Microcontrollers", "Hardware Debugging"],
            "tier2_skills": ["ARM Cortex", "ESP32", "I2C / SPI / UART", "Linux Device Drivers", "Oscilloscopes"]
        }
    ],
    "Business Intelligence & Data Analytics": [
        {
            "id": "role_1",
            "title": "BI & Analytics Engineer",
            "primary_focus": "Advanced SQL, Power BI, Tableau, Data Modeling, ETL Pipelines, Stakeholder Dashboards",
            "tier1_skills": ["SQL", "Power BI", "Tableau", "Data Modeling", "Data Analysis"],
            "tier2_skills": ["Python", "dbt", "Snowflake", "Excel Modeling", "DAX"]
        }
    ]
}
