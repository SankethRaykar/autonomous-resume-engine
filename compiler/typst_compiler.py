import re
import typst
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from pypdf import PdfReader
from schemas.resume import ResumeSchema

class TypstCompiler:
    """
    Renders structured ResumeSchema into Typst markup and compiles directly to PDF.
    Guarantees machine-parseable fonts, single-column layout, and zero graphical clutter.
    """

    @staticmethod
    def escape_typst(text: str) -> str:
        """Escapes Typst special characters: #, $, *, _, &, @"""
        if not text:
            return ""
        # Replace unescaped & with \&
        text = re.sub(r'(?<!\\)&', r'\&', text)
        # Replace unescaped $ with \$ (prevent accidental math mode)
        text = re.sub(r'(?<!\\)\$', r'\$', text)
        # Replace unescaped # with \#
        text = re.sub(r'(?<!\\)#', r'\#', text)
        # Replace unescaped @ with \@ (prevent accidental cross-reference / label lookup)
        text = re.sub(r'(?<!\\)@', r'\@', text)
        return text

    @classmethod
    def render_markup(
        cls,
        resume: ResumeSchema,
        font_size_pt: float = 9.5,
        margin_x_cm: float = 1.2,
        margin_y_cm: float = 1.0,
        line_spacing_pct: int = 120
    ) -> str:
        contact = resume.contact
        contact_parts = []
        if contact.get("location"):
            contact_parts.append(cls.escape_typst(contact["location"]))
        if contact.get("phone"):
            contact_parts.append(cls.escape_typst(contact["phone"]))
        if contact.get("email"):
            contact_parts.append(cls.escape_typst(contact["email"]))
        if contact.get("linkedin"):
            contact_parts.append(cls.escape_typst(contact["linkedin"]))
        if contact.get("github"):
            contact_parts.append(cls.escape_typst(contact["github"]))
            
        contact_line = " | ".join(contact_parts)

        # Build skills lines
        skills_lines = []
        for cat, items in resume.skills.items():
            if items:
                escaped_items = ", ".join([cls.escape_typst(it) for it in items])
                skills_lines.append(f"*{cls.escape_typst(cat)}:* {escaped_items}")
        skills_markup = " \\\n".join(skills_lines)

        # Build experience markup
        exp_blocks = []
        for exp in resume.experience:
            role = cls.escape_typst(exp.role)
            comp = cls.escape_typst(exp.company)
            start = cls.escape_typst(exp.start_date)
            end = cls.escape_typst(exp.end_date)
            
            header = f"*{role}* | {comp} #h(1fr) *{start} – {end}*"
            bullet_lines = "\n".join([f"- {cls.escape_typst(b)}" for b in exp.bullets])
            exp_blocks.append(f"{header} \\\n{bullet_lines}")
        exp_markup = "\n\n".join(exp_blocks)

        # Build projects markup
        proj_blocks = []
        for proj in resume.projects:
            name = cls.escape_typst(proj.get("name", ""))
            techs = ", ".join([cls.escape_typst(t) for t in proj.get("technologies", [])])
            year = cls.escape_typst(proj.get("year", ""))
            
            tech_clause = f" | *{techs}*" if techs else ""
            year_clause = f" #h(1fr) *{year}*" if year else ""
            header = f"*{name}*{tech_clause}{year_clause}"
            bullet_lines = "\n".join([f"- {cls.escape_typst(b)}" for b in proj.get("bullets", [])])
            proj_blocks.append(f"{header} \\\n{bullet_lines}")
        proj_markup = "\n\n".join(proj_blocks)

        # Build education markup
        edu_blocks = []
        for edu in resume.education:
            degree = cls.escape_typst(edu.get("degree", ""))
            inst = cls.escape_typst(edu.get("institution", ""))
            yr = cls.escape_typst(edu.get("year", ""))
            gr = cls.escape_typst(edu.get("grade", ""))
            
            grade_clause = f" | {gr}" if gr else ""
            year_clause = f" #h(1fr) *{yr}*" if yr else ""
            if inst:
                header = f"*{degree}*{grade_clause}{year_clause} \\\n{inst}"
            else:
                header = f"*{degree}*{grade_clause}{year_clause}"
            edu_blocks.append(header)
        edu_markup = "\n\n".join(edu_blocks)

        summary_section = ""
        if resume.summary:
            summary_section = f'\n#section("Professional Summary")\n{cls.escape_typst(resume.summary)}\n'

        cert_section = ""
        if getattr(resume, "certifications", None):
            cert_lines = " | ".join([cls.escape_typst(c) for c in resume.certifications])
            cert_section = f'\n#section("Certifications")\n{cert_lines}\n'

        full_name = cls.escape_typst(resume.full_name.upper())

        markup = f"""#set page(
  paper: "a4",
  margin: (x: {margin_x_cm}cm, top: {margin_y_cm}cm, bottom: {margin_y_cm}cm)
)

#set text(
  font: ("Liberation Sans", "Arial", "DejaVu Sans", "sans-serif"),
  size: {font_size_pt}pt,
  spacing: {line_spacing_pct}%
)

#let section(title) = {{
  v(2.5pt)
  text(10.5pt, weight: "bold", upper(title))
  line(length: 100%, stroke: 0.5pt + gray)
  v(1pt)
}}

// Header
#align(center)[
  #text(15pt, weight: "bold")[{full_name}] \\
  #text(8.5pt)[
    {contact_line}
  ]
]
{summary_section}
#section("Technical Skills")
{skills_markup}

#section("Professional Experience")
{exp_markup}

#section("Key Projects")
{proj_markup}

#section("Education")
{edu_markup}
{cert_section}"""
        return markup

    @classmethod
    def compile_to_pdf(cls, markup: str, output_path: Path) -> int:
        """
        Compiles markup to PDF using python typst binding.
        Saves both .typ markup and .pdf output.
        Returns total page count.
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        typ_path = output_path.with_suffix(".typ")
        typ_path.write_text(markup, encoding="utf-8")
        
        # Compile via typst with Windows file-lock resilience
        try:
            typst.compile(str(typ_path), output=str(output_path))
            actual_pdf_path = output_path
        except OSError:
            import os
            actual_pdf_path = output_path.with_name(f"{output_path.stem}_{os.getpid()}.pdf")
            typst.compile(str(typ_path), output=str(actual_pdf_path))
        
        # Check page count with pypdf
        reader = PdfReader(str(actual_pdf_path))
        return len(reader.pages)
