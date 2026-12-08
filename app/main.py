
import os
import shutil

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.rag import ingest_document, ask_question, SUPPORTED_EXTENSIONS

from pathlib import Path
from app.database import vector_store


app = FastAPI(
    title="Enterprise Document Q&A Chatbot"
)

os.makedirs("documents", exist_ok=True)


class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {
        "message": "Enterprise RAG Chatbot is running"
    }



## API 1: Upload document
@app.post("/upload")
def upload_document(file: UploadFile = File(...)):

    filename = os.path.basename(file.filename or "")
    extension = os.path.splitext(filename)[1].lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format. Upload PDF, DOCX, TXT, MD, CSV, XLSX or PPTX."
        )

    file_path = os.path.join("documents", filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        chunk_count = ingest_document(
            file_path,
            filename
        )

        return {
            "message": "Document uploaded successfully",
            "filename": filename,
            "chunks_created": chunk_count
        }

    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        file.file.close()



# API 2: Ask question

@app.post("/ask")
def ask(request: QuestionRequest):
    try:
        answer, sources = ask_question(request.question)

        return {
            "question": request.question,
            "answer": answer,
            "sources": sources
        }

    except Exception as e:
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )






@app.get("/documents")
def list_documents():
    files = []

    for file_path in Path("documents").glob("*.pdf"):
        files.append({
            "filename": file_path.name,
            "size_kb": round(file_path.stat().st_size / 1024, 2)
        })

    return {"documents": files}


@app.delete("/documents/{filename}")
def delete_document(filename: str):
    # Only allow a filename, not a folder path
    if Path(filename).name != filename or not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF filename"
        )

    file_path = Path("documents") / filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    try:
        # Delete all vector chunks belonging to this PDF
        vector_store.delete(filter={"source": filename})

        # Delete the original PDF
        file_path.unlink()

        return {
            "message": "Document deleted successfully",
            "filename": filename
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
