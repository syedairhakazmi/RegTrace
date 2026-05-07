import fitz  # pymupdf
import os

def parse_pdf(file_path: str) -> list:
    print(f"\n[PDF Parser] Reading: {file_path}")
    chunks = []

    if not os.path.exists(file_path):
        print(f"[PDF Parser] ERROR: File not found: {file_path}")
        return chunks

    try:
        doc = fitz.open(file_path)
        for page_num, page in enumerate(doc):
            text = page.get_text()
            paragraphs = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 50]
            for i, para in enumerate(paragraphs):
                chunks.append({
                    "id": f"p{page_num}_{i}",
                    "page": page_num + 1,
                    "text": para,
                    "source": os.path.basename(file_path)
                })
        print(f"[PDF Parser] Extracted {len(chunks)} chunks from {len(doc)} pages.")
    except Exception as e:
        print(f"[PDF Parser] ERROR: {e}")

    return chunks
