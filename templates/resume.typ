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
  v(3pt)
  text(11pt, weight: "bold", upper(title))
  line(length: 100%, stroke: 0.5pt + gray)
  v(1pt)
}

// Header
#align(center)[
  #text(16pt, weight: "bold")[SANKETH S RAYKAR] \
  #text(9pt)[
    Bengaluru, India | +91-XXXXXXXXXX | email\@domain.com | linkedin.com/in/sanketh | github.com/sanketh
  ]
]

#section("Technical Skills")
*Core Languages:* Python, Java, SQL, TypeScript \
*Frameworks & Tools:* FastAPI, LangGraph, vLLM, Docker, Next.js \
*Cloud & DevOps:* AWS (Fargate, S3), Redis, CI/CD, Git

#section("Professional Experience")
*AI Researcher & Agentic AI Engineer* | Truefocus Automation #h(1fr) *Jul 2025 – Present* \
- Architected agentic automation workflows using LangGraph and browser automation, cutting manual testing overhead by 42%.
- Integrated local VLM and OCR pipelines to parse unstructured tabular documents with 98.4% field accuracy.
- Containerized LLM worker nodes with Docker and AWS Fargate, maintaining sub-300ms API response latencies.

#section("Key Projects")
*Autonomous Resume & ATS Optimization Engine* | *Python, LangGraph, Typst* #h(1fr) *2026* \
- Engineered a stateful multi-agent system executing OCR extraction, JD gap analysis, and automated ATS compliance scoring.
- Implemented deterministic mathematical scoring auditing that consistently yields $\ge 90\%$ keyword match against target JDs.

#section("Education")
*Bachelor of Engineering in Information Science* | CGPA: 8.7/10 #h(1fr) *2021 – 2025* \
Vivekananda Institute of Technology, Bangalore
