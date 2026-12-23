
from pathlib import Path
from uuid import uuid4
import shutil

import httpx
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from search import load_document, topic_exists
from answer import answer


BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
IMAGES_DIR = PROJECT_DIR / "images"
UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(title="AI Tutor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Make PNG images accessible through URLs
app.mount(
    "/images",
    StaticFiles(directory=str(IMAGES_DIR)),
    name="images"
)


class ChatRequest(BaseModel):
    topicId: str
    question: str = Field(min_length=2, max_length=500)


@app.get("/")
def home():
    return {"message": "AI Tutor API is running!"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    topic_id = uuid4().hex

    pdf_path = UPLOAD_DIR / f"{topic_id}.pdf"

    try:
        with pdf_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        load_document(pdf_path, topic_id)

        return {
            "message": "PDF uploaded and processed successfully!",
            "topicId": topic_id,
            "filename": file.filename
        }

    except Exception as error:
        pdf_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=400,
            detail=f"Could not process PDF: {error}"
        )


@app.post("/chat")
def chat(request: ChatRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Please type a question.")

    try:
        found = topic_exists(request.topicId)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid topicId.")
    if not found:
        raise HTTPException(status_code=404, detail="Upload a PDF first.")

    try:
        result = answer(question, request.topicId)
        return result

    except httpx.HTTPError:
        raise HTTPException(
            status_code=503,
            detail="Ollama is not responding. Check that it is running and the model is pulled."
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.get("/images")
def get_images():
    import json

    metadata_path = BASE_DIR / "data" / "images.json"

    with metadata_path.open("r", encoding="utf-8") as file:
        images = json.load(file)

    return images
