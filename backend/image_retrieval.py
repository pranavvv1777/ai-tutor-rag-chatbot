
import json
from pathlib import Path
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "image_embeddings.json"

print("Loading image retrieval system...")

model = SentenceTransformer("all-MiniLM-L6-v2")

with open(DATA_FILE, "r", encoding="utf-8") as file:
    images = json.load(file)


def retrieve_image(question):
    question_vector = model.encode(
        question,
        normalize_embeddings=True
    )

    best_image = None
    best_score = -1

    for image in images:
        image_vector = image["embedding"]
        score = sum(
            a * b for a, b in zip(question_vector, image_vector)
        )

        if score > best_score:
            best_score = score
            best_image = image

    if best_score < 0.30:
        return None

    return {
        "id": best_image["id"],
        "title": best_image["title"],
        "filename": best_image["filename"],
        "image_url": f"/images/{best_image['filename']}",
        "score": round(float(best_score), 3)
    }
