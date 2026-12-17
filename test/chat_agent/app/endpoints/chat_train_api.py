from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
import uuid

from app.embedding_model.model import GeminiEmbeddingModel, chunk_text
from app.vector.qdrant import QdrantVectorDB
from app.vector.file_handler import extract_text
from app.core import settings

router = APIRouter(prefix="/rag", tags=["RAG"])

embedding_model = GeminiEmbeddingModel()

vector_db: Optional[QdrantVectorDB] = None


@router.post("/train")
async def train_rag(
    file: UploadFile = File(...),
    image_train: bool = Form(False),
):
    """
    Upload → extract → chunk → embed → store in Qdrant
    """

    if not file:
        raise HTTPException(status_code=400, detail="Provide file")

    try:
        task_id = str(uuid.uuid4())

        file_bytes = await file.read()
        if not file_bytes:
            raise HTTPException(status_code=400, detail="Empty file")

        # ── Extract text ───────────────────────────────
        raw_text = extract_text(
            file_bytes=file_bytes,
            filename=file.filename,
            image_train=image_train,
        )

        if not raw_text.strip():
            raise HTTPException(status_code=500, detail="No text extracted")

        # ── Chunk ─────────────────────────────────────
        chunks = chunk_text(raw_text)
        if not chunks:
            raise HTTPException(status_code=400, detail="No chunks created")

        # ── Embed ─────────────────────────────────────
        embeddings = embedding_model.embed_text(chunks)

        # ── Init Qdrant ───────────────────────────────
        global vector_db
        if vector_db is None:
            vector_db = QdrantVectorDB(
                vector_size=len(embeddings[0])
            )

        # ── Store ─────────────────────────────────────
        vector_db.upsert_documents(
            embeddings=embeddings,
            texts=chunks,
            metadata={
                "filename": file.filename,
                "task_id": task_id,
                "source": "upload",
            },
        )

        return {
            "status": "success",
            "task_id": task_id,
            "filename": file.filename,
            "chunks_stored": len(chunks),
            "message": "Training complete",
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))