
import json
from pathlib import Path
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent
METADATA_FILE = BASE_DIR / "data" / "images.json"
OUTPUT_FILE = BASE_DIR / "data" / "image_embeddings.json"

print("Loading image metadata...")

with open(METADATA_FILE, "r", encoding="utf-8") as file:
    images = json.load(file)

print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")


texts = [
    f"{img['title']}. Keywords: {', '.join(img['keywords'])}. {img['description']}"
    for img in images
]

print("Creating image embeddings...")
vectors = model.encode(texts, normalize_embeddings=True)

# Save metadata and embeddings together
for img, vector in zip(images, vectors):
    img["embedding"] = vector.tolist()

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(images, file, indent=2)

print(f"Success! Created embeddings for {len(images)} images.")
print(f"Saved to: {OUTPUT_FILE}")
