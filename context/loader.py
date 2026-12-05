from pypdf import PdfReader
import pandas as pd

def load_resume_text(pdf_path):
    reader = PdfReader(pdf_path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)
    # for page in reader.pages:
    #     print(page.extract_text())

def chunk_text(text, chunk_size=400, overlap=50):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end].strip())
        start += chunk_size - overlap
    return [c for c in chunks if c]

# load_resume_text('data/resume.pdf')


def load_faqs(csv_path):
    df = pd.read_csv(csv_path)

    chunks = []

    for _, row in df.iterrows():
        chunks.append({
            "text": f"Question: {row['question']}\nAnswer: {row['answer']}",
            "source": "faq",
            "category": row["category"]
        })

    return chunks