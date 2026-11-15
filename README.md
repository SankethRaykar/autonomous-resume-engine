# Autonomous Resume & ATS Optimization Engine

An end-to-end multi-agent system built with **LangGraph**, **Typst**, and a **Deterministic Mathematical ATS Scoring Engine** that ingests resumes, analyzes Job Descriptions (JDs), executes Human-In-The-Loop (HITL) interrogation to bridge gaps without hallucination, enforces the Google XYZ bullet framework, audits ATS compliance ($\ge 90/100$), and compiles clean, strict 1-page PDFs.

---

## 🏗️ End-to-End System Architecture

```text
End-to-End System Architecture   [User Input: Resume Image/PDF + Target Domain / Raw JD]
                              │
                              ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ LAYER 1: Ingestion, Multi-Modal OCR & Document Structuring   │
 │ - Marker / pdfplumber layout-aware extraction               │
 │ - Canonical Structured Resume Entity Model (Pydantic)       │
 └────────────────────────────┬────────────────────────────────┘
                              ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ LAYER 2: Taxonomy Engine & Dynamic Role Branching           │
 │ - Domain Embeddings Index (Tech, DevOps, AI/ML, etc.)       │
 │ - Generates 3-5 Probabilistic Role Profiles                 │
 │ - User selects target role or provides JD                   │
 └────────────────────────────┬────────────────────────────────┘
                              ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ LAYER 3: JD Semantic Skill Extractor & Gap Analyzer         │
 │ - Hard Requirements (Tier-1) vs Soft/Tool Skills Matrix     │
 │ - Graph Skill Delta (JD Needed vs. Resume Present)          │
 └────────────────────────────┬────────────────────────────────┘
                              ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ LAYER 4: Interactive Multiple-Choice Interrogator (HITL)    │
 │ - Generates granular skill option matrices                  │
 │ - User selects proficiencies/depth to bridge gaps           │
 └────────────────────────────┬────────────────────────────────┘
                              ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ LAYER 5: ATS Optimization & Resume Synthesis Engine         │
 │ - Contextual Keyword Insertion & Synonyms                   │
 │ - Google XYZ Bullet Structure Enforcer                      │
 └────────────────────────────┬────────────────────────────────┘
                              ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ LAYER 6: Automated ATS Scoring Audit & Compilation Loop     │
 │ - Parser Audit (Taleo/Workday simulated parser)             │
 │ - Mathematical ATS Formula Scoring (Target: >=90/100)       │
 │ - If Score < 90 -> Auto-remediation feedback loop          │
 └────────────────────────────┬────────────────────────────────┘
                              ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ LAYER 7: Deterministic 1-Page Layout Compiler               │
 │ - Typst Engine (Zero visual hallucination)                  │
 │ - Automated Font/Line-Budget Compaction                     │
 └─────────────────────────────────────────────────────────────┘
```

---

## 📐 Mathematical ATS Scoring Formula

To guarantee that resumes pass enterprise ATS systems (Workday, Taleo, Greenhouse, iCIMS), the engine deterministically computes:

$$\text{ATS Score} = (0.35 \times S_{\text{parse}}) + (0.35 \times S_{\text{kw}}) + (0.15 \times S_{\text{xyz}}) + (0.15 \times S_{\text{density}})$$

| Metric Component | Weight | Deterministic Verification Rules |
| :--- | :---: | :--- |
| **Parsability ($S_{\text{parse}}$)** | **35%** | • Single-column layout (no tables, floating boxes, or icons)<br>• Standard heading tokens (`Professional Experience`, `Education`, `Technical Skills`)<br>• Standard date parsing format: `Mon YYYY – Mon YYYY` (e.g. `Jul 2025 – Present`) |
| **Keyword Match ($S_{\text{kw}}$)** | **35%** | • Jaccard similarity & semantic token matching between JD Tier-1/Tier-2 keywords and Resume tokens<br>• Presence in BOTH the Technical Skills section AND contextualized inside Experience bullets |
| **Impact / XYZ Metrics ($S_{\text{xyz}}$)** | **15%** | • $\ge 70\%$ of bullets contain quantifiable metrics (`%`, `$`, `\d+x`, `ms`, `TB`, integers)<br>• Bullets start with recognized strong action verbs (e.g., *Architected*, *Reduced*, *Engineered*, not *Worked on*) |
| **Keyword Density ($S_{\text{density}}$)** | **15%** | • Target keyword repetition capped at 2–3 occurrences across the document to prevent keyword-stuffing penalties |

If the calculated score is $< 90$, the internal **Auditor Node** injects specific diagnosis back into the LLM synthesis node to remediate bullets until $\ge 90/100$.

---

## 🛠️ Project Structure

```text
resume_agents/
├── README.md                      # Complete system documentation
├── requirements.txt               # Dependencies
├── .env.example                   # Environment configuration
├── cli.py                         # Interactive CLI runner
├── app.py                         # Streamlit Interactive Web Application
├── templates/
│   └── resume.typ                 # 1-Page ATS-compliant Typst template
├── schemas/
│   ├── resume.py                  # Canonical Pydantic ResumeSchema
│   ├── state.py                   # LangGraph AgentState TypedDict
│   └── scoring.py                 # ATSScoringReport schema
├── taxonomy/
│   ├── taxonomy_data.py           # O*NET / ESCO job classification database
│   └── engine.py                  # Similarity & role branching engine
├── ingestion/
│   ├── ocr_extractor.py           # Layout-aware PDF & Image extractor
│   └── document_parser.py         # Unstructured text to ResumeSchema parser
├── analyzer/
│   ├── jd_analyzer.py             # Tier-1 / Tier-2 skill extractor & gap analyzer
│   └── interrogator.py            # HITL MCQ option matrix generator
├── synthesizer/
│   ├── xyz_synthesizer.py         # Google XYZ bullet enforcer & keyword injector
│   └── llm_client.py              # Pluggable LLM client (Groq, Mistral, OpenAI, Gemini)
├── scorer/
│   └── ats_scorer.py              # Deterministic 4-component ATS scoring auditor
├── compiler/
│   ├── typst_compiler.py          # Typst markup renderer & PDF compiler
│   └── page_budget.py             # Strict 1-page compaction cascading controller
├── workflow/
│   └── graph.py                   # LangGraph StateGraph workflow definition
└── tests/
    ├── test_ats_scorer.py         # Mathematical scoring unit tests
    ├── test_typst_compiler.py     # Typst rendering & compilation tests
    └── test_end_to_end.py         # Full 7-layer workflow integration test
```

---

## 🚀 Getting Started

### 1. Installation

```bash
# Clone or navigate to the directory
cd "resume agents"

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Optional LLM Backend (Optional)

The engine runs completely offline in deterministic heuristic mode by default. You can optionally configure an external LLM provider by copying `.env.example` to `.env`:

```bash
cp .env.example .env
```

Supported providers: `groq`, `mistral`, `openai`, `gemini`, or `heuristic` (default).

---

## 💻 Usage

### Option A: Interactive Streamlit Web UI

Launch the rich web dashboard to upload resumes, view role branchings, answer HITL skill matrices, inspect real-time ATS gauge metrics, and download the compiled 1-page PDF:

```bash
streamlit run app.py
```

### Option B: Terminal CLI

Run the full pipeline directly in your terminal:

```bash
python cli.py
```

### Option C: Python API / LangGraph Integration

```python
from schemas.state import AgentState
from workflow.graph import resume_app

initial_state: AgentState = {
    "raw_input": open("my_resume.txt").read(),
    "target_domain": "DevOps & Cloud",
    "selected_role": "Platform / Infrastructure Engineer",
    "target_jd": open("job_description.txt").read(),
    "user_selections": {},
    "retry_count": 0
}

final_state = resume_app.invoke(initial_state)

print(f"Final ATS Score: {final_state['ats_score']:.1f}/100")
print(f"Generated PDF: {final_state['pdf_path']}")
```

---

## 🧪 Running Unit Tests

Run the full automated test suite verifying all 7 layers, scoring math, and strict 1-page budget:

```bash
python -m unittest discover tests
```
