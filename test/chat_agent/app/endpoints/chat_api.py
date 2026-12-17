from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

from app.embedding_model.model import GeminiEmbeddingModel
from app.vector.qdrant import QdrantVectorDB
from app.core import settings
from langchain_google_genai import ChatGoogleGenerativeAI

router = APIRouter(prefix="/rag", tags=["RAG"])

embedding_model = GeminiEmbeddingModel()

llm = ChatGoogleGenerativeAI(
    model=settings.GOOGLE_MODEL_NAME,
    google_api_key=settings.GOOGLE_API_KEY,
    temperature=0.2,
)

vector_db: QdrantVectorDB | None = None


class ChatRequest(BaseModel):
    query: str


class ChatResponse(BaseModel):
    answer: str
    sources: List[str]


@router.post("/chat", response_model=ChatResponse)
async def chat_rag(request: ChatRequest):

    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    global vector_db

    try:
        # ── Embed query ───────────────────────────────
        query_embedding = embedding_model.embedding_model.embed_query(
            request.query
        )

        # ── Connect to existing Qdrant collection ─────
        if vector_db is None:
            vector_db = QdrantVectorDB(
                vector_size=len(query_embedding)
            )

        # ── Similarity search ─────────────────────────
        results = vector_db.similarity_search(
            query_embedding=query_embedding,
            top_k=5,
        )

        if not results:
            return ChatResponse(
                answer="I don't have enough information to answer this.",
                sources=[],
            )

        # ── Context ──────────────────────────────────
        context = "\n\n".join(r["text"] for r in results)

        prompt = f"""
You are a helpful assistant.
Answer ONLY using the context below.
If the answer is not present, say you don't know.

Context:
{context}

Question:
{request.query}
"""

        response = llm.invoke(prompt)

        answer = response.content
        if isinstance(answer, list):
            answer = "".join(
                block.get("text", "") if isinstance(block, dict) else str(block)
                for block in answer
            )
        elif not isinstance(answer, str):
            answer = str(answer)

        return ChatResponse(
            answer=answer,
            sources=[
                r["metadata"].get("filename", "")
                for r in results
            ],
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))