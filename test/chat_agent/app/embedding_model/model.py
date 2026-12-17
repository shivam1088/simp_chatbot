


from typing import List
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.core import settings

load_dotenv()


class GeminiEmbeddingModel:
    """
    Gemini Embedding Wrapper (CORRECT)
    """

    def __init__(self):
        if not settings.GOOGLE_API_KEY:
            raise RuntimeError("GOOGLE_API_KEY is not set")

        self.embedding_model = GoogleGenerativeAIEmbeddings(
            model=settings.GOOGLE_EMBEDDING_MODEL_NAME,
            google_api_key=settings.GOOGLE_API_KEY,
        )

    def embed_text(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for text chunks
        """
        if not texts:
            return []

        # ✅ Correct LangChain call
        return self.embedding_model.embed_documents(texts)


def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50,
) -> List[str]:
    """
    Simple overlapping text chunking
    """
    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap

        if start < 0:
            start = 0

    return chunks