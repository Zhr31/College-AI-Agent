import io
from pypdf import PdfReader
from docx import Document
from pptx import Presentation

class ParserService:
    @staticmethod
    def extract_text_from_pdf(file_bytes):
        reader = PdfReader(io.BytesIO(file_bytes))
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text

    @staticmethod
    def extract_text_from_docx(file_bytes):
        doc = Document(io.BytesIO(file_bytes))
        text = ""
        for para in doc.paragraphs:
            text += para.text + "\n"
        return text

    @staticmethod
    def extract_text_from_pptx(file_bytes):
        prs = Presentation(io.BytesIO(file_bytes))
        text = ""
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + "\n"
        return text

    @classmethod
    def parse_file(cls, filename: str, file_bytes: bytes):
        if filename.lower().endswith('.pdf'):
            return cls.extract_text_from_pdf(file_bytes)
        elif filename.lower().endswith('.docx'):
            return cls.extract_text_from_docx(file_bytes)
        elif filename.lower().endswith('.pptx'):
            return cls.extract_text_from_pptx(file_bytes)
        else:
            raise ValueError(f"Unsupported file type: {filename}")
