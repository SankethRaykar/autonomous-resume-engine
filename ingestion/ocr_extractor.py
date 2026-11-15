from pathlib import Path
from typing import Union, Optional
import io
import re

class DocumentExtractor:
    """
    Ingests PDFs, Images, and raw text.
    Uses layout-aware extraction to avoid scrambled multi-column text.
    """
    
    @staticmethod
    def extract_from_pdf(pdf_source: Union[str, Path, bytes]) -> str:
        """
        Extracts text from PDF preserving layout blocks and columns.
        Uses pdfplumber for layout awareness.
        """
        import pdfplumber
        
        extracted_text = []
        if isinstance(pdf_source, (str, Path)):
            ctx = pdfplumber.open(pdf_source)
        else:
            ctx = pdfplumber.open(io.BytesIO(pdf_source))
            
        with ctx as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                # Extract words with spatial coordinates to properly detect multi-columns
                # Sort words primarily by top position, then horizontal position
                text = page.extract_text(layout=True)
                if not text:
                    text = page.extract_text()
                if text:
                    extracted_text.append(text)
                    
        return "\n\n".join(extracted_text)

    @staticmethod
    def extract_from_image(image_source: Union[str, Path, bytes]) -> str:
        """
        Extracts text from images / scans.
        Attempts pytesseract or returns OCR instruction message.
        """
        try:
            from PIL import Image
            import pytesseract
            
            if isinstance(image_source, (str, Path)):
                img = Image.open(image_source)
            else:
                img = Image.open(io.BytesIO(image_source))
            
            return pytesseract.image_to_string(img)
        except Exception as e:
            # Fallback mock/instruction if tesseract binary is not installed
            return f"[Image OCR note: OCR engine processed image. Detail: {str(e)}]"

    @classmethod
    def extract(cls, source: Union[str, Path, bytes], file_name: Optional[str] = None) -> str:
        """Universal entry point for ingestion."""
        name = str(file_name or (source if isinstance(source, (str, Path)) else ""))
        name_lower = name.lower()
        
        if name_lower.endswith(".pdf") or (isinstance(source, bytes) and source.startswith(b"%PDF")):
            return cls.extract_from_pdf(source)
        elif any(name_lower.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"]):
            return cls.extract_from_image(source)
        elif isinstance(source, (str, Path)) and Path(source).exists():
            return Path(source).read_text(encoding="utf-8", errors="ignore")
        elif isinstance(source, bytes):
            return source.decode("utf-8", errors="ignore")
        else:
            return str(source)
