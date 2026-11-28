#set page(
  paper: "a4",
  margin: (x: 1.2cm, top: 1.0cm, bottom: 1.0cm)
)

#set text(
  font: ("Liberation Sans", "Arial", "DejaVu Sans", "sans-serif"),
  size: 9.5pt,
  spacing: 120%
)

#let section(title) = {
  v(2.5pt)
  text(10.5pt, weight: "bold", upper(title))
  line(length: 100%, stroke: 0.5pt + gray)
  v(1pt)
}

// Header
#align(center)[
  #text(15pt, weight: "bold")[SANKETH S RAYKAR] \
  #text(8.5pt)[
    Bengaluru, India | email\@domain.com | linkedin.com/in/sanketh | github.com/sanketh
  ]
]

#section("Technical Skills")
*Languages:* Python, Java, SQL, TypeScript \
*Frameworks \& Tools:* Next.Js, FastAPI, LangGraph, vLLM, Apache Kafka \
*Cloud \& DevOps:* Docker, AWS, Fargate, S3, CI/CD, Git, Kubernetes, Terraform \
*Databases:* Redis, PostgreSQL

#section("Professional Experience")
*AI Researcher \& Agentic AI Engineer* | Truefocus Automation #h(1fr) *Jul 2025 – Present* \
- Architected agentic automation workflows using LangGraph and browser automation, cutting manual testing overhead by 42%, leveraging Apache Kafka (Cluster administration, topic partitions) to ensure reliable execution.
- Integrated local VLM and OCR pipelines to parse unstructured tabular documents with 98.4% field accuracy, leveraging Kubernetes (Deployment manifests, horizontal pod autoscaling) to ensure reliable execution.
- Containerized LLM worker nodes with Docker and AWS Fargate, maintaining sub-300ms API response latencies, leveraging Terraform (Infrastructure as code, remote state locking) to ensure reliable execution.
- Implemented modular components utilizing PostgreSQL (Complex query optimization, indexing), improving overall workflow efficiency by 25%.

#section("Key Projects")
*Autonomous Resume \& ATS Optimization Engine* | *Python, LangGraph, Typst* #h(1fr) *2026* \
- Engineered a stateful multi-agent system executing OCR extraction, JD gap analysis, and automated ATS compliance scoring, utilizing SQL, achieving 95%+ test pass rate across validation suites.
- Implemented deterministic mathematical scoring auditing that consistently yields >= 90% keyword match against target JDs, utilizing CI/CD to ensure reliable execution.
- Engineered integration workflows utilizing Redis, eliminating manual configuration overhead by 40%.

#section("Education")
*Bachelor of Engineering in Information Science* | CGPA: 8.7/10 #h(1fr) *2021 – 2025*

*Vivekananda Institute of Technology, Bangalore*
