import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

from pdf_processing import extract_pages, chunk_pages

BASE_DIR = Path(__file__).resolve().parent
TOPICS_DIR = BASE_DIR / "data" / "topics"

print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")


def topic_dir(topic_id):
    # letters and numbers only, so a value like "../../x" cannot leave the folder
    if not topic_id.isalnum():
        raise ValueError("Invalid topicId")
    return TOPICS_DIR / topic_id


def load_document(pdf_path, topic_id):
    chunks = chunk_pages(extract_pages(pdf_path))

    # Remove duplicate chunks
    unique = {}
    for chunk in chunks:
        unique.setdefault(chunk["text"], chunk)
    chunks = list(unique.values())

    if not chunks:
        raise ValueError("No readable text found in the PDF.")

    vectors = model.encode([c["text"] for c in chunks], normalize_embeddings=True)

    folder = topic_dir(topic_id)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
    np.save(folder / "vectors.npy", vectors)

    print(f"Saved {len(chunks)} chunks for topic {topic_id}")


def topic_exists(topic_id):
    return (topic_dir(topic_id) / "vectors.npy").exists()


def search(question, topic_id, top_k=3):
    folder = topic_dir(topic_id)
    chunks = json.loads((folder / "chunks.json").read_text(encoding="utf-8"))
    vectors = np.load(folder / "vectors.npy")

    q = model.encode(question, normalize_embeddings=True)
    scores = vectors @ q
    best = scores.argsort()[::-1][:top_k]

    return [(float(scores[i]), chunks[i]) for i in best]