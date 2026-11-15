#set page(
  paper: "a4",
  margin: (x: 1.0cm, top: 0.8cm, bottom: 0.8cm)
)

#set text(
  font: ("Liberation Sans", "Arial", "DejaVu Sans", "sans-serif"),
  size: 8.7pt,
  spacing: 110%
)

#let section(title) = {
  v(2pt)
  text(10pt, weight: "bold", upper(title))
  line(length: 100%, stroke: 0.5pt + gray)
  v(1pt)
}

// Header
#align(center)[
  #text(14.5pt, weight: "bold")[SANKETH S RAYKAR] \
  #text(8.5pt)[
    Bengaluru, India | +91 8073373123 | #link("mailto:sanketh17062003@gmail.com")[sanketh17062003\@gmail.com] | #link("https://linkedin.com/in/Sankethraykar")[linkedin.com/in/Sankethraykar] | #link("https://github.com/SankethRaykar")[github.com/SankethRaykar]
  ]
]

#section("Professional Summary")
Information Science Engineer with strong programming foundations in Python, Java, and SQL, combined with practical experience in machine learning pipelines, Python/Selenium workflow automation, and RESTful API integration. Certified in Cloud Computing (NPTEL) with hands-on exposure to Generative AI prompting, document information extraction, and relational database management. Seeking to contribute to AI-driven automation and software engineering at HP.

#section("Technical Skills")
*Programming Languages:* Python, Java (Core Java, JDBC), SQL, C, C++, JavaScript, HTML5/CSS3 \
*AI & Document Intelligence:* Generative AI (LLM APIs), Prompt Engineering, Scikit-learn, Pandas, NumPy, Document Processing, OCR \
*Automation & RPA:* RPA \& Workflow Automation, Python Automation Scripts, Selenium WebDriver, Data Validation, Exception Handling \
*Backend & Databases:* Spring (Core, MVC), Hibernate, Django, REST APIs, MySQL, PHP \
*Cloud & DevOps:* AWS Fundamentals, Cloud Computing (NPTEL), Docker Fundamentals, Git, GitHub, CI/CD, Power BI

#section("Professional Experience")
*Java Full Stack Intern* | JSpiders #h(1fr) *Jul 2024 – Present* \
- Developed modular backend components and 8+ RESTful API endpoints utilizing Java, Spring MVC, and Hibernate, integrating with MySQL for transactional data persistence.
- Implemented structured exception-handling routines, input validation filters, and JDBC connection pooling, reducing unhandled runtime exceptions by 40% across staging tests.
- Containerized local Spring Boot service environments using Docker and Git version control, applying CI/CD pipeline automation principles across 10+ build runs.

*ML Intern* | DevMinds #h(1fr) *Jan 2023 – Dec 2023* \
- Built end-to-end predictive modeling pipelines in Python using Scikit-learn and Pandas, handling data cleaning, feature encoding, and normalization across 10,000+ records.
- Engineered Generative AI and prompt engineering workflows utilizing LLM APIs to extract structured tabular information from unstructured documents with 88% extraction precision.
- Evaluated machine learning model performance across 5-fold cross-validation, logging classification metrics (Precision, Recall, F1) and deploying testing scripts to AWS cloud infrastructure.

#section("Key Projects")
*Olympic Data Analysis & Prediction* | *Python, Streamlit, Scikit-learn, Pandas* #h(1fr) *2024* \
- Engineered an interactive Streamlit analytics dashboard to analyze and visualize multi-decade athlete performance trends across 10,000+ historical Olympic records.
- Trained machine learning classification models using Scikit-learn to predict medal outcomes based on demographic and athletic features, achieving 84% classification accuracy.

*Automated Document & Web Data Extraction Bot* | *Python, Selenium, RPA* #h(1fr) *2024* \
- Developed a Python and Selenium RPA workflow automation bot to automate multipage data extraction from web portals, eliminating manual data entry by over 60%.
- Integrated automated document and text parsing rules with built-in validation checks and structured logging, processing 50+ test document samples with zero defects.

*Crime Reporting & Case Management System* | *PHP, MySQL, JavaScript, REST APIs* #h(1fr) *2023* \
- Architected a role-based web application enabling citizens to register online grievances and police officers to track, update, and manage 100+ simulated case records.
- Designed normalized relational database schemas in MySQL across 6+ tables, implementing input sanitization, form validation, and query optimization to prevent SQL injection vulnerabilities.

#section("Education")
*B.E. in Information Science and Engineering* | CGPA: 8.7/10 #h(1fr) *2021 – Present* \
Vivekananda Institute of Technology, Bengaluru \
*Pre-University (PCMC: 82%)* – PES Pre-University College (2021) | *Secondary School (SSLC: 80%)* – SSM Public School (2019)

#section("Certifications")
NPTEL: Cloud Computing | NPTEL: The Joy of Computing using Python | NPTEL: Programming in Java | NCC Grade A Certification
