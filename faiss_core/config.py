import faiss
import os
import json
import numpy as np
from context.loader import load_resume_text, chunk_text, load_faqs
from embedding.config import model, query_model
# from sentence_transformers import SentenceTransformer
# model = SentenceTransformer("all-MiniLM-L6-v2")

index_path = "data/gemini_rag.index"
metadata_path = "data/metadata.json"

def load_all_documents():

    # Load resume
    resume_text = load_resume_text("data/resume.pdf")
    resume_strings = chunk_text(resume_text)

    resume_chunks = [
        {
            "text": text,
            "source": "resume",
            "category": "professional_background"
        }
        for text in resume_strings
    ]

    # Load FAQs
    faq_chunks = load_faqs("data/faqs.csv")
    # print(faq_chunks)
    # Combine both sources
    return resume_chunks + faq_chunks

def create_embeddings():
    # resume_text = load_resume_text("data/resume.pdf")
    # chunks = chunk_text(resume_text)
    texts = load_all_documents()
    chunks = [chunk["text"] for chunk in texts]


    # Create embeddings as float32 NumPy array
    doc_response = model(chunks)
    doc_embeddings = np.array([e.values for e in doc_response.embeddings], dtype="float32")
    faiss.normalize_L2(doc_embeddings)

# 3. BUILD & SAVE FAISS INDEX + METADATA
    dimension = doc_embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(doc_embeddings)

    os.makedirs("data", exist_ok=True)
    faiss.write_index(index, index_path)
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    return index, chunks


def load_embeddings():
    if not os.path.exists(index_path) or not os.path.exists(metadata_path):
        return create_embeddings() 
    
    loaded_index = faiss.read_index(index_path)
    with open(metadata_path, "r", encoding="utf-8") as f:
        loaded_chunks = json.load(f)

    if loaded_index.ntotal == 0 or not loaded_chunks:
        return create_embeddings()

    if loaded_index.ntotal != len(loaded_chunks):
        return create_embeddings()
        raise ValueError("FAISS index and metadata are inconsistent.")

    return loaded_index, loaded_chunks

def retrieve_context(query, top_k=3):
    query_response = query_model(query)
    query_vec = np.array([query_response.embeddings[0].values], dtype="float32")
    faiss.normalize_L2(query_vec)

    index, chunks = load_embeddings()

    scores, indices = index.search(query_vec, top_k)
    for rank, idx in enumerate(indices[0]):
        if 0 <= idx < len(chunks):
            print(f"Rank {rank + 1} (Score: {scores[0][rank]:.4f})")
            print(chunks[idx][:200], "...\n")
            print(chunks)
    # for rank, idx in enumerate(indices[0]):
    #     if 0 <= idx < len(chunks):
    #         print(f"Rank {rank + 1} (Score: {scores[0][rank]:.4f}) | Page {chunks[idx]['page']}")
    #         print(chunks[idx]["text"][:200], "...\n")
    return [chunks[i] for i in indices[0] if 0 <= i < len(chunks)]
