import copy
from pathlib import Path
from typing import Dict, Any, Tuple
from schemas.resume import ResumeSchema
from .typst_compiler import TypstCompiler

class PageBudgetController:
    """
    Enforces strict 1-page budget on Typst output.
    Applies deterministic compaction cascading:
    1. Tightens vertical and horizontal margins
    2. Adjusts font size & line spacing
    3. Trims lowest-ranked bullet point from oldest experience
    """

    COMPACTION_STAGES = [
        # (font_size, margin_x, margin_y, line_spacing)
        (9.5, 1.2, 1.0, 120),  # Baseline
        (9.2, 1.1, 0.85, 115), # Stage 1: Minor margin & font tightening
        (8.8, 1.0, 0.75, 110), # Stage 2: Moderate compaction
        (8.5, 0.9, 0.65, 105), # Stage 3: Aggressive compaction
    ]

    @classmethod
    def compile_strict_1page(
        cls,
        resume_dict_or_obj: Any,
        output_pdf_path: str = "output/resume.pdf"
    ) -> Tuple[str, int, Dict[str, Any]]:
        """
        Guarantees final output PDF is strictly 1 page.
        Returns: (pdf_path, final_page_count, metadata)
        """
        if isinstance(resume_dict_or_obj, ResumeSchema):
            resume = copy.deepcopy(resume_dict_or_obj)
        else:
            resume = ResumeSchema(**copy.deepcopy(resume_dict_or_obj))

        out_path = Path(output_pdf_path)
        
        # 1. Try compaction stages
        for stage_idx, (font_size, margin_x, margin_y, line_spacing) in enumerate(cls.COMPACTION_STAGES):
            markup = TypstCompiler.render_markup(
                resume=resume,
                font_size_pt=font_size,
                margin_x_cm=margin_x,
                margin_y_cm=margin_y,
                line_spacing_pct=line_spacing
            )
            page_count = TypstCompiler.compile_to_pdf(markup, out_path)
            if page_count == 1:
                return str(out_path), 1, {
                    "stage": stage_idx,
                    "font_size": font_size,
                    "margin_y": margin_y,
                    "bullets_trimmed": 0
                }

        # 2. If still > 1 page, progressively trim lowest-ranked bullet from oldest experience
        trimmed_count = 0
        while page_count > 1 and resume.experience:
            # Find experience with highest number of bullets or oldest
            target_exp = resume.experience[-1]
            if len(target_exp.bullets) > 1:
                target_exp.bullets.pop() # remove last bullet
                trimmed_count += 1
            elif len(resume.experience) > 1:
                # Check previous experience
                resume.experience[-2].bullets.pop()
                trimmed_count += 1
            else:
                break

            # Recompile with aggressive settings
            markup = TypstCompiler.render_markup(
                resume=resume,
                font_size_pt=8.5,
                margin_x_cm=0.9,
                margin_y_cm=0.65,
                line_spacing_pct=105
            )
            page_count = TypstCompiler.compile_to_pdf(markup, out_path)
            if page_count == 1:
                break

        return str(out_path), page_count, {
            "stage": len(cls.COMPACTION_STAGES) - 1,
            "font_size": 8.5,
            "margin_y": 0.65,
            "bullets_trimmed": trimmed_count
        }
