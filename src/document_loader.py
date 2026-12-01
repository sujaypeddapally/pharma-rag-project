


from pathlib import Path
import pymupdf
from langchain_core.documents import Document

BASE_DIR = Path(__file__).resolve().parent.parent
PDF_FOLDER = BASE_DIR / "data" / "rag_pdfs"


def load_pdfs():
    documents = []

    pdf_files = sorted(PDF_FOLDER.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in {PDF_FOLDER}"
        )

    for pdf_path in pdf_files:
        print(f"Reading: {pdf_path.name}")

        pdf = pymupdf.open(pdf_path)

        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()

            if text:
                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": pdf_path.name,
                            "page": page_number
                        }
                    )
                )

        pdf.close()

    return documents
